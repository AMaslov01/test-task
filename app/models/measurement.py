from datetime import datetime

from sqlalchemy import DateTime, Float, ForeignKey, Index, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

class Measurement(Base):
    __tablename__ = "measurements"
    __table_args__ = (
        UniqueConstraint("device_id", "ts", name="uq_measurements_device_id_ts"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    device_id: Mapped[int] = mapped_column(
        ForeignKey("devices.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    ts: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    x: Mapped[float] = mapped_column(Float, nullable=False)
    y: Mapped[float] = mapped_column(Float, nullable=False)
    z: Mapped[float] = mapped_column(Float, nullable=False)

    device: Mapped["Device"] = relationship(back_populates="measurements")


Index("ix_measurements_device_id_ts_desc", Measurement.device_id, Measurement.ts.desc())
