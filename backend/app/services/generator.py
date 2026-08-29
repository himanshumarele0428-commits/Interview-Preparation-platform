"""Intelligent & Dynamic Interview Question Generator.

Supports flexible AI Providers (Groq & Google Gemini) with user-supplied API keys or environment variables,
with fallback to an authentic verified question pool and procedural scenario generator.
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

# Preload seed question pool in memory for instant retrieval and rich diversity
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


# Rich dynamic scenario bank with real technical code, edge cases, and architectures
DYNAMIC_SCENARIOS: list[dict] = [
    # JavaScript Scenarios
    {
        "technology": "javascript",
        "category": "logical",
        "topic": "event-loop",
        "difficulty": "medium",
        "question": "What is the logged output order of the following JavaScript code?\n\nconsole.log('1');\nsetTimeout(() => console.log('2'), 0);\nPromise.resolve().then(() => console.log('3'));\nconsole.log('4');",
        "options": [
            "1, 4, 3, 2",
            "1, 2, 3, 4",
            "1, 4, 2, 3",
            "1, 3, 4, 2",
        ],
        "correct_index": 0,
        "explanation": "Synchronous code runs first ('1' then '4'). Then the microtask queue (Promise .then '3') runs before macrotasks (setTimeout '2'). Output is 1, 4, 3, 2.",
        "tags": ["event-loop", "microtasks", "promises"],
    },
    {
        "technology": "javascript",
        "category": "definition",
        "topic": "closures",
        "difficulty": "low",
        "question": "What is a closure in JavaScript?",
        "options": [
            "A function combined with references to its surrounding lexical environment",
            "An anonymous self-invoking function that executes immediately",
            "A method to close network connections and file descriptors",
            "An object with only private getters and setters",
        ],
        "correct_index": 0,
        "explanation": "A closure gives a function access to its outer scope's variables even after the outer function has finished executing.",
        "tags": ["closures", "scope", "lexical-environment"],
    },
    {
        "technology": "javascript",
        "category": "use-case",
        "topic": "async-await",
        "difficulty": "medium",
        "question": "When should you use Promise.allSettled() instead of Promise.all()?",
        "options": [
            "When you want results for every promise even if some of them reject",
            "When you want the operation to fail immediately on the first rejection",
            "When you want to execute promises sequentially one by one",
            "Only when working with Web Workers",
        ],
        "correct_index": 0,
        "explanation": "Promise.all() rejects as soon as any input promise rejects. Promise.allSettled() waits for all promises to resolve or reject and returns an array of outcome objects.",
        "tags": ["promises", "async-await", "concurrency"],
    },
    {
        "technology": "javascript",
        "category": "real-world",
        "topic": "performance",
        "difficulty": "high",
        "question": "How do you avoid memory leaks when adding event listeners to long-lived DOM elements or window in a Single Page App?",
        "options": [
            "Remove event listeners in cleanup/unmount hooks, or use AbortController signal with addEventListener",
            "Set the listener function to null after calling it",
            "Run window.gc() manually inside every component",
            "Wrap all listener callbacks in setTimeout with 0ms delay",
        ],
        "correct_index": 0,
        "explanation": "Detached elements retain references if listeners are not removed on unmount. Passing an AbortSignal ({ signal: controller.signal }) or calling removeEventListener prevents memory leaks.",
        "tags": ["memory-leaks", "dom", "lifecycle"],
    },
    {
        "technology": "javascript",
        "category": "logical",
        "topic": "prototypes",
        "difficulty": "medium",
        "question": "What does the expression `[] == ![]` evaluate to in JavaScript, and why?",
        "options": [
            "true, because ![] is false (0), and [] converts to empty string \"\" which coerces to 0",
            "false, because two distinct array references never equal each other",
            "TypeError, because logical NOT cannot be applied to objects",
            "undefined, because coercion fails across truthy and falsy values",
        ],
        "correct_index": 0,
        "explanation": "![] coerces truthy array to false. Then `[] == false` converts [] to \"\" and false to 0, which yields 0 == 0 -> true.",
        "tags": ["type-coercion", "equality", "quirks"],
    },
    {
        "technology": "javascript",
        "category": "use-case",
        "topic": "functions",
        "difficulty": "medium",
        "question": "What is the primary difference between debounce and throttle utility functions?",
        "options": [
            "Debounce waits for silence after the last call before executing; throttle ensures execution at most once per fixed time interval",
            "Throttle delays execution until the call stack is empty; debounce runs immediately and blocks the thread",
            "Debounce is for asynchronous code; throttle is strictly for synchronous DOM animations",
            "There is no difference; they are aliases in Lodash",
        ],
        "correct_index": 0,
        "explanation": "Debounce resets the timer on each trigger (e.g. search autocomplete). Throttle guarantees execution at steady intervals (e.g. window scroll/resize).",
        "tags": ["debounce", "throttle", "patterns"],
    },

    # TypeScript Scenarios
    {
        "technology": "typescript",
        "category": "definition",
        "topic": "types",
        "difficulty": "low",
        "question": "What is the difference between `unknown` and `any` in TypeScript?",
        "options": [
            "`unknown` is type-safe: you must narrow or assert its type before performing operations on it, whereas `any` turns off type checking",
            "`unknown` can only hold primitive values, while `any` can hold objects and functions",
            "`unknown` is deprecated in modern TypeScript in favor of `never`",
            "`any` requires runtime type validation, while `unknown` is checked only at compile time",
        ],
        "correct_index": 0,
        "explanation": "`unknown` is the type-safe counterpart of `any`. Any value can be assigned to `unknown`, but TypeScript disallows property access or invocation until you narrow the type.",
        "tags": ["unknown", "any", "type-safety"],
    },
    {
        "technology": "typescript",
        "category": "use-case",
        "topic": "generics",
        "difficulty": "medium",
        "question": "How does the utility type `Pick<T, K>` differ from `Omit<T, K>`?",
        "options": [
            "`Pick<T, K>` constructs a type with only the specified keys K; `Omit<T, K>` removes the keys K from T",
            "`Pick` works on tuples, while `Omit` works only on interfaces",
            "`Pick` makes properties optional; `Omit` makes them readonly",
            "`Pick` is evaluated at runtime; `Omit` is compile-time only",
        ],
        "correct_index": 0,
        "explanation": "`Pick<T, K>` includes only keys K from T. `Omit<T, K>` strips keys K from T.",
        "tags": ["utility-types", "pick", "omit"],
    },
    {
        "technology": "typescript",
        "category": "real-world",
        "topic": "advanced-types",
        "difficulty": "high",
        "question": "In a Redux or state machine pattern, how do Discriminated Unions provide exhaustiveness checking in TypeScript?",
        "options": [
            "By using a shared literal field (e.g. `type: 'FETCH_SUCCESS'`) in switch statements and assigning `_exhaustiveCheck: never = action` in the default case",
            "By adding runtime `instanceof` checks on every action class",
            "By marking every action interface with the `@sealed` decorator",
            "By using the `keyof typeof` operator inside every reducer",
        ],
        "correct_index": 0,
        "explanation": "A common discriminant property allows narrowing in a switch/case. Assigning the unhandled value to type `never` in default will cause a TypeScript compile error if a case is missing.",
        "tags": ["discriminated-unions", "exhaustiveness", "never"],
    },
    {
        "technology": "typescript",
        "category": "logical",
        "topic": "type-narrowing",
        "difficulty": "medium",
        "question": "Given a custom type predicate function `function isFish(pet: Fish | Bird): pet is Fish`, what does the return signature `pet is Fish` do?",
        "options": [
            "Tells the TypeScript compiler to narrow `pet` to `Fish` in any block where the function returns `true`",
            "Forces JavaScript runtime to convert `pet` into an instance of `Fish`",
            "Throws a TypeError at runtime if `pet` does not implement all Fish methods",
            "Automatically generates type guard interfaces at compile time",
        ],
        "correct_index": 0,
        "explanation": "A type predicate (`parameterName is Type`) enables custom user-defined type guards that narrow types across if-statements.",
        "tags": ["type-predicates", "narrowing", "guards"],
    },

    # Playwright Scenarios
    {
        "technology": "playwright",
        "category": "definition",
        "topic": "locators",
        "difficulty": "low",
        "question": "What is the primary advantage of Playwright Locators (`page.getByRole(...)`, `page.locator(...)`) over legacy ElementHandles (`page.$`)?",
        "options": [
            "Locators are lazy and automatically re-query the DOM with built-in auto-waiting and actionability checks",
            "Locators execute faster because they bypass Chromium's DOM tree entirely",
            "ElementHandles support CSS selectors, while Locators only support XPath",
            "Locators automatically create database snapshots before clicks",
        ],
        "correct_index": 0,
        "explanation": "Playwright Locators are strict, lazy, and perform auto-waiting checks (visible, stable, enabled, receives events) right before an action is performed.",
        "tags": ["locators", "auto-waiting", "best-practices"],
    },
    {
        "technology": "playwright",
        "category": "use-case",
        "topic": "network",
        "difficulty": "medium",
        "question": "How do you intercept and mock an API endpoint in Playwright tests?",
        "options": [
            "Use `await page.route('**/api/users', async route => { await route.fulfill({ json: [...] }); });`",
            "Use `page.mockNetwork({ url: '/api/users', response: [...] })`",
            "Override `window.fetch` inside `page.evaluate()` on each page load",
            "Set `browser.interceptHttp = true` in playwright.config.ts",
        ],
        "correct_index": 0,
        "explanation": "`page.route()` or `context.route()` allows routing and fulfilling network requests with custom status codes, headers, and mock JSON payloads.",
        "tags": ["network", "mocking", "route"],
    },
    {
        "technology": "playwright",
        "category": "real-world",
        "topic": "fixtures",
        "difficulty": "high",
        "question": "How do Playwright custom test fixtures (`test.extend<{ authenticatedPage: Page }>()`) improve test suite reliability and isolation?",
        "options": [
            "They set up isolated browser contexts, authenticate users on demand, and cleanly tear down state per test without global state leakage",
            "They disable animations globally across all test workers",
            "They compile TypeScript tests into C++ binaries for parallel speed",
            "They prevent tests from failing when third-party CDN assets fail to load",
        ],
        "correct_index": 0,
        "explanation": "Playwright fixtures provide modular, composable setup/teardown with automatic context scoping, ensuring test isolation and reusable authentication states.",
        "tags": ["fixtures", "isolation", "architecture"],
    },
    {
        "technology": "playwright",
        "category": "logical",
        "topic": "assertions",
        "difficulty": "medium",
        "question": "Why is `await expect(page.getByRole('button')).toBeVisible()` preferred over `expect(await page.getByRole('button').isVisible()).toBe(true)`?",
        "options": [
            "The web-first `expect(locator).toBeVisible()` retries until the timeout, whereas `isVisible()` evaluates only once without waiting",
            "The latter throws a compilation error in TypeScript",
            "Web-first assertions only work in WebKit and Firefox",
            "There is no difference; both poll the DOM continuously",
        ],
        "correct_index": 0,
        "explanation": "Web-first assertions (`await expect(locator).toBeVisible()`) poll and auto-wait until the condition passes or times out. Immediate boolean checks (`isVisible()`) run once and cause flaky tests if DOM is still rendering.",
        "tags": ["assertions", "web-first", "flakiness"],
    },
]


def _build_ai_prompt(technology: str, category: str, exclude_list: list[str]) -> str:
    exclude_text = ", ".join(exclude_list[-5:]) if exclude_list else "none"
    return (
        f"You are a senior technical interviewer specializing in {technology}. "
        f"Generate a single, unique, highly practical multiple-choice question (MCQ) for the category '{category}'.\n"
        f"Category definitions: definition (core concept), use-case (when/why to apply), "
        f"real-world (production issue/architecture/debugging/edge case), logical (code output or puzzle).\n"
        f"Do not generate any question similar to: {exclude_text}.\n\n"
        f"Return ONLY valid JSON with this exact schema (no markdown formatting, no code fences, no extra text):\n"
        "{\n"
        '  "question": "The question text or code snippet",\n'
        '  "options": ["Option A text", "Option B text", "Option C text", "Option D text"],\n'
        '  "correct_index": 0,\n'
        '  "explanation": "Comprehensive explanation of why the correct option is right and others are incorrect.",\n'
        '  "topic": "topic-slug",\n'
        '  "difficulty": "medium",\n'
        '  "tags": ["tag1", "tag2"]\n'
        "}"
    )


def _call_gemini_api(api_key: str, technology: str, category: str, exclude_list: list[str], model: str | None = None) -> dict | None:
    """Synchronous worker that calls Google Generative Language API (Gemini)."""
    prompt = _build_ai_prompt(technology, category, exclude_list)
    models_to_try = [model] if model else ["gemini-1.5-flash", "gemini-2.0-flash", "gemini-1.5-pro"]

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
            with urllib.request.urlopen(req, timeout=8.0) as resp:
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
                        return parsed
        except Exception as e:
            logger.debug("Gemini API call to %s failed: %s", m, e)
            continue

    return None


def _call_groq_api(api_key: str, technology: str, category: str, exclude_list: list[str], model: str | None = None) -> dict | None:
    """Synchronous worker that calls Groq OpenAI-compatible Chat Completions API."""
    prompt = _build_ai_prompt(technology, category, exclude_list)
    chosen_model = model or "llama-3.3-70b-versatile"
    url = "https://api.groq.com/openai/v1/chat/completions"

    payload = {
        "model": chosen_model,
        "messages": [
            {
                "role": "system",
                "content": "You are a senior technical interviewer. Always produce strictly valid JSON matching the requested schema without any markdown formatting or extra commentary.",
            },
            {"role": "user", "content": prompt},
        ],
        "response_format": {"type": "json_object"},
        "temperature": 0.8,
    }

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
        with urllib.request.urlopen(req, timeout=8.0) as resp:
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
                    return parsed
    except Exception as e:
        logger.debug("Groq API call (%s) failed: %s", chosen_model, e)

    return None


async def test_ai_connection(provider: str, api_key: str, model: str | None = None) -> dict:
    """Test connection with the specified AI provider and return validation status."""
    prov = provider.strip().lower()
    key = api_key.strip()

    if prov == "groq":
        chosen_model = model or "llama-3.3-70b-versatile"

        def _test_groq():
            url = "https://api.groq.com/openai/v1/chat/completions"
            payload = {
                "model": chosen_model,
                "messages": [{"role": "user", "content": "Respond with JSON: {\"status\": \"ok\"}"}],
                "response_format": {"type": "json_object"},
                "max_tokens": 10,
            }
            req = urllib.request.Request(
                url,
                data=json.dumps(payload).encode("utf-8"),
                headers={
                    "Authorization": f"Bearer {key}",
                    "Content-Type": "application/json",
                },
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=6.0) as resp:
                return resp.status == 200

        try:
            ok = await asyncio.to_thread(_test_groq)
            if ok:
                return {
                    "success": True,
                    "provider": "groq",
                    "model": chosen_model,
                    "message": f"Connection successful! Groq API is active ({chosen_model}).",
                }
        except urllib.error.HTTPError as e:
            if e.code in (401, 403):
                return {
                    "success": False,
                    "provider": "groq",
                    "model": chosen_model,
                    "message": "Authentication failed: Invalid Groq API Key.",
                }
            return {
                "success": False,
                "provider": "groq",
                "model": chosen_model,
                "message": f"Groq API error ({e.code}): {e.reason}",
            }
        except Exception as e:
            return {
                "success": False,
                "provider": "groq",
                "model": chosen_model,
                "message": f"Connection failed: {str(e)}",
            }

    elif prov == "gemini":
        chosen_model = model or "gemini-1.5-flash"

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
        "message": f"Unsupported provider '{prov}'. Use 'gemini' or 'groq'.",
    }


def _shuffle_and_format(q_dict: dict, source: str = "verified_bank", seed: str | None = None) -> dict:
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
        "explanation": q_dict.get("explanation", ""),
        "tags": q_dict.get("tags", []),
        "source": source,
    }


def _build_question(technology: str, topic: str, category: str, seed: str) -> dict:
    """Fallback generator for tests and edge cases."""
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
    env_groq_key = os.environ.get("GROQ_API_KEY")

    # If user provided explicit key & provider:
    if active_key and not seed:
        if active_provider == "groq":
            try:
                ai_q = await asyncio.to_thread(
                    _call_groq_api, active_key, tech_slug, chosen_category, exclude_list, active_model
                )
                if ai_q and "question" in ai_q:
                    return _shuffle_and_format(ai_q, source="ai")
            except Exception as e:
                logger.info("Custom Groq generation failed: %s", e)
        elif active_provider == "gemini":
            try:
                ai_q = await asyncio.to_thread(
                    _call_gemini_api, active_key, tech_slug, chosen_category, exclude_list, active_model
                )
                if ai_q and "question" in ai_q:
                    return _shuffle_and_format(ai_q, source="ai")
            except Exception as e:
                logger.info("Custom Gemini generation failed: %s", e)

    # Fall back to server environment variables if configured
    if not seed:
        if env_groq_key and (active_provider in ("groq", "") or not active_provider):
            try:
                ai_q = await asyncio.to_thread(
                    _call_groq_api, env_groq_key, tech_slug, chosen_category, exclude_list, active_model
                )
                if ai_q and "question" in ai_q:
                    return _shuffle_and_format(ai_q, source="ai")
            except Exception as e:
                logger.debug("Env Groq generation failed: %s", e)

        if env_gemini_key and (active_provider in ("gemini", "") or not active_provider):
            try:
                ai_q = await asyncio.to_thread(
                    _call_gemini_api, env_gemini_key, tech_slug, chosen_category, exclude_list, active_model
                )
                if ai_q and "question" in ai_q:
                    return _shuffle_and_format(ai_q, source="ai")
            except Exception as e:
                logger.debug("Env Gemini generation failed: %s", e)

    # 2. Query Question Pool from Database & Seed Files
    seed_pool = _load_seed_pool()
    tech_pool = seed_pool.get(tech_slug, [])

    # Also query matching database questions
    try:
        tech_obj = (
            await db.execute(select(Technology).where(Technology.slug == tech_slug))
        ).scalar_one_or_none()
        if tech_obj:
            db_query = select(MCQuestion).where(MCQuestion.technology_id == tech_obj.id)
            db_results = (await db.execute(db_query)).scalars().all()
            for row in db_results:
                try:
                    tech_pool.append({
                        "technology": tech_slug,
                        "topic": row.category or "general",
                        "difficulty": row.difficulty,
                        "category": row.category if row.category in CATEGORIES else "definition",
                        "question": row.question,
                        "options": json.loads(row.options),
                        "correct_index": row.correct_index,
                        "explanation": row.explanation or "",
                        "tags": json.loads(row.tags or "[]"),
                    })
                except Exception:
                    pass
    except Exception as e:
        logger.debug("Database question retrieval notice: %s", e)

    # Filter candidate questions by category and exclusion list
    def _is_valid(q: dict) -> bool:
        q_text = q.get("question", "").lower()
        if any(ex in q_text for ex in exclude_list):
            return False
        return True

    category_candidates = [
        q for q in tech_pool if q.get("category") == chosen_category and _is_valid(q)
    ]
    all_tech_candidates = [q for q in tech_pool if _is_valid(q)]

    candidates = category_candidates or all_tech_candidates

    # Also include Dynamic Scenarios matching the tech
    scenario_candidates = [
        s for s in DYNAMIC_SCENARIOS
        if s["technology"] == tech_slug
        and (s["category"] == chosen_category or not category_candidates)
        and _is_valid(s)
    ]
    candidates.extend(scenario_candidates)

    if candidates:
        if seed:
            rng = random.Random(seed)
            selected = rng.choice(candidates)
        else:
            selected = random.choice(candidates)
        return _shuffle_and_format(selected, source="verified_bank", seed=seed)

    # 3. Fallback to dynamic template builder
    chosen_topic = f"{tech_slug}-interview-concepts"
    effective_seed = seed or f"{tech_slug}:{chosen_category}:{random.random()}"
    fallback = _build_question(tech_slug, chosen_topic, chosen_category, effective_seed)
    return _shuffle_and_format(fallback, source="dynamic_engine", seed=seed)
