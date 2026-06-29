from pydantic import BaseModel
from datetime import datetime


class DeliveryChannelBase(BaseModel):
    persona_id: int
    channel_type: str
    config: dict = {}
    is_active: bool = True


class DeliveryChannelCreate(DeliveryChannelBase):
    pass


class DeliveryChannelUpdate(BaseModel):
    config: dict | None = None
    is_active: bool | None = None


class DeliveryChannelResponse(DeliveryChannelBase):
    id: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class DeliveryTestRequest(BaseModel):
    channel_id: int
    digest_id: int
