from datetime import datetime
from typing import Any
from uuid import uuid4

from celery.result import AsyncResult
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.celery_app import celery_app
from app.core.exceptions import EntityNotFoundError, InvalidPeriodError
from app.repositories.analysis_job import AnalysisJobRepository
from app.repositories.device import DeviceRepository
from app.repositories.user import UserRepository
from app.schemas.analytics import DeviceAnalyticsRequest, UserAnalyticsRequest
from app.tasks.analytics import run_device_analytics_task, run_user_analytics_task


class AnalyticsService:
    def __init__(
        self,
        jobs: AnalysisJobRepository | None = None,
        devices: DeviceRepository | None = None,
        users: UserRepository | None = None,
    ) -> None:
        self.jobs = jobs or AnalysisJobRepository()
        self.devices = devices or DeviceRepository()
        self.users = users or UserRepository()

    async def enqueue_device_analytics(
        self,
        session: AsyncSession,
        *,
        device_id: int,
        payload: DeviceAnalyticsRequest,
    ) -> str:
        self._validate_period(payload.from_ts, payload.to_ts)
        if await self.devices.get(session, device_id) is None:
            raise EntityNotFoundError("device", device_id)

        job_id = str(uuid4())
        params = {
            "scope": "device",
            "device_id": device_id,
            "from": self._serialize_datetime(payload.from_ts),
            "to": self._serialize_datetime(payload.to_ts),
        }
        await self.jobs.create(session, job_id=job_id, status="queued", params=params)
        await session.commit()

        run_device_analytics_task.apply_async(
            args=[device_id, params["from"], params["to"]],
            task_id=job_id,
        )
        return job_id

    async def enqueue_user_analytics(
        self,
        session: AsyncSession,
        *,
        user_id: int,
        payload: UserAnalyticsRequest,
    ) -> str:
        self._validate_period(payload.from_ts, payload.to_ts)
        if await self.users.get(session, user_id) is None:
            raise EntityNotFoundError("user", user_id)

        job_id = str(uuid4())
        params = {
            "scope": "user",
            "user_id": user_id,
            "aggregation": payload.aggregation,
            "from": self._serialize_datetime(payload.from_ts),
            "to": self._serialize_datetime(payload.to_ts),
        }
        await self.jobs.create(session, job_id=job_id, status="queued", params=params)
        await session.commit()

        run_user_analytics_task.apply_async(
            args=[user_id, payload.aggregation, params["from"], params["to"]],
            task_id=job_id,
        )
        return job_id

    async def get_task_status(self, session: AsyncSession, task_id: str) -> dict[str, Any]:
        job = await self.jobs.get(session, task_id)
        result = AsyncResult(task_id, app=celery_app)
        if job is not None:
            if job.status in {"queued", "started"} and result.failed():
                return {
                    "task_id": job.id,
                    "status": "failure",
                    "result": None,
                    "error": str(result.result),
                }
            if job.status in {"queued", "started"} and result.successful():
                return {
                    "task_id": job.id,
                    "status": "success",
                    "result": result.result,
                    "error": None,
                }
            return {
                "task_id": job.id,
                "status": job.status,
                "result": job.result if job.status == "success" else None,
                "error": job.error,
            }

        status = result.status.lower()
        return {
            "task_id": task_id,
            "status": status,
            "result": result.result if result.successful() else None,
            "error": str(result.result) if result.failed() else None,
        }

    @staticmethod
    def _validate_period(from_ts: datetime | None, to_ts: datetime | None) -> None:
        if from_ts is not None and to_ts is not None and from_ts > to_ts:
            raise InvalidPeriodError()

    @staticmethod
    def _serialize_datetime(value: datetime | None) -> str | None:
        return value.isoformat() if value is not None else None
