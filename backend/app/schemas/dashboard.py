from datetime import datetime

from pydantic import BaseModel


class LatestRun(BaseModel):
    report_id: int
    collection_name: str | None = None
    status: str
    pass_rate: float
    duration: float
    created_at: datetime


class DashboardSummary(BaseModel):
    project_count: int
    endpoint_count: int
    testcase_count: int
    collection_count: int
    report_count: int
    today_run_count: int
    today_failed_count: int
    pending_queue_count: int
    running_queue_count: int
    latest_pass_rate: float
    latest_runs: list[LatestRun]
