import csv
import math
from fastapi import APIRouter, Depends, HTTPException, Path, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi.security import OAuth2PasswordRequestForm
from app.core.response import CustomResponse
from app.db.database import SessionLocal
from app.models.ragas_dataset import RagasDataset
from app.models.ragas_task import RagasDatasetDetailTask
from app.schemas.user import UserCreate, UserLogin
from app.db.user import get_user_by_name, create_user
from passlib.hash import bcrypt
from app.auth.jwt import create_access_token, get_current_user
from app.schemas import ragas_dataset as schemas
# router = APIRouter()
from fastapi import APIRouter, Depends, HTTPException, status, Header
from sqlalchemy.ext.asyncio import AsyncSession
#from app.db.database import get_db
from app.schemas import ragas_dataset as schemas
from app.db import ragas_dataset as db_ragas_dataset  # 为了避免命名冲突
from app.models.user import User
from typing import List, Optional
from jose import JWTError, jwt
from sqlalchemy import select
import os
from fastapi import UploadFile, File, Form
from app.schemas.ragas_dataset import RagasDatasetCreateResponse, RagasDatasetListItem
from app.db.ragas_dataset import create_ragas_dataset, delete_ragas_dataset_by_id, get_all_ragas_datasets, get_ragas_dataset_by_id_and_user, get_ragas_dataset_detail
from app.db.database import get_db
import logging

logging.basicConfig(level=logging.DEBUG) # 设置日志级别为 DEBUG，会显示更详细的信息

router = APIRouter( )


@router.post(
    "/ragas/createDataset",
    summary="上传并注册一个新的RAGAS数据集"
)
async def upload_ragas_dataset(
    file: UploadFile = File(...),
    name: str = Form(...),
    description: str = Form(...),
    type: int = Form(...),
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user)
):
    try:
        contents = await file.read()
        result = await create_ragas_dataset(
            db=db,
            file_bytes=contents,
            filename=file.filename,
            name=name,
            description=description,
            type=type,
            user_id=current_user.id
        )
        return CustomResponse(code=200, message="dataset created", data=result)
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception:
        raise HTTPException(status_code=500, detail="服务器内部错误")

@router.get(
    "/ragas/datasetDetail/{datasetid}",
    summary="获取指定id数据集的所有数据"
)
async def list_ragas_datasetDetail_by_datasetid(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    datasetid: int = Path(..., description="数据集ID"),
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user)
):
    logging.debug(f"请求 /ragas/datasetDetail/{datasetid}, page={page}, size={size}, user_id={current_user.id}")
    try:
        logging.debug(f"尝试获取数据集信息，dataset_id={datasetid}, user_id={current_user.id}")
        dataset = await db_ragas_dataset.get_ragas_dataset_by_id_and_user(db, datasetid, current_user.id)
        logging.debug(f"获取数据集信息结果: {dataset}")
        if not dataset:
            logging.warning(f"数据集不存在或无权限，dataset_id={datasetid}, user_id={current_user.id}")
            raise HTTPException(status_code=404, detail="数据集不存在或无权限")

        logging.debug(f"尝试获取数据集详细数据，dataset_id={datasetid}, user_id={current_user.id}, page={page}, size={size}")
        result,all_len_of_datasets,actual_len = await get_ragas_dataset_detail(db, datasetid, current_user.id, page, size)
        logging.debug(f"获取数据集详细数据结果 (前几条): {result[:5] if result else []}, 总条数: {len(result) if result else 0}")
        total_pages=math.ceil(all_len_of_datasets/size)

        combined_result = {
            "meta":{
                "total": all_len_of_datasets,
                "totalPages": total_pages,
                "currentPage": page,
                "pageSize": size
            },
            "dataset_info": {
                "datasetid": dataset.datasetid,
                "datasetname": dataset.datasetname,
                "datanums": dataset.datanums,
                "createtime": dataset.createtime,
                "tasknum": dataset.tasknum,
                "type": dataset.type,
                "description": dataset.description
            },
            "data": result
        }
        logging.debug(f"成功返回数据，dataset_id={datasetid}")
        return CustomResponse(code=200, message="success", data=combined_result)
    except HTTPException as http_exc:
        logging.warning(f"HTTPException 发生: status_code={http_exc.status_code}, detail='{http_exc.detail}'")
        raise http_exc
    except Exception as e:
        logging.error(f"发生未知错误: {e}", exc_info=True) # exc_info=True 会打印完整的堆栈跟踪
        raise HTTPException(status_code=500, detail="服务器内部错误")


