from fastapi import APIRouter, Depends, Query
from fastapi.responses import HTMLResponse

from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.core.auth import get_current_user
from app.core.exceptions import NotFoundError
from app.dependencies import DbSession
from app.models.digest import Digest
from app.schemas.digest import DigestResponse, DigestDetailResponse

router = APIRouter(dependencies=[Depends(get_current_user)])


@router.get("", response_model=list[DigestResponse])
async def list_digests(
    db: DbSession,
    persona_id: int | None = Query(None),
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
):
    query = select(Digest).order_by(Digest.generated_at.desc())
    if persona_id:
        query = query.where(Digest.persona_id == persona_id)
    query = query.offset((page - 1) * limit).limit(limit)
    result = await db.execute(query)
    return result.scalars().all()


@router.get("/{digest_id}", response_model=DigestDetailResponse)
async def get_digest(digest_id: int, db: DbSession):
    result = await db.execute(
        select(Digest)
        .options(selectinload(Digest.sections))
        .where(Digest.id == digest_id)
    )
    digest = result.scalar_one_or_none()
    if not digest:
        raise NotFoundError("Digest", digest_id)
    return digest


@router.get("/{digest_id}/html", response_class=HTMLResponse)
async def get_digest_html(digest_id: int, db: DbSession):
    result = await db.execute(select(Digest).where(Digest.id == digest_id))
    digest = result.scalar_one_or_none()
    if not digest:
        raise NotFoundError("Digest", digest_id)
    return digest.html_content or "<p>No HTML content generated</p>"


@router.delete("/{digest_id}", status_code=204)
async def delete_digest(digest_id: int, db: DbSession):
    result = await db.execute(select(Digest).where(Digest.id == digest_id))
    digest = result.scalar_one_or_none()
    if not digest:
        raise NotFoundError("Digest", digest_id)
    await db.delete(digest)
