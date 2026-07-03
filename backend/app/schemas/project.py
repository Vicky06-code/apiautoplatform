from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

ProjectStatus = Literal["active", "archived"]


class ProjectBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100, description="项目名称")
    description: str | None = Field(default=None, description="项目描述")
    owner: str | None = Field(default=None, max_length=100, description="负责人")
    status: ProjectStatus = Field(default="active", description="项目状态")

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str) -> str:
        name = value.strip()
        if not name:
            raise ValueError("项目名称不能为空")
        return name


class ProjectCreate(ProjectBase):
    pass


class ProjectUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=100, description="项目名称")
    description: str | None = Field(default=None, description="项目描述")
    owner: str | None = Field(default=None, max_length=100, description="负责人")
    status: ProjectStatus | None = Field(default=None, description="项目状态")

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str | None) -> str | None:
        if value is None:
            return value
        name = value.strip()
        if not name:
            raise ValueError("项目名称不能为空")
        return name


class ProjectRead(ProjectBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
    updated_at: datetime


class ProjectListData(BaseModel):
    items: list[ProjectRead]
    total: int
    page: int
    page_size: int
