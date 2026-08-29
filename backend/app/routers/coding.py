import json

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.repositories import data as repo
from app.schemas.api import (
    CodingQuestionDetail,
    CodingQuestionListItem,
    CodingSubmitRequest,
    CodingSubmitResponse,
    TestResultOut,
    VisibleTestCase,
)
from app.services.code_runner import run_tests

router = APIRouter()


def _mask_hidden(test_cases) -> list[dict]:
    """Return full test case list but mask hidden case details for the client."""
    out = []
    for i, tc in enumerate(test_cases):
        if tc.is_hidden:
            out.append({"label": f"Hidden test {i + 1}"})
        else:
            out.append({"label": tc.description or f"Test {i + 1}"})
    return out


@router.get("/coding/questions", response_model=list[CodingQuestionListItem])
async def list_coding_questions(
    technology: str | None = None,
    difficulty: str | None = None,
    topic: str | None = None,
    db: AsyncSession = Depends(get_db),
):
    questions = await repo.list_coding_questions(db, technology, difficulty, topic)
    return [
        CodingQuestionListItem(
            id=q.id,
            technology=q.technology.slug if q.technology else "",
            topic=q.topic.slug if q.topic else "",
            difficulty=q.difficulty,
            title=q.title,
            slug=q.slug,
        )
        for q in questions
    ]


@router.get("/coding/questions/{question_id}", response_model=CodingQuestionDetail)
async def get_coding_question(question_id: str, db: AsyncSession = Depends(get_db)):
    q = await repo.get_coding_by_id(db, question_id)
    if not q:
        raise HTTPException(status_code=404, detail="Coding question not found")

    visible_tests = []
    for tc in q.test_cases:
        if not tc.is_hidden:
            visible_tests.append(VisibleTestCase(
                id=tc.id,
                description=tc.description,
                args=json.loads(tc.args),
                expected=json.loads(tc.expected),
            ))

    return CodingQuestionDetail(
        id=q.id,
        technology=q.technology.slug if q.technology else "",
        topic=q.topic.slug if q.topic else "",
        difficulty=q.difficulty,
        title=q.title,
        slug=q.slug,
        problem_statement=q.problem_statement,
        input_format=q.input_format,
        output_format=q.output_format,
        constraints=q.constraints,
        examples=json.loads(q.examples or "[]"),
        starter_code=q.starter_code,
        function_name=q.function_name,
        hints=json.loads(q.hints or "[]"),
        expected_complexity=q.expected_complexity,
        visible_tests=visible_tests,
    )


@router.post("/coding/submit", response_model=CodingSubmitResponse)
async def submit_coding(payload: CodingSubmitRequest, db: AsyncSession = Depends(get_db)):
    q = await repo.get_coding_by_id(db, payload.question_id)
    if not q:
        raise HTTPException(status_code=404, detail="Coding question not found")

    test_cases = await repo.get_test_cases(db, payload.question_id)
    if not test_cases:
        raise HTTPException(status_code=404, detail="No test cases found for this question")

    runnable = [{"args": json.loads(tc.args), "expected": json.loads(tc.expected), "description": tc.description} for tc in test_cases]

    outcome = await run_tests(payload.code, q.function_name, runnable)

    # Build the client-facing results; hidden tests get masked expected/args.
    masked_results = []
    for idx, r in enumerate(outcome["results"]):
        tc = test_cases[idx] if idx < len(test_cases) else None
        hidden = tc.is_hidden if tc else False
        masked_results.append(TestResultOut(
            status=r.get("status", "ERROR"),
            label=(f"Hidden test {idx + 1}" if hidden else r.get("label") or f"Test {idx + 1}"),
            passed=r.get("passed", False),
            input=None if hidden else r.get("input"),
            expected=None if hidden else r.get("expected"),
            actual=None if hidden else r.get("actual"),
            error=r.get("error"),
        ))

    submission = await repo.create_coding_submission(
        db,
        question_id=q.id,
        code=payload.code,
        status=outcome["status"],
        tests_passed=outcome["tests_passed"],
        tests_total=outcome["tests_total"],
        results=[r.model_dump() for r in masked_results],
    )

    return CodingSubmitResponse(
        submission_id=submission.id,
        question_id=q.id,
        status=outcome["status"],
        tests_passed=outcome["tests_passed"],
        tests_total=outcome["tests_total"],
        results=masked_results,
    )
