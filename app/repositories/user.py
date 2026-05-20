from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User


class UserRepository:
    async def create(self, session: AsyncSession, *, name: str, email: str) -> User:
        user = User(name=name, email=email)
        session.add(user)
        await session.flush()
        await session.refresh(user)
        return user

    async def get(self, session: AsyncSession, user_id: int) -> User | None:
        return await session.get(User, user_id)

    async def get_by_email(self, session: AsyncSession, email: str) -> User | None:
        result = await session.execute(select(User).where(User.email == email))
        return result.scalar_one_or_none()
