# Interview Prep Platform

A portfolio-quality interview preparation platform for **JavaScript**, **TypeScript**, and **Playwright**. Practice multiple-choice quizzes and real coding challenges, get immediate feedback, track your progress to find weak spots, and generate fresh questions on demand with **OpenAI** or **Google Gemini**.

![Python](https://img.shields.io/badge/Python-3.11%2B-3776ab?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/React-18-61dafb?logo=react&logoColor=black)
![TypeScript](https://img.shields.io/badge/TypeScript-5.6-3178c6?logo=typescript&logoColor=white)
![Tailwind](https://img.shields.io/badge/Tailwind-3.4-38bdf8?logo=tailwindcss&logoColor=white)
![Node.js](https://img.shields.io/badge/Node.js-20%2B-339933?logo=nodedotjs&logoColor=white)
![Vercel](https://img.shields.io/badge/Vercel-Ready-000000?logo=vercel&logoColor=white)

---

## Table of Contents

- [Features](#features)
- [Architecture](#architecture)
- [Technology Choices](#technology-choices)
- [AI-Powered Question Generation](#ai-powered-question-generation)
- [Database Schema](#database-schema)
- [API Reference](#api-reference)
- [Code Execution Security Model](#code-execution-security-model)
- [Getting Started](#getting-started)
  - [Prerequisites](#prerequisites)
  - [Run the Backend](#run-the-backend)
  - [Run the Frontend](#run-the-frontend)
  - [Run with Docker](#run-with-docker)
- [Running Tests](#running-tests)
- [Environment Variables](#environment-variables)
- [Production Deployment](#production-deployment)
- [Future Enhancements](#future-enhancements)

---

## Features

- **Three technology tracks** — JavaScript, TypeScript, and Playwright, each with 10 core topics.
- **Difficulty levels** — Beginner, Intermediate, and Advanced, applied to both MCQs and coding challenges.
- **MCQ quizzes** — answer, navigate, change answers, submit, then review with correct answers and explanations.
- **Coding challenges** — an integrated JavaScript editor with syntax highlighting, `Run` (browser-side) and `Submit` (server-side full test suite).
- **Question categories** — every MCQ is tagged as `concept`, `definition`, `use-case`, `real-world`, or `logical`, including real questions asked at companies (FAANG-style `call/apply/bind`, interface vs type, Playwright vs Selenium, and more).
- **AI-powered question generator** — generate a fresh, non-repeating MCQ (question + options + answer + explanation) on demand using **OpenAI** or **Google Gemini**, for any technology and category.
- **Provider settings & connection test** — select your AI provider, pick from a curated model catalog, save your key locally, and validate the connection before generating.
- **Deterministic fallback engine** — a rule-based template generator powers the test suite and returns reproducible questions when a `seed` is supplied.
- **Progress dashboard** — per-technology and per-topic accuracy, weak-area detection, and a recommended next step.
- **Data-driven question bank** — 120 MCQs and 18 coding problems seeded into SQLite, fully extensible to new technologies.

---

## Architecture

```
Project37_InterviewPrepration/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI app + lifespan + CORS + router wiring
│   │   ├── config.py            # pydantic-settings (.env)
│   │   ├── database.py          # async SQLAlchemy engine/session (lazy, serverless-safe)
│   │   ├── models/              # ORM entities
│   │   ├── schemas/             # pydantic v2 request/response contracts
│   │   ├── repositories/        # data-access layer
│   │   ├── services/            # scoring, code_runner, seed, generator (AI + deterministic)
│   │   ├── routers/             # technologies, questions, quizzes, coding, dashboard, ai
│   │   └── seed_data/           # JSON question bank (base, mcq_*, extra_*, coding_*)
│   ├── tests/                   # pytest unit + integration
│   ├── requirements.txt
│   └── Dockerfile
├── api/                         # Vercel serverless functions
│   ├── index.py                 # Mangum adapter for the FastAPI app
│   ├── coding-submit.js         # Node vm sandbox for coding submissions
│   └── coding-tests.json        # Build-time snapshot of coding test cases
├── frontend/
│   ├── src/
│   │   ├── api/client.ts        # axios /api/v1 client
│   │   ├── types/               # shared TS interfaces
│   │   ├── components/          # Common, Layout, AI, reusable UI
│   │   ├── context/             # AISettingsContext + aiModels catalog
│   │   ├── pages/               # Dashboard, Technology, Quiz, Coding, Progress, Generate
│   │   ├── utils/jsRunner.ts    # browser-side JS runner
│   │   └── App.tsx              # routes
│   ├── e2e/                     # Playwright spec
│   └── Dockerfile
├── docker-compose.yml
├── vercel.json
├── .env.example
└── README.md
```

The frontend (React SPA), backend (FastAPI), database (SQLite via SQLAlchemy), and code execution (isolated Node `vm` sandbox) are separated so each can scale or be swapped independently. On Vercel, the FastAPI app is served through a Mangum serverless handler (`api/index.py`) and coding submissions are evaluated by a dedicated Node function (`api/coding-submit.js`).

---

## Technology Choices

| Layer | Choice | Rationale |
|---|---|---|
| Backend | FastAPI + Uvicorn | Async, typed, auto OpenAPI docs |
| ORM/DB | SQLAlchemy 2 (async) + SQLite/aiosqlite | Zero-config local; swap to Postgres via `DATABASE_URL` |
| Validation | pydantic v2 + pydantic-settings | Typed contracts + env config |
| AI generation | OpenAI Chat Completions + Google Gemini API | Live, non-repeating question generation |
| Code execution | Node `vm` sandbox in a subprocess | Isolated JS evaluation with strict limits |
| Frontend | React 18 + Vite + TypeScript | Fast, typed SPA |
| Styling | Tailwind CSS | Consistent dark professional theme |
| Charts | recharts | Progress analytics |
| Editor | CodeMirror 6 | Lightweight syntax highlighting |
| Serverless | Mangum + Vercel functions | Deploy FastAPI and code runner on Vercel |
| Tests | pytest + httpx, Vitest, Playwright | Unit, integration, and e2e coverage |

---

## AI-Powered Question Generation

The `/generate` page produces fresh MCQs using a live AI provider. The core application (quizzes, coding challenges, dashboard) works with **no external dependencies**; AI is an optional enhancement layered on top of the question generator.

### Providers

| Provider | Default model | Key format | Env fallback |
|---|---|---|---|
| OpenAI | `gpt-5.6-sol` | `sk-...` | `OPENAI_API_KEY` |
| Google Gemini | `gemini-3.7-flash` | `AIza...` | `GEMINI_API_KEY` / `GOOGLE_API_KEY` |
| Built-in bank | *(template engine)* | — | — |

The frontend ships a curated **model catalog** (`frontend/src/context/aiModels.ts`) grouped by provider and generation, with a "Recommended" marker and per-model hints. The backend is **model-aware**: reasoning-family models (o-series, GPT-5) omit unsupported `temperature` / `response_format` parameters and use `max_completion_tokens` instead of `max_tokens`.

### How it works

1. The user picks a provider (OpenAI or Gemini) and enters an API key in the settings modal.
2. The key is stored **only in browser `localStorage`** and sent per-request via `X-AI-Provider` / `X-AI-Api-Key` / `X-AI-Model` headers.
3. `POST /api/v1/ai/test-connection` validates the key before use.
4. `GET /api/v1/questions/generate` calls the provider, parses the JSON response, shuffles options, and guarantees a structured explanation (stating the correct option and why each wrong option is incorrect).
5. When a `seed` is passed (used by the test suite), a deterministic rule-based template is returned instead — no API key required.

> The frontend requires a valid key for live generation. The backend rejects requests with a `400` when no key is supplied and no server-side key is configured.

---

## Database Schema

Core entities (all with `id` and `created_at` where applicable):

- **Technology** — `slug`, `name`, `description`, `icon`, `color`, `sort_order`
- **Topic** — `technology_id`, `slug`, `name`
- **Difficulty** — `slug`, `name`, `sort_order`
- **MCQuestion** — `technology_id`, `topic_id`, `difficulty`, `category`, `question`, `options` (JSON), `correct_index`, `explanation`, `tags` (JSON), `is_active`
- **CodingQuestion** — `technology_id`, `topic_id`, `difficulty`, `title`, `slug`, problem metadata, `starter_code`, `function_name`, `solution_code`, `expected_complexity`
- **TestCase** — `coding_question_id`, `is_hidden`, `args` (JSON), `expected` (JSON), `description`
- **QuizAttempt** — `user_id` (nullable seam), `technology_id`, `difficulty`, `total`, `attempted`, `correct`, `wrong`, `unanswered`, `percentage`
- **QuizAnswer** — `quiz_attempt_id`, `question_id`, `selected_index`, `is_correct`
- **CodingSubmission** — `user_id` (nullable seam), `coding_question_id`, `code`, `status`, `tests_passed`, `tests_total`, `results` (JSON)

`correct_index`, `solution_code`, `solution_explanation`, and hidden `TestCase.expected` are **server-only** — never exposed to the client before submission. `user_id` columns on attempts and submissions are reserved seams for future authentication.

---

## API Reference

Base URL: `/api/v1`

| Method | Endpoint | Auth | Status | Description |
|---|---|---|---|---|
| GET | `/technologies` | Public | 200 | List technologies with topic + question counts |
| GET | `/difficulties` | Public | 200 | List difficulty levels |
| GET | `/questions` | Public | 200 | List MCQs (filter by technology/difficulty/topic; paginated) — no answers |
| GET | `/questions/generate` | Public | 200/400 | Generate a fresh MCQ via AI (params: `technology`, `category`, `provider`, `model`, `seed`, `exclude`) |
| GET | `/questions/{id}` | Public | 200 | Single MCQ (no answer) |
| POST | `/quizzes/start` | Public | 200 | Create an attempt and return questions (no answers) |
| POST | `/quizzes/{id}/submit` | Public | 200 | Submit answers, get scored summary |
| GET | `/quizzes/{id}/result` | Public | 200 | Post-submit review with correct answers + explanations |
| GET | `/coding/questions` | Public | 200 | List coding problems (filterable) |
| GET | `/coding/questions/{id}` | Public | 200 | Problem detail + visible tests + starter code + hints |
| POST | `/coding/submit` | Public | 200 | Server-side evaluation against full test suite |
| GET | `/dashboard` | Public | 200 | Aggregated progress analytics |
| POST | `/ai/test-connection` | Public | 200 | Validate an OpenAI/Gemini key + model |

Health check is served at `/api/health`. Errors use a consistent `{ "detail": "..." }` shape with appropriate 4xx/5xx codes.

### Question categories

MCQs are tagged with a `category` so candidates can practice different interview question styles:

| Category | Purpose |
|---|---|
| `concept` | Core syntax and language-internals knowledge |
| `definition` | "What is X?" style conceptual recall |
| `use-case` | "When is X the right approach?" |
| `real-world` | Production scenarios and engineering trade-offs |
| `logical` | Output-prediction and reasoning questions |

Several `real-world` and `logical` questions are drawn from patterns frequently asked at companies (FAANG-style `call/apply/bind`, `interface` vs `type`, `unknown` vs `any`, Playwright vs Selenium, `test.extend`, etc.).

### Example — Generate a question on demand

```bash
curl "http://localhost:8000/api/v1/questions/generate?technology=typescript&category=logical" \
  -H "X-AI-Provider: openai" \
  -H "X-AI-Api-Key: sk-..." \
  -H "X-AI-Model: gpt-4o-mini"
```

```json
{
  "technology": "typescript",
  "topic": "conditional-types",
  "difficulty": "high",
  "category": "logical",
  "question": "Given two TypeScript implementations of conditional types, what determines which one is more correct?",
  "options": ["...", "..."],
  "correct_index": 1,
  "explanation": "...",
  "tags": ["logical", "conditional-types"],
  "source": "ai"
}
```

> For a **deterministic** result without an API key, pass `seed=anything` — the backend returns a rule-based template instead of calling a provider.

### Example — Validate an AI connection

```bash
curl -X POST http://localhost:8000/api/v1/ai/test-connection \
  -H 'Content-Type: application/json' \
  -d '{"provider":"openai","api_key":"sk-...","model":"gpt-4o-mini"}'
```

```json
{
  "success": true,
  "provider": "openai",
  "model": "gpt-4o-mini",
  "message": "Connection successful! OpenAI API is active (gpt-4o-mini)."
}
```

### Example — Start and submit a quiz

```bash
curl -X POST http://localhost:8000/api/v1/quizzes/start \
  -H 'Content-Type: application/json' \
  -d '{"technology":"javascript","difficulty":"low","count":5}'
```

```bash
curl -X POST http://localhost:8000/api/v1/quizzes/<attempt_id>/submit \
  -H 'Content-Type: application/json' \
  -d '{"answers":[{"question_id":"...","selected_index":0}]}'
```

---

## Code Execution Security Model

User code is treated as untrusted and isolated from the main API process.

- **Run Code (visible tests):** executes entirely **in the browser** via a function-scoped `Function` runner. No backend involvement and no network access.
- **Submit Code (full suite):** runs on the backend inside a short-lived **Node `vm` sandbox** (`vm.createContext`) with a stripped global scope — no `require`, `process`, `fetch`, `XMLHttpRequest`, `import`, filesystem, or environment access.
- **Limits enforced:** subprocess timeout (`EXECUTION_TIMEOUT_MS`), memory cap (`--max-old-space-size`), sanitized error output (no paths or Node internals).
- **Hidden tests** never leave the backend; clients receive only pass/fail counts and masked labels.
- **On Vercel**, coding submissions are routed to a standalone Node function (`api/coding-submit.js`) that evaluates against a committed, read-only snapshot of test cases (`api/coding-tests.json`) — no database access needed inside the sandbox.

> This is a local/dev-grade sandbox. For production, run the code-execution path in a containerized worker (gVisor/Firecracker or an isolated Docker service) rather than a bare subprocess.

---

## Getting Started

### Prerequisites

- Python 3.11+
- Node.js 20+ (required on the backend for code execution)
- npm
- *(optional)* An OpenAI or Google Gemini API key for on-demand question generation

### Run the Backend

```bash
cd backend
python -m venv venv
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

On first startup the database is created and seeded automatically. Verify at `http://localhost:8000/api/health` and explore docs at `http://localhost:8000/docs`.

### Run the Frontend

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`. The Vite dev server proxies `/api` to `http://localhost:8000`.

Key routes:

- `/` — dashboard (technology cards + generator shortcut)
- `/technology/:slug` — difficulty + practice type selection
- `/quiz/:slug/:difficulty` — MCQ quiz
- `/quiz/result/:attemptId` — quiz results & answer review
- `/coding/:slug` and `/coding/:slug/:problemId` — coding challenges
- `/progress` — performance analytics
- `/generate` — AI-powered question generator

### Run with Docker

```bash
docker compose up --build
```

- Frontend: `http://localhost:3000`
- Backend: `http://localhost:8000`

---

## Running Tests

```bash
# Backend (unit + integration)
cd backend
python -m pytest

# Frontend (unit)
cd frontend
npm test

# End-to-end (requires both servers running on :8000 and :5173)
cd frontend
npm run e2e
```

---

## Environment Variables

Copy `.env.example` to `.env` and adjust as needed.

| Variable | Default | Description |
|---|---|---|
| `DATABASE_URL` | `sqlite+aiosqlite:///./interview_prep.db` | SQLAlchemy connection string (Vercel: `/tmp/interview_prep.db`) |
| `SECRET_KEY` | dev value | Reserved for future auth |
| `CORS_ORIGINS` | `*` | Allowed origins (comma-separated, or `*`) |
| `EXECUTION_TIMEOUT_MS` | `3000` | Code execution timeout |
| `EXECUTION_MEMORY_MB` | `64` | Node subprocess memory cap |
| `EXECUTION_MAX_OUTPUT_CHARS` | `20000` | Max sanitized output |
| `NODE_PATH` | `node` | Node binary for code execution |
| `QUIZ_DEFAULT_COUNT` | `10` | Default questions per quiz |
| `OPENAI_API_KEY` | *(empty)* | Server-side OpenAI key fallback for generation |
| `GEMINI_API_KEY` | *(empty)* | Server-side Gemini key fallback for generation |
| `GOOGLE_API_KEY` | *(empty)* | Alias for the Gemini key fallback |

---

## Production Deployment

### Vercel (serverless)

The project includes a `vercel.json` and serverless functions under `api/`:

- `npm ci && npm run build` builds the React SPA to `frontend/dist`.
- `/api/(.*)` routes to the FastAPI app via Mangum (`api/index.py`).
- `/api/v1/coding/submit` is rewritten to the dedicated Node sandbox (`api/coding-submit.js`).
- SQLite lives under `/tmp` on Vercel (read-only filesystem elsewhere).

```bash
vercel --prod
```

### Self-hosted / Docker

- Serve the frontend `dist/` via nginx (see `frontend/nginx.conf`) or any static host.
- Run the backend with a production ASGI server (`uvicorn`/`gunicorn`) behind HTTPS.
- Swap SQLite for PostgreSQL by changing `DATABASE_URL`.
- Isolate the code-execution path in a containerized worker with gVisor/Firecracker for hard boundaries.
- Add user authentication (the schema already includes nullable `user_id` seams on attempts and submissions).

---

## Future Enhancements

- User authentication and personalized history/bookmarks
- Leaderboards and interview simulation mode
- AI-based personalized recommendations and adaptive difficulty
- Timed assessments
- Admin question-management interface
- Additional programming languages (Python, Java, SQL) and testing frameworks (Cypress, Selenium)
- Multi-provider model catalog sync and streaming generation
