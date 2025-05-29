import traceback
from fastapi import APIRouter, Depends, HTTPException, status, Query, Path, Body
import random
import json
import csv
from sqlalchemy import select, insert, update, delete  # 导入 insert 和 update
from sqlalchemy import func  # 并且没有重复的导入
from sqlalchemy.orm import joinedload
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import Request

from typing import List, Optional, Dict
from jose import jwt
# Import JWTError and ExpiredSignatureError
from jose.exceptions import JWTError, ExpiredSignatureError
from app.core.response import CustomResponse
from app.db.database import SessionLocal, engine  # 导入 SessionLocal 和 engine
from app.models.ragas_dataset import RagasDataset
from app.models.ragas_task import RagasDatasetDetailTask
from app.schemas.ragas_task import RagasAddEpochRequest, RagasRenameRequest

from app.models.user import User
from datetime import datetime
from app.auth.jwt import  get_current_user  # 导入 jwt 相关函数
from fastapi import Header
from app.db.database import get_db

from app.schemas.ragas_task import RagasTaskCreateRequest
from app.db.ragas_task import add_new_epoch_for_ragas_task, create_ragas_task, delete_ragas_task_by_id, get_all_ragas_task_detail, get_available_datasets_for_new_epoch_by_taskid, get_ragas_epoch_detail, get_ragas_task_detail, get_ragas_task_list, rename_for_ragas_task
from app.metric.evaluate import METRIC_ID_TO_CLASS, METRIC_ID_WITH_REFERENCE_WITH_CONTEXT, METRIC_ID_WITHOUT_REFERENCE_WITH_CONTEXT, METRIC_ID_WITH_REFERENCE_WITHOUT_CONTEXT, METRIC_ID_WITHOUT_REFERENCE_WITHOUT_CONTEXT
from app.db.ragas_task import get_ragas_general_task_by_id, update_ragas_general_task  # 更新导入
from app.schemas.ragas_task import RagasTaskRenameRequest, RagasGeneralTaskResponse,SimpleRenameRequest  # 更新导入



router = APIRouter()




@router.post(
    "/ragas/tasks",
    summary="创建新的RAG评估任务"
)
async def create_ragas_eval_task(
    req: RagasTaskCreateRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    print(f"收到创建 Ragas 任务的 POST 请求。用户 ID: {current_user.id}, 请求数据: {req}")
    try:
        print("调用 create_ragas_task 服务函数...")
        result = await create_ragas_task(db, req, current_user.id)
        print(f"create_ragas_task 服务函数调用成功，返回结果: {result}")
        return CustomResponse(
            code=200,
            message="Task created successfully",
            data=result
        )
    except ValueError as e:
        error_message = f"create_ragas_task 抛出 ValueError: {e}"
        print(error_message)
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        error_message = f"create_ragas_task 抛出 Exception: {e}"
        print(f"发生未知异常: {error_message}")
        raise HTTPException(status_code=500, detail="服务器内部错误")
    finally:
        print("create_ragas_eval_task 函数执行完成。")



@router.get(
    "/ragas/tasks/{taskid}/epochs/{epochid}/details",
    summary="获取某轮评估数据集中每条数据的详情"
)
async def get_epoch_detail(
    taskid: int,
    epochid: int,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user)
):
    try:
        result = await get_ragas_epoch_detail(db, taskid, epochid, current_user.id)
        return CustomResponse(code=200, message="Epoch details retrieved successfully", data=result)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception:
        raise HTTPException(status_code=500, detail="服务器内部错误")


@router.get(
    "/ragas/tasks",
    summary="获取所有ragas评估任务列表"
)
async def get_ragas_task_list_route(
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1),
    userId: int = Query(None, description="（可选）指定用户ID，否则为当前登录用户"),
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user)
):
    try:
        uid = userId if userId is not None else current_user.id
        #print("使用用户ID：", uid)

        data = await get_ragas_task_list(db, uid, page, size)
        return CustomResponse(
            code=200,
            message="success",
            data=data
        )
    except Exception as e:
        #print("捕获异常:", str(e))
        traceback.print_exc()
        raise HTTPException(status_code=500, detail="服务器内部错误")


@router.delete(
    "/ragas/tasks/{taskid}",
    summary="删除指定ID的RAGAS评估任务"
)
async def delete_ragas_task(
    taskid: int,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user)
):
    try:
        success = await delete_ragas_task_by_id(db, taskid, current_user.id)
        if not success:
            raise HTTPException(status_code=404, detail="任务不存在或你无权删除该任务")
        return CustomResponse(
            code=200,
            message="任务删除成功"
        )
    except HTTPException as he:
        raise he
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"服务器内部错误: {str(e)}")



