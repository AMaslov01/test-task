import asyncio
from datetime import datetime
from typing import Literal

from app.core.celery_app import celery_app
from app.db import models as _models  # noqa: F401
from app.db.session import AsyncSessionLocal, engine
from app.repositories.analysis_job import AnalysisJobRepository
from app.repositories.analytics import AnalyticsRepository


def _parse_datetime(value: str | None) -> datetime | None:
    return datetime.fromisoformat(value) if value is not None else None


@celery_app.task(bind=True, name="analytics.device")
def run_device_analytics_task(
    self,
    device_id: int,
    from_ts: str | None,
    to_ts: str | None,
) -> dict:
    return asyncio.run(
        _run_device_analytics(
            task_id=self.request.id,
            device_id=device_id,
            from_ts=_parse_datetime(from_ts),
            to_ts=_parse_datetime(to_ts),
        )
    )


@celery_app.task(bind=True, name="analytics.user")
def run_user_analytics_task(
    self,
    user_id: int,
    aggregation: Literal["per_device", "combined"],
    from_ts: str | None,
    to_ts: str | None,
) -> dict | list[dict]:
    return asyncio.run(
        _run_user_analytics(
            task_id=self.request.id,
            user_id=user_id,
            aggregation=aggregation,
            from_ts=_parse_datetime(from_ts),
            to_ts=_parse_datetime(to_ts),
        )
    )


async def _run_device_analytics(
    *,
    task_id: str,
    device_id: int,
    from_ts: datetime | None,
    to_ts: datetime | None,
) -> dict:
    jobs = AnalysisJobRepository()
    analytics = AnalyticsRepository()

    try:
        async with AsyncSessionLocal() as session:
            await jobs.mark_started(session, job_id=task_id)
            await session.commit()
            try:
                result = await analytics.device_stats(
                    session,
                    device_id=device_id,
                    from_ts=from_ts,
                    to_ts=to_ts,
                )
                await jobs.mark_success(session, job_id=task_id, result=result)
                await session.commit()
                return result
            except Exception as exc:
                await session.rollback()
                await jobs.mark_failure(session, job_id=task_id, error=str(exc))
                await session.commit()
                raise
    finally:
        await engine.dispose()


async def _run_user_analytics(
    *,
    task_id: str,
    user_id: int,
    aggregation: Literal["per_device", "combined"],
    from_ts: datetime | None,
    to_ts: datetime | None,
) -> dict | list[dict]:
    jobs = AnalysisJobRepository()
    analytics = AnalyticsRepository()

    try:
        async with AsyncSessionLocal() as session:
            await jobs.mark_started(session, job_id=task_id)
            await session.commit()
            try:
                if aggregation == "combined":
                    result = await analytics.user_combined_stats(
                        session,
                        user_id=user_id,
                        from_ts=from_ts,
                        to_ts=to_ts,
                    )
                else:
                    result = await analytics.user_per_device_stats(
                        session,
                        user_id=user_id,
                        from_ts=from_ts,
                        to_ts=to_ts,
                    )
                await jobs.mark_success(session, job_id=task_id, result=result)
                await session.commit()
                return result
            except Exception as exc:
                await session.rollback()
                await jobs.mark_failure(session, job_id=task_id, error=str(exc))
                await session.commit()
                raise
    finally:
        await engine.dispose()
