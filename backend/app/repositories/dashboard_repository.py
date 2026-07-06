from datetime import datetime, time

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.api_endpoint import ApiEndpoint
from app.models.collection import Collection
from app.models.execution_queue import ExecutionQueue
from app.models.project import Project
from app.models.test_case import TestCase
from app.models.test_report import TestReport


def count_projects(db: Session) -> int:
    return db.scalar(select(func.count(Project.id))) or 0


def count_endpoints(db: Session) -> int:
    return db.scalar(select(func.count(ApiEndpoint.id))) or 0


def count_testcases(db: Session) -> int:
    return db.scalar(select(func.count(TestCase.id))) or 0


def count_collections(db: Session) -> int:
    return db.scalar(select(func.count(Collection.id))) or 0


def count_reports(db: Session) -> int:
    return db.scalar(select(func.count(TestReport.id))) or 0


def get_latest_report(db: Session) -> TestReport | None:
    return db.scalar(select(TestReport).order_by(TestReport.created_at.desc()).limit(1))


def count_today_reports(db: Session) -> int:
    today_start = datetime.combine(datetime.utcnow().date(), time.min)
    return db.scalar(select(func.count(TestReport.id)).where(TestReport.created_at >= today_start)) or 0


def count_today_failed_reports(db: Session) -> int:
    today_start = datetime.combine(datetime.utcnow().date(), time.min)
    return db.scalar(
        select(func.count(TestReport.id)).where(TestReport.created_at >= today_start, TestReport.status == "FAIL")
    ) or 0


def count_queues_by_status(db: Session, status: str) -> int:
    return db.scalar(select(func.count(ExecutionQueue.id)).where(ExecutionQueue.status == status)) or 0
