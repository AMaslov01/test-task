from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.device import Device


class DeviceRepository:
    async def create(self, session: AsyncSession, *, owner_id: int, name: str) -> Device:
        device = Device(owner_id=owner_id, name=name)
        session.add(device)
        await session.flush()
        await session.refresh(device)
        return device

    async def get(self, session: AsyncSession, device_id: int) -> Device | None:
        return await session.get(Device, device_id)

    async def list_by_owner(self, session: AsyncSession, owner_id: int) -> list[Device]:
        result = await session.execute(
            select(Device).where(Device.owner_id == owner_id).order_by(Device.created_at.desc())
        )
        return list(result.scalars().all())
