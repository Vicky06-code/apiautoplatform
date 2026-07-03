from typing import Any, Literal

from pydantic import BaseModel, Field, field_validator

DebugMethod = Literal["GET", "POST", "PUT", "DELETE", "PATCH"]
DebugBodyType = Literal["json", "form", "raw"]


class DebugSendRequest(BaseModel):
    project_id: int | None = Field(default=None, description="项目 ID")
    method: DebugMethod = Field(..., description="请求方法")
    url: str = Field(..., min_length=1, description="完整请求地址")
    headers: dict[str, Any] = Field(default_factory=dict, description="请求头")
    query_params: dict[str, Any] = Field(default_factory=dict, description="查询参数")
    body: dict[str, Any] | str | None = Field(default_factory=dict, description="请求体")
    body_type: DebugBodyType = Field(default="json", description="请求体类型")
    timeout: float = Field(default=30, gt=0, le=300, description="请求超时时间，单位秒")

    @field_validator("method", mode="before")
    @classmethod
    def normalize_method(cls, value: str) -> str:
        return value.upper() if isinstance(value, str) else value

    @field_validator("url")
    @classmethod
    def validate_url(cls, value: str) -> str:
        url = value.strip()
        if not url:
            raise ValueError("请求地址不能为空")
        return url

    @field_validator("headers", "query_params", mode="before")
    @classmethod
    def normalize_mapping(cls, value: Any) -> dict[str, Any]:
        return value or {}


class DebugSendResponse(BaseModel):
    success: bool
    status_code: int | None = None
    elapsed_time: float
    headers: dict[str, str] = Field(default_factory=dict)
    body: Any = None
    error: str | None = None
