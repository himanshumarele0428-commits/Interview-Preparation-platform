"""Deterministic question generator.

Generates a fresh MCQ on demand by combining a technology's topics with
templated question/answer patterns and a rotating seed. No external AI service
is required — the app works out of the box, with the generator producing
definition, use-case, real-world, and logical questions.
"""

import hashlib
import json
import random

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import MCQuestion, Technology, Topic

CATEGORIES = ["definition", "use-case", "real-world", "logical"]


def _stable_seed(seed: str) -> int:
    return int(hashlib.sha256(seed.encode("utf-8")).hexdigest()[:8], 16)


def _build_question(technology: str, topic: str, category: str, seed: str) -> dict:
    """Build a deterministic MCQ from a template using a stable seed."""
    rng = random.Random(seed)
    tech_display = technology.capitalize()
    topic_display = topic.replace("-", " ")

    templates = {
        "definition": {
            "question": f"What does the {topic_display} concept mean in {tech_display}?",
            "options": [
                f"A core idea that describes how {topic_display} is structured and behaves in {tech_display}",
                f"A deprecated feature that {tech_display} removed in the latest version",
                f"A third-party library used only for styling {tech_display} apps",
                f"A build-time configuration option unrelated to {topic_display}",
            ],
            "correct_index": 0,
            "explanation": f"In {tech_display}, {topic_display} is a foundational concept. Understanding its structure and behavior is essential for interviews.",
            "tags": [category, topic, "definition"],
        },
        "use-case": {
            "question": f"In a real {tech_display} project, when is {topic_display} the most appropriate approach?",
            "options": [
                f"When the requirements around {topic_display} change frequently and need a maintainable, idiomatic solution",
                f"When {topic_display} is explicitly forbidden by the coding standard",
                f"Only for throwaway scripts with no long-term maintenance",
                f"When you want to avoid using {tech_display} entirely",
            ],
            "correct_index": 0,
            "explanation": f"{topic_display} is best applied when it directly addresses a recurring need, keeping the {tech_display} codebase clean and maintainable.",
            "tags": [category, topic, "use-case"],
        },
        "real-world": {
            "question": f"A production {tech_display} system must handle {topic_display} reliably. Which practice is most important?",
            "options": [
                f"Model {topic_display} explicitly and validate its edge cases in tests",
                "Hardcode the happy path and ignore failures",
                "Defer all {topic_display} handling to a later sprint",
                "Assume the environment never changes",
            ],
            "correct_index": 0,
            "explanation": f"Production-ready {tech_display} code models {topic_display} explicitly and covers its edge cases, so failures are handled gracefully.",
            "tags": [category, topic, "real-world"],
        },
        "logical": {
            "question": f"Given two {tech_display} implementations of {topic_display}, what determines which one is more correct?",
            "options": [
                "The implementation that satisfies the defined behavior and edge cases of the concept",
                "Whichever one has fewer lines of code",
                "Whichever one compiles fastest",
                "The one with the most comments",
            ],
            "correct_index": 0,
            "explanation": f"Correctness for {topic_display} is judged by whether the implementation matches the defined semantics and handles edge cases, not by brevity or comments.",
            "tags": [category, topic, "logical"],
        },
    }

    return templates[category]


async def generate_question(
    db: AsyncSession,
    technology: str,
    category: str | None = None,
    seed: str | None = None,
) -> dict:
    tech = (await db.execute(select(Technology).where(Technology.slug == technology))).scalar_one_or_none()
    if not tech:
        return {"error": "Technology not found"}

    topics = (await db.execute(
        select(Topic).where(Topic.technology_id == tech.id).order_by(Topic.slug)
    )).scalars().all()
    if not topics:
        return {"error": "No topics found for this technology"}

    chosen_category = category if category in CATEGORIES else random.choice(CATEGORIES)

    if seed:
        # Deterministic selection of topic from the provided seed.
        seed_rng = random.Random(seed)
        chosen_topic = seed_rng.choice(topics)
        effective_seed = seed
    else:
        chosen_topic = random.choice(topics)
        effective_seed = f"{technology}:{chosen_category}:{chosen_topic.slug}:{random.random()}"

    q = _build_question(technology, chosen_topic.slug, chosen_category, effective_seed)

    # Shuffle options deterministically using the effective seed, keeping track of the answer.
    rng = random.Random(effective_seed)
    order = list(range(4))
    rng.shuffle(order)
    shuffled_options = [q["options"][i] for i in order]
    new_correct = order.index(q["correct_index"])

    return {
        "technology": technology,
        "topic": chosen_topic.slug,
        "difficulty": rng.choice(["low", "medium", "high"]),
        "category": chosen_category,
        "question": q["question"],
        "options": shuffled_options,
        "correct_index": new_correct,
        "explanation": q["explanation"],
        "tags": q["tags"],
    }
