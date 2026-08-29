import json
from collections import defaultdict

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.repositories import data as repo

router = APIRouter()


@router.get("/dashboard")
async def get_dashboard(db: AsyncSession = Depends(get_db)):
    data = await repo.dashboard_aggregates(db)
    attempts = data["attempts"]
    submissions = data["submissions"]

    total_attempts = len(attempts)
    coding_submissions = len(submissions)
    coding_solved = sum(1 for s in submissions if s.status == "PASSED")

    avg_pct = round(sum(a.percentage or 0 for a in attempts) / total_attempts, 1) if total_attempts else 0.0

    # Per-technology accuracy (from quiz attempts)
    tech_accuracy: dict[str, list[float]] = defaultdict(list)
    for a in attempts:
        slug = a.technology.slug if a.technology else "unknown"
        tech_accuracy[slug].append(a.percentage or 0)

    technologies = []
    for slug, pcts in tech_accuracy.items():
        technologies.append({
            "technology": slug,
            "attempts": len(pcts),
            "accuracy": round(sum(pcts) / len(pcts), 1),
        })

    # Difficulty breakdown
    diff_map: dict[str, list[float]] = defaultdict(list)
    for a in attempts:
        diff_map[a.difficulty].append(a.percentage or 0)
    difficulty_breakdown = [
        {"difficulty": d, "attempts": len(p), "accuracy": round(sum(p) / len(p), 1)}
        for d, p in diff_map.items()
    ]

    # Weakest topics (from answered questions we can derive from stored answers)
    topic_correct: dict[str, list[int]] = defaultdict(list)
    for a in attempts:
        for ans in a.answers:
            q = ans.question
            topic_name = q.topic.name if q.topic else "General"
            topic_correct[topic_name].append(1 if ans.is_correct else 0)

    weakest_topics = []
    for topic, values in topic_correct.items():
        acc = round(sum(values) / len(values) * 100, 1) if values else 0.0
        weakest_topics.append({"topic": topic, "answered": len(values), "accuracy": acc})
    weakest_topics.sort(key=lambda x: x["accuracy"])

    # Recent activity
    recent = []
    for a in sorted(attempts, key=lambda x: x.created_at or "", reverse=True)[:5]:
        recent.append({
            "type": "quiz",
            "technology": a.technology.slug if a.technology else "",
            "difficulty": a.difficulty,
            "percentage": a.percentage,
            "at": a.created_at.isoformat() if a.created_at else None,
        })
    for s in sorted(submissions, key=lambda x: x.created_at or "", reverse=True)[:5]:
        recent.append({
            "type": "coding",
            "technology": s.coding_question.technology.slug if s.coding_question and s.coding_question.technology else "",
            "title": s.coding_question.title if s.coding_question else "",
            "status": s.status,
            "at": s.created_at.isoformat() if s.created_at else None,
        })
    recent.sort(key=lambda x: x["at"] or "", reverse=True)
    recent = recent[:8]

    # Recommendation: weakest technology or weakest topic
    recommendation = {"label": "Practice more questions", "reason": "No activity yet — start a quiz."}
    if weakest_topics:
        recommendation = {
            "label": f"Review '{weakest_topics[0]['topic']}'",
            "reason": f"Your lowest topic accuracy is {weakest_topics[0]['accuracy']}%.",
        }

    return {
        "total_quiz_attempts": total_attempts,
        "total_coding_submissions": coding_submissions,
        "coding_solved": coding_solved,
        "average_quiz_percentage": avg_pct,
        "technologies": technologies,
        "difficulty_breakdown": difficulty_breakdown,
        "weakest_topics": weakest_topics[:5],
        "recent_activity": recent,
        "recommendation": recommendation,
    }
