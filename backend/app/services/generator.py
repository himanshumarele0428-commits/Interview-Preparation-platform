"""Intelligent & Dynamic Interview Question Generator.

Requires a valid OpenAI API Key or Google Gemini API Key for dynamic generation.
"""

import asyncio
import json
import logging
import os
from pathlib import Path
import random
import re
import urllib.error
import urllib.parse
import urllib.request

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.models import MCQuestion, Technology, Topic

logger = logging.getLogger(__name__)

CATEGORIES = ["definition", "use-case", "real-world", "logical"]

# Reasoning-family models reject `temperature` and `response_format: json_object`.
_REASONING_PREFIXES = ("o1", "o3", "o4", "gpt-5")


def _is_reasoning_model(model: str | None) -> bool:
    if not model:
        return False
    return model.strip().lower().startswith(_REASONING_PREFIXES)

# Preload seed question pool in memory for deterministic tests
_CACHED_SEED_QUESTIONS: dict[str, list[dict]] = {}


def _load_seed_pool() -> dict[str, list[dict]]:
    global _CACHED_SEED_QUESTIONS
    if _CACHED_SEED_QUESTIONS:
        return _CACHED_SEED_QUESTIONS

    seed_dir = Path(__file__).resolve().parent.parent / "seed_data"
    pool: dict[str, list[dict]] = {"javascript": [], "typescript": [], "playwright": []}

    if seed_dir.is_dir():
        for file in seed_dir.glob("*.json"):
            try:
                with open(file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    tech = data.get("technology", "").lower()
                    questions = data.get("questions", [])
                    if tech in pool and isinstance(questions, list):
                        for q in questions:
                            if "question" in q and "options" in q:
                                pool[tech].append({
                                    "technology": tech,
                                    "topic": q.get("topic_slug", "general"),
                                    "difficulty": q.get("difficulty", "medium"),
                                    "category": q.get("category", "definition"),
                                    "question": q["question"],
                                    "options": q["options"],
                                    "correct_index": q.get("correct_index", 0),
                                    "explanation": q.get("explanation", ""),
                                    "tags": q.get("tags", []),
                                })
            except Exception as e:
                logger.warning("Could not load seed file %s: %s", file, e)

    _CACHED_SEED_QUESTIONS = pool
    return pool


def _build_ai_prompt(technology: str, category: str, exclude_list: list[str]) -> str:
    exclude_text = ", ".join(exclude_list[-5:]) if exclude_list else "none"
    return (
        f"You are a senior technical interviewer specializing in {technology}. "
        f"Generate a single, unique, highly practical multiple-choice question (MCQ) for the category '{category}'.\n"
        f"Category definitions: definition (core concept), use-case (when/why to apply), "
        f"real-world (production issue/architecture/debugging/edge case), logical (code output or puzzle).\n"
        f"Do not generate any question similar to: {exclude_text}.\n\n"
        f"IMPORTANT — the explanation MUST be thorough and structured so a learner fully understands the answer. "
        f"Write the explanation as 2-4 concise sentences that:\n"
        f"1. State which option is correct by quoting its EXACT text (never by letter A/B/C/D, because the order will be randomized) and WHY it is correct.\n"
        f"2. Explain specifically why each of the OTHER three options is wrong, referencing each by its exact text.\n"
        f"Be concrete and technical, not generic. Never write a one-line or vague explanation.\n\n"
        f"Return ONLY valid JSON with this exact schema (no markdown formatting, no code fences, no extra text):\n"
        "{\n"
        '  "question": "The question text or code snippet",\n'
        '  "options": ["Option A text", "Option B text", "Option C text", "Option D text"],\n'
        '  "correct_index": 0,\n'
        '  "explanation": "A detailed, multi-sentence explanation stating the correct option and why it is right, then why each wrong option is incorrect.",\n'
        '  "topic": "topic-slug",\n'
        '  "difficulty": "medium",\n'
        '  "tags": ["tag1", "tag2"]\n'
        "}"
    )


def _call_gemini_api(api_key: str, technology: str, category: str, exclude_list: list[str], model: str | None = None) -> tuple[dict | None, str | None]:
    """Synchronous worker that calls Google Generative Language API (Gemini)."""
    prompt = _build_ai_prompt(technology, category, exclude_list)
    models_to_try = [model] if model else ["gemini-3.7-flash", "gemini-3.6-flash", "gemini-2.5-flash"]

    last_error = None
    for m in models_to_try:
        if not m:
            continue
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent?key={urllib.parse.quote(api_key)}"
        payload = {
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {
                "temperature": 0.85,
                "topP": 0.95,
                "responseMimeType": "application/json",
            },
        }
        try:
            req = urllib.request.Request(
                url,
                data=json.dumps(payload).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=9.0) as resp:
                if resp.status == 200:
                    data = json.loads(resp.read().decode("utf-8"))
                    text_content = data["candidates"][0]["content"]["parts"][0]["text"]
                    clean_json = re.sub(r"^```json\s*", "", text_content.strip())
                    clean_json = re.sub(r"```$", "", clean_json.strip())
                    parsed = json.loads(clean_json)
                    if (
                        isinstance(parsed, dict)
                        and "question" in parsed
                        and isinstance(parsed.get("options"), list)
                        and len(parsed["options"]) == 4
                        and isinstance(parsed.get("correct_index"), int)
                    ):
                        parsed["technology"] = technology.lower()
                        parsed["category"] = category
                        parsed["source"] = "ai"
                        return parsed, None
        except urllib.error.HTTPError as e:
            if e.code in (400, 403):
                return None, "Invalid Google Gemini API key. Please check your API key."
            last_error = f"Gemini API error ({e.code}): {e.reason}"
        except Exception as e:
            last_error = str(e)
            logger.debug("Gemini API call to %s failed: %s", m, e)

    return None, last_error or "Failed to generate question with Gemini"


def _call_openai_api(api_key: str, technology: str, category: str, exclude_list: list[str], model: str | None = None) -> tuple[dict | None, str | None]:
    """Synchronous worker that calls OpenAI Chat Completions API."""
    prompt = _build_ai_prompt(technology, category, exclude_list)
    chosen_model = model or "gpt-4o-mini"
    url = "https://api.openai.com/v1/chat/completions"

    payload: dict = {
        "model": chosen_model,
        "messages": [
            {
                "role": "system",
                "content": "You are a senior technical interviewer. Always produce strictly valid JSON matching the requested schema without any markdown formatting or extra commentary.",
            },
            {"role": "user", "content": prompt},
        ],
    }

    if _is_reasoning_model(chosen_model):
        # Reasoning models only accept `max_completion_tokens` (and no temperature / response_format).
        payload["max_completion_tokens"] = 1024
    else:
        payload["response_format"] = {"type": "json_object"}
        payload["temperature"] = 0.8

    try:
        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Authorization": f"Bearer {api_key.strip()}",
                "Content-Type": "application/json",
            },
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=12.0) as resp:
            if resp.status == 200:
                data = json.loads(resp.read().decode("utf-8"))
                text_content = data["choices"][0]["message"]["content"]
                clean_json = re.sub(r"^```json\s*", "", text_content.strip())
                clean_json = re.sub(r"```$", "", clean_json.strip())
                parsed = json.loads(clean_json)
                if (
                    isinstance(parsed, dict)
                    and "question" in parsed
                    and isinstance(parsed.get("options"), list)
                    and len(parsed["options"]) == 4
                    and isinstance(parsed.get("correct_index"), int)
                ):
                    parsed["technology"] = technology.lower()
                    parsed["category"] = category
                    parsed["source"] = "ai"
                    return parsed, None
    except urllib.error.HTTPError as e:
        try:
            body = e.read().decode("utf-8")
            err_data = json.loads(body)
            err_msg = err_data.get("error", {}).get("message", e.reason)
        except Exception:
            err_msg = e.reason
        if e.code in (401, 403):
            return None, f"Invalid OpenAI API key. {err_msg}"
        if e.code == 429:
            return None, f"OpenAI quota exceeded or rate limit hit. {err_msg}"
        return None, f"OpenAI API error ({e.code}): {err_msg}"
    except Exception as e:
        logger.debug("OpenAI API call (%s) failed: %s", chosen_model, e)
        return None, str(e)

    return None, "Failed to generate question with OpenAI"


