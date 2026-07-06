from datetime import datetime, timezone
from typing import Any

from pydantic import BaseModel, Field

from app.schemas.collection import ExecutionConfig


class ExecutionContext(BaseModel):
    environment_id: int | None = None
    runtime_variables: dict[str, Any] = Field(default_factory=dict)
    start_time: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    current_case_id: int | None = None
    config: ExecutionConfig = Field(default_factory=ExecutionConfig)
    results: list[Any] = Field(default_factory=list)
    hook_results: list[Any] = Field(default_factory=list)
