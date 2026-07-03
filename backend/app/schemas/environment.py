from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator


class EnvironmentBase(BaseModel):
    project_id: int = Field(..., gt=0, description="项目 ID")
    name: str = Field(..., min_length=1, max_length=100, description="环境名称")
    base_url: str = Field(..., min_length=1, max_length=255, description="Base URL")
    description: str | None = Field(default=None, description="描述")
    enabled: bool = Field(default=True, description="是否启用")

    @field_validator("name", "base_url")
    @classmethod
    def validate_text(cls, value: str) -> str:
        text = value.strip()
        if not text:
            raise ValueError("字段不能为空")
        return text


class EnvironmentCreate(EnvironmentBase):
    pass


class EnvironmentUpdate(BaseModel):
    project_id: int | None = Field(default=None, gt=0)
    name: str | None = Field(default=None, min_length=1, max_length=100)
    base_url: str | None = Field(default=None, min_length=1, max_length=255)
    description: str | None = None
    enabled: bool | None = None


class EnvironmentRead(EnvironmentBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
    updated_at: datetime


class EnvironmentListData(BaseModel):
    items: list[EnvironmentRead]
    total: int
    page: int
    page_size: int


class EnvironmentVariableBase(BaseModel):
    environment_id: int = Field(..., gt=0, description="环境 ID")
    key: str = Field(..., min_length=1, max_length=100, description="变量 Key")
    value: str | None = Field(default=None, description="变量值")
    description: str | None = Field(default=None, description="描述")
    enabled: bool = Field(default=True, description="是否启用")

    @field_validator("key")
    @classmethod
    def validate_key(cls, value: str) -> str:
        key = value.strip()
        if not key:
            raise ValueError("变量 Key 不能为空")
        return key


class EnvironmentVariableCreate(EnvironmentVariableBase):
    pass


class EnvironmentVariableUpdate(BaseModel):
    environment_id: int | None = Field(default=None, gt=0)
    key: str | None = Field(default=None, min_length=1, max_length=100)
    value: str | None = None
    description: str | None = None
    enabled: bool | None = None


class EnvironmentVariableRead(EnvironmentVariableBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
    updated_at: datetime


class EnvironmentVariableListData(BaseModel):
    items: list[EnvironmentVariableRead]
    total: int
    page: int
    page_size: int
