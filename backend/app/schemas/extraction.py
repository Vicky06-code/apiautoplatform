from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator


class ExtractionBase(BaseModel):
    case_id: int | None = Field(default=None, gt=0, description="测试用例 ID")
    name: str = Field(..., min_length=1, max_length=100, description="提取名称")
    json_path: str = Field(..., min_length=1, max_length=255, description="JSONPath")
    variable_name: str = Field(..., min_length=1, max_length=100, description="保存变量名")
    enabled: bool = Field(default=True, description="是否启用")

    @field_validator("name", "json_path", "variable_name")
    @classmethod
    def validate_text(cls, value: str) -> str:
        text = value.strip()
        if not text:
            raise ValueError("字段不能为空")
        return text


class ExtractionCreate(ExtractionBase):
    pass


class ExtractionUpdate(BaseModel):
    id: int | None = None
    case_id: int | None = Field(default=None, gt=0)
    name: str | None = Field(default=None, min_length=1, max_length=100)
    json_path: str | None = Field(default=None, min_length=1, max_length=255)
    variable_name: str | None = Field(default=None, min_length=1, max_length=100)
    enabled: bool | None = None


class ExtractionRead(ExtractionBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    case_id: int
    created_at: datetime
    updated_at: datetime


class ExtractionListData(BaseModel):
    items: list[ExtractionRead]
    total: int
    page: int
    page_size: int
