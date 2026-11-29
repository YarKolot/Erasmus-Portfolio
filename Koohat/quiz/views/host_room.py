from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from quiz.models import Quiz, QuizRoom

@login_required
def host_room(request, quiz_id):
    quiz = get_object_or_404(Quiz, id=quiz_id, owner=request.user)
    room, _ = QuizRoom.objects.get_or_create(quiz=quiz, defaults={"code": quiz.code})
    return render(request, "quiz/host_room.html", {
        "quiz": quiz,
        "room": room,
    })
