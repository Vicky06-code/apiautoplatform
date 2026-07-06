from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator


class ScheduleBase(BaseModel):
    project_id: int = Field(..., gt=0)
    collection_id: int = Field(..., gt=0)
    cron_expression: str = Field(..., min_length=1, max_length=100)
    enabled: bool = True

    @field_validator("cron_expression")
    @classmethod
    def validate_cron(cls, value: str) -> str:
        text = value.strip()
        if not text:
            raise ValueError("cron_expression is required")
        return text


class ScheduleCreate(ScheduleBase):
    pass


class ScheduleUpdate(BaseModel):
    project_id: int | None = Field(default=None, gt=0)
    collection_id: int | None = Field(default=None, gt=0)
    cron_expression: str | None = Field(default=None, min_length=1, max_length=100)
    enabled: bool | None = None


class ScheduleRead(ScheduleBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    last_run_time: datetime | None = None
    next_run_time: datetime | None = None
    created_at: datetime
    updated_at: datetime
    collection_name: str | None = None


class ScheduleListData(BaseModel):
    items: list[ScheduleRead]
    total: int
    page: int
    page_size: int


class RunPendingResult(BaseModel):
    enqueued_count: int
    queue_ids: list[int]
