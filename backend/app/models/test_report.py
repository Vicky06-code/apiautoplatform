from datetime import datetime

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.session import Base
from app.models.mixins import TimestampMixin


class TestReport(Base):
    __tablename__ = "test_reports"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    project_id: Mapped[int] = mapped_column(ForeignKey("projects.id"), nullable=False, index=True)
    collection_id: Mapped[int | None] = mapped_column(Integer, index=True)
    environment_id: Mapped[int | None] = mapped_column(Integer, index=True)
    name: Mapped[str] = mapped_column(String(150), nullable=False)
    status: Mapped[str] = mapped_column(String(20), default="PENDING", nullable=False, index=True)
    total_cases: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    passed_cases: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    failed_cases: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    skipped_cases: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    pass_rate: Mapped[float] = mapped_column(Float, default=0, nullable=False)
    duration: Mapped[float] = mapped_column(Float, default=0, nullable=False)
    started_at: Mapped[datetime | None] = mapped_column(DateTime)
    finished_at: Mapped[datetime | None] = mapped_column(DateTime)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False, index=True)


class TestReportCase(Base):
    __tablename__ = "test_report_cases"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    report_id: Mapped[int] = mapped_column(ForeignKey("test_reports.id"), nullable=False, index=True)
    case_id: Mapped[int | None] = mapped_column(Integer, index=True)
    case_name: Mapped[str] = mapped_column(String(150), nullable=False)
    status: Mapped[str] = mapped_column(String(20), nullable=False, index=True)
    elapsed_time: Mapped[float] = mapped_column(Float, default=0, nullable=False)
    response_status: Mapped[int | None] = mapped_column(Integer)
    response_headers: Mapped[dict | None] = mapped_column(JSON)
    response_body: Mapped[object | None] = mapped_column(JSON)
    error_message: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)


class TestReportAssertion(Base):
    __tablename__ = "test_report_assertions"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    report_case_id: Mapped[int] = mapped_column(ForeignKey("test_report_cases.id"), nullable=False, index=True)
    assertion_type: Mapped[str] = mapped_column(String(50), nullable=False)
    expression: Mapped[str | None] = mapped_column(String(255))
    operator: Mapped[str | None] = mapped_column(String(30))
    expected: Mapped[str | None] = mapped_column(Text)
    actual: Mapped[object | None] = mapped_column(JSON)
    passed: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False, index=True)
    message: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
