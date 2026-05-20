from datetime import UTC, datetime, timedelta

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import EntityNotFoundError
from app.repositories.device import DeviceRepository
from app.repositories.measurement import MeasurementRepository
from app.schemas.measurement import MeasurementBatchCreate, MeasurementCreate


class MeasurementService:
    def __init__(
        self,
        measurements: MeasurementRepository | None = None,
        devices: DeviceRepository | None = None,
    ) -> None:
        self.measurements = measurements or MeasurementRepository()
        self.devices = devices or DeviceRepository()

    async def add_measurement(
        self,
        session: AsyncSession,
        *,
        device_id: int,
        payload: MeasurementCreate,
    ):
        if await self.devices.get(session, device_id) is None:
            raise EntityNotFoundError("device", device_id)

        measurement = await self.measurements.upsert(
            session,
            device_id=device_id,
            ts=payload.ts or datetime.now(UTC),
            x=payload.x,
            y=payload.y,
            z=payload.z,
        )
        await session.commit()
        return measurement

    async def add_measurement_batch(
        self,
        session: AsyncSession,
        *,
        device_id: int,
        payload: MeasurementBatchCreate,
    ):
        if await self.devices.get(session, device_id) is None:
            raise EntityNotFoundError("device", device_id)

        now = datetime.now(UTC)
        deduplicated: dict[datetime, dict] = {}
        for index, item in enumerate(payload.measurements):
            ts = item.ts or now + timedelta(microseconds=index)
            deduplicated[ts] = {
                "device_id": device_id,
                "ts": ts,
                "x": item.x,
                "y": item.y,
                "z": item.z,
            }

        measurements = await self.measurements.bulk_upsert(
            session,
            values=list(deduplicated.values()),
        )
        await session.commit()
        return measurements
