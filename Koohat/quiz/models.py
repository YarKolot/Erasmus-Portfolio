from django.conf import settings
from django.db import models
from django.utils import timezone


class Quiz(models.Model):
    code = models.CharField(max_length=32, unique=True, help_text='Unique quiz code')
    title = models.CharField(max_length=255)
    data = models.JSONField(help_text='JSON payload with questions, answers and correct answer')
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="quizzes"
    )

    def __str__(self):
        return f"{self.title} ({self.code})"
    
    class Meta:
        verbose_name = "Quiz"
        verbose_name_plural = "Quizzes"

    def question_count(self):
        try:
            return len(self.data.get('questions', []))
        except Exception:
            return 0


class QuizRoom(models.Model):
    STATUS_WAITING = "waiting"
    STATUS_ACTIVE = "active"
    STATUS_FINISHED = "finished"

    STATUS_CHOICES = (
        (STATUS_WAITING, "Waiting"),
        (STATUS_ACTIVE, "Active"),
        (STATUS_FINISHED, "Finished"),
    )

    quiz = models.OneToOneField(Quiz, on_delete=models.CASCADE, related_name="room")
    code = models.CharField(max_length=32, db_index=True)
    status = models.CharField(max_length=16, choices=STATUS_CHOICES, default=STATUS_WAITING)
    current_question_index = models.PositiveIntegerField(default=0)
    question_duration = models.PositiveIntegerField(default=15)
    question_started_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Quiz room"
        verbose_name_plural = "Quiz rooms"

    def __str__(self):
        return f"Room {self.code} ({self.quiz.title})"

    def start_question(self, question_index: int):
        self.current_question_index = max(0, int(question_index))
        self.question_started_at = timezone.now()
        self.save(update_fields=["current_question_index", "question_started_at", "updated_at"])


class RoomParticipant(models.Model):
    room = models.ForeignKey(QuizRoom, on_delete=models.CASCADE, related_name="participants")
    client_id = models.CharField(max_length=64)
    connection_id = models.CharField(max_length=255, blank=True, default="")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL)
    username = models.CharField(max_length=64)
    is_host = models.BooleanField(default=False)
    score = models.IntegerField(default=0)
    connected = models.BooleanField(default=True)
    joined_at = models.DateTimeField(auto_now_add=True)
    last_seen = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Room participant"
        verbose_name_plural = "Room participants"
        constraints = [
            models.UniqueConstraint(fields=["room", "client_id"], name="uq_room_participant_client")
        ]

    def __str__(self):
        return f"{self.username} @ {self.room.code}"


class PlayerAnswer(models.Model):
    participant = models.ForeignKey(RoomParticipant, on_delete=models.CASCADE, related_name="answers")
    question_index = models.PositiveIntegerField()
    answer = models.CharField(max_length=2)
    is_correct = models.BooleanField(default=False)
    points = models.IntegerField(default=0)
    answered_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Player answer"
        verbose_name_plural = "Player answers"
        constraints = [
            models.UniqueConstraint(
                fields=["participant", "question_index"],
                name="uq_participant_question_answer"
            )
        ]

    def __str__(self):
        return (
            f"{self.participant.username} q{self.question_index + 1}"
            f" -> {self.answer} ({self.points})"
        )
