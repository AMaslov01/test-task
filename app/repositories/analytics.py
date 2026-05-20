from datetime import datetime
from typing import Any

from sqlalchemy import Select, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.device import Device
from app.models.measurement import Measurement


def _stats_columns() -> list[Any]:
    return [
        func.count(Measurement.id).label("count"),
        func.min(Measurement.x).label("x_min"),
        func.max(Measurement.x).label("x_max"),
        func.sum(Measurement.x).label("x_sum"),
        func.percentile_cont(0.5).within_group(Measurement.x).label("x_median"),
        func.min(Measurement.y).label("y_min"),
        func.max(Measurement.y).label("y_max"),
        func.sum(Measurement.y).label("y_sum"),
        func.percentile_cont(0.5).within_group(Measurement.y).label("y_median"),
        func.min(Measurement.z).label("z_min"),
        func.max(Measurement.z).label("z_max"),
        func.sum(Measurement.z).label("z_sum"),
        func.percentile_cont(0.5).within_group(Measurement.z).label("z_median"),
    ]


def _with_period(stmt: Select, from_ts: datetime | None, to_ts: datetime | None) -> Select:
    if from_ts is not None:
        stmt = stmt.where(Measurement.ts >= from_ts)
    if to_ts is not None:
        stmt = stmt.where(Measurement.ts <= to_ts)
    return stmt


def _float_or_none(value: Any) -> float | None:
    return None if value is None else float(value)


def format_stats(mapping: Any) -> dict[str, Any]:
    return {
        "count": int(mapping["count"] or 0),
        "x": {
            "min": _float_or_none(mapping["x_min"]),
            "max": _float_or_none(mapping["x_max"]),
            "sum": _float_or_none(mapping["x_sum"]),
            "median": _float_or_none(mapping["x_median"]),
        },
        "y": {
            "min": _float_or_none(mapping["y_min"]),
            "max": _float_or_none(mapping["y_max"]),
            "sum": _float_or_none(mapping["y_sum"]),
            "median": _float_or_none(mapping["y_median"]),
        },
        "z": {
            "min": _float_or_none(mapping["z_min"]),
            "max": _float_or_none(mapping["z_max"]),
            "sum": _float_or_none(mapping["z_sum"]),
            "median": _float_or_none(mapping["z_median"]),
        },
    }


class AnalyticsRepository:
    async def device_stats(
        self,
        session: AsyncSession,
        *,
        device_id: int,
        from_ts: datetime | None,
        to_ts: datetime | None,
    ) -> dict[str, Any]:
        stmt = select(*_stats_columns()).where(Measurement.device_id == device_id)
        stmt = _with_period(stmt, from_ts, to_ts)
        row = (await session.execute(stmt)).mappings().one()
        return format_stats(row)

    async def user_combined_stats(
        self,
        session: AsyncSession,
        *,
        user_id: int,
        from_ts: datetime | None,
        to_ts: datetime | None,
    ) -> dict[str, Any]:
        stmt = (
            select(*_stats_columns())
            .join(Device, Device.id == Measurement.device_id)
            .where(Device.owner_id == user_id)
        )
        stmt = _with_period(stmt, from_ts, to_ts)
        row = (await session.execute(stmt)).mappings().one()
        return format_stats(row)

    async def user_per_device_stats(
        self,
        session: AsyncSession,
        *,
        user_id: int,
        from_ts: datetime | None,
        to_ts: datetime | None,
    ) -> list[dict[str, Any]]:
        stmt = (
            select(Measurement.device_id, *_stats_columns())
            .join(Device, Device.id == Measurement.device_id)
            .where(Device.owner_id == user_id)
            .group_by(Measurement.device_id)
            .order_by(Measurement.device_id)
        )
        stmt = _with_period(stmt, from_ts, to_ts)
        rows = (await session.execute(stmt)).mappings().all()
        return [
            {
                "device_id": int(row["device_id"]),
                **format_stats(row),
            }
            for row in rows
        ]
