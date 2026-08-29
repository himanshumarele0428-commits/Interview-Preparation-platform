from app.models import QuizAttempt


def score_quiz(attempt: QuizAttempt, selected_map: dict[str, int | None]) -> dict:
    total = attempt.total or 0
    attempted = 0
    correct = 0
    wrong = 0
    unanswered = 0

    for answer in attempt.answers:
        selected = selected_map.get(answer.question_id)
        if selected is None:
            unanswered += 1
            continue
        attempted += 1
        is_correct = selected == answer.question.correct_index
        answer.selected_index = selected
        answer.is_correct = is_correct
        if is_correct:
            correct += 1
        else:
            wrong += 1

    percentage = round((correct / total) * 100, 1) if total > 0 else 0.0

    attempt.attempted = attempted
    attempt.correct = correct
    attempt.wrong = wrong
    attempt.unanswered = unanswered
    attempt.percentage = percentage

    return {
        "attempt_id": attempt.id,
        "total": total,
        "attempted": attempted,
        "correct": correct,
        "wrong": wrong,
        "unanswered": unanswered,
        "percentage": percentage,
    }
