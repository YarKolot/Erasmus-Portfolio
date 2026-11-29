import json
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from django.views.decorators.csrf import csrf_exempt

@login_required
@csrf_exempt
def submit_answer(request, quiz_id):
    if request.method != "POST":
        return JsonResponse({"status": "error", "message": "POST required"}, status=400)

    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({"status": "error", "message": "Invalid JSON"}, status=400)

    q_id_raw = data.get("question_id")
    answer_raw = data.get("answer")

    if q_id_raw is None or answer_raw is None:
        return JsonResponse({"status": "error", "message": "Missing question_id or answer"}, status=400)

    # Normalize
    q_id = str(q_id_raw).strip()
    answer = str(answer_raw).strip().upper()

    if "quiz_answers" not in request.session:
        request.session["quiz_answers"] = {}
    request.session["quiz_answers"][q_id] = answer
    request.session.modified = True

    return JsonResponse({"status": "ok"})
