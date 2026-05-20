from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_session
from app.schemas.measurement import MeasurementBatchCreate, MeasurementCreate, MeasurementRead
from app.services.measurement import MeasurementService

router = APIRouter(prefix="/devices/{device_id}/measurements")
measurement_service = MeasurementService()


@router.post("", response_model=MeasurementRead, status_code=status.HTTP_201_CREATED)
async def add_measurement(
    device_id: int,
    payload: MeasurementCreate,
    session: Annotated[AsyncSession, Depends(get_session)],
):
    return await measurement_service.add_measurement(
        session,
        device_id=device_id,
        payload=payload,
    )


@router.post("/batch", response_model=list[MeasurementRead], status_code=status.HTTP_201_CREATED)
async def add_measurement_batch(
    device_id: int,
    payload: MeasurementBatchCreate,
    session: Annotated[AsyncSession, Depends(get_session)],
):
    return await measurement_service.add_measurement_batch(
        session,
        device_id=device_id,
        payload=payload,
    )
