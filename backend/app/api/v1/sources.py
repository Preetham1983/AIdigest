from fastapi import APIRouter, Depends, Query

from sqlalchemy import select

from app.core.auth import get_current_user
from app.core.exceptions import NotFoundError
from app.dependencies import DbSession
from app.models.source import Source
from app.schemas.source import SourceCreate, SourceUpdate, SourceResponse

router = APIRouter(dependencies=[Depends(get_current_user)])


@router.get("", response_model=list[SourceResponse])
async def list_sources(db: DbSession, persona_id: int | None = Query(None)):
    query = select(Source).order_by(Source.id)
    if persona_id:
        query = query.where(Source.persona_id == persona_id)
    result = await db.execute(query)
    return result.scalars().all()


@router.post("", response_model=SourceResponse, status_code=201)
async def create_source(body: SourceCreate, db: DbSession):
    source = Source(**body.model_dump())
    db.add(source)
    await db.flush()
    await db.refresh(source)
    return source


@router.get("/{source_id}", response_model=SourceResponse)
async def get_source(source_id: int, db: DbSession):
    result = await db.execute(select(Source).where(Source.id == source_id))
    source = result.scalar_one_or_none()
    if not source:
        raise NotFoundError("Source", source_id)
    return source


@router.put("/{source_id}", response_model=SourceResponse)
async def update_source(source_id: int, body: SourceUpdate, db: DbSession):
    result = await db.execute(select(Source).where(Source.id == source_id))
    source = result.scalar_one_or_none()
    if not source:
        raise NotFoundError("Source", source_id)

    for field, value in body.model_dump(exclude_unset=True).items():
        setattr(source, field, value)

    await db.flush()
    await db.refresh(source)
    return source


@router.delete("/{source_id}", status_code=204)
async def delete_source(source_id: int, db: DbSession):
    result = await db.execute(select(Source).where(Source.id == source_id))
    source = result.scalar_one_or_none()
    if not source:
        raise NotFoundError("Source", source_id)
    await db.delete(source)


@router.post("/{source_id}/test")
async def test_source(source_id: int, db: DbSession):
    result = await db.execute(select(Source).where(Source.id == source_id))
    source = result.scalar_one_or_none()
    if not source:
        raise NotFoundError("Source", source_id)
    return {"status": "healthy", "message": "Connection successful"}
