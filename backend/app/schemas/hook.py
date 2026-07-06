from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

HookScopeType = Literal["collection", "testcase"]
HookType = Literal["pre", "post"]
ScriptType = Literal["builtin", "javascript_placeholder", "python_placeholder"]


class HookBase(BaseModel):
    project_id: int = Field(..., gt=0, description="Project ID")
    scope_type: HookScopeType = Field(..., description="collection or testcase")
    scope_id: int = Field(..., gt=0, description="Collection ID or TestCase ID")
    hook_type: HookType = Field(..., description="pre or post")
    script_type: ScriptType = Field(default="builtin", description="Script type")
    script_content: dict[str, Any] = Field(..., description="Builtin action JSON")
    enabled: bool = Field(default=True, description="Enabled")

    @field_validator("script_content")
    @classmethod
    def validate_script_content(cls, value: dict[str, Any]) -> dict[str, Any]:
        if not isinstance(value, dict):
            raise ValueError("script_content must be a JSON object")
        return value


class HookCreate(HookBase):
    pass


class HookUpdate(BaseModel):
    project_id: int | None = Field(default=None, gt=0)
    scope_type: HookScopeType | None = None
    scope_id: int | None = Field(default=None, gt=0)
    hook_type: HookType | None = None
    script_type: ScriptType | None = None
    script_content: dict[str, Any] | None = None
    enabled: bool | None = None

    @field_validator("script_content")
    @classmethod
    def validate_script_content(cls, value: dict[str, Any] | None) -> dict[str, Any] | None:
        if value is not None and not isinstance(value, dict):
            raise ValueError("script_content must be a JSON object")
        return value


class HookRead(HookBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
    updated_at: datetime


class HookListData(BaseModel):
    items: list[HookRead]
    total: int
    page: int
    page_size: int


class HookLogRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int | None = None
    report_id: int | None = None
    collection_id: int | None = None
    case_id: int | None = None
    hook_id: int | None = None
    hook_type: str
    scope_type: str | None = None
    status: str
    message: str | None = None
    started_at: datetime | None = None
    finished_at: datetime | None = None
    duration: float
    created_at: datetime | None = None