async def test_ai_connection(provider: str, api_key: str, model: str | None = None) -> dict:
    """Test connection with the specified AI provider and return validation status."""
    prov = provider.strip().lower()
    key = api_key.strip()

    if prov == "openai":
        chosen_model = model or "gpt-4o-mini"

        def _test_openai():
            url = "https://api.openai.com/v1/chat/completions"
            payload: dict = {
                "model": chosen_model,
                "messages": [{"role": "user", "content": "Respond with JSON: {\"status\": \"ok\"}"}],
            }
            if _is_reasoning_model(chosen_model):
                payload["max_completion_tokens"] = 10
            else:
                payload["response_format"] = {"type": "json_object"}
                payload["max_tokens"] = 10
            req = urllib.request.Request(
                url,
                data=json.dumps(payload).encode("utf-8"),
                headers={
                    "Authorization": f"Bearer {key}",
                    "Content-Type": "application/json",
                },
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=8.0) as resp:
                return resp.status == 200

        try:
            ok = await asyncio.to_thread(_test_openai)
            if ok:
                return {
                    "success": True,
                    "provider": "openai",
                    "model": chosen_model,
                    "message": f"Connection successful! OpenAI API is active ({chosen_model}).",
                }
        except urllib.error.HTTPError as e:
            try:
                body = e.read().decode("utf-8")
                err_data = json.loads(body)
                err_msg = err_data.get("error", {}).get("message", e.reason)
            except Exception:
                err_msg = e.reason
            if e.code in (401, 403):
                return {
                    "success": False,
                    "provider": "openai",
                    "model": chosen_model,
                    "message": f"Authentication failed: Invalid OpenAI API Key. {err_msg}",
                }
            return {
                "success": False,
                "provider": "openai",
                "model": chosen_model,
                "message": f"OpenAI API error ({e.code}): {err_msg}",
            }
        except Exception as e:
            return {
                "success": False,
                "provider": "openai",
                "model": chosen_model,
                "message": f"Connection failed: {str(e)}",
            }

    elif prov == "gemini":
        chosen_model = model or "gemini-3.7-flash"

        def _test_gemini():
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{chosen_model}:generateContent?key={urllib.parse.quote(key)}"
            payload = {
                "contents": [{"parts": [{"text": "Reply with ok"}]}],
                "generationConfig": {"maxOutputTokens": 5},
            }
            req = urllib.request.Request(
                url,
                data=json.dumps(payload).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=6.0) as resp:
                return resp.status == 200

        try:
            ok = await asyncio.to_thread(_test_gemini)
            if ok:
                return {
                    "success": True,
                    "provider": "gemini",
                    "model": chosen_model,
                    "message": f"Connection successful! Google Gemini API is active ({chosen_model}).",
                }
        except urllib.error.HTTPError as e:
            if e.code in (400, 403):
                return {
                    "success": False,
                    "provider": "gemini",
                    "model": chosen_model,
                    "message": "Authentication failed: Invalid Google Gemini API Key.",
                }
            return {
                "success": False,
                "provider": "gemini",
                "model": chosen_model,
                "message": f"Gemini API error ({e.code}): {e.reason}",
            }
        except Exception as e:
            return {
                "success": False,
                "provider": "gemini",
                "model": chosen_model,
                "message": f"Connection failed: {str(e)}",
            }

    return {
        "success": False,
        "provider": prov,
        "model": model or "unknown",
        "message": f"Unsupported provider '{prov}'. Use 'gemini' or 'openai'.",
    }


