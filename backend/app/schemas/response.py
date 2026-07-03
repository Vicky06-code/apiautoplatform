from typing import Any, Generic, TypeVar

from pydantic import BaseModel

T = TypeVar("T")


class ApiResponse(BaseModel, Generic[T]):
    code: int = 0
    message: str = "success"
    data: T | None = None

    @classmethod
    def success(cls, data: Any = None, message: str = "success") -> "ApiResponse[Any]":
        return cls(code=0, message=message, data=data)

    @classmethod
    def fail(cls, message: str = "error", code: int = 40000, data: Any = None) -> "ApiResponse[Any]":
        return cls(code=code, message=message, data=data)
