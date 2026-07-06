from app.models.hook import Hook
from app.services.execution.context import ExecutionContext
from app.services.hooks.builtins import BuiltinActionRegistry


class ScriptEngine:
    def __init__(self) -> None:
        self.builtins = BuiltinActionRegistry()

    def execute(self, hook: Hook, context: ExecutionContext) -> str:
        if hook.script_type == "builtin":
            if not isinstance(hook.script_content, dict):
                raise ValueError("script_content must be a JSON object")
            return self.builtins.execute(context, hook.script_content)
        if hook.script_type in {"javascript_placeholder", "python_placeholder"}:
            return "Script execution is reserved and not enabled in this stage"
        raise ValueError(f"Unsupported script_type: {hook.script_type}")
