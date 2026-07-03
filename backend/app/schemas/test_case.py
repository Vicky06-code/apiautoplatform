from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.schemas.extraction import ExtractionCreate, ExtractionRead, ExtractionUpdate

AssertionType = Literal["status_code", "jsonpath", "contains", "response_time"]
AssertionOperator = Literal["==", "!=", ">", ">=", "<", "<=", "exists", "not_exists", "contains"]


class AssertionBase(BaseModel):
    type: AssertionType = Field(..., description="断言类型")
    operator: AssertionOperator = Field(..., description="断言操作符")
    expression: str | None = Field(default=None, max_length=255, description="断言表达式")
    expected: str | None = Field(default=None, description="期望值")
    enabled: bool = Field(default=True, description="是否启用")


class AssertionCreate(AssertionBase):
    pass


class AssertionUpdate(AssertionBase):
    id: int | None = None


class AssertionRead(AssertionBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    case_id: int
    created_at: datetime
    updated_at: datetime


class TestCaseBase(BaseModel):
    project_id: int = Field(..., gt=0, description="项目 ID")
    endpoint_id: int = Field(..., gt=0, description="接口 ID")
    name: str = Field(..., min_length=1, max_length=100, description="用例名称")
    description: str | None = Field(default=None, description="用例描述")
    headers: dict[str, Any] = Field(default_factory=dict, description="请求头")
    query_params: dict[str, Any] = Field(default_factory=dict, description="查询参数")
    body: dict[str, Any] = Field(default_factory=dict, description="请求体")
    enabled: bool = Field(default=True, description="是否启用")

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str) -> str:
        name = value.strip()
        if not name:
            raise ValueError("用例名称不能为空")
        return name

    @field_validator("headers", "query_params", "body", mode="before")
    @classmethod
    def normalize_json_object(cls, value: Any) -> dict[str, Any]:
        return value or {}


class TestCaseCreate(TestCaseBase):
    assertions: list[AssertionCreate] = Field(default_factory=list, description="断言列表")
    extractions: list[ExtractionCreate] = Field(default_factory=list, description="参数提取列表")


class TestCaseUpdate(BaseModel):
    project_id: int | None = Field(default=None, gt=0, description="项目 ID")
    endpoint_id: int | None = Field(default=None, gt=0, description="接口 ID")
    name: str | None = Field(default=None, min_length=1, max_length=100, description="用例名称")
    description: str | None = Field(default=None, description="用例描述")
    headers: dict[str, Any] | None = Field(default=None, description="请求头")
    query_params: dict[str, Any] | None = Field(default=None, description="查询参数")
    body: dict[str, Any] | None = Field(default=None, description="请求体")
    enabled: bool | None = Field(default=None, description="是否启用")
    assertions: list[AssertionUpdate] | None = Field(default=None, description="断言列表")
    extractions: list[ExtractionUpdate] | None = Field(default=None, description="参数提取列表")

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str | None) -> str | None:
        if value is None:
            return value
        name = value.strip()
        if not name:
            raise ValueError("用例名称不能为空")
        return name


class TestCaseRead(TestCaseBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
    updated_at: datetime
    assertions: list[AssertionRead] = Field(default_factory=list)
    extractions: list[ExtractionRead] = Field(default_factory=list)


class TestCaseListData(BaseModel):
    items: list[TestCaseRead]
    total: int
    page: int
    page_size: int


class AssertionExecutionResult(BaseModel):
    type: str
    operator: str
    expression: str | None = None
    expected: str | None = None
    actual: Any = None
    passed: bool
    message: str


class TestCaseExecutionResult(BaseModel):
    status_code: int | None = None
    elapsed_time: float
    response: dict[str, Any]
    assertions: list[AssertionExecutionResult]
    total: int
    passed_count: int
    failed_count: int
    passed: bool
    extracted_variables: dict[str, Any] = Field(default_factory=dict)
