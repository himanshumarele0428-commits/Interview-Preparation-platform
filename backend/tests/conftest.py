import asyncio
import os
import sys

import pytest_asyncio

os.environ["DATABASE_URL"] = "sqlite+aiosqlite:///./test_interview_prep.db"
os.environ.setdefault("NODE_PATH", "node")

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))


@pytest_asyncio.fixture(scope="session", loop_scope="session", autouse=True)
async def _setup_db():
    from app.database import Base, _get_engine, _get_sessionmaker, init_db
    from app.services.seed import seed_if_empty

    await init_db()
    async with _get_sessionmaker()() as session:
        await seed_if_empty(session)
    yield
    engine = _get_engine()
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest_asyncio.fixture(loop_scope="session")
async def db_session():
    from app.database import _get_sessionmaker

    async with _get_sessionmaker()() as session:
        yield session
