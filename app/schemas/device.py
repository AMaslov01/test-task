from datetime import datetime

from pydantic import BaseModel, ConfigDict


class DeviceCreate(BaseModel):
    name: str


class DeviceRead(BaseModel):
    id: int
    owner_id: int
    name: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
