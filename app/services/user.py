from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import DuplicateEntityError, EntityNotFoundError
from app.repositories.user import UserRepository
from app.schemas.user import UserCreate


class UserService:
    #for testing
    def __init__(self, users: UserRepository | None = None) -> None:
        self.users = users or UserRepository()

    async def create_user(self, session: AsyncSession, payload: UserCreate):
        if await self.users.get_by_email(session, str(payload.email)) is not None:
            raise DuplicateEntityError("user with this email already exists")

        try:
            user = await self.users.create(session, name=payload.name, email=str(payload.email))
            await session.commit()
            return user
        except IntegrityError as exc:
            await session.rollback()
            raise DuplicateEntityError("user with this email already exists") from exc

    async def get_user(self, session: AsyncSession, user_id: int):
        user = await self.users.get(session, user_id)
        if user is None:
            raise EntityNotFoundError("user", user_id)
        return user
