from fastapi import APIRouter

from app.schemas.debug import DebugSendRequest, DebugSendResponse
from app.schemas.response import ApiResponse
from app.services.debug_service import send_debug_request

router = APIRouter(prefix="/debug")


@router.post("/send", summary="发送接口调试请求")
async def send_debug(payload: DebugSendRequest) -> ApiResponse[DebugSendResponse]:
    data = await send_debug_request(payload)
    return ApiResponse.success(data)
