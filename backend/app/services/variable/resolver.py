import re
import uuid
from datetime import datetime, timezone
from typing import Any, Protocol

from sqlalchemy.orm import Session

from app.repositories import environment_repository

VARIABLE_PATTERN = re.compile(r"\{\{\s*([a-zA-Z_][a-zA-Z0-9_]*)\s*\}\}")


class VariableSource(Protocol):
    def get(self, key: str) -> str | None:
        raise NotImplementedError


class DictVariableSource:
    def __init__(self, values: dict[str, Any]) -> None:
        self.values = values

    def get(self, key: str) -> str | None:
        value = self.values.get(key)
        return None if value is None else str(value)


class SystemVariableSource:
    def get(self, key: str) -> str | None:
        if key == "timestamp":
            return str(int(datetime.now(timezone.utc).timestamp()))
        if key == "uuid":
            return str(uuid.uuid4())
        return None


class VariableResolver:
    def __init__(self, sources: list[VariableSource]) -> None:
        self.sources = sources

    @classmethod
    def from_environment(
        cls,
        db: Session,
        *,
        environment_id: int | None = None,
        project_id: int | None = None,
        runtime_variables: dict[str, Any] | None = None,
    ) -> "VariableResolver":
        values: dict[str, Any] = {}
        environment = None
        if environment_id is not None:
            environment = environment_repository.get_environment(db, environment_id)
        elif project_id is not None:
            environment = environment_repository.get_default_environment(db, project_id)

        if environment is not None:
            values["baseUrl"] = environment.base_url
            values["base_url"] = environment.base_url
            variables, _ = environment_repository.list_variables(
                db,
                environment_id=environment.id,
                enabled_only=True,
                page=1,
                page_size=1000,
            )
            values.update({variable.key: variable.value for variable in variables})

        return cls([
            DictVariableSource(values),
            DictVariableSource(runtime_variables or {}),
            SystemVariableSource(),
        ])

    def resolve(self, value: Any) -> Any:
        if isinstance(value, str):
            return self._resolve_string(value)
        if isinstance(value, dict):
            return {key: self.resolve(item) for key, item in value.items()}
        if isinstance(value, list):
            return [self.resolve(item) for item in value]
        return value

    def get_value(self, key: str) -> str | None:
        for source in self.sources:
            value = source.get(key)
            if value is not None:
                return value
        return None

    def _resolve_string(self, value: str) -> str:
        def replace(match: re.Match[str]) -> str:
            key = match.group(1)
            resolved = self.get_value(key)
            return match.group(0) if resolved is None else resolved

        return VARIABLE_PATTERN.sub(replace, value)
