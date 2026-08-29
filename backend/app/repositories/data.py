import json

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models import (
    CodingQuestion,
    CodingSubmission,
    MCQuestion,
    QuizAnswer,
    QuizAttempt,
    Technology,
    TestCase,
    Topic,
)


def _json(value: str | None, default):
    if not value:
        return default
    try:
        return json.loads(value)
    except (TypeError, json.JSONDecodeError):
        return default


# ---- Technologies -----------------------------------------------------------


async def list_technologies(db: AsyncSession) -> list[dict]:
    result = await db.execute(
        select(Technology)
        .options(selectinload(Technology.topics))
        .order_by(Technology.sort_order)
    )
    techs = result.scalars().all()

    mcq_counts = dict(
        (await db.execute(
            select(MCQuestion.technology_id, func.count(MCQuestion.id))
            .where(MCQuestion.is_active.is_(True))
            .group_by(MCQuestion.technology_id)
        )).all()
    )
    coding_counts = dict(
        (await db.execute(
            select(CodingQuestion.technology_id, func.count(CodingQuestion.id))
            .where(CodingQuestion.is_active.is_(True))
            .group_by(CodingQuestion.technology_id)
        )).all()
    )

    out = []
    for t in techs:
        out.append({
            "slug": t.slug,
            "name": t.name,
            "description": t.description,
            "icon": t.icon,
            "color": t.color,
            "topics": [{"slug": tp.slug, "name": tp.name} for tp in t.topics],
            "mcq_count": mcq_counts.get(t.id, 0),
            "coding_count": coding_counts.get(t.id, 0),
        })
    return out


async def get_technology_by_slug(db: AsyncSession, slug: str) -> Technology | None:
    return (await db.execute(select(Technology).where(Technology.slug == slug))).scalar_one_or_none()


# ---- MCQ questions ---------------------------------------------------------


async def list_mcq_questions(
    db: AsyncSession,
    technology: str | None = None,
    difficulty: str | None = None,
    topic: str | None = None,
    limit: int = 20,
    offset: int = 0,
) -> tuple[list[MCQuestion], int]:
    filters = [MCQuestion.is_active.is_(True)]
    if technology:
        filters.append(MCQuestion.technology.has(Technology.slug == technology))
    if difficulty:
        filters.append(MCQuestion.difficulty == difficulty)
    if topic:
        filters.append(MCQuestion.topic.has(Topic.slug == topic))

    total = (await db.execute(
        select(func.count(MCQuestion.id)).where(*filters)
    )).scalar_one()

    result = await db.execute(
        select(MCQuestion)
        .options(selectinload(MCQuestion.technology), selectinload(MCQuestion.topic))
        .where(*filters)
        .order_by(func.random())
        .limit(limit)
        .offset(offset)
    )
    return result.scalars().all(), total


async def get_mcq_by_id(db: AsyncSession, question_id: str) -> MCQuestion | None:
    return await db.get(MCQuestion, question_id)


async def get_random_mcqs(
    db: AsyncSession, technology: str, difficulty: str, count: int
) -> list[MCQuestion]:
    result = await db.execute(
        select(MCQuestion)
        .options(selectinload(MCQuestion.technology), selectinload(MCQuestion.topic))
        .where(
            MCQuestion.is_active.is_(True),
            MCQuestion.technology.has(Technology.slug == technology),
            MCQuestion.difficulty == difficulty,
        )
        .order_by(func.random())
        .limit(count)
    )
    return result.scalars().all()


# ---- Coding questions ------------------------------------------------------


async def list_coding_questions(
    db: AsyncSession,
    technology: str | None = None,
    difficulty: str | None = None,
    topic: str | None = None,
) -> list[CodingQuestion]:
    filters = [CodingQuestion.is_active.is_(True)]
    if technology:
        filters.append(CodingQuestion.technology.has(Technology.slug == technology))
    if difficulty:
        filters.append(CodingQuestion.difficulty == difficulty)
    if topic:
        filters.append(CodingQuestion.topic.has(Topic.slug == topic))

    result = await db.execute(
        select(CodingQuestion)
        .options(selectinload(CodingQuestion.technology), selectinload(CodingQuestion.topic))
        .where(*filters)
        .order_by(CodingQuestion.difficulty, CodingQuestion.title)
    )
    return result.scalars().all()


async def get_coding_by_id(db: AsyncSession, question_id: str) -> CodingQuestion | None:
    return (await db.execute(
        select(CodingQuestion)
        .options(
            selectinload(CodingQuestion.test_cases),
            selectinload(CodingQuestion.technology),
            selectinload(CodingQuestion.topic),
        )
        .where(CodingQuestion.id == question_id)
    )).scalar_one_or_none()


async def get_test_cases(db: AsyncSession, question_id: str) -> list[TestCase]:
    result = await db.execute(
        select(TestCase).where(TestCase.coding_question_id == question_id).order_by(TestCase.id)
    )
    return result.scalars().all()


# ---- Quiz attempts ---------------------------------------------------------


async def create_quiz_attempt(
    db: AsyncSession, technology: Technology, difficulty: str, questions: list[MCQuestion]
) -> QuizAttempt:
    attempt = QuizAttempt(
        technology_id=technology.id,
        difficulty=difficulty,
        total=len(questions),
    )
    db.add(attempt)
    await db.flush()

    for q in questions:
        db.add(QuizAnswer(quiz_attempt_id=attempt.id, question_id=q.id))

    await db.commit()
    await db.refresh(attempt)
    return attempt


async def get_quiz_attempt(db: AsyncSession, attempt_id: str) -> QuizAttempt | None:
    return (await db.execute(
        select(QuizAttempt)
        .options(
            selectinload(QuizAttempt.answers).selectinload(QuizAnswer.question),
            selectinload(QuizAttempt.technology),
        )
        .where(QuizAttempt.id == attempt_id)
    )).scalar_one_or_none()


# ---- Coding submissions ----------------------------------------------------


async def create_coding_submission(
    db: AsyncSession,
    question_id: str,
    code: str,
    status: str,
    tests_passed: int,
    tests_total: int,
    results: list[dict],
) -> CodingSubmission:
    sub = CodingSubmission(
        coding_question_id=question_id,
        code=code,
        status=status,
        tests_passed=tests_passed,
        tests_total=tests_total,
        results=json.dumps(results),
    )
    db.add(sub)
    await db.commit()
    await db.refresh(sub)
    return sub


# ---- Dashboard -------------------------------------------------------------


async def dashboard_aggregates(db: AsyncSession) -> dict:
    attempts = (await db.execute(
        select(QuizAttempt)
        .options(
            selectinload(QuizAttempt.technology),
            selectinload(QuizAttempt.answers).selectinload(QuizAnswer.question).selectinload(MCQuestion.topic),
        )
    )).scalars().all()
    submissions = (await db.execute(
        select(CodingSubmission).options(
            selectinload(CodingSubmission.coding_question).selectinload(CodingQuestion.technology)
        )
    )).scalars().all()
    return {"attempts": attempts, "submissions": submissions}
