from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import EntityNotFoundError
from app.repositories.device import DeviceRepository
from app.repositories.user import UserRepository
from app.schemas.device import DeviceCreate


class DeviceService:
    def __init__(
        self,
        devices: DeviceRepository | None = None,
        users: UserRepository | None = None,
    ) -> None:
        self.devices = devices or DeviceRepository()
        self.users = users or UserRepository()

    async def create_device(self, session: AsyncSession, user_id: int, payload: DeviceCreate):
        if await self.users.get(session, user_id) is None:
            raise EntityNotFoundError("user", user_id)

        device = await self.devices.create(session, owner_id=user_id, name=payload.name)
        await session.commit()
        return device

    async def get_device(self, session: AsyncSession, device_id: int):
        device = await self.devices.get(session, device_id)
        if device is None:
            raise EntityNotFoundError("device", device_id)
        return device

    async def list_user_devices(self, session: AsyncSession, user_id: int):
        if await self.users.get(session, user_id) is None:
            raise EntityNotFoundError("user", user_id)
        return await self.devices.list_by_owner(session, user_id)
