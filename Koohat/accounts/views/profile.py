from django.contrib.auth.decorators import login_required
from django.shortcuts import render

@login_required
def profile_view(request):
    quizzes = request.user.quizzes.all()
    return render(request, "accounts/profile.html", {
        "user": request.user,
        "quizzes": quizzes
    })