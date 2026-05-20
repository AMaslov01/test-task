from datetime import datetime

from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.measurement import Measurement


class MeasurementRepository:
    async def upsert(
        self,
        session: AsyncSession,
        *,
        device_id: int,
        ts: datetime,
        x: float,
        y: float,
        z: float,
    ) -> Measurement:
        stmt = insert(Measurement).values(device_id=device_id, ts=ts, x=x, y=y, z=z)
        stmt = stmt.on_conflict_do_update(
            index_elements=[Measurement.device_id, Measurement.ts],
            set_={
                "x": stmt.excluded.x,
                "y": stmt.excluded.y,
                "z": stmt.excluded.z,
            },
        ).returning(Measurement)
        result = await session.execute(stmt)
        return result.scalar_one()

    async def bulk_upsert(
        self,
        session: AsyncSession,
        *,
        values: list[dict],
    ) -> list[Measurement]:
        stmt = insert(Measurement).values(values)
        stmt = stmt.on_conflict_do_update(
            index_elements=[Measurement.device_id, Measurement.ts],
            set_={
                "x": stmt.excluded.x,
                "y": stmt.excluded.y,
                "z": stmt.excluded.z,
            },
        ).returning(Measurement)
        result = await session.execute(stmt)
        return list(result.scalars().all())
