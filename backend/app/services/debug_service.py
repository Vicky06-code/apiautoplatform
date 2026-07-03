from time import perf_counter
from typing import Any

import httpx

from app.schemas.debug import DebugSendRequest, DebugSendResponse


def _stringify_mapping(data: dict[str, Any]) -> dict[str, str]:
    return {str(key): str(value) for key, value in data.items() if value is not None}


def _parse_response_body(response: httpx.Response) -> Any:
    content_type = response.headers.get("content-type", "")
    if "application/json" in content_type.lower():
        try:
            return response.json()
        except ValueError:
            return response.text
    return response.text


def _build_request_kwargs(payload: DebugSendRequest) -> dict[str, Any]:
    kwargs: dict[str, Any] = {
        "headers": _stringify_mapping(payload.headers),
        "params": payload.query_params,
        "timeout": payload.timeout,
    }

    if payload.method in {"POST", "PUT", "PATCH", "DELETE"} and payload.body not in (None, "", {}):
        if payload.body_type == "form":
            kwargs["data"] = payload.body if isinstance(payload.body, dict) else {"value": payload.body}
        elif payload.body_type == "raw":
            kwargs["content"] = payload.body if isinstance(payload.body, str) else str(payload.body)
        else:
            kwargs["json"] = payload.body

    return kwargs


async def send_debug_request(payload: DebugSendRequest) -> DebugSendResponse:
    start_time = perf_counter()

    try:
        async with httpx.AsyncClient(follow_redirects=True, verify=True) as client:
            response = await client.request(
                payload.method,
                payload.url,
                **_build_request_kwargs(payload),
            )
        elapsed_time = round((perf_counter() - start_time) * 1000, 2)
        return DebugSendResponse(
            success=200 <= response.status_code < 400,
            status_code=response.status_code,
            elapsed_time=elapsed_time,
            headers=dict(response.headers),
            body=_parse_response_body(response),
            error=None if 200 <= response.status_code < 400 else f"HTTP {response.status_code}",
        )
    except httpx.TimeoutException as exc:
        error = f"请求超时: {exc}"
    except httpx.ConnectError as exc:
        error = f"连接失败: {exc}"
    except httpx.TransportError as exc:
        error = f"网络异常: {exc}"
    except httpx.HTTPError as exc:
        error = f"HTTP 请求异常: {exc}"
    except Exception as exc:
        error = f"未知异常: {exc}"

    elapsed_time = round((perf_counter() - start_time) * 1000, 2)
    return DebugSendResponse(
        success=False,
        status_code=None,
        elapsed_time=elapsed_time,
        headers={},
        body=None,
        error=error,
    )