@router.get(
    "/ragas/tasks/{taskid}",
    summary="分页获取指定任务的详情"
)
async def get_ragas_task_detail_route(
    taskid: int,
    page: int = Query(1, ge=1),
    size: int = Query(5, ge=1),
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user)
):
    try:
        result = await get_ragas_task_detail(db, taskid, current_user.id, page, size)
        return CustomResponse(code=200, message="success", data=result)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception:
        raise HTTPException(status_code=500, detail="服务器内部错误")


@router.get(
    "/ragas/tasks/all/{taskid}",
    summary="获取指定ID任务的所有评估轮次（用于画图）"
)
async def get_all_ragas_task_detail_route(
    taskid: int,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user)
):
    try:
        result = await get_all_ragas_task_detail(db, taskid, current_user.id)
        return CustomResponse(code=200, message="success", data=result)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception:
        raise HTTPException(status_code=500, detail="服务器内部错误")


@router.post(
    "/ragas/newepoch/{taskid}",
    summary="添加评估任务的新一轮epoch",
    status_code=201
)
async def add_ragas_task_epoch(
    taskid: int,
    body: RagasAddEpochRequest,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user)
):
    try:
        result = await add_new_epoch_for_ragas_task(db, taskid, current_user.id, body)
        return CustomResponse(code=201, message="Task epoch added/updated successfully", data=result)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception:
        raise HTTPException(status_code=500, detail="服务器内部错误")

@router.post(
    "/ragas/rename/{taskid}",
    summary="将任务重命名或修改描述",
    status_code=201
)
async def add_ragas_task_epoch(
    taskid: int,
    body: RagasRenameRequest,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user)
):
    try:
        result = await rename_for_ragas_task(db, taskid, current_user.id, body)
        return CustomResponse(code=201, message="Task renamed successfully", data=result)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception:
        raise HTTPException(status_code=500, detail="服务器内部错误")



@router.get(
    "/datasets/ragas/newepoch/{taskid}/list",
    summary="获取RAGAS可用于新一轮评估的数据集列表"
)
async def get_available_datasets_for_new_epoch(
    taskid: int = Path(..., description="任务ID"),
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user)
):
    try:
        result = await get_available_datasets_for_new_epoch_by_taskid(db, taskid, current_user.id)
        return CustomResponse(code=201, message="success", data=result)
    except HTTPException as he:
        raise he
    except Exception as e:
        raise HTTPException(status_code=500, detail="服务器内部错误")
    


# @router.post("/simple_rename")
# async def simple_rename(data: SimpleRenameRequest = Body(...)):
#     print(f"Received simple data: {data}")
#     return {"message": "Simple rename received", "data": data}

# @router.post("/test_rename")
# async def test_rename(data: RagasTaskRenameRequest):
#     print(f"Received data in test_rename: {data}")
#     return {"message": "Test rename received", "data": data}

# @router.post(
#     "/ragas/rename/{taskid}",
#     summary="修改指定ID任务的名字或任务描述",
# )
# async def rename_ragas_task(
#     request: Request,
#     taskid: int = Path(..., description="任务ID"),
#     body: RagasTaskRenameRequest = Body(...),
#     db: AsyncSession = Depends(get_db),
#     current_user: User = Depends(get_current_user),
# ):
#     print(f"Received rename request for task ID: {taskid}")
#     print(f"Request body: {body}")
#     print(f"Current User: {current_user}")
#     try:
#         task = await get_ragas_general_task_by_id(db, taskid, current_user.id)
#         if not task:
#             raise HTTPException(status_code=404, detail="任务未找到或无权限修改")

#         updated_task = await update_ragas_general_task(db, task, body.taskname, body.description)

#         # 手动创建 RagasGeneralTaskResponse 实例
#         response_data = RagasGeneralTaskResponse(
#             id=updated_task.taskid,
#             taskname=updated_task.taskname,
#             createTime=updated_task.createTime,
#             taskepoch=updated_task.taskepoch,
#             metric=updated_task.metric,
#             description=updated_task.description,
#             userid=updated_task.userid
#         )

#         return CustomResponse(
#             code=200,
#             message="Task renamed successfully",
#             data=response_data # 返回手动创建的实例
#         )
#     except HTTPException as he:
#         raise he
#     except Exception as e:
#         raise HTTPException(status_code=500, detail=f"服务器内部错误: {str(e)}")