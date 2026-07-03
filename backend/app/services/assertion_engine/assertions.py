from typing import Any

from app.services.assertion_engine.base import BaseAssertion
from app.utils.json_path import MISSING, get_json_path_value


class StatusCodeAssertion(BaseAssertion):
    assertion_type = "status_code"

    def evaluate(self, assertion: Any, context: dict[str, Any]):
        actual = context.get("status_code")
        try:
            passed = self.compare(actual, assertion.operator, assertion.expected)
            return self.result(assertion, actual=actual, passed=passed, message="status code assertion evaluated")
        except Exception as exc:
            return self.result(assertion, actual=actual, passed=False, message=f"status code assertion error: {exc}")


class JsonPathAssertion(BaseAssertion):
    assertion_type = "jsonpath"

    def evaluate(self, assertion: Any, context: dict[str, Any]):
        actual = get_json_path_value(context.get("response_body"), assertion.expression)
        actual_value = None if actual is MISSING else actual
        try:
            passed = self.compare(actual_value, assertion.operator, assertion.expected)
            return self.result(assertion, actual=actual_value, passed=passed, message="jsonpath assertion evaluated")
        except Exception as exc:
            return self.result(assertion, actual=actual_value, passed=False, message=f"jsonpath assertion error: {exc}")


class ContainsAssertion(BaseAssertion):
    assertion_type = "contains"

    def evaluate(self, assertion: Any, context: dict[str, Any]):
        actual = context.get("response_text", "")
        expected = assertion.expected or assertion.expression or ""
        passed = expected in actual
        return self.result(assertion, actual=actual, passed=passed, message="contains assertion evaluated")


class ResponseTimeAssertion(BaseAssertion):
    assertion_type = "response_time"

    def evaluate(self, assertion: Any, context: dict[str, Any]):
        actual = context.get("elapsed_time")
        try:
            passed = self.compare(actual, assertion.operator, assertion.expected)
            return self.result(assertion, actual=actual, passed=passed, message="response time assertion evaluated")
        except Exception as exc:
            return self.result(assertion, actual=actual, passed=False, message=f"response time assertion error: {exc}")
