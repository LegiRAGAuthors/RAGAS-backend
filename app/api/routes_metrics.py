from fastapi import APIRouter, Body, Depends, HTTPException, Path, Query, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi.security import OAuth2PasswordRequestForm
from app.core.response import CustomResponse
from app.db.database import SessionLocal
from app.db.metric import create_user_defined_prompt_metric, create_user_defined_ragas_metric, delete_user_metric_if_unused, get_all_system_metrics, get_system_prompt_metrics_in_db, get_system_ragas_metrics_by_datasetid, get_user_prompt_metrics, get_user_prompt_metrics_all, get_user_ragas_metrics, get_user_ragas_metrics_all
from app.models.metric import Metric
from app.models.ragas_dataset import RagasDataset
from app.schemas.metrics import CreatePromptMetricRequest, CreateRagasMetricRequest, MetricSelfResponse, MetricSystemResponse
from app.schemas.user import UserCreate, UserLogin
from app.db.user import get_user_by_name, create_user
from passlib.hash import bcrypt
from app.auth.jwt import create_access_token, get_current_user
from app.db.database import get_db



router = APIRouter()

# @router.get(
#     "/metrics/system/list",
#     summary="获取所有系统指标"
# )
# async def list_system_metrics(
#     db: AsyncSession = Depends(get_db),
#     current_user=Depends(get_current_user)
# ):
#     try:
#         metrics = await get_all_system_metrics(db)
#         return CustomResponse(
#             code=200,
#             message="获取系统指标成功",
#             data=[MetricSystemResponse.model_validate(m) for m in metrics]
#         )
#     except Exception as e:
#         raise HTTPException(status_code=500, detail="服务器内部错误")

# 根据dataset类型获取系统 ragas 指标
@router.get("/metrics/system/ragas/{datasetid}/list")
async def get_ragas_metrics_by_datasetid(
    datasetid: int = Path(..., description="数据集ID"),
    db: AsyncSession = Depends(get_db),
):
    try:
        metrics = await get_system_ragas_metrics_by_datasetid(db, datasetid)
        print(metrics)
        if metrics is None:
            raise HTTPException(status_code=404, detail="数据集未查询到")
        return CustomResponse(
            code=200,
            message="success",
            data=[MetricSystemResponse.model_validate(m) for m in metrics]
        )
    except HTTPException as he:
        raise he
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"服务器内部错误: {str(e)}")

#获取prompt模板评估能使用的指标
@router.get("/metrics/system/prompt/list", summary="获取prompt系统指标")
async def get_system_prompt_metrics(
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user)
):
    try:
        metrics = await get_system_prompt_metrics_in_db(db)
        if metrics is None:
            raise HTTPException(status_code=404, detail="数据集不存在")
        return CustomResponse(
            code=200,
            message="success",
            data=[MetricSystemResponse.model_validate(m) for m in metrics]
        )
    except HTTPException as he:
        raise he
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"服务器内部错误: {str(e)}")

@router.get(
    "/metrics/user-defined/prompt/list",
    summary="获取当前用户的 Prompt 自定义指标"
)
async def get_user_prompt_metrics_list(
    page: int = Query(1, ge=1, description="页码"),
    size: int = Query(20, ge=1, le=100, description="每页大小"),
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user)
):
    try:
        offset = (page - 1) * size
        metrics = await get_user_prompt_metrics(db, current_user.id, offset, size)
        return CustomResponse(
            code=200,
            message="分页获取用户 Prompt 自定义指标成功",
            data=[MetricSelfResponse.model_validate(m) for m in metrics]
        )
    except HTTPException as he:
        raise he
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"服务器内部错误: {str(e)}")


@router.get("/metrics/user-defined/prompt/listall")
async def list_all_user_prompt_metrics(
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user)
):
    try:
        metrics = await get_user_prompt_metrics_all(db, current_user.id)
        return CustomResponse(
            code=200,
            message="获取用户所有 Prompt 自定义指标成功",
            data=[MetricSelfResponse.model_validate(m) for m in metrics]
        )
    except HTTPException as he:
        raise he
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"服务器内部错误: {str(e)}")

