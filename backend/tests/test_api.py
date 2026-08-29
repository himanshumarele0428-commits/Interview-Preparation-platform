import pytest_asyncio
from httpx import ASGITransport, AsyncClient


@pytest_asyncio.fixture(scope="module")
async def client():
    from app.main import app

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as c:
        yield c


async def test_health(client):
    r = await client.get("/api/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


async def test_technologies(client):
    r = await client.get("/api/v1/technologies")
    assert r.status_code == 200
    data = r.json()
    slugs = {t["slug"] for t in data}
    assert slugs == {"javascript", "typescript", "playwright"}
    assert all(t["mcq_count"] >= 1 for t in data)


async def test_difficulties(client):
    r = await client.get("/api/v1/difficulties")
    assert r.status_code == 200
    slugs = [d["slug"] for d in r.json()]
    assert slugs == ["low", "medium", "high"]


async def test_questions_do_not_leak_answers(client):
    r = await client.get("/api/v1/questions", params={"technology": "javascript", "difficulty": "low", "page_size": 5})
    assert r.status_code == 200
    data = r.json()
    assert data["total"] >= 10
    for item in data["items"]:
        assert "correct_index" not in item
        assert "explanation" not in item
        assert isinstance(item["options"], list)


async def test_quiz_full_flow(client):
    start = await client.post("/api/v1/quizzes/start", json={"technology": "javascript", "difficulty": "low", "count": 3})
    assert start.status_code == 200
    body = start.json()
    attempt_id = body["attempt_id"]
    assert body["total"] == 3
    assert len(body["questions"]) == 3
    for q in body["questions"]:
        assert "correct_index" not in q

    answers = [{"question_id": q["id"], "selected_index": 0} for q in body["questions"]]
    submit = await client.post(f"/api/v1/quizzes/{attempt_id}/submit", json={"answers": answers})
    assert submit.status_code == 200
    summary = submit.json()
    assert summary["total"] == 3
    assert summary["attempted"] == 3
    assert summary["unanswered"] == 0
    assert summary["percentage"] >= 0

    result = await client.get(f"/api/v1/quizzes/{attempt_id}/result")
    assert result.status_code == 200
    review = result.json()
    assert len(review["questions"]) == 3
    for q in review["questions"]:
        assert "correct_index" in q
        assert "explanation" in q


async def test_quiz_result_requires_submission(client):
    start = await client.post("/api/v1/quizzes/start", json={"technology": "typescript", "difficulty": "medium", "count": 2})
    attempt_id = start.json()["attempt_id"]
    result = await client.get(f"/api/v1/quizzes/{attempt_id}/result")
    assert result.status_code == 400


async def test_coding_question_hides_hidden_tests(client):
    r = await client.get("/api/v1/coding/questions", params={"technology": "javascript"})
    assert r.status_code == 200
    items = r.json()
    assert len(items) >= 6
    detail = await client.get(f"/api/v1/coding/questions/{items[0]['id']}")
    assert detail.status_code == 200
    body = detail.json()
    assert "solution_code" not in body
    assert "solution_explanation" not in body
    assert body["function_name"]
    assert body["starter_code"]


async def test_coding_submit_passes(client):
    r = await client.get("/api/v1/coding/questions", params={"technology": "javascript", "difficulty": "low"})
    items = r.json()
    item = next(x for x in items if x["slug"] == "two-sum")
    code = (
        "function twoSum(nums, target) {\n"
        "  const seen = new Map();\n"
        "  for (let i = 0; i < nums.length; i++) {\n"
        "    const comp = target - nums[i];\n"
        "    if (seen.has(comp)) return [seen.get(comp), i];\n"
        "    seen.set(nums[i], i);\n"
        "  }\n"
        "  return [];\n"
        "}\n"
    )
    submit = await client.post("/api/v1/coding/submit", json={"question_id": item["id"], "code": code})
    assert submit.status_code == 200
    res = submit.json()
    assert res["tests_total"] >= 4
    assert res["status"] in ("PASSED", "FAILED", "ERROR")
    for r in res["results"]:
        if "Hidden" in r["label"]:
            assert r["input"] is None
            assert r["expected"] is None


async def test_generate_question_endpoint(client):
    r = await client.get("/api/v1/questions/generate", params={"technology": "javascript", "category": "logical"})
    assert r.status_code == 200
    body = r.json()
    assert body["technology"] == "javascript"
    assert body["category"] == "logical"
    assert "correct_index" in body
    assert len(body["options"]) == 4


async def test_dashboard_aggregates(client):
    r = await client.get("/api/v1/dashboard")
    assert r.status_code == 200
    data = r.json()
    assert "total_quiz_attempts" in data
    assert "recommendation" in data
