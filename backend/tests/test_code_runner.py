import pytest

from app.services.code_runner import run_tests


@pytest.mark.asyncio
async def test_passes_all_tests():
    result = await run_tests(
        "function add(a,b){return a+b;}",
        "add",
        [{"args": [1, 2], "expected": 3, "description": "one"}, {"args": [2, 3], "expected": 5, "description": "two"}],
    )
    assert result["status"] == "PASSED"
    assert result["tests_passed"] == 2
    assert result["tests_total"] == 2


@pytest.mark.asyncio
async def test_fails_on_wrong_answer():
    result = await run_tests(
        "function add(a,b){return a-b;}",
        "add",
        [{"args": [1, 2], "expected": 3, "description": "one"}],
    )
    assert result["status"] == "FAILED"
    assert result["tests_passed"] == 0


@pytest.mark.asyncio
async def test_timeout_is_killed():
    result = await run_tests(
        "function loop(){ while(true){} }",
        "loop",
        [{"args": [], "expected": None, "description": "infinite"}],
    )
    assert result["status"] == "ERROR"
    assert any("timeout" in r.get("label", "").lower() for r in result["results"])


@pytest.mark.asyncio
async def test_sandbox_blocks_process():
    result = await run_tests(
        "function leak(){ return typeof process; }",
        "leak",
        [{"args": [], "expected": "undefined", "description": "no process"}],
    )
    assert result["status"] == "PASSED"
    assert result["results"][0]["actual"] == "undefined"


@pytest.mark.asyncio
async def test_missing_function_reports_error():
    result = await run_tests(
        "function other(){}",
        "missing",
        [{"args": [], "expected": None, "description": "x"}],
    )
    assert result["status"] == "ERROR"
