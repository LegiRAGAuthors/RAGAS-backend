import csv
from typing import List

from fastapi import HTTPException
from sqlalchemy import select, func, ScalarSelect
from app.models.ragas_dataset import RagasDataset
from app.schemas.ragas_dataset import RagasDatasetCreateResponse, RagasDatasetDetailItem, RagasDatasetListItem
import os
import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.ragas_task import RagasDetailTask
from typing import List
from sqlalchemy.orm import joinedload  # 导入 joinedload
import logging
from sqlalchemy.orm import Session

UPLOAD_DIR = "uploads/datasets/"  # 建议配置到 settings 中

async def create_ragas_dataset(
    db: AsyncSession,
    file_bytes: bytes,
    filename: str,
    name: str,
    description: str,
    type: int,
    user_id: int
) -> RagasDatasetCreateResponse:
    # 检查是否 csv
    if not filename.endswith(".csv"):
        raise ValueError("仅支持上传CSV文件")

    os.makedirs(UPLOAD_DIR, exist_ok=True)
    save_path = os.path.join(UPLOAD_DIR, f"{user_id}_{int(datetime.datetime.utcnow().timestamp())}_{filename}")
    
    with open(save_path, "wb") as f:
        f.write(file_bytes)

    # 计算行数（去掉标题行）
    with open(save_path, "r", encoding="utf-8") as f:
        reader = csv.reader(f)
        row_count = sum(1 for _ in reader) - 1  # 去掉header

    dataset = RagasDataset(
        datasetname=name,
        datanums=row_count,
        createtime=datetime.datetime.utcnow(),
        tasknum=0,
        userid=user_id,
        path=save_path,
        description=description,
        type=type
    )
    db.add(dataset)
    await db.commit()
    await db.refresh(dataset)

    return RagasDatasetCreateResponse(
        id=dataset.datasetid,
        name=dataset.datasetname,
        description=dataset.description or "",
        type=dataset.type
    )


async def get_all_ragas_datasets(
    db: AsyncSession,
    user_id: int,
    page: int = 1,
    size: int = 20
) -> List[RagasDatasetListItem]:
    try:
        if page < 1:
            raise HTTPException(status_code=400, detail="Page number must be >= 1")

        offset = (page - 1) * size

        logging.debug(f"Fetching datasets for user {user_id}, page {page}, size {size}")

        # Corrected subquery using ScalarSelect
        subquery = select(func.count(RagasDetailTask.taskid)).\
            where(RagasDetailTask.datasetid == RagasDataset.datasetid).\
            where(RagasDataset.datasetid == RagasDataset.datasetid).   scalar_subquery()

        stmt = select(RagasDataset, subquery.label("task_count")).\
            where(RagasDataset.userid == user_id).\
            order_by(RagasDataset.createtime.desc()).\
            offset(offset).\
            limit(size)

        result = await db.execute(stmt)
        items = result.all()

        total_items = await db.execute(select(func.count(RagasDataset.datasetid)).where(RagasDataset.userid == user_id))
        total_count = total_items.scalar_one()
        total_pages = (total_count + size - 1) // size  # 向上取整

        logging.debug(f"Fetched {len(items)} datasets, total count: {total_count}")

        datasets = [
            RagasDatasetListItem(
                id=d.RagasDataset.datasetid,
                name=d.RagasDataset.datasetname,
                datanums=d.RagasDataset.datanums,
                createtime=d.RagasDataset.createtime,
                tasknum=d.task_count,
                type="with reference" if d.RagasDataset.type == 1 
                     else ("without reference" if d.RagasDataset.type == 0 
                           else f"unknown type: {d.RagasDataset.type}")
            )
            for d in items
        ]

        return {
            "items": datasets,
            "meta": {
                "total": total_count,
                "total_pages": total_pages,
                "current_page": page,
                "page_size": size
            }
        }

    except Exception as e:
        logging.error(f"Error fetching datasets: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error")
    




async def get_all_ragas_datasets_for_choose(
    db: AsyncSession,
    user_id: int,
) -> List[RagasDatasetListItem]:
    try:
        # Corrected subquery using ScalarSelect
        subquery = select(func.count(RagasDetailTask.taskid)).\
            where(RagasDetailTask.datasetid == RagasDataset.datasetid).\
            where(RagasDataset.datasetid == RagasDataset.datasetid).   scalar_subquery()

        stmt = select(RagasDataset, subquery.label("task_count")).\
            where(RagasDataset.userid == user_id).\
            order_by(RagasDataset.createtime.desc())
   

        result = await db.execute(stmt)
        items = result.all()

        datasets = [
            RagasDatasetListItem(
                id=d.RagasDataset.datasetid,
                name=d.RagasDataset.datasetname,
                datanums=d.RagasDataset.datanums,
                createtime=d.RagasDataset.createtime,
                tasknum=d.task_count,
                type="with reference" if d.RagasDataset.type == 1 
                     else ("without reference" if d.RagasDataset.type == 0 
                           else f"unknown type: {d.RagasDataset.type}")
            )
            for d in items
        ]

        return datasets

    except Exception as e:
        logging.error(f"Error fetching datasets: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error")
    