def _ensure_explanation(q_dict: dict) -> str:
    """Return a helpful explanation even when the AI omits or returns a vague one."""
    explanation = (q_dict.get("explanation") or "").strip()
    if len(explanation) >= 40:
        return explanation

    options = q_dict.get("options", [])
    correct_index = q_dict.get("correct_index", 0)
    if isinstance(options, list) and 0 <= correct_index < len(options):
        correct_text = options[correct_index]
        wrong_texts = [o for i, o in enumerate(options) if i != correct_index]
        parts = [f"The correct answer is: \"{correct_text}\"."]
        if wrong_texts:
            parts.append(
                "The other options are incorrect: "
                + "; ".join(f"\"{t}\"" for t in wrong_texts)
                + ". They describe a different behavior or an inaccurate statement and do not apply to this scenario."
            )
        return " ".join(parts)

    return "The correct answer is the one that accurately matches the concept described in the question."


def _shuffle_and_format(q_dict: dict, source: str = "ai", seed: str | None = None) -> dict:
    """Safely shuffle options so the correct answer position is varied."""
    options = list(q_dict.get("options", []))
    if len(options) != 4:
        return q_dict

    original_correct = q_dict.get("correct_index", 0)
    correct_text = options[original_correct] if 0 <= original_correct < len(options) else options[0]

    indices = list(range(len(options)))
    if seed:
        rng = random.Random(seed)
        rng.shuffle(indices)
    else:
        random.shuffle(indices)
    shuffled_options = [options[i] for i in indices]
    new_correct_index = shuffled_options.index(correct_text)

    return {
        "technology": q_dict.get("technology", "javascript"),
        "topic": q_dict.get("topic", "general"),
        "difficulty": q_dict.get("difficulty", "medium"),
        "category": q_dict.get("category", "definition"),
        "question": q_dict.get("question", ""),
        "options": shuffled_options,
        "correct_index": new_correct_index,
        "explanation": _ensure_explanation(q_dict),
        "tags": q_dict.get("tags", []),
        "source": source,
    }


