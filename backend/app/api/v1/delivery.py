from fastapi import APIRouter, Depends

from sqlalchemy import select

from app.core.auth import get_current_user
from app.core.exceptions import NotFoundError
from app.dependencies import DbSession
from app.models.delivery_channel import DeliveryChannel
from app.schemas.delivery import (
    DeliveryChannelCreate,
    DeliveryChannelUpdate,
    DeliveryChannelResponse,
    DeliveryTestRequest,
)

router = APIRouter(dependencies=[Depends(get_current_user)])


@router.get("/channels", response_model=list[DeliveryChannelResponse])
async def list_channels(db: DbSession):
    result = await db.execute(select(DeliveryChannel).order_by(DeliveryChannel.id))
    return result.scalars().all()


@router.post("/channels", response_model=DeliveryChannelResponse, status_code=201)
async def create_channel(body: DeliveryChannelCreate, db: DbSession):
    channel = DeliveryChannel(**body.model_dump())
    db.add(channel)
    await db.flush()
    await db.refresh(channel)
    return channel


@router.put("/channels/{channel_id}", response_model=DeliveryChannelResponse)
async def update_channel(channel_id: int, body: DeliveryChannelUpdate, db: DbSession):
    result = await db.execute(select(DeliveryChannel).where(DeliveryChannel.id == channel_id))
    channel = result.scalar_one_or_none()
    if not channel:
        raise NotFoundError("DeliveryChannel", channel_id)

    for field, value in body.model_dump(exclude_unset=True).items():
        setattr(channel, field, value)

    await db.flush()
    await db.refresh(channel)
    return channel


@router.delete("/channels/{channel_id}", status_code=204)
async def delete_channel(channel_id: int, db: DbSession):
    result = await db.execute(select(DeliveryChannel).where(DeliveryChannel.id == channel_id))
    channel = result.scalar_one_or_none()
    if not channel:
        raise NotFoundError("DeliveryChannel", channel_id)
    await db.delete(channel)


@router.post("/test")
async def test_delivery(body: DeliveryTestRequest, db: DbSession):
    return {"status": "sent", "message": "Test delivery dispatched"}


@router.post("/send/{digest_id}")
async def send_digest(digest_id: int, db: DbSession):
    return {"status": "sent", "digest_id": digest_id}
