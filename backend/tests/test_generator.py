import pytest

from app.services.generator import _build_question, generate_question


@pytest.mark.asyncio
async def test_generate_question_returns_valid_structure(db_session):
    q = await generate_question(db_session, "javascript", category="definition", seed="fixed-seed")
    assert q["technology"] == "javascript"
    assert q["category"] == "definition"
    assert q["question"]
    assert len(q["options"]) == 4
    assert 0 <= q["correct_index"] <= 3
    assert q["explanation"]
    assert "source" in q


@pytest.mark.asyncio
async def test_generate_question_deterministic_with_seed(db_session):
    q1 = await generate_question(db_session, "javascript", category="logical", seed="same")
    q2 = await generate_question(db_session, "javascript", category="logical", seed="same")
    assert q1["question"] == q2["question"]
    assert q1["correct_index"] == q2["correct_index"]


@pytest.mark.asyncio
async def test_generate_question_exclude_filter(db_session):
    q1 = await generate_question(db_session, "javascript", category="definition")
    q2 = await generate_question(db_session, "javascript", category="definition", exclude=[q1["question"][:20]])
    assert q1["question"] != q2["question"]


def test_build_question_all_categories():
    for cat in ["definition", "use-case", "real-world", "logical"]:
        q = _build_question("javascript", "closures", cat, "s")
        assert q["correct_index"] == 0
        assert len(q["options"]) == 4
