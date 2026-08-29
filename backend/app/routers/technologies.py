from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.repositories import data as repo

router = APIRouter()


@router.get("/technologies")
async def get_technologies(db: AsyncSession = Depends(get_db)):
    return await repo.list_technologies(db)


@router.get("/difficulties")
async def get_difficulties(db: AsyncSession = Depends(get_db)):
    from sqlalchemy import select

    from app.models import Difficulty

    result = await db.execute(select(Difficulty).order_by(Difficulty.sort_order))
    rows = result.scalars().all()
    return [{"slug": d.slug, "name": d.name, "sort_order": d.sort_order} for d in rows]
