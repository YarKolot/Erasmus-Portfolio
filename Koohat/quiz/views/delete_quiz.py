from django.shortcuts import redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from quiz.models import Quiz

@login_required
def delete_quiz(request, quiz_id):
    quiz = get_object_or_404(Quiz, id=quiz_id, owner=request.user)
    quiz.delete()
    return redirect("profile")
