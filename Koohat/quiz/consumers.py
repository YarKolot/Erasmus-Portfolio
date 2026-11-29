import json
import logging
import asyncio
from datetime import timedelta

from channels.db import database_sync_to_async
from channels.generic.websocket import AsyncJsonWebsocketConsumer
from django.db.models import F
from django.db.models import Q
from django.utils import timezone

from .models import PlayerAnswer, Quiz, QuizRoom, RoomParticipant


logger = logging.getLogger(__name__)
ROOM_TIMER_TASKS: dict[int, asyncio.Task] = {}


class QuizRoomConsumer(AsyncJsonWebsocketConsumer):
    async def connect(self):
        try:
            self.quiz_id = int(self.scope["url_route"]["kwargs"]["quiz_id"])
            self.group_name = f"quiz_room_{self.quiz_id}"
            self.participant_id = None
            self.is_host = False

            logger.info(
                "WS connect attempt room=%s user=%s",
                self.group_name,
                getattr(self.scope.get("user"), "username", "anonymous"),
            )

            exists = await self._quiz_exists()
            if not exists:
                logger.warning("WS connect rejected: quiz does not exist quiz_id=%s", self.quiz_id)
                await self.close(code=4004)
                return

            await self.channel_layer.group_add(self.group_name, self.channel_name)
            await self.accept()
            await self.send_json({"type": "connected"})
            logger.info("WS connected room=%s", self.group_name)
        except Exception:
            logger.exception("WS connect failed")
            await self.close(code=1011)

    async def disconnect(self, close_code):
        logger.info(
            "WS disconnect room=%s close_code=%s participant_id=%s",
            getattr(self, "group_name", "unknown"),
            close_code,
            self.participant_id,
        )
        if self.participant_id is not None:
            await self._set_participant_connected(self.participant_id, False, self.channel_name)
            await self._broadcast_lobby_update()

        await self.channel_layer.group_discard(self.group_name, self.channel_name)

    async def receive_json(self, content, **kwargs):
        try:
            action = content.get("action")
            logger.info("WS receive room=%s action=%s", getattr(self, "group_name", "unknown"), action)

            if action == "join":
                await self._handle_join(content)
                return

            if action == "start_quiz":
                await self._handle_start_quiz()
                return

            if action == "submit_answer":
                await self._handle_submit_answer(content)
                return

            if action == "get_summary":
                await self._send_personal_summary()
                return
        except Exception:
            logger.exception("WS receive failed room=%s", getattr(self, "group_name", "unknown"))
            await self.send_json({"type": "error", "message": "Internal websocket error"})

    async def _handle_join(self, content):
        username = str(content.get("username") or "").strip()
        if not username:
            username = "Player"

        client_id = str(content.get("client_id") or "").strip()
        if not client_id:
            await self.send_json({"type": "error", "message": "Missing client_id"})
            return

        wants_host = bool(content.get("is_host"))
        participant_data = await self._upsert_participant(username, client_id, wants_host, self.channel_name)
        self.participant_id = participant_data["id"]
        self.is_host = participant_data["is_host"]

        room_snapshot = await self._build_room_snapshot()
        await self.send_json({
            "type": "state_sync",
            **room_snapshot,
            "self": {
                "username": participant_data["username"],
                "is_host": participant_data["is_host"],
            },
        })

        if room_snapshot.get("room", {}).get("status") == QuizRoom.STATUS_FINISHED:
            summary = await self._build_personal_summary(self.participant_id)
            await self.send_json({"type": "summary", "summary": summary})

        await self._broadcast_lobby_update()

    async def _handle_start_quiz(self):
        if not self.is_host:
            await self.send_json({"type": "error", "message": "Only host can start quiz"})
            return

        result = await self._start_quiz()
        if not result["ok"]:
            await self.send_json({"type": "error", "message": result["message"]})
            return

        await self.channel_layer.group_send(
            self.group_name,
            {
                "type": "quiz_started",
                "question": result["question"],
            },
        )
        await self._schedule_timer_for_question(result["question"])
        await self._broadcast_lobby_update()

    async def _handle_submit_answer(self, content):
        if self.participant_id is None:
            await self.send_json({"type": "error", "message": "Join room first"})
            return

        answer = str(content.get("answer") or "").strip().upper()
        submitted_question_index = content.get("question_index")
        try:
            submitted_question_index = int(submitted_question_index)
        except (TypeError, ValueError):
            submitted_question_index = None

        if not answer:
            await self.send_json({"type": "answer_ack", "accepted": False, "reason": "missing_answer"})
            return

        result = await self._submit_answer(self.participant_id, answer, submitted_question_index)
        await self.send_json({"type": "answer_ack", **result})

        if result.get("accepted"):
            await self._broadcast_lobby_update()

    async def _broadcast_lobby_update(self):
        snapshot = await self._build_lobby_payload()
        await self.channel_layer.group_send(
            self.group_name,
            {
                "type": "lobby_update",
                "payload": snapshot,
            },
        )

    async def lobby_update(self, event):
        await self.send_json({"type": "lobby_update", **event["payload"]})

    async def quiz_started(self, event):
        await self.send_json({"type": "quiz_started", "question": event["question"]})

    async def question_update(self, event):
        await self.send_json({"type": "question", "question": event["question"]})

    async def quiz_finished(self, event):
        summary = []
        if self.participant_id:
            summary = await self._build_personal_summary(self.participant_id)
        await self.send_json({
            "type": "quiz_finished",
            "leaderboard": event["leaderboard"],
            "summary": summary,
        })

    async def _send_personal_summary(self):
        if not self.participant_id:
            await self.send_json({"type": "summary", "summary": []})
            return

        summary = await self._build_personal_summary(self.participant_id)
        await self.send_json({"type": "summary", "summary": summary})

    async def _schedule_timer_for_question(self, question):
        room_id = self.quiz_id
        existing_task = ROOM_TIMER_TASKS.get(room_id)
        if existing_task and not existing_task.done():
            existing_task.cancel()

        duration = int(question.get("duration") or 15)
        question_index = int(question.get("index") or 0)

        async def timer_worker():
            try:
                await asyncio.sleep(max(1, duration))
                result = await self._advance_question_after_timer(question_index)

                if result["status"] == "finished":
                    await self.channel_layer.group_send(
                        self.group_name,
                        {
                            "type": "quiz_finished",
                            "leaderboard": result["leaderboard"],
                        },
                    )
                    await self._broadcast_lobby_update()
                    ROOM_TIMER_TASKS.pop(room_id, None)
                    return

                if result["status"] == "ok":
                    await self.channel_layer.group_send(
                        self.group_name,
                        {
                            "type": "question_update",
                            "question": result["question"],
                        },
                    )
                    await self._broadcast_lobby_update()
                    await self._schedule_timer_for_question(result["question"])
                    return

                ROOM_TIMER_TASKS.pop(room_id, None)
            except asyncio.CancelledError:
                pass
            except Exception:
                logger.exception("Timer worker failed room=%s", self.group_name)
                ROOM_TIMER_TASKS.pop(room_id, None)

        ROOM_TIMER_TASKS[room_id] = asyncio.create_task(timer_worker())

    @database_sync_to_async
    def _quiz_exists(self):
        return Quiz.objects.filter(id=self.quiz_id).exists()

    @database_sync_to_async
    def _upsert_participant(self, username: str, client_id: str, wants_host: bool, connection_id: str):
        quiz = Quiz.objects.select_related("owner").get(id=self.quiz_id)
        room, _ = QuizRoom.objects.get_or_create(quiz=quiz, defaults={"code": quiz.code})

        user = self.scope.get("user")
        can_host = bool(user and user.is_authenticated and quiz.owner_id == user.id)
        is_host = wants_host and can_host

        if room.status == QuizRoom.STATUS_FINISHED:
            room.status = QuizRoom.STATUS_WAITING
            room.current_question_index = 0
            room.question_started_at = None
            room.save(update_fields=["status", "current_question_index", "question_started_at", "updated_at"])
            RoomParticipant.objects.filter(room=room).update(score=0)
            PlayerAnswer.objects.filter(participant__room=room).delete()

        participant, _ = RoomParticipant.objects.update_or_create(
            room=room,
            client_id=client_id,
            defaults={
                "username": username[:64],
                "is_host": is_host,
                "connected": True,
                "connection_id": connection_id,
                "user": user if user and user.is_authenticated else None,
            },
        )

        if is_host:
            RoomParticipant.objects.filter(room=room, is_host=True).exclude(id=participant.id).update(is_host=False)

        return {"id": participant.id, "username": participant.username, "is_host": participant.is_host}

    @database_sync_to_async
    def _set_participant_connected(self, participant_id: int, connected: bool, connection_id: str | None = None):
        queryset = RoomParticipant.objects.filter(id=participant_id)
        if connection_id is not None:
            queryset = queryset.filter(connection_id=connection_id)

        update_payload = {
            "connected": connected,
            "last_seen": timezone.now(),
        }

        if not connected:
            update_payload["connection_id"] = ""

        queryset.update(**update_payload)

    @database_sync_to_async
    def _build_lobby_payload(self):
        room = QuizRoom.objects.select_related("quiz").get(quiz_id=self.quiz_id)
        participants = list(
            room.participants.filter(connected=True)
            .order_by("joined_at")
            .values("username", "is_host", "score")
        )
        return {
            "room": {
                "code": room.code,
                "status": room.status,
                "quiz_title": room.quiz.title,
                "players_count": len(participants),
            },
            "participants": participants,
        }

    @database_sync_to_async
    def _build_room_snapshot(self):
        room = QuizRoom.objects.select_related("quiz").get(quiz_id=self.quiz_id)
        questions = self._get_questions(room.quiz)

        lobby = {
            "room": {
                "code": room.code,
                "status": room.status,
                "quiz_title": room.quiz.title,
                "players_count": room.participants.filter(connected=True).count(),
            },
            "participants": list(
                room.participants.filter(connected=True)
                .order_by("joined_at")
                .values("username", "is_host", "score")
            ),
        }

        if room.status == QuizRoom.STATUS_ACTIVE and questions:
            question = self._serialize_question(room, questions)
            return {**lobby, "active_question": question}

        if room.status == QuizRoom.STATUS_FINISHED:
            leaderboard = list(self._leaderboard_queryset(room).values("username", "score"))
            return {**lobby, "leaderboard": leaderboard}

        return lobby

    @database_sync_to_async
    def _start_quiz(self):
        quiz = Quiz.objects.get(id=self.quiz_id)
        room, _ = QuizRoom.objects.get_or_create(quiz=quiz, defaults={"code": quiz.code})
        questions = self._get_questions(quiz)
        if not questions:
            return {"ok": False, "message": "Quiz has no questions"}

        room.participants.filter(connected=False).delete()
        room.status = QuizRoom.STATUS_ACTIVE
        room.current_question_index = 0
        room.question_started_at = timezone.now()
        room.save(update_fields=["status", "current_question_index", "question_started_at", "updated_at"])

        room.participants.update(score=0)
        PlayerAnswer.objects.filter(participant__room=room).delete()

        return {"ok": True, "question": self._serialize_question(room, questions)}

    def _advance_question_sync(self):
        quiz = Quiz.objects.get(id=self.quiz_id)
        room = QuizRoom.objects.get(quiz=quiz)
        questions = self._get_questions(quiz)

        if room.status != QuizRoom.STATUS_ACTIVE:
            return {"status": "error", "message": "Quiz is not active"}

        next_index = room.current_question_index + 1
        if next_index >= len(questions):
            room.status = QuizRoom.STATUS_FINISHED
            room.question_started_at = None
            room.save(update_fields=["status", "question_started_at", "updated_at"])

            leaderboard = list(self._leaderboard_queryset(room).values("username", "score"))
            return {"status": "finished", "leaderboard": leaderboard}

        room.current_question_index = next_index
        room.question_started_at = timezone.now()
        room.save(update_fields=["current_question_index", "question_started_at", "updated_at"])

        return {"status": "ok", "question": self._serialize_question(room, questions)}

    @database_sync_to_async
    def _advance_question(self):
        return self._advance_question_sync()

    @database_sync_to_async
    def _advance_question_after_timer(self, expected_index: int):
        quiz = Quiz.objects.get(id=self.quiz_id)
        room = QuizRoom.objects.get(quiz=quiz)

        if room.status != QuizRoom.STATUS_ACTIVE:
            return {"status": "error", "message": "Quiz is not active"}

        if room.current_question_index != expected_index:
            return {"status": "error", "message": "Question already advanced"}

        return self._advance_question_sync()

    @database_sync_to_async
    def _submit_answer(self, participant_id: int, answer: str, submitted_question_index: int | None):
        participant = RoomParticipant.objects.select_related("room", "room__quiz").get(id=participant_id)
        room = participant.room

        if room.status != QuizRoom.STATUS_ACTIVE:
            return {"accepted": False, "reason": "quiz_not_active"}

        questions = self._get_questions(room.quiz)
        if room.current_question_index >= len(questions):
            return {"accepted": False, "reason": "invalid_question"}

        if submitted_question_index is None or submitted_question_index != room.current_question_index:
            return {"accepted": False, "reason": "stale_question"}

        if room.question_started_at:
            lock_at = room.question_started_at + timedelta(seconds=int(room.question_duration))
            if timezone.now() >= lock_at:
                return {"accepted": False, "reason": "question_locked"}

        if PlayerAnswer.objects.filter(
            participant=participant,
            question_index=room.current_question_index,
        ).exists():
            return {"accepted": False, "reason": "already_answered"}

        question = questions[room.current_question_index]
        correct_answer = str(question.get("correctAnswer") or "").strip().upper()
        is_correct = answer == correct_answer

        elapsed_seconds = 0
        if room.question_started_at:
            elapsed_delta = timezone.now() - room.question_started_at
            elapsed_seconds = max(0, int(elapsed_delta.total_seconds()))

        remaining = max(0, int(room.question_duration) - elapsed_seconds)
        points = (1000 + remaining * 10) if is_correct else 0

        PlayerAnswer.objects.create(
            participant=participant,
            question_index=room.current_question_index,
            answer=answer[:2],
            is_correct=is_correct,
            points=points,
        )

        if points > 0:
            RoomParticipant.objects.filter(id=participant.id).update(score=F("score") + points)

        return {
            "accepted": True,
        }

    def _leaderboard_queryset(self, room: QuizRoom):
        return (
            room.participants
            .filter(Q(connected=True) | Q(answers__isnull=False))
            .distinct()
            .order_by("-score", "joined_at")
        )

    @database_sync_to_async
    def _build_personal_summary(self, participant_id: int):
        participant = RoomParticipant.objects.select_related("room", "room__quiz").get(id=participant_id)
        questions = self._get_questions(participant.room.quiz)

        answers_by_index = {
            item["question_index"]: item
            for item in PlayerAnswer.objects.filter(participant=participant).values(
                "question_index",
                "answer",
                "is_correct",
                "points",
            )
        }

        rows = []
        for index, question in enumerate(questions):
            answer_item = answers_by_index.get(index)
            correct_key = str(question.get("correctAnswer") or "").strip().upper()
            user_key = (answer_item.get("answer") if answer_item else None)
            answers_map = question.get("answers", {}) or {}

            rows.append({
                "question_index": index,
                "question_text": question.get("text", ""),
                "correct_key": correct_key,
                "correct_text": answers_map.get(correct_key),
                "user_key": user_key,
                "user_text": answers_map.get(user_key) if user_key else None,
                "is_correct": bool(answer_item and answer_item.get("is_correct")),
                "points": int(answer_item.get("points") or 0) if answer_item else 0,
            })

        return rows

    def _get_questions(self, quiz: Quiz):
        if isinstance(quiz.data, str):
            try:
                quiz_data = json.loads(quiz.data)
            except json.JSONDecodeError:
                return []
        else:
            quiz_data = quiz.data or {}
        return quiz_data.get("questions", [])

    def _serialize_question(self, room: QuizRoom, questions):
        index = int(room.current_question_index)
        question = questions[index]
        started_at = room.question_started_at or timezone.now()
        return {
            "index": index,
            "total": len(questions),
            "id": question.get("id", index + 1),
            "text": question.get("text", ""),
            "answers": question.get("answers", {}),
            "duration": room.question_duration,
            "started_at": started_at.isoformat(),
        }
