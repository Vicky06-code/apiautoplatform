from abc import ABC, abstractmethod
from typing import Any

from app.schemas.test_case import AssertionExecutionResult


class BaseAssertion(ABC):
    assertion_type: str

    @abstractmethod
    def evaluate(self, assertion: Any, context: dict[str, Any]) -> AssertionExecutionResult:
        raise NotImplementedError

    def compare(self, actual: Any, operator: str, expected: str | None) -> bool:
        if operator == "exists":
            return actual is not None
        if operator == "not_exists":
            return actual is None
        if operator == "contains":
            return str(expected or "") in str(actual)

        normalized_expected = self._coerce_expected(actual, expected)
        if operator == "==":
            return actual == normalized_expected
        if operator == "!=":
            return actual != normalized_expected
        if operator in {">", ">=", "<", "<="}:
            actual_number = float(actual)
            expected_number = float(normalized_expected)
            if operator == ">":
                return actual_number > expected_number
            if operator == ">=":
                return actual_number >= expected_number
            if operator == "<":
                return actual_number < expected_number
            return actual_number <= expected_number
        return False

    def _coerce_expected(self, actual: Any, expected: str | None) -> Any:
        if isinstance(actual, bool):
            return str(expected).lower() == "true"
        if isinstance(actual, int) and expected is not None:
            return int(expected)
        if isinstance(actual, float) and expected is not None:
            return float(expected)
        return expected

    def result(
        self,
        assertion: Any,
        *,
        actual: Any,
        passed: bool,
        message: str,
    ) -> AssertionExecutionResult:
        return AssertionExecutionResult(
            type=assertion.type,
            operator=assertion.operator,
            expression=assertion.expression,
            expected=assertion.expected,
            actual=actual,
            passed=passed,
            message=message,
        )
