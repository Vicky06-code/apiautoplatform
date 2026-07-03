from typing import Annotated

from fastapi import APIRouter, Depends, Path, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.response import ApiResponse
from app.schemas.test_case import (
    TestCaseCreate,
    TestCaseExecutionResult,
    TestCaseListData,
    TestCaseRead,
    TestCaseUpdate,
)
from app.services import test_case_service

router = APIRouter(prefix="/testcases")


@router.get("", summary="获取测试用例列表")
def list_test_cases(
    db: Annotated[Session, Depends(get_db)],
    project_id: Annotated[int | None, Query(gt=0, description="项目 ID")] = None,
    endpoint_id: Annotated[int | None, Query(gt=0, description="接口 ID")] = None,
    name: Annotated[str | None, Query(description="用例名称模糊搜索")] = None,
    page: Annotated[int, Query(ge=1, description="页码")] = 1,
    page_size: Annotated[int, Query(ge=1, le=100, description="每页数量")] = 10,
) -> ApiResponse[TestCaseListData]:
    data = test_case_service.list_test_cases(
        db,
        project_id=project_id,
        endpoint_id=endpoint_id,
        name=name,
        page=page,
        page_size=page_size,
    )
    return ApiResponse.success(data)


@router.get("/{case_id}", summary="获取测试用例详情")
def get_test_case(
    db: Annotated[Session, Depends(get_db)],
    case_id: Annotated[int, Path(gt=0, description="测试用例 ID")],
) -> ApiResponse[TestCaseRead]:
    return ApiResponse.success(test_case_service.get_test_case(db, case_id))


@router.post("", summary="创建测试用例")
def create_test_case(
    case_in: TestCaseCreate,
    db: Annotated[Session, Depends(get_db)],
) -> ApiResponse[TestCaseRead]:
    data = test_case_service.create_test_case(db, case_in)
    return ApiResponse.success(data, message="测试用例创建成功")


@router.put("/{case_id}", summary="更新测试用例")
def update_test_case(
    case_in: TestCaseUpdate,
    db: Annotated[Session, Depends(get_db)],
    case_id: Annotated[int, Path(gt=0, description="测试用例 ID")],
) -> ApiResponse[TestCaseRead]:
    data = test_case_service.update_test_case(db, case_id, case_in)
    return ApiResponse.success(data, message="测试用例更新成功")


@router.delete("/{case_id}", summary="删除测试用例")
def delete_test_case(
    db: Annotated[Session, Depends(get_db)],
    case_id: Annotated[int, Path(gt=0, description="测试用例 ID")],
) -> ApiResponse[None]:
    test_case_service.delete_test_case(db, case_id)
    return ApiResponse.success(message="测试用例删除成功")


@router.post("/{case_id}/execute", summary="执行测试用例")
async def execute_test_case(
    db: Annotated[Session, Depends(get_db)],
    case_id: Annotated[int, Path(gt=0, description="测试用例 ID")],
    environment_id: Annotated[int | None, Query(gt=0, description="执行环境 ID")] = None,
) -> ApiResponse[TestCaseExecutionResult]:
    data = await test_case_service.execute_test_case(db, case_id, environment_id=environment_id)
    return ApiResponse.success(data, message="测试用例执行完成")
