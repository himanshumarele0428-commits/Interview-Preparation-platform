import asyncio

from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine, AsyncSession
from sqlalchemy.orm import DeclarativeBase

from app.config import get_settings

_engine = None
_async_session = None
_init_lock = asyncio.Lock()
_initialized = False


def _get_engine():
    global _engine
    if _engine is None:
        settings = get_settings()
        _engine = create_async_engine(settings.DATABASE_URL, echo=False)
    return _engine


def _get_sessionmaker():
    global _async_session
    if _async_session is None:
        _async_session = async_sessionmaker(_get_engine(), class_=AsyncSession, expire_on_commit=False)
    return _async_session


class Base(DeclarativeBase):
    pass


async def _ensure_initialized() -> None:
    """Create tables and seed once per process, safe for serverless cold starts.

    Vercel runs the app with lifespan disabled, so this is invoked lazily on the
    first DB use rather than relying on a startup hook.
    """
    global _initialized
    if _initialized:
        return
    async with _init_lock:
        if _initialized:
            return
        # Import models so they are registered on Base.metadata before create_all.
        from app import models  # noqa: F401
        from app.services.seed import seed_if_empty

        engine = _get_engine()
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)

        async with _get_sessionmaker()() as session:
            try:
                await seed_if_empty(session)
            except Exception:
                import logging
                logging.getLogger(__name__).exception("Seeding failed; continuing.")
        _initialized = True


async def get_db():
    await _ensure_initialized()
    async with _get_sessionmaker()() as session:
        try:
            yield session
        finally:
            await session.close()


async def init_db() -> None:
    # Import models so they are registered on Base.metadata before create_all.
    from app import models  # noqa: F401

    engine = _get_engine()
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
