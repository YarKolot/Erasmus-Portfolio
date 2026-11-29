import json
from django.shortcuts import render, get_object_or_404
from quiz.models import Quiz, QuizRoom

def play_quiz(request, quiz_id):
    quiz = get_object_or_404(Quiz, id=quiz_id)
    room, _ = QuizRoom.objects.get_or_create(quiz=quiz, defaults={"code": quiz.code})

    if isinstance(quiz.data, str):
        quiz_data = json.loads(quiz.data)
    else:
        quiz_data = quiz.data

    questions = quiz_data.get("questions", [])
    username = (
        request.GET.get("username")
        or (request.user.username if request.user.is_authenticated else "")
        or "Player"
    )
    is_host = bool(
        request.user.is_authenticated and
        request.user.id == quiz.owner_id and
        request.GET.get("host") == "1"
    )

    return render(request, "quiz/play_quiz.html", {
        "quiz": quiz,
        "room": room,
        "quiz_data": quiz_data,
        "questions": questions,
        "default_username": username,
        "is_host": is_host,
    })
