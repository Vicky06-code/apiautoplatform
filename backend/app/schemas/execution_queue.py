from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict

QueueStatus = Literal["Pending", "Running", "Success", "Failed", "Canceled"]


class QueueRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    schedule_id: int | None = None
    collection_id: int
    status: str
    retry_count: int
    started_at: datetime | None = None
    finished_at: datetime | None = None
    created_at: datetime
    updated_at: datetime
    collection_name: str | None = None


class QueueListData(BaseModel):
    items: list[QueueRead]
    total: int
    page: int
    page_size: int
