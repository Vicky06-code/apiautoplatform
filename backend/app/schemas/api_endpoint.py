from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

HttpMethod = Literal["GET", "POST", "PUT", "DELETE", "PATCH"]
EndpointStatus = Literal["active", "disabled"]


class ApiEndpointBase(BaseModel):
    project_id: int = Field(..., gt=0, description="所属项目 ID")
    module: str | None = Field(default=None, max_length=100, description="模块名称")
    name: str = Field(..., min_length=1, max_length=100, description="接口名称")
    method: HttpMethod = Field(..., description="请求方法")
    path: str = Field(..., min_length=1, max_length=255, description="接口路径")
    url: str | None = Field(default=None, max_length=500, description="完整地址")
    headers: dict[str, Any] = Field(default_factory=dict, description="请求头")
    query_params: dict[str, Any] = Field(default_factory=dict, description="查询参数")
    body: dict[str, Any] = Field(default_factory=dict, description="请求体")
    content_type: str = Field(default="application/json", max_length=100, description="Content-Type")
    description: str | None = Field(default=None, description="接口描述")
    status: EndpointStatus = Field(default="active", description="接口状态")

    @field_validator("name", "path", "content_type")
    @classmethod
    def validate_required_text(cls, value: str) -> str:
        text = value.strip()
        if not text:
            raise ValueError("字段不能为空")
        return text

    @field_validator("method", mode="before")
    @classmethod
    def normalize_method(cls, value: str) -> str:
        return value.upper() if isinstance(value, str) else value

    @field_validator("headers", "query_params", "body", mode="before")
    @classmethod
    def normalize_json_object(cls, value: Any) -> dict[str, Any]:
        return value or {}


class ApiEndpointCreate(ApiEndpointBase):
    pass


class ApiEndpointUpdate(BaseModel):
    project_id: int | None = Field(default=None, gt=0, description="所属项目 ID")
    module: str | None = Field(default=None, max_length=100, description="模块名称")
    name: str | None = Field(default=None, min_length=1, max_length=100, description="接口名称")
    method: HttpMethod | None = Field(default=None, description="请求方法")
    path: str | None = Field(default=None, min_length=1, max_length=255, description="接口路径")
    url: str | None = Field(default=None, max_length=500, description="完整地址")
    headers: dict[str, Any] | None = Field(default=None, description="请求头")
    query_params: dict[str, Any] | None = Field(default=None, description="查询参数")
    body: dict[str, Any] | None = Field(default=None, description="请求体")
    content_type: str | None = Field(default=None, max_length=100, description="Content-Type")
    description: str | None = Field(default=None, description="接口描述")
    status: EndpointStatus | None = Field(default=None, description="接口状态")

    @field_validator("name", "path", "content_type")
    @classmethod
    def validate_optional_text(cls, value: str | None) -> str | None:
        if value is None:
            return value
        text = value.strip()
        if not text:
            raise ValueError("字段不能为空")
        return text

    @field_validator("method", mode="before")
    @classmethod
    def normalize_method(cls, value: str | None) -> str | None:
        return value.upper() if isinstance(value, str) else value


class ApiEndpointRead(ApiEndpointBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
    updated_at: datetime


class ApiEndpointListData(BaseModel):
    items: list[ApiEndpointRead]
    total: int
    page: int
    page_size: int
