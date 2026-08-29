import json

from fastapi import APIRouter, Depends, Header, HTTPException, Query, Response
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.repositories import data as repo
from app.schemas.api import GeneratedQuestion, MCQOut
from app.services.generator import generate_question

router = APIRouter()


def _to_mcq_out(q) -> MCQOut:
    return MCQOut(
        id=q.id,
        technology=q.technology.slug if q.technology else "",
        topic=q.topic.slug if q.topic else "",
        difficulty=q.difficulty,
        category=getattr(q, "category", "concept"),
        question=q.question,
        options=json.loads(q.options),
        tags=json.loads(q.tags or "[]"),
    )


@router.get("/questions")
async def list_questions(
    technology: str | None = None,
    difficulty: str | None = None,
    topic: str | None = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    offset = (page - 1) * page_size
    questions, total = await repo.list_mcq_questions(
        db, technology=technology, difficulty=difficulty, topic=topic,
        limit=page_size, offset=offset,
    )
    return {
        "items": [_to_mcq_out(q).model_dump() for q in questions],
        "total": total,
        "page": page,
        "page_size": page_size,
    }


@router.get("/questions/generate", response_model=GeneratedQuestion)
async def generate_new_question(
    technology: str,
    response: Response,
    category: str | None = Query(default=None, pattern="^(definition|use-case|real-world|logical)$"),
    seed: str | None = None,
    exclude: str | None = Query(default=None, description="Comma-separated question keywords or titles to exclude"),
    provider: str | None = Query(default=None, description="AI Provider: 'gemini', 'openai', or 'builtin'"),
    api_key: str | None = Query(default=None, description="Custom API key"),
    model: str | None = Query(default=None, description="Custom model name"),
    x_ai_provider: str | None = Header(default=None, alias="X-AI-Provider"),
    x_ai_api_key: str | None = Header(default=None, alias="X-AI-Api-Key"),
    x_ai_model: str | None = Header(default=None, alias="X-AI-Model"),
    _t: str | None = Query(default=None, description="Cache buster timestamp"),
    db: AsyncSession = Depends(get_db),
):
    response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
    response.headers["Pragma"] = "no-cache"

    effective_provider = provider or x_ai_provider
    effective_api_key = api_key or x_ai_api_key
    effective_model = model or x_ai_model

    exclude_list = [x.strip() for x in exclude.split(",") if x.strip()] if exclude else []
    result = await generate_question(
        db,
        technology,
        category,
        seed=seed,
        exclude=exclude_list,
        provider=effective_provider,
        api_key=effective_api_key,
        model=effective_model,
    )
    if "error" in result:
        status_code = result.get("status_code", 400)
        raise HTTPException(status_code=status_code, detail=result["error"])
    return result


@router.get("/questions/{question_id}")
async def get_question(question_id: str, db: AsyncSession = Depends(get_db)):
    q = await repo.get_mcq_by_id(db, question_id)
    if not q:
        raise HTTPException(status_code=404, detail="Question not found")
    return _to_mcq_out(q).model_dump()
