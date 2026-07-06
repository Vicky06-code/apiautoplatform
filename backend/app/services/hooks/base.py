from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class HookExecutionResult(BaseModel):
    hook_id: int | None = None
    hook_type: str
    scope_type: str
    collection_id: int | None = None
    case_id: int | None = None
    status: str
    message: str | None = None
    started_at: datetime
    finished_at: datetime
    duration: float
    metadata: dict[str, Any] = Field(default_factory=dict)
