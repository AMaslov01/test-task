from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class AnalyticsPeriod(BaseModel):
    from_ts: datetime | None = Field(default=None, alias="from")
    to_ts: datetime | None = Field(default=None, alias="to")

    model_config = ConfigDict(populate_by_name=True)


class DeviceAnalyticsRequest(AnalyticsPeriod):
    pass


class UserAnalyticsRequest(AnalyticsPeriod):
    aggregation: Literal["per_device", "combined"] = "per_device"


class TaskEnqueued(BaseModel):
    task_id: str
    status: Literal["queued"] = "queued"


class AxisStats(BaseModel):
    min: float | None
    max: float | None
    sum: float | None
    median: float | None


class AnalyticsStats(BaseModel):
    count: int
    x: AxisStats
    y: AxisStats
    z: AxisStats


class PerDeviceAnalyticsStats(AnalyticsStats):
    device_id: int


class TaskStatus(BaseModel):
    task_id: str
    status: str
    result: AnalyticsStats | list[PerDeviceAnalyticsStats] | None = None
    error: str | None = None
