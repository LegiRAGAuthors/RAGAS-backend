import csv
import datetime
from io import StringIO
import os
from fastapi import Path, UploadFile, File, Form, Depends, Query, APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from app.schemas.prompt_dataset import PromptDatasetCreateResponse, PromptDatasetListItem
from app.db.prompt_dataset import create_prompt_dataset, delete_prompt_dataset_by_id, get_prompt_dataset_path_by_id, get_prompt_datasets_by_user, get_prompt_datasets_by_user_for_choose
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.database import get_db
from app.auth.jwt import get_current_user
from app.core.response import CustomResponse
from sqlalchemy import select, func

router = APIRouter()


@router.post(
    "/prompt/createDataset",
    summary="创建Prompt数据集"
)
async def upload_prompt_dataset(
    file: UploadFile = File(...),
    name: str = Form(...),
    description: str = Form(...),
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user)
):
    try:
        content = await file.read()
        result = await create_prompt_dataset(
            db, content, file.filename, name, description, current_user.id
        )
        return CustomResponse(code=200, message="dataset created", data=result)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"服务器内部错误: {str(e)}")

# @router.get(
#     "/prompt/getAllDatasets",
#     summary="获取所有Prompt数据集"
# )
# async def list_prompt_datasets(
#     page: int = Query(1, ge=1),
#     size: int = Query(20, ge=1, le=100),
#     db: AsyncSession = Depends(get_db),
#     current_user=Depends(get_current_user)
# ):
#     try:
#         data = await get_prompt_datasets_by_user(db, current_user.id, page, size)
#         return CustomResponse(code=200, message="success", data=data)
#     except Exception as e:
#         raise HTTPException(status_code=500, detail=f"服务器内部错误: {str(e)}")
@router.get(
    "/prompt/getAllDatasets",
    summary="分页获取所有Prompt数据集"
)
async def list_prompt_datasets(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user)
):
    try:
        data = await get_prompt_datasets_by_user(db, current_user.id, page, size)
        return CustomResponse(code=200, message="success", data=data)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"服务器内部错误: {str(e)}")
    
@router.get(
    "/prompt_template/choose/allDatasets",
    summary="获取所有Prompt数据集（用于下拉菜单）"
)
async def list_prompt_datasets(
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user)
):
    try:
        data = await get_prompt_datasets_by_user_for_choose(db, current_user.id)
        return CustomResponse(code=200, message="success", data=data)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"服务器内部错误: {str(e)}")

@router.get(
    "/prompt/downloadDataset/{id}",
    summary="下载 Prompt 数据集 CSV 文件"
)
async def download_prompt_dataset(
    id: int,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user)
):
    try:
        path = await get_prompt_dataset_path_by_id(db, id, current_user.id)
        if not path or not os.path.exists(path):
            raise HTTPException(status_code=404, detail="file not found")

        with open(path, newline='', encoding='utf-8') as f:
            reader = csv.reader(f)
            rows = list(reader)

        if not rows:
            raise HTTPException(status_code=500, detail="文件为空")

        headers = rows[0] + ["createtime"]
        rows_data = rows[1:]
        createtime = datetime.datetime.fromtimestamp(os.path.getctime(path)).isoformat()

        output = StringIO()
        writer = csv.writer(output)
        writer.writerow(["index"] + headers)

        for i, row in enumerate(rows_data, start=1):
            writer.writerow([i] + row + [createtime])

        output.seek(0)
        filename = f"dataset_{id}.csv"

        return StreamingResponse(
            output,
            media_type="text/csv",
            headers={"Content-Disposition": f'attachment; filename="{filename}"'}
        )

    except HTTPException as he:
        raise he
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"服务器内部错误: {str(e)}")


@router.delete(
    "/prompt/{datasetid}",
    summary="删除指定 Prompt 数据集"
)
async def delete_prompt_dataset(
    datasetid: int = Path(..., description="数据集ID"),
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user)
):
    try:
        success, msg = await delete_prompt_dataset_by_id(db, datasetid, current_user.id)
        if success:
            return CustomResponse(code=200, message=msg)
        elif msg == "data cannot be deleted":
            return CustomResponse(code=409, message=msg)
        else:
            raise HTTPException(status_code=404, detail=msg)
    except HTTPException as he:
        raise he
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"服务器内部错误: {str(e)}")
