import json
from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from quiz.models import Quiz

@login_required
def results(request, quiz_id):
    quiz = get_object_or_404(Quiz, id=quiz_id)

    if isinstance(quiz.data, str):
        quiz_data = json.loads(quiz.data)
    else:
        quiz_data = quiz.data

    questions = quiz_data.get("questions", [])
    user_answers = request.session.get("quiz_answers", {})

    score = 0
    rows = []

    for q in questions:
        q_id = str(q.get("id"))
        correct = q.get("correctAnswer")
        # Normalize just in case
        correct_norm = str(correct).strip().upper() if correct is not None else None
        user_answer = user_answers.get(q_id)
        user_norm = str(user_answer).strip().upper() if user_answer is not None else None

        is_correct = (user_norm == correct_norm) if (user_norm and correct_norm) else False
        if is_correct:
            score += 1

        answers_map = q.get("answers", {}) or {}
        rows.append({
            "text": q.get("text"),
            "user_answer": user_norm,
            "user_answer_text": answers_map.get(user_norm),
            "correct_answer": correct_norm,
            "correct_answer_text": answers_map.get(correct_norm),
            "is_correct": is_correct,
        })

    total = len(questions)
    percent = round((score / total) * 100) if total > 0 else 0

    return render(request, "quiz/results.html", {
        "quiz": quiz,
        "score": score,
        "total": total,
        "percent": percent,
        "results": rows
    })
