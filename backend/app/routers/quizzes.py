import json

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.database import get_db
from app.repositories import data as repo
from app.schemas.api import (
    MCQReviewOut,
    QuizResultResponse,
    QuizStartRequest,
    QuizStartResponse,
    QuizSubmitRequest,
    QuizSubmitResponse,
)
from app.services.scoring import score_quiz

router = APIRouter()


@router.post("/quizzes/start", response_model=QuizStartResponse)
async def start_quiz(payload: QuizStartRequest, db: AsyncSession = Depends(get_db)):
    settings = get_settings()
    tech = await repo.get_technology_by_slug(db, payload.technology)
    if not tech:
        raise HTTPException(status_code=404, detail="Technology not found")

    count = payload.count or settings.QUIZ_DEFAULT_COUNT
    questions = await repo.get_random_mcqs(db, payload.technology, payload.difficulty, count)
    if not questions:
        raise HTTPException(status_code=404, detail="No questions found for this technology and difficulty")

    attempt = await repo.create_quiz_attempt(db, tech, payload.difficulty, questions)

    # Re-fetch with answers loaded so question relationship is available for scoring later.
    attempt = await repo.get_quiz_attempt(db, attempt.id)

    safe_questions = []
    for a in attempt.answers:
        q = a.question
        safe_questions.append({
            "id": q.id,
            "technology": tech.slug,
            "topic": q.topic.slug if q.topic else "",
            "difficulty": q.difficulty,
            "category": getattr(q, "category", "concept"),
            "question": q.question,
            "options": json.loads(q.options),
            "tags": json.loads(q.tags or "[]"),
        })

    return QuizStartResponse(
        attempt_id=attempt.id,
        technology=tech.slug,
        difficulty=payload.difficulty,
        total=attempt.total,
        questions=safe_questions,
    )


@router.post("/quizzes/{attempt_id}/submit", response_model=QuizSubmitResponse)
async def submit_quiz(attempt_id: str, payload: QuizSubmitRequest, db: AsyncSession = Depends(get_db)):
    attempt = await repo.get_quiz_attempt(db, attempt_id)
    if not attempt:
        raise HTTPException(status_code=404, detail="Quiz attempt not found")

    selected_map = {a.question_id: a.selected_index for a in payload.answers}
    summary = score_quiz(attempt, selected_map)
    await db.commit()
    return summary


@router.get("/quizzes/{attempt_id}/result", response_model=QuizResultResponse)
async def quiz_result(attempt_id: str, db: AsyncSession = Depends(get_db)):
    attempt = await repo.get_quiz_attempt(db, attempt_id)
    if not attempt:
        raise HTTPException(status_code=404, detail="Quiz attempt not found")

    if attempt.attempted == 0 and attempt.unanswered == 0:
        raise HTTPException(status_code=400, detail="Quiz has not been submitted yet")

    questions = []
    for a in attempt.answers:
        q = a.question
        questions.append(MCQReviewOut(
            id=q.id,
            question=q.question,
            options=json.loads(q.options),
            correct_index=q.correct_index,
            explanation=q.explanation,
            selected_index=a.selected_index,
            is_correct=a.is_correct,
        ))

    return QuizResultResponse(
        attempt_id=attempt.id,
        technology=attempt.technology.slug if attempt.technology else "",
        difficulty=attempt.difficulty,
        total=attempt.total,
        attempted=attempt.attempted,
        correct=attempt.correct,
        wrong=attempt.wrong,
        unanswered=attempt.unanswered,
        percentage=attempt.percentage,
        questions=questions,
    )
