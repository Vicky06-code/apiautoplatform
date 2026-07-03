from typing import Any

from app.schemas.test_case import AssertionExecutionResult
from app.services.assertion_engine.assertions import (
    ContainsAssertion,
    JsonPathAssertion,
    ResponseTimeAssertion,
    StatusCodeAssertion,
)
from app.services.assertion_engine.base import BaseAssertion


class AssertionEngine:
    def __init__(self) -> None:
        self._registry: dict[str, BaseAssertion] = {}
        self.register(StatusCodeAssertion())
        self.register(JsonPathAssertion())
        self.register(ContainsAssertion())
        self.register(ResponseTimeAssertion())

    def register(self, assertion: BaseAssertion) -> None:
        self._registry[assertion.assertion_type] = assertion

    def evaluate(self, assertions: list[Any], context: dict[str, Any]) -> list[AssertionExecutionResult]:
        results: list[AssertionExecutionResult] = []
        for assertion in assertions:
            strategy = self._registry.get(assertion.type)
            if strategy is None:
                results.append(
                    AssertionExecutionResult(
                        type=assertion.type,
                        operator=assertion.operator,
                        expression=assertion.expression,
                        expected=assertion.expected,
                        actual=None,
                        passed=False,
                        message=f"unsupported assertion type: {assertion.type}",
                    )
                )
                continue
            results.append(strategy.evaluate(assertion, context))
        return results
