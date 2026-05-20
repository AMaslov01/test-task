from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class MeasurementCreate(BaseModel):
    ts: datetime | None = Field(default=None, description="Optional device timestamp.")
    x: float
    y: float
    z: float


class MeasurementBatchCreate(BaseModel):
    measurements: list[MeasurementCreate] = Field(min_length=1, max_length=10_000)


class MeasurementRead(BaseModel):
    id: int
    device_id: int
    ts: datetime
    x: float
    y: float
    z: float

    model_config = ConfigDict(from_attributes=True)
