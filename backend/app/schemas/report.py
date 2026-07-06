from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field
from app.schemas.hook import HookLogRead


class ReportAssertionRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    report_case_id: int
    assertion_type: str
    expression: str | None = None
    operator: str | None = None
    expected: str | None = None
    actual: Any = None
    passed: bool
    message: str | None = None
    created_at: datetime


class ReportCaseRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    report_id: int
    case_id: int | None = None
    case_name: str
    status: str
    elapsed_time: float
    response_status: int | None = None
    response_headers: dict[str, Any] | None = None
    response_body: Any = None
    error_message: str | None = None
    created_at: datetime
    assertions: list[ReportAssertionRead] = Field(default_factory=list)


class ReportRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    project_id: int
    collection_id: int | None = None
    environment_id: int | None = None
    name: str
    status: str
    total_cases: int
    passed_cases: int
    failed_cases: int
    skipped_cases: int
    pass_rate: float
    duration: float
    started_at: datetime | None = None
    finished_at: datetime | None = None
    created_at: datetime
    collection_name: str | None = None
    environment_name: str | None = None
    cases: list[ReportCaseRead] = Field(default_factory=list)
    hook_logs: list[HookLogRead] = Field(default_factory=list)


class ReportListData(BaseModel):
    items: list[ReportRead]
    total: int
    page: int
    page_size: int
