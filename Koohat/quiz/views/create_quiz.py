from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.urls import reverse
import json
import secrets
from quiz.models import Quiz

@login_required
def create_quiz(request):
    if request.method == 'POST':
        title = request.POST.get('title', '').strip()
        try:
            question_count = int(request.POST.get('question_count', '0'))
        except ValueError:
            question_count = 0

        errors = []
        questions = []

        if not title:
            errors.append('Missing quiz title.')

        for i in range(question_count):
            qprefix = f'questions-{i}'
            qtext = request.POST.get(f'{qprefix}-text', '').strip()
            qtype = request.POST.get(f'{qprefix}-type', '2')
            try:
                option_count = int(qtype)
            except Exception:
                option_count = 2

            if not qtext:
                errors.append(f'Missing text for question {i + 1}.')

            opts = ['A', 'B', 'C', 'D'][:option_count]
            answers = {}
            for L in opts:
                a = request.POST.get(f'{qprefix}-answer-{L}', '').strip()
                if not a:
                    errors.append(f'Missing answer {L} for question {i + 1}.')
                answers[L] = a

            correct = request.POST.get(f'{qprefix}-correct', '')
            if correct not in opts:
                errors.append(f'Invalid correct answer for question {i + 1}.')

            questions.append({
                'id': i + 1,
                'text': qtext,
                'type': 'AB' if option_count == 2 else 'ABCD',
                'answers': answers,
                'correctAnswer': correct,
            })

        if errors:
            for e in errors:
                messages.error(request, e)

                old = {
                    'title': title,
                    'questions': questions,
                }
                return render(
                    request,
                    'quiz/create_quiz.html',
                    {
                        'old_data_json': json.dumps(old),
                        'old_question_count': question_count,
                        'old': old
                    }
                )

        for _ in range(5):
            code = secrets.token_urlsafe(4).upper().replace('-', '')[:6]
            if not Quiz.objects.filter(code=code).exists():
                break

        data = {'title': title, 'questions': questions}
        q = Quiz.objects.create(
            code=code,
            title=title,
            data=data,
            owner=request.user   # assign quiz to logged-in user
        )
        messages.success(request, f'Quiz has been saved successfully. Code: {q.code}')
        return redirect(reverse('create_quiz'))

    return render(request, 'quiz/create_quiz.html')
