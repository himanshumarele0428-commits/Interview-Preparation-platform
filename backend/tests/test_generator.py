import pytest

from app.services.generator import _build_question, generate_question


@pytest.mark.asyncio
async def test_generate_question_returns_valid_structure_with_seed(db_session):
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
async def test_generate_question_requires_api_key(db_session):
    # When no seed and no API key is provided, generator should reject with 400 error
    res = await generate_question(db_session, "javascript", category="definition")
    assert "error" in res
    assert res.get("status_code") == 400
    assert "API Key Required" in res["error"]


def test_build_question_all_categories():
    for cat in ["definition", "use-case", "real-world", "logical"]:
        q = _build_question("javascript", "closures", cat, "s")
        assert q["correct_index"] == 0
        assert len(q["options"]) == 4
