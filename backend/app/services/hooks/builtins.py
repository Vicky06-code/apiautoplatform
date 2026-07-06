import uuid
from datetime import datetime, timezone
from typing import Any

from app.services.execution.context import ExecutionContext


class BuiltinActionRegistry:
    def __init__(self) -> None:
        self._actions = {
            "set_variable": self.set_variable,
            "remove_variable": self.remove_variable,
            "clear_runtime_variables": self.clear_runtime_variables,
            "generate_uuid": self.generate_uuid,
            "generate_timestamp": self.generate_timestamp,
            "log": self.log,
        }

    def execute(self, context: ExecutionContext, content: dict[str, Any]) -> str:
        action = content.get("action")
        if not action:
            raise ValueError("script_content.action is required")
        handler = self._actions.get(str(action))
        if handler is None:
            raise ValueError(f"Unknown builtin action: {action}")
        return handler(context, content)

    def set_variable(self, context: ExecutionContext, content: dict[str, Any]) -> str:
        key = _required_string(content, "key")
        context.runtime_variables[key] = content.get("value")
        return f"Set runtime variable: {key}"

    def remove_variable(self, context: ExecutionContext, content: dict[str, Any]) -> str:
        key = _required_string(content, "key")
        context.runtime_variables.pop(key, None)
        return f"Removed runtime variable: {key}"

    def clear_runtime_variables(self, context: ExecutionContext, content: dict[str, Any]) -> str:
        context.runtime_variables.clear()
        return "Cleared runtime variables"

    def generate_uuid(self, context: ExecutionContext, content: dict[str, Any]) -> str:
        target_variable = _required_string(content, "target_variable")
        context.runtime_variables[target_variable] = str(uuid.uuid4())
        return f"Generated UUID into: {target_variable}"

    def generate_timestamp(self, context: ExecutionContext, content: dict[str, Any]) -> str:
        target_variable = _required_string(content, "target_variable")
        context.runtime_variables[target_variable] = str(int(datetime.now(timezone.utc).timestamp()))
        return f"Generated timestamp into: {target_variable}"

    def log(self, context: ExecutionContext, content: dict[str, Any]) -> str:
        return str(content.get("message") or "Hook log")


def _required_string(content: dict[str, Any], key: str) -> str:
    value = content.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"script_content.{key} is required")
    return value.strip()
