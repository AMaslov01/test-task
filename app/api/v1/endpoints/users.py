from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_session
from app.schemas.device import DeviceRead
from app.schemas.user import UserCreate, UserRead
from app.services.device import DeviceService
from app.services.user import UserService

router = APIRouter(prefix="/users")
user_service = UserService()
device_service = DeviceService()


@router.post("", response_model=UserRead, status_code=status.HTTP_201_CREATED)
async def create_user(
    payload: UserCreate,
    session: Annotated[AsyncSession, Depends(get_session)],
):
    return await user_service.create_user(session, payload)


@router.get("/{user_id}", response_model=UserRead)
async def get_user(
    user_id: int,
    session: Annotated[AsyncSession, Depends(get_session)],
):
    return await user_service.get_user(session, user_id)


@router.get("/{user_id}/devices", response_model=list[DeviceRead])
async def list_user_devices(
    user_id: int,
    session: Annotated[AsyncSession, Depends(get_session)],
):
    return await device_service.list_user_devices(session, user_id)
