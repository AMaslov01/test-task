from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_session
from app.schemas.analytics import (
    DeviceAnalyticsRequest,
    TaskEnqueued,
    TaskStatus,
    UserAnalyticsRequest,
)
from app.services.analytics import AnalyticsService

router = APIRouter()
analytics_service = AnalyticsService()


@router.post(
    "/devices/{device_id}/analytics",
    response_model=TaskEnqueued,
    status_code=status.HTTP_202_ACCEPTED,
)
async def enqueue_device_analytics(
    device_id: int,
    payload: DeviceAnalyticsRequest,
    session: Annotated[AsyncSession, Depends(get_session)],
):
    task_id = await analytics_service.enqueue_device_analytics(
        session,
        device_id=device_id,
        payload=payload,
    )
    return TaskEnqueued(task_id=task_id)


@router.post(
    "/users/{user_id}/analytics",
    response_model=TaskEnqueued,
    status_code=status.HTTP_202_ACCEPTED,
)
async def enqueue_user_analytics(
    user_id: int,
    payload: UserAnalyticsRequest,
    session: Annotated[AsyncSession, Depends(get_session)],
):
    task_id = await analytics_service.enqueue_user_analytics(
        session,
        user_id=user_id,
        payload=payload,
    )
    return TaskEnqueued(task_id=task_id)


@router.get("/analytics/{task_id}", response_model=TaskStatus)
async def get_analytics_status(
    task_id: str,
    session: Annotated[AsyncSession, Depends(get_session)],
):
    return await analytics_service.get_task_status(session, task_id)
