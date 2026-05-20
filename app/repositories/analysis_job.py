from datetime import UTC, datetime
from typing import Any

from sqlalchemy import update
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.analysis_job import AnalysisJob


class AnalysisJobRepository:
    async def create(
        self,
        session: AsyncSession,
        *,
        job_id: str,
        status: str,
        params: dict[str, Any],
    ) -> AnalysisJob:
        job = AnalysisJob(id=job_id, status=status, params=params)
        session.add(job)
        await session.flush()
        await session.refresh(job)
        return job

    async def get(self, session: AsyncSession, job_id: str) -> AnalysisJob | None:
        return await session.get(AnalysisJob, job_id)

    async def mark_started(self, session: AsyncSession, *, job_id: str) -> None:
        await session.execute(
            update(AnalysisJob)
            .where(AnalysisJob.id == job_id)
            .values(status="started", started_at=datetime.now(UTC), error=None)
            .execution_options(synchronize_session=False)
        )

    async def mark_success(self, session: AsyncSession, *, job_id: str, result: Any) -> None:
        await session.execute(
            update(AnalysisJob)
            .where(AnalysisJob.id == job_id)
            .values(status="success", result=result, finished_at=datetime.now(UTC), error=None)
            .execution_options(synchronize_session=False)
        )

    async def mark_failure(self, session: AsyncSession, *, job_id: str, error: str) -> None:
        await session.execute(
            update(AnalysisJob)
            .where(AnalysisJob.id == job_id)
            .values(status="failure", error=error, finished_at=datetime.now(UTC))
            .execution_options(synchronize_session=False)
        )
