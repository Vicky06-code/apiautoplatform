from datetime import datetime

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.session import Base
from app.models.mixins import TimestampMixin


class Hook(Base, TimestampMixin):
    __tablename__ = "hooks"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    project_id: Mapped[int] = mapped_column(ForeignKey("projects.id"), nullable=False, index=True)
    scope_type: Mapped[str] = mapped_column(String(20), nullable=False, index=True)
    scope_id: Mapped[int] = mapped_column(Integer, nullable=False, index=True)
    hook_type: Mapped[str] = mapped_column(String(20), nullable=False, index=True)
    script_type: Mapped[str] = mapped_column(String(50), default="builtin", nullable=False, index=True)
    script_content: Mapped[dict] = mapped_column(JSON, nullable=False)
    enabled: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False, index=True)


class HookLog(Base):
    __tablename__ = "hook_logs"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    report_id: Mapped[int | None] = mapped_column(ForeignKey("test_reports.id"), index=True)
    collection_id: Mapped[int | None] = mapped_column(Integer, index=True)
    case_id: Mapped[int | None] = mapped_column(Integer, index=True)
    hook_id: Mapped[int | None] = mapped_column(Integer, index=True)
    hook_type: Mapped[str] = mapped_column(String(20), nullable=False, index=True)
    scope_type: Mapped[str | None] = mapped_column(String(20), index=True)
    status: Mapped[str] = mapped_column(String(20), nullable=False, index=True)
    message: Mapped[str | None] = mapped_column(Text)
    started_at: Mapped[datetime | None] = mapped_column(DateTime)
    finished_at: Mapped[datetime | None] = mapped_column(DateTime)
    duration: Mapped[float] = mapped_column(Float, default=0, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False, index=True)