async def get_ragas_dataset_by_id_and_user(
    db: AsyncSession,
    datasetid: int,
    user_id: int
) -> RagasDataset:
    logging.debug(f"查询数据集信息，dataset_id={datasetid}, user_id={user_id}")
    try:
        # 构建子查询计算任务数量 (SQLAlchemy 2.0 语法)
        subquery = select(func.count(RagasDetailTask.taskid)).\
            where(RagasDetailTask.datasetid == RagasDataset.datasetid).\
            where(RagasDataset.datasetid == datasetid)  # 将 datasetid 关联到子查询
        logging.debug(f"构建的子查询: {subquery}")

        stmt = select(RagasDataset, subquery.label("task_count")).\
            where(
                RagasDataset.datasetid == datasetid,
                RagasDataset.userid == user_id
            )
        logging.debug(f"构建的主查询: {stmt}")

        result = await db.execute(stmt)
        dataset_and_count = result.first()

        logging.debug(f"查询结果: {dataset_and_count}")

        if not dataset_and_count:
            logging.info(f"未找到数据集，dataset_id={datasetid}, user_id={user_id}")
            return None

        dataset = dataset_and_count[0]
        logging.debug(f"获取到的数据集对象: {dataset}")
        dataset.tasknum = dataset_and_count[1]
        logging.debug(f"设置 dataset.tasknum = {dataset.tasknum}")
        return dataset
    
    except Exception as e:
        logging.error(f"查询数据集信息时发生错误: {e}", exc_info=True)
        raise

async def delete_ragas_dataset_by_id(
    db: AsyncSession,
    datasetid: int,
    user_id: int
) -> tuple[bool, str]:
    stmt = select(RagasDataset).where(
        RagasDataset.datasetid == datasetid,
        RagasDataset.userid == user_id
    )
    result_1 = await db.execute(stmt)
    dataset_1 = result_1.scalar_one_or_none()
    # 构建子查询计算任务数量 (SQLAlchemy 2.0 语法)
    subquery = select(func.count(RagasDetailTask.taskid)).\
        where(RagasDetailTask.datasetid == RagasDataset.datasetid).\
        where(RagasDataset.datasetid == datasetid)  # 将 datasetid 关联到子查询
    logging.debug(f"构建的子查询: {subquery}")

    stmt = select(RagasDataset, subquery.label("task_count")).\
            where(
                RagasDataset.datasetid == datasetid,
                RagasDataset.userid == user_id
            )
    logging.debug(f"构建的主查询: {stmt}")

    result = await db.execute(stmt)
    dataset_and_count = result.first()

    logging.debug(f"查询结果: {dataset_and_count}")

    if not dataset_and_count:
        logging.info(f"未找到数据集，dataset_id={datasetid}, user_id={user_id}")
        return None

    dataset = dataset_and_count[0]
    logging.debug(f"获取到的数据集对象: {dataset}")
    dataset.tasknum = dataset_and_count[1]

    if not dataset_1:
        return False, "数据集不存在或无权限"

    if dataset.tasknum > 0:
        return False, "data cannot be deleted"

    # 删除文件（若存在）
    if os.path.exists(dataset_1.path):
        os.remove(dataset_1.path)

    # 删除数据库记录
    await db.delete(dataset_1)
    await db.commit()

    return True, "data deleted successfully"

async def get_ragas_dataset_detail(
    db: AsyncSession,
    datasetid: int,
    user_id: int,
    page: int,
    size: int
) -> List[RagasDatasetDetailItem]:
    try:
        print(f"查询参数：datasetid={datasetid}, user_id={user_id}, page={page}, size={size}")

        stmt = select(RagasDataset).where(
            RagasDataset.datasetid == datasetid,
            RagasDataset.userid == user_id
        )
        result = await db.execute(stmt)
        dataset = result.scalar_one_or_none()

        if not dataset:
            print("未找到数据集或用户无权限访问")
            raise HTTPException(status_code=404, detail="数据集不存在或无权限")

        path = dataset.path
        print(f"数据集路径: {path}")

        if not os.path.exists(path):
            print("CSV 文件不存在")
            raise HTTPException(status_code=404, detail="CSV 文件不存在")

        # 读取所有行
        all_len_of_datasets=0
        actual_len=0

        with open(path, newline='', encoding='utf-8') as f:
            reader = list(csv.DictReader(f))
            print(f"总行数：{len(reader)}")
            all_len_of_datasets=len(reader)

            start = (page - 1) * size
            end = start + size
            print(f"分页范围：start={start}, end={end}")

            page_rows = reader[start:end]
            print(f"实际返回行数：{len(page_rows)}")
            actual_len=len(page_rows)

            items = []
            for i, row in enumerate(page_rows, start=start + 1):
                print(f"第{i}行数据: {row}")
                items.append(RagasDatasetDetailItem(
                    index=i,
                    input=row.get("input", ""),
                    output=row.get("output", ""),
                    contexts=row.get("contexts", ""),
                    reference=row.get("reference", "*"),
                    createtime=row.get("createtime", dataset.createtime.isoformat())
                ))

        print("数据集详情构建完成，返回结果")
        return items,all_len_of_datasets,actual_len

    except HTTPException as http_exc:
        print(f"HTTP 异常: {http_exc.detail}")
        raise
    except Exception as e:
        print(f"未处理的异常: {str(e)}")
        raise HTTPException(status_code=500, detail=f"服务器内部错误: {str(e)}")


    