@router.get(
    "/metrics/user-defined/ragas/list",
    summary="获取当前用户的 Ragas 自定义指标"
)
async def get_user_ragas_metrics_list(
    page: int = Query(1, ge=1, description="页码"),
    size: int = Query(20, ge=1, le=100, description="每页大小"),
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user)
):
    try:
        offset = (page - 1) * size
        metrics = await get_user_ragas_metrics(db, current_user.id, offset, size)
        return CustomResponse(
            code=200,
            message="分页获取用户 Ragas 自定义指标成功",
            data=[MetricSelfResponse.model_validate(m) for m in metrics]
        )
    except HTTPException as he:
        raise he
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"服务器内部错误: {str(e)}")

@router.get("/metrics/user-defined/ragas/listall")
async def list_all_user_prompt_metrics(
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user)
):
    try:
        metrics = await get_user_ragas_metrics_all(db, current_user.id)
        return CustomResponse(
            code=200,
            message="获取用户所有 Ragas 自定义指标成功",
            data=[MetricSelfResponse.model_validate(m) for m in metrics]
        )
    except HTTPException as he:
        raise he
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"服务器内部错误: {str(e)}")

@router.delete(
    "/metrics/{metricid}",
    summary="删除用户自定义指标"
)
async def delete_metric(
    metricid: int = Path(..., description="指标ID"),
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user)
):
    try:
        success = await delete_user_metric_if_unused(db, metricid, current_user.id)
        if not success:
            raise HTTPException(status_code=409, detail="指标无法删除（可能已被使用或不是你创建的）")
        return CustomResponse(code=200, message="指标删除成功")
    except HTTPException as he:
        raise he
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"服务器内部错误: {str(e)}")

@router.post(
    "/metrics/user-defined/prompt",
    summary="创建新的 Prompt 自定义指标"
)
async def create_prompt_metric(
    data: CreatePromptMetricRequest = Body(...),
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user)
):
    try:
        if data.user_defined_type == 0 and not data.definition:
            raise HTTPException(status_code=400, detail="Aspect 类型必须提供 definition")
        if data.user_defined_type == 1 and not all([
            data.score1_description,
            data.score2_description,
            data.score3_description,
            data.score4_description,
            data.score5_description
        ]):
            raise HTTPException(status_code=400, detail="Rubic 类型必须提供五个等级描述")

        metric = await create_user_defined_prompt_metric(db, current_user.id, data)
        if not metric:
            raise HTTPException(status_code=409, detail="名称重复：该指标名已存在")

        return CustomResponse(
            code=200,
            message="指标创建成功",
            data=MetricSystemResponse.model_validate(metric)
        )
    except HTTPException as he:
        raise he
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"服务器内部错误: {str(e)}")

@router.post(
    "/metrics/user-defined/ragas",
    summary="创建新的 Ragas 自定义指标"
)
async def create_ragas_metric(
    data: CreateRagasMetricRequest = Body(...),
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user)
):
    try:
        if data.user_defined_type == 0 and not data.definition:
            raise HTTPException(status_code=400, detail="Aspect 类型必须提供 definition")
        if data.user_defined_type == 1 and not all([
            data.score1_description,
            data.score2_description,
            data.score3_description,
            data.score4_description,
            data.score5_description
        ]):
            raise HTTPException(status_code=400, detail="Rubic 类型必须提供五个等级描述")

        metric = await create_user_defined_ragas_metric(db, current_user.id, data)
        if not metric:
            raise HTTPException(status_code=409, detail="名称重复：该指标名已存在")

        return CustomResponse(
            code=200,
            message="指标创建成功",
            data=MetricSystemResponse.model_validate(metric)
        )
    except HTTPException as he:
        raise he
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"服务器内部错误: {str(e)}")