@router.get(
    "/ragas/allDatasets",
    summary="分页获取RAGAS已创建的数据集列表"
)
async def list_all_datasets(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user)
):
    try:
        print(f"Fetching datasets for user: {current_user.id}, page: {page}, size: {size}")  # Debug: Log input parameters
        datasets = await db_ragas_dataset.get_all_ragas_datasets(db, current_user.id, page, size)
        print(f"Successfully fetched {len(datasets)} datasets.")  # Debug: Log the number of datasets fetched
        return CustomResponse(code=200, message="success", data=datasets)
    except Exception as e:
        print(f"Error fetching datasets: {e}")  # Debug: Log the exception
        raise HTTPException(status_code=500, detail="服务器内部错误")


@router.get(
    "/ragas/choose/allDatasets",
    summary="获取RAGAS所有已创建的数据集（用于下拉菜单）"
)
async def list_all_datasets_for_choose(
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user)
):
    try:
        datasets = await db_ragas_dataset.get_all_ragas_datasets_for_choose(db, current_user.id)
        print(f"Successfully fetched {len(datasets)} datasets.")  # Debug: Log the number of datasets fetched
        return CustomResponse(code=200, message="success", data=datasets)
    except Exception as e:
        print(f"Error fetching datasets: {e}")  # Debug: Log the exception
        raise HTTPException(status_code=500, detail="服务器内部错误")

@router.delete(
    "/ragas/{datasetid}/{index}",
    summary="删除RAGAS数据集中指定下标的数据"
)
async def delete_dataset_row(
    datasetid: int = Path(..., description="数据集ID"),
    index: int = Path(..., description="数据索引（从1开始）"),
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user)
):
    dataset = await get_ragas_dataset_by_id_and_user(db, datasetid, current_user.id)
    if not dataset:
        raise HTTPException(status_code=404, detail="数据集不存在或无权限")

    if dataset.tasknum > 0:
        return CustomResponse(code=409, message="data cannot be deleted")

    path = dataset.path
    if not os.path.exists(path):
        raise HTTPException(status_code=404, detail="CSV 文件不存在")

    try:
        # 读取所有行
        with open(path, newline='', encoding='utf-8') as f:
            rows = list(csv.reader(f))

        if index < 1 or index > len(rows) - 1:
            raise HTTPException(status_code=400, detail="index 超出范围")

        # 保留 header + 其余行（跳过目标行）
        header = rows[0]
        updated_rows = [rows[0]] + rows[1:index] + rows[index + 1:]

        # 写回原文件
        with open(path, "w", newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerows(updated_rows)

        # 更新 datanums 字段
        dataset.datanums = len(updated_rows) - 1
        await db.commit()

        return CustomResponse(code=200, message="data deleted successfully")
    except Exception as e:
        raise HTTPException(status_code=500, detail="服务器内部错误")


@router.delete(
    "/ragas/{datasetid}",
    summary="删除指定RAGAS数据集"
)
async def delete_ragas_dataset(
    datasetid: int = Path(..., description="数据集ID"),
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user)
):
    try:
        success, msg = await delete_ragas_dataset_by_id(db, datasetid, current_user.id)
        if success:
            return CustomResponse(code=200, message=msg)
        elif msg == "data cannot be deleted":
            return CustomResponse(code=409, message=msg)
        else:
            raise HTTPException(status_code=404, detail=msg)
    except Exception:
        raise HTTPException(status_code=500, detail="服务器内部错误")
