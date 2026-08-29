from types import SimpleNamespace


def _make_attempt(questions):
    attempt = SimpleNamespace(id="test-attempt", total=len(questions))
    attempt.answers = []
    for q in questions:
        question = SimpleNamespace(correct_index=q["correct_index"])
        ans = SimpleNamespace(
            question_id=q["id"],
            question=question,
            selected_index=None,
            is_correct=False,
        )
        attempt.answers.append(ans)
    return attempt


def test_scoring_perfect():
    from app.services.scoring import score_quiz

    questions = [{"id": "q1", "correct_index": 0}, {"id": "q2", "correct_index": 1}]
    attempt = _make_attempt(questions)
    summary = score_quiz(attempt, {"q1": 0, "q2": 1})
    assert summary == {
        "attempt_id": "test-attempt",
        "total": 2,
        "attempted": 2,
        "correct": 2,
        "wrong": 0,
        "unanswered": 0,
        "percentage": 100.0,
    }


def test_scoring_mixed():
    from app.services.scoring import score_quiz

    questions = [
        {"id": "q1", "correct_index": 0},
        {"id": "q2", "correct_index": 1},
        {"id": "q3", "correct_index": 2},
    ]
    attempt = _make_attempt(questions)
    summary = score_quiz(attempt, {"q1": 0, "q2": 0, "q3": None})
    assert summary["total"] == 3
    assert summary["correct"] == 1
    assert summary["wrong"] == 1
    assert summary["unanswered"] == 1
    assert summary["attempted"] == 2


def test_scoring_75_percent_example():
    """Mirror the requirement example: 20 total, 15 correct, 4 wrong, 1 unanswered = 75%."""
    from app.services.scoring import score_quiz

    questions = [{"id": f"q{i}", "correct_index": 0} for i in range(20)]
    attempt = _make_attempt(questions)
    selected = {}
    for i in range(20):
        if i < 15:
            selected[f"q{i}"] = 0  # correct
        elif i < 19:
            selected[f"q{i}"] = 1  # wrong
        # q19 left unanswered
    summary = score_quiz(attempt, selected)
    assert summary["total"] == 20
    assert summary["correct"] == 15
    assert summary["wrong"] == 4
    assert summary["unanswered"] == 1
    assert summary["percentage"] == 75.0


def test_scoring_empty():
    from app.services.scoring import score_quiz

    attempt = _make_attempt([])
    summary = score_quiz(attempt, {})
    assert summary["total"] == 0
    assert summary["percentage"] == 0.0
