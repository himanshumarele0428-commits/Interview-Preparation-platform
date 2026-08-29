import json
import logging
from pathlib import Path

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import CodingQuestion, Difficulty, MCQuestion, Technology, TestCase, Topic

logger = logging.getLogger(__name__)

SEED_DIR = Path(__file__).resolve().parent.parent / "seed_data"


async def _seed_base(db: AsyncSession) -> dict[str, dict]:
    """Load technologies, topics, and difficulties; return id maps."""
    base = json.loads((SEED_DIR / "base.json").read_text(encoding="utf-8"))

    tech_map: dict[str, dict] = {}
    for i, d in enumerate(base["difficulties"]):
        existing = (await db.execute(select(Difficulty).where(Difficulty.slug == d["slug"]))).scalar_one_or_none()
        if not existing:
            db.add(Difficulty(**d))
    await db.flush()

    for t in base["technologies"]:
        tech = (await db.execute(select(Technology).where(Technology.slug == t["slug"]))).scalar_one_or_none()
        if not tech:
            tech = Technology(
                slug=t["slug"],
                name=t["name"],
                description=t.get("description", ""),
                icon=t.get("icon", ""),
                color=t.get("color", "#6366f1"),
                sort_order=t.get("sort_order", 0),
            )
            db.add(tech)
            await db.flush()
        tech_map[t["slug"]] = {"id": tech.id}

        topic_map = {}
        for topic in t["topics"]:
            existing = (await db.execute(
                select(Topic).where(Topic.technology_id == tech.id, Topic.slug == topic["slug"])
            )).scalar_one_or_none()
            if not existing:
                existing = Topic(technology_id=tech.id, slug=topic["slug"], name=topic["name"])
                db.add(existing)
                await db.flush()
            topic_map[topic["slug"]] = existing.id
        tech_map[t["slug"]]["topics"] = topic_map

    await db.commit()
    return tech_map


async def _seed_mcqs(db: AsyncSession, tech_map: dict[str, dict]) -> int:
    added = 0
    file_patterns = ["mcq_{slug}.json", "extra_{slug}.json"]
    for slug in ["javascript", "typescript", "playwright"]:
        for pattern in file_patterns:
            path = SEED_DIR / pattern.format(slug=slug)
            if not path.is_file():
                continue
            data = json.loads(path.read_text(encoding="utf-8"))
            tech_id = tech_map[data["technology"]]["id"]
            topic_map = tech_map[data["technology"]]["topics"]

            for q in data["questions"]:
                topic_id = topic_map.get(q.get("topic_slug"))
                existing = (await db.execute(
                    select(MCQuestion).where(MCQuestion.question == q["question"], MCQuestion.technology_id == tech_id)
                )).scalar_one_or_none()
                if existing:
                    continue
                db.add(MCQuestion(
                    technology_id=tech_id,
                    topic_id=topic_id,
                    difficulty=q["difficulty"],
                    category=q.get("category", "concept"),
                    question=q["question"],
                    options=json.dumps(q["options"]),
                    correct_index=q["correct_index"],
                    explanation=q.get("explanation", ""),
                    tags=json.dumps(q.get("tags", [])),
                    is_active=True,
                ))
                added += 1
    await db.commit()
    return added


async def _seed_coding(db: AsyncSession, tech_map: dict[str, dict]) -> int:
    added = 0
    for slug in ["javascript", "typescript", "playwright"]:
        path = SEED_DIR / f"coding_{slug}.json"
        if not path.is_file():
            continue
        data = json.loads(path.read_text(encoding="utf-8"))
        tech_id = tech_map[data["technology"]]["id"]
        topic_map = tech_map[data["technology"]]["topics"]

        for p in data["problems"]:
            topic_id = topic_map.get(p.get("topic_slug"))
            existing = (await db.execute(
                select(CodingQuestion).where(CodingQuestion.slug == p["slug"], CodingQuestion.technology_id == tech_id)
            )).scalar_one_or_none()
            if existing:
                continue
            cq = CodingQuestion(
                technology_id=tech_id,
                topic_id=topic_id,
                difficulty=p["difficulty"],
                title=p["title"],
                slug=p["slug"],
                problem_statement=p["problem_statement"],
                input_format=p.get("input_format", ""),
                output_format=p.get("output_format", ""),
                constraints=p.get("constraints", ""),
                examples=json.dumps(p.get("examples", [])),
                starter_code=p.get("starter_code", ""),
                function_name=p["function_name"],
                hints=json.dumps(p.get("hints", [])),
                solution_code=p.get("solution_code", ""),
                solution_explanation=p.get("solution_explanation", ""),
                expected_complexity=p.get("expected_complexity", ""),
                is_active=True,
            )
            db.add(cq)
            await db.flush()

            for tc in p.get("test_cases", []):
                db.add(TestCase(
                    coding_question_id=cq.id,
                    is_hidden=tc.get("is_hidden", False),
                    args=json.dumps(tc["args"]),
                    expected=json.dumps(tc["expected"]),
                    description=tc.get("description", ""),
                ))
            added += 1
    await db.commit()
    return added


async def seed_if_empty(db: AsyncSession) -> dict:
    """Seed the database if it has no technologies. Idempotent."""
    existing = (await db.execute(select(func.count(Technology.id)))).scalar_one()
    if existing > 0:
        logger.info("Database already seeded; skipping.")
        return {"seeded": False}

    tech_map = await _seed_base(db)
    mcq_added = await _seed_mcqs(db, tech_map)
    coding_added = await _seed_coding(db, tech_map)

    logger.info(f"Seeded {mcq_added} MCQs and {coding_added} coding problems.")
    return {"seeded": True, "mcq_added": mcq_added, "coding_added": coding_added}
