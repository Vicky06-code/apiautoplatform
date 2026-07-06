from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.schemas.test_case import TestCaseExecutionResult
from app.schemas.hook import HookLogRead


class CollectionCaseBase(BaseModel):
    case_id: int = Field(..., gt=0, description="测试用例 ID")
    execution_order: int = Field(default=1, ge=1, description="执行顺序")
    enabled: bool = Field(default=True, description="是否启用")


class CollectionCaseCreate(CollectionCaseBase):
    pass


class CollectionCaseRead(CollectionCaseBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    collection_id: int
    created_at: datetime
    updated_at: datetime


class CollectionBase(BaseModel):
    project_id: int = Field(..., gt=0, description="项目 ID")
    name: str = Field(..., min_length=1, max_length=100, description="集合名称")
    description: str | None = Field(default=None, description="描述")
    enabled: bool = Field(default=True, description="是否启用")

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str) -> str:
        name = value.strip()
        if not name:
            raise ValueError("集合名称不能为空")
        return name


class CollectionCreate(CollectionBase):
    cases: list[CollectionCaseCreate] = Field(default_factory=list, description="集合用例")


class CollectionUpdate(BaseModel):
    project_id: int | None = Field(default=None, gt=0)
    name: str | None = Field(default=None, min_length=1, max_length=100)
    description: str | None = None
    enabled: bool | None = None
    cases: list[CollectionCaseCreate] | None = None


class CollectionRead(CollectionBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
    updated_at: datetime
    cases: list[CollectionCaseRead] = Field(default_factory=list)


class CollectionListData(BaseModel):
    items: list[CollectionRead]
    total: int
    page: int
    page_size: int


class ExecutionConfig(BaseModel):
    continue_on_failure: bool = False
    retry_count: int = 0
    parallel: bool = False
    timeout: int | None = None


class CaseResult(BaseModel):
    case_id: int
    case_name: str
    status: str
    elapsed_time: float
    assertion_result: TestCaseExecutionResult
    response_status: int | None = None
    error: str | None = None


class CollectionResult(BaseModel):
    report_id: int | None = None
    collection_name: str
    total_cases: int
    passed_cases: int
    failed_cases: int
    duration: float
    status: str
    results: list[CaseResult]
    context: dict[str, Any] = Field(default_factory=dict)
    hook_results: list[HookLogRead] = Field(default_factory=list)