def _build_question(technology: str, topic: str, category: str, seed: str) -> dict:
    """Fallback generator for deterministic unit testing."""
    tech_display = technology.capitalize()
    topic_display = topic.replace("-", " ")

    templates = {
        "definition": {
            "question": f"What is the fundamental role of {topic_display} in modern {tech_display} development?",
            "options": [
                f"It defines the core architecture and standard conventions for {topic_display} in {tech_display}",
                f"A legacy utility removed from recent {tech_display} releases",
                f"A third-party plugin used exclusively for styling",
                f"A compile-time linting rule unrelated to {topic_display}",
            ],
            "correct_index": 0,
            "explanation": f"Understanding {topic_display} is critical in {tech_display} interviews because it directly dictates how data flow and execution are structured.",
            "tags": [category, topic, "definition"],
        },
        "use-case": {
            "question": f"In a high-scale {tech_display} application, when is {topic_display} the recommended pattern?",
            "options": [
                f"When you require an idiomatic, maintainable approach to solve problems involving {topic_display}",
                f"When {topic_display} is forbidden by team coding standards",
                f"Only when developing prototype scripts with no unit tests",
                f"To bypass runtime type checking completely",
            ],
            "correct_index": 0,
            "explanation": f"{topic_display} is best utilized when building robust, scalable {tech_display} architectures.",
            "tags": [category, topic, "use-case"],
        },
        "real-world": {
            "question": f"When debugging a production incident involving {topic_display} in {tech_display}, what is the best diagnostic practice?",
            "options": [
                f"Isolate {topic_display} edge cases and add regression test coverage",
                "Hardcode the success branch and ignore exception handlers",
                "Disable all telemetry and monitoring metrics",
                "Restart servers repeatedly without inspecting logs",
            ],
            "correct_index": 0,
            "explanation": f"Robust {tech_display} development requires isolating root causes and validating edge cases with automated tests.",
            "tags": [category, topic, "real-world"],
        },
        "logical": {
            "question": f"When evaluating two {tech_display} implementations of {topic_display}, what is the primary criterion for correctness?",
            "options": [
                "Adherence to the formal specification, deterministic state handling, and proper boundary conditions",
                "Whichever implementation uses the shortest variable names",
                "The file that was saved most recently",
                "Whichever version avoids using any functions",
            ],
            "correct_index": 0,
            "explanation": f"Correctness in {tech_display} is determined by semantics and error resilience rather than cosmetic brevity.",
            "tags": [category, topic, "logical"],
        },
    }

    q = templates.get(category, templates["definition"])
    return {
        "technology": technology,
        "topic": topic,
        "difficulty": "medium",
        "category": category,
        "question": q["question"],
        "options": q["options"],
        "correct_index": q["correct_index"],
        "explanation": q["explanation"],
        "tags": q["tags"],
        "source": "dynamic_engine",
    }


