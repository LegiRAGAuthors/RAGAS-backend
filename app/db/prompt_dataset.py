import os
import csv
import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.prompt_dataset import PromptDataset
from app.models.ragas_dataset import RagasDataset
from app.schemas.prompt_dataset import PromptDatasetCreateResponse, PromptDatasetListItem
from app.models.prompt_task import PromptGeneralTask
from sqlalchemy.future import select
from sqlalchemy import select, func


UPLOAD_DIR = "uploads/prompt_datasets/"

async def create_prompt_dataset(
    db: AsyncSession,
    file_bytes: bytes,
    filename: str,
    name: str,
    description: str,
    user_id: int
) -> PromptDatasetCreateResponse:
    if not filename.endswith(".csv"):
        raise ValueError("仅支持上传CSV文件")

    os.makedirs(UPLOAD_DIR, exist_ok=True)
    filepath = os.path.join(UPLOAD_DIR, f"{user_id}_{int(datetime.datetime.utcnow().timestamp())}_{filename}")

    with open(filepath, "wb") as f:
        f.write(file_bytes)

    with open(filepath, "r", encoding="utf-8") as f:
        reader = csv.reader(f)
        datanums = sum(1 for _ in reader) - 1  # exclude header

    dataset = PromptDataset(
        datasetname=name,
        datanums=datanums,
        createtime=datetime.datetime.utcnow(),
        tasknum=0,
        userid=user_id,
        path=filepath,
        description=description
    )
    db.add(dataset)
    await db.commit()
    await db.refresh(dataset)

    return PromptDatasetCreateResponse(
        id=dataset.datasetid,
        name=dataset.datasetname,
        description=dataset.description or ""
    )

# async def get_prompt_datasets_by_user(
#     db: AsyncSession,
#     user_id: int,
#     page: int = 1,
#     size: int = 20
# ) -> list[PromptDatasetListItem]:
#     if page < 1:
#         page = 1  # 或 raise ValueError
#     offset = (page - 1) * size
#     stmt = select(PromptDataset).where(
#         PromptDataset.userid == user_id
#     ).order_by(PromptDataset.createtime.desc()).offset(offset).limit(size)

#     result = await db.execute(stmt)
#     datasets = result.scalars().all()

#     return [
#         PromptDatasetListItem(
#             id=d.datasetid,
#             name=d.datasetname,
#             datanums=d.datanums,
#             createtime=d.createtime,
#             tasknum=d.tasknum
#         )
#         for d in datasets
#     ]

# async def get_prompt_datasets_by_user(
#     db: AsyncSession,
#     user_id: int,
#     page: int = 1,
#     size: int = 20
# ) -> list[PromptDatasetListItem]:
#     if page < 1:
#         page = 1  # 或 raise ValueError
#     offset = (page - 1) * size
#     stmt = select(PromptDataset).where(
#         PromptDataset.userid == user_id
#     ).order_by(PromptDataset.createtime.desc()).offset(offset).limit(size)

#     result = await db.execute(stmt)
#     datasets = result.scalars().all()

#     return [
#         PromptDatasetListItem(
#             id=d.datasetid,
#             name=d.datasetname,
#             datanums=d.datanums,
#             createtime=d.createtime,
#             tasknum=d.tasknum
#         )
#         for d in datasets
#     ]

async def get_prompt_datasets_by_user(
    db: AsyncSession,
    user_id: int,
    page: int = 1,
    size: int = 20
) -> dict:
    if page < 1:
        page = 1
    offset = (page - 1) * size

    # 构建查询，获取 PromptDataset 并计算每个数据集的任务数量
    stmt = select(
        PromptDataset.datasetid,
        PromptDataset.datasetname,
        PromptDataset.datanums,
        PromptDataset.createtime,
        func.count(PromptGeneralTask.taskid).label("tasknum")
    ).outerjoin(
        PromptGeneralTask, PromptDataset.path == PromptGeneralTask.fillpath  # 修正关联条件
    ).where(
        PromptDataset.userid == user_id
    ).group_by(
        PromptDataset.datasetid,
        PromptDataset.datasetname,
        PromptDataset.datanums,
        PromptDataset.createtime
    ).order_by(PromptDataset.createtime.desc()).offset(offset).limit(size)

    result = await db.execute(stmt)
    datasets_with_tasknum = result.all()

    total_items = await db.execute(select(func.count(PromptDataset.datasetid)).where(PromptDataset.userid == user_id))
    total_count = total_items.scalar_one()
    total_pages = (total_count + size - 1) // size

    prompt_datasets_list = [
        PromptDatasetListItem(
            id=d.datasetid,
            name=d.datasetname,
            datanums=d.datanums,
            createtime=d.createtime,
            tasknum=d.tasknum
        )
        for d in datasets_with_tasknum
    ]

    return {
        "items": prompt_datasets_list,
        "meta": {
            "total": total_count,
            "total_pages": total_pages,
            "current_page": page,
            "page_size": size
        }
    }


