# Interview Prep Platform

A portfolio-quality interview preparation platform for **JavaScript**, **TypeScript**, and **Playwright**. Practice multiple-choice quizzes and real coding challenges, get immediate feedback, and track your progress to find weak spots.

![Python](https://img.shields.io/badge/Python-3.11%2B-3776ab?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/React-18-61dafb?logo=react&logoColor=black)
![TypeScript](https://img.shields.io/badge/TypeScript-5.6-3178c6?logo=typescript&logoColor=white)
![Tailwind](https://img.shields.io/badge/Tailwind-3.4-38bdf8?logo=tailwindcss&logoColor=white)

---

## Table of Contents

- [Features](#features)
- [Architecture](#architecture)
- [Technology Choices](#technology-choices)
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
- **On-demand question generator** — generate a fresh question in the same MCQ format (with answer + explanation) on demand, for any technology and category, with no external AI dependency.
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
│   │   ├── database.py          # async SQLAlchemy engine/session
│   │   ├── models/              # ORM entities
│   │   ├── schemas/             # pydantic v2 request/response contracts
│   │   ├── repositories/        # data-access layer
│   │   ├── services/            # scoring, code_runner, seed, generator
│   │   ├── routers/             # API endpoints
│   │   └── seed_data/           # JSON question bank (base, mcq_*, extra_*, coding_*)
│   ├── tests/                   # pytest unit + integration
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── api/client.ts        # axios /api/v1 client
│   │   ├── types/               # shared TS interfaces
│   │   ├── components/          # Common, Layout, reusable UI
│   │   ├── pages/               # Dashboard, Technology, Quiz, Coding, Progress, Generate
│   │   ├── utils/jsRunner.ts    # browser-side JS runner
│   │   └── App.tsx              # routes
│   ├── e2e/                     # Playwright spec
│   └── Dockerfile
├── docker-compose.yml
├── .env.example
└── README.md
```

The frontend (React SPA), backend (FastAPI), database (SQLite via SQLAlchemy), and code execution (isolated Node `vm` subprocess) are separated so each can scale or be swapped independently.

---

## Technology Choices

| Layer | Choice | Rationale |
|---|---|---|
| Backend | FastAPI + Uvicorn | Async, typed, auto OpenAPI docs |
| ORM/DB | SQLAlchemy 2 (async) + SQLite/aiosqlite | Zero-config local; swap to Postgres via `DATABASE_URL` |
| Validation | pydantic v2 + pydantic-settings | Typed contracts + env config |
| Code execution | Node `vm` sandbox in a subprocess | Isolated JS evaluation with strict limits |
| Frontend | React 18 + Vite + TypeScript | Fast, typed SPA |
| Styling | Tailwind CSS | Consistent dark professional theme |
| Charts | recharts | Progress analytics |
| Editor | CodeMirror 6 | Lightweight syntax highlighting |
| Tests | pytest + httpx, Vitest, Playwright | Unit, integration, and e2e coverage |

---

## Database Schema

Core entities (all with `id` and `created_at` where applicable):

- **Technology** — `slug`, `name`, `description`, `icon`, `color`, `sort_order`
- **Topic** — `technology_id`, `slug`, `name`
- **Difficulty** — `slug`, `name`, `sort_order`
- **MCQuestion** — `technology_id`, `topic_id`, `difficulty`, `category`, `question`, `options` (JSON), `correct_index`, `explanation`, `tags` (JSON)
- **CodingQuestion** — `technology_id`, `topic_id`, `difficulty`, `title`, `slug`, problem metadata, `starter_code`, `function_name`, `solution_code`, `expected_complexity`
- **TestCase** — `coding_question_id`, `is_hidden`, `args` (JSON), `expected` (JSON), `description`
- **QuizAttempt** — `technology_id`, `difficulty`, `total`, `attempted`, `correct`, `wrong`, `unanswered`, `percentage`
- **QuizAnswer** — `quiz_attempt_id`, `question_id`, `selected_index`, `is_correct`
- **CodingSubmission** — `coding_question_id`, `code`, `status`, `tests_passed`, `tests_total`, `results` (JSON)

`correct_index`, `solution_code`, `solution_explanation`, and hidden `TestCase.expected` are **server-only** — never exposed to the client before submission.

---

## API Reference

Base URL: `/api/v1`

| Method | Endpoint | Auth | Status | Description |
|---|---|---|---|---|
| GET | `/technologies` | Public | 200 | List technologies with topic + question counts |
| GET | `/difficulties` | Public | 200 | List difficulty levels |
| GET | `/questions` | Public | 200 | List MCQs (filter by technology/difficulty/topic/category; paginated) — no answers |
| GET | `/questions/generate` | Public | 200 | Generate a fresh MCQ (params: `technology`, `category`, optional `seed`) |
| GET | `/questions/{id}` | Public | 200 | Single MCQ (no answer) |
| POST | `/quizzes/start` | Public | 200 | Create an attempt and return questions (no answers) |
| POST | `/quizzes/{id}/submit` | Public | 200 | Submit answers, get scored summary |
| GET | `/quizzes/{id}/result` | Public | 200 | Post-submit review with correct answers + explanations |
| GET | `/coding/questions` | Public | 200 | List coding problems (filterable) |
| GET | `/coding/questions/{id}` | Public | 200 | Problem detail + visible tests + starter code + hints |
| POST | `/coding/submit` | Public | 200 | Server-side evaluation against full test suite |
| GET | `/dashboard` | Public | 200 | Aggregated progress analytics |

Errors use a consistent `{ "detail": "..." }` shape with appropriate 4xx/5xx codes.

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
curl "http://localhost:8000/api/v1/questions/generate?technology=typescript&category=logical"
```

```json
{
  "technology": "typescript",
  "topic": "conditional-types",
  "difficulty": "high",
  "category": "logical",
  "question": "Given two Typescript implementations of conditional types, what determines which one is more correct?",
  "options": ["...", "..."],
  "correct_index": 1,
  "explanation": "...",
  "tags": ["logical", "conditional-types", "logical"]
}
```

> The generator is **deterministic by default** (rule-based templates, no external AI service). Pass the same `seed` to reproduce the same question, or omit `seed` for a fresh question each time.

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

> This is a local/dev-grade sandbox. For production, run the code-execution path in a containerized worker (gVisor/Firecracker or an isolated Docker service) rather than a bare subprocess.

---

## Getting Started

### Prerequisites

- Python 3.11+
- Node.js 20+ (required on the backend for code execution)
- npm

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
- `/coding/:slug` and `/coding/:slug/:problemId` — coding challenges
- `/progress` — performance analytics
- `/generate` — on-demand question generator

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
| `DATABASE_URL` | `sqlite+aiosqlite:///./interview_prep.db` | SQLAlchemy connection string |
| `SECRET_KEY` | dev value | Reserved for future auth |
| `CORS_ORIGINS` | `http://localhost:5173,http://localhost:3000` | Allowed origins |
| `EXECUTION_TIMEOUT_MS` | `3000` | Code execution timeout |
| `EXECUTION_MEMORY_MB` | `64` | Node subprocess memory cap |
| `EXECUTION_MAX_OUTPUT_CHARS` | `20000` | Max sanitized output |
| `NODE_PATH` | `node` | Node binary for code execution |
| `QUIZ_DEFAULT_COUNT` | `10` | Default questions per quiz |

---

## Production Deployment

- Serve the frontend `dist/` via nginx (see `frontend/nginx.conf`) or any static host.
- Run the backend with a production ASGI server (`uvicorn`/`gunicorn`) behind HTTPS.
- Swap SQLite for PostgreSQL by changing `DATABASE_URL`.
- Isolate the code-execution path in a containerized worker with gVisor/Firecracker for hard boundaries.
- Add user authentication (the schema already includes nullable `user_id` seams on attempts and submissions).

---

## Future Enhancements

- User authentication and personalized history/bookmarks
- Leaderboards and interview simulation mode
- AI-based explanations and personalized recommendations
- Timed assessments
- Admin question-management interface
- Additional programming languages (Python, Java, SQL) and testing frameworks (Cypress, Selenium)
- Cloud deployment (Vercel frontend + managed backend + isolated worker)