async def generate_question(
    db: AsyncSession,
    technology: str,
    category: str | None = None,
    seed: str | None = None,
    exclude: list[str] | None = None,
    provider: str | None = None,
    api_key: str | None = None,
    model: str | None = None,
) -> dict:
    tech_slug = technology.lower().strip()
    chosen_category = category if category in CATEGORIES else random.choice(CATEGORIES)
    exclude_list = [x.strip().lower() for x in (exclude or []) if x.strip()]

    # If seed is provided (e.g. for unit testing), return deterministic template
    if seed:
        chosen_topic = f"{tech_slug}-concepts"
        effective_seed = seed
        fallback = _build_question(tech_slug, chosen_topic, chosen_category, effective_seed)
        return _shuffle_and_format(fallback, source="dynamic_engine", seed=seed)

    # 1. Determine active AI provider and key
    active_provider = (provider or "").strip().lower()
    active_key = (api_key or "").strip()
    active_model = (model or "").strip() or None

    settings = get_settings()
    env_gemini_key = (
        getattr(settings, "GEMINI_API_KEY", None)
        or getattr(settings, "GOOGLE_API_KEY", None)
        or os.environ.get("GEMINI_API_KEY")
        or os.environ.get("GOOGLE_API_KEY")
        or os.environ.get("GOOGLE_AI_KEY")
    )
    env_openai_key = os.environ.get("OPENAI_API_KEY")

    # STRICT REQUIREMENT: API Key validation
    # If no key is provided in request and no server key is present, reject with 400
    if not active_key and not env_openai_key and not env_gemini_key:
        return {
            "error": "API Key Required: Please provide a valid OpenAI API Key or Google Gemini API Key to generate dynamic questions.",
            "status_code": 400,
        }

    # Case A: User supplied OpenAI key
    if active_key and active_provider == "openai":
        ai_q, err = await asyncio.to_thread(
            _call_openai_api, active_key, tech_slug, chosen_category, exclude_list, active_model
        )
        if ai_q and "question" in ai_q:
            return _shuffle_and_format(ai_q, source="ai")
        return {
            "error": f"OpenAI Error: {err or 'Invalid OpenAI API key or generation error.'}",
            "status_code": 401 if err and "Invalid" in err else 500,
        }

    # Case B: User supplied Gemini key
    if active_key and active_provider == "gemini":
        ai_q, err = await asyncio.to_thread(
            _call_gemini_api, active_key, tech_slug, chosen_category, exclude_list, active_model
        )
        if ai_q and "question" in ai_q:
            return _shuffle_and_format(ai_q, source="ai")
        return {
            "error": f"Gemini Error: {err or 'Invalid Google Gemini API key or generation error.'}",
            "status_code": 401 if err and "Invalid" in err else 500,
        }

    # Case C: User supplied a key with unspecified provider -> auto-detect (sk- is OpenAI, AIza is Gemini)
    if active_key:
        is_openai = active_key.startswith("sk-") or active_provider == "openai"
        if is_openai:
            ai_q, err = await asyncio.to_thread(
                _call_openai_api, active_key, tech_slug, chosen_category, exclude_list, active_model
            )
            if ai_q and "question" in ai_q:
                return _shuffle_and_format(ai_q, source="ai")
            return {
                "error": f"OpenAI Error: {err or 'Invalid OpenAI API key.'}",
                "status_code": 401 if err and "Invalid" in err else 500,
            }
        else:
            ai_q, err = await asyncio.to_thread(
                _call_gemini_api, active_key, tech_slug, chosen_category, exclude_list, active_model
            )
            if ai_q and "question" in ai_q:
                return _shuffle_and_format(ai_q, source="ai")
            return {
                "error": f"Gemini Error: {err or 'Invalid Gemini API key.'}",
                "status_code": 401 if err and "Invalid" in err else 500,
            }

    # Case D: Server environment fallback (OpenAI or Gemini)
    if env_openai_key:
        ai_q, err = await asyncio.to_thread(
            _call_openai_api, env_openai_key, tech_slug, chosen_category, exclude_list, active_model
        )
        if ai_q and "question" in ai_q:
            return _shuffle_and_format(ai_q, source="ai")

    if env_gemini_key:
        ai_q, err = await asyncio.to_thread(
            _call_gemini_api, env_gemini_key, tech_slug, chosen_category, exclude_list, active_model
        )
        if ai_q and "question" in ai_q:
            return _shuffle_and_format(ai_q, source="ai")

    return {
        "error": "API Key Required: Please provide a valid OpenAI API Key or Google Gemini API Key to generate dynamic questions.",
        "status_code": 400,
    }
