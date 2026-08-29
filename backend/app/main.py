import asyncio
import logging
import sys
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.database import init_db
from app.services.seed import seed_if_empty

if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    from app.database import _get_sessionmaker

    async with _get_sessionmaker()() as session:
        try:
            await seed_if_empty(session)
        except Exception:
            logger.exception("Seeding failed; continuing startup.")
    yield


app = FastAPI(
    title="Interview Prep Platform",
    description="Interview preparation for JavaScript, TypeScript, and Playwright.",
    version="1.0.0",
    lifespan=lifespan,
)

settings = get_settings()
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

from app.routers import ai, coding, dashboard, questions, quizzes, technologies  # noqa: E402

app.include_router(technologies.router, prefix="/api/v1", tags=["Technologies"])
app.include_router(questions.router, prefix="/api/v1", tags=["Questions"])
app.include_router(quizzes.router, prefix="/api/v1", tags=["Quizzes"])
app.include_router(coding.router, prefix="/api/v1", tags=["Coding"])
app.include_router(dashboard.router, prefix="/api/v1", tags=["Dashboard"])
app.include_router(ai.router, prefix="/api/v1", tags=["AI Settings"])


@app.get("/api/health")
async def health_check():
    return {"status": "ok", "service": "Interview Prep Platform"}