async def get_prompt_datasets_by_user_for_choose(
    db: AsyncSession,
    user_id: int,
) -> list[PromptDatasetListItem]:
    
    # 构建查询，获取 PromptDataset 并计算每个数据集的任务数量
    stmt = select(
        PromptDataset.datasetid,
        PromptDataset.datasetname,
        PromptDataset.datanums,
        PromptDataset.createtime,
        func.count(PromptGeneralTask.taskid).label("tasknum")
    ).outerjoin(
        PromptGeneralTask, PromptDataset.path == PromptGeneralTask.fillpath  # 修正关联条件
    ).where(
        PromptDataset.userid == user_id
    ).group_by(
        PromptDataset.datasetid,
        PromptDataset.datasetname,
        PromptDataset.datanums,
        PromptDataset.createtime
    ).order_by(PromptDataset.createtime.desc())

    result = await db.execute(stmt)
    datasets_with_tasknum = result.all()

    prompt_datasets_list = [
        PromptDatasetListItem(
            id=d.datasetid,
            name=d.datasetname,
            datanums=d.datanums,
            createtime=d.createtime,
            tasknum=d.tasknum
        )
        for d in datasets_with_tasknum
    ]

    return prompt_datasets_list

async def get_prompt_dataset_path_by_id(
    db: AsyncSession,
    dataset_id: int,
    user_id: int
) -> str:
    stmt = select(PromptDataset).where(
        PromptDataset.datasetid == dataset_id,
        PromptDataset.userid == user_id
    )
    result = await db.execute(stmt)
    dataset = result.scalar_one_or_none()
    if not dataset:
        return None
    return dataset.path


# async def delete_prompt_dataset_by_id(
#     db: AsyncSession,
#     datasetid: int,
#     user_id: int
# ) -> tuple[bool, str]:
#     stmt = select(PromptDataset).where(
#         PromptDataset.datasetid == datasetid,
#         PromptDataset.userid == user_id
#     )
#     result = await db.execute(stmt)
#     dataset = result.scalar_one_or_none()

#     if not dataset:
#         return False, "数据集不存在或无权限"

#     if dataset.tasknum > 0:
#         return False, "data cannot be deleted"

#     # 删除文件（若存在）
#     if os.path.exists(dataset.path):
#         os.remove(dataset.path)

#     await db.delete(dataset)
#     await db.commit()

#     return True, "data deleted successfully"
async def delete_prompt_dataset_by_id(
    db: AsyncSession,
    datasetid: int,
    user_id: int
) -> tuple[bool, str]:
    # 查询要删除的数据集
    stmt_dataset = select(PromptDataset).where(
        PromptDataset.datasetid == datasetid,
        PromptDataset.userid == user_id
    )
    result_dataset = await db.execute(stmt_dataset)
    dataset = result_dataset.scalar_one_or_none()

    if not dataset:
        return False, "数据集不存在或无权限"

    # 查询 PromptGeneralTask 表中 fillpath 与要删除数据集的 path 相同的记录数量
    stmt_task_count = select(func.count(PromptGeneralTask.taskid)).where(
        PromptGeneralTask.fillpath == dataset.path
    )
    result_task_count = await db.execute(stmt_task_count)
    task_count = result_task_count.scalar_one()
    print("数据集数目")
    print(task_count)


    # 如果存在关联的任务，则不允许删除
    if task_count > 0:
        return False, "data cannot be deleted"

    # 删除文件（若存在）
    if os.path.exists(dataset.path):
        os.remove(dataset.path)

    await db.delete(dataset)
    await db.commit()

    return True, "data deleted successfully"
