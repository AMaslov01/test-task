from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_session
from app.schemas.device import DeviceCreate, DeviceRead
from app.services.device import DeviceService

router = APIRouter()
device_service = DeviceService()


@router.post(
    "/users/{user_id}/devices",
    response_model=DeviceRead,
    status_code=status.HTTP_201_CREATED,
)
async def create_device(
    user_id: int,
    payload: DeviceCreate,
    session: Annotated[AsyncSession, Depends(get_session)],
):
    return await device_service.create_device(session, user_id, payload)


@router.get("/devices/{device_id}", response_model=DeviceRead)
async def get_device(
    device_id: int,
    session: Annotated[AsyncSession, Depends(get_session)],
):
    return await device_service.get_device(session, device_id)
