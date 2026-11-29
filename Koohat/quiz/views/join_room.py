from django.http import JsonResponse
from django.shortcuts import render

from quiz.models import Quiz


def join_room(request):
    default_username = request.user.username if request.user.is_authenticated else ""
    return render(request, 'quiz/join_room.html', {
        "default_username": default_username,
    })


def resolve_room_code(request):
    code = str(request.GET.get("code") or "").strip().upper()
    if not code:
        return JsonResponse({"ok": False, "message": "Missing code"}, status=400)

    quiz = Quiz.objects.filter(code=code).only("id", "code").first()
    if quiz is None:
        return JsonResponse({"ok": False, "message": "Room not found"}, status=404)

    return JsonResponse({
        "ok": True,
        "quiz_id": quiz.id,
        "room_code": quiz.code,
    })