import traceback
from fastapi import APIRouter, Depends, HTTPException, Path, Query
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.database import get_db
from app.auth.jwt import get_current_user
from app.schemas.prompt_task import (
    PromptDetailTaskItem,
    PromptDetailTaskNewRequest,
    PromptDetailTaskNewResponse,
    PromptGeneralTaskCreateRequest,
    PromptGeneralTaskCreateResponse,
    RenameRequest
)
from app.core.response import CustomResponse
from app.db.prompt_task import create_prompt_detail_task, delete_prompt_task_by_id, get_prompt_task_by_name, create_prompt_general_task, get_task_detail_by_taskid, rename_prompt_task_by_id

from app.schemas.prompt_task import PromptGeneralTaskListItem
from app.db.prompt_task import get_prompt_task_list_by_user
from typing import List

router = APIRouter()


@router.post(
    "/prompt_template/createtask",
    summary="创建新的Prompt任务"
)
async def create_prompt_task(
    data: PromptGeneralTaskCreateRequest,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user)
):
    try:
        existing = await get_prompt_task_by_name(db, data.taskname, current_user.id)
        if existing:
            raise HTTPException(status_code=409, detail=f"任务名称'{data.taskname}'已存在")

        # if data.filltype == 0 and data.fillnums <= 0:
        #     raise HTTPException(status_code=400, detail="参数校验失败: 'fillnums'不能为空")
        # elif data.filltype == 1 and data.datasetid == -1:
        #     raise HTTPException(status_code=400, detail="参数校验失败: 手动填充必须提供 datasetid")

        #print("🚀 开始创建任务")
    
        task_data = await create_prompt_general_task(db, data, current_user.id)
        #print("✅ 创建任务成功")
        return CustomResponse(
            code=201,
            message="任务创建成功",
            data=task_data
        )
    
    except Exception as e:
        import traceback
        #print("❌ 捕获到异常:", str(e))
        traceback.print_exc()
        raise HTTPException(status_code=500, detail="服务器内部错误，任务创建失败")


@router.get(
    "/prompt_template/tasklist",
    summary="获取当前用户的所有Prompt模板评估任务"
)
async def list_prompt_tasks(
    page: int = Query(1, ge=1, description="页码"),
    size: int = Query(20, ge=1, le=100, description="每页大小"),
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user)
):
    try:
        offset = (page - 1) * size
        task_list = await get_prompt_task_list_by_user(db, current_user.id, offset, size)

        return CustomResponse(
            code=200,
            message="success",
            data=task_list
        )
    except HTTPException as he:
        raise he
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"服务器内部错误: {str(e)}")


@router.delete(
    "/prompt_template/task/{taskid}",
    summary="删除指定ID的Prompt评估任务"
)
async def delete_prompt_task(
    taskid: int = Path(..., description="要删除的评估任务ID"),
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user)
):
    try:
        success = await delete_prompt_task_by_id(db, taskid, current_user.id)

        if not success:
            raise HTTPException(status_code=404, detail="任务不存在或你无权删除该任务")

        return CustomResponse(
            code=200,
            message="Task deleted successfully"
        )
    except HTTPException as he:
        raise he
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"服务器内部错误: {str(e)}")

@router.post(
    "/prompt_task/rename/{taskid}",
    summary="重命名指定ID的Prompt评估任务"
)
async def rename_prompt_task(
    body: RenameRequest,
    taskid: int = Path(..., description="要删除的评估任务ID"),
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user)
):
    try:
        success = await rename_prompt_task_by_id(db, taskid, current_user.id,body)

        if not success:
            raise HTTPException(status_code=404, detail="任务不存在或你无权重命名该任务")

        return CustomResponse(
            code=200,
            message="Task rename successfully",
            data=success
        )
    except HTTPException as he:
        raise he
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"服务器内部错误: {str(e)}")


@router.get(
    "/prompt_template/taskdetail/{taskid}",
    summary="获取某个评估任务的所有历史评估与优化记录"
)
async def get_prompt_task_detail(
    taskid: int = Path(..., description="评估任务ID"),
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user)
):
    try:
        detail_list = await get_task_detail_by_taskid(db, taskid, current_user.id)
        return CustomResponse(code=200, message="success", data=detail_list)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"服务器内部错误: {str(e)}")


@router.post(
    "/prompt_template/taskdetailnew/{taskid}",
    summary="提交新的评估或优化请求"
)
async def submit_prompt_detail_task(
    taskid: int,
    request: PromptDetailTaskNewRequest,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user)
):
    try:
        result = await create_prompt_detail_task(db, taskid, current_user.id, request)
        return CustomResponse(
            code=200,
            message="success",
            data=result
        )
    except ValueError as ve:
        raise HTTPException(status_code=404, detail=str(ve))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"服务器内部错误: {str(e)}")
