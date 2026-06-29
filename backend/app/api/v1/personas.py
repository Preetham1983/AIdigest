from fastapi import APIRouter, Depends

from sqlalchemy import select

from app.core.auth import get_current_user
from app.core.exceptions import NotFoundError
from app.dependencies import DbSession
from app.models.persona import Persona
from app.schemas.persona import PersonaCreate, PersonaUpdate, PersonaResponse

router = APIRouter(dependencies=[Depends(get_current_user)])


@router.get("", response_model=list[PersonaResponse])
async def list_personas(db: DbSession):
    result = await db.execute(select(Persona).order_by(Persona.id))
    return result.scalars().all()


@router.post("", response_model=PersonaResponse, status_code=201)
async def create_persona(body: PersonaCreate, db: DbSession):
    persona = Persona(**body.model_dump())
    db.add(persona)
    await db.flush()
    await db.refresh(persona)
    return persona


@router.get("/{persona_id}", response_model=PersonaResponse)
async def get_persona(persona_id: int, db: DbSession):
    result = await db.execute(select(Persona).where(Persona.id == persona_id))
    persona = result.scalar_one_or_none()
    if not persona:
        raise NotFoundError("Persona", persona_id)
    return persona


@router.put("/{persona_id}", response_model=PersonaResponse)
async def update_persona(persona_id: int, body: PersonaUpdate, db: DbSession):
    result = await db.execute(select(Persona).where(Persona.id == persona_id))
    persona = result.scalar_one_or_none()
    if not persona:
        raise NotFoundError("Persona", persona_id)

    for field, value in body.model_dump(exclude_unset=True).items():
        setattr(persona, field, value)

    await db.flush()
    await db.refresh(persona)
    return persona


@router.delete("/{persona_id}", status_code=204)
async def delete_persona(persona_id: int, db: DbSession):
    result = await db.execute(select(Persona).where(Persona.id == persona_id))
    persona = result.scalar_one_or_none()
    if not persona:
        raise NotFoundError("Persona", persona_id)
    await db.delete(persona)
