from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import delete
from app.models.metric import Metric
from app.models.prompt_dataset import PromptDataset
from app.models.prompt_task import PromptGeneralTask
from app.models.ragas_dataset import RagasDataset
from app.metric import METRIC_ID_WITH_REFERENCE_WITH_CONTEXT,METRIC_ID_WITHOUT_REFERENCE_WITH_CONTEXT,METRIC_ID_WITHOUT_REFERENCE_WITHOUT_CONTEXT
from app.models.ragas_task import RagasGeneralTask
# 查询系统指标
async def get_all_system_metrics(db: AsyncSession):
    stmt = select(Metric).where(Metric.systype == 0)
    result = await db.execute(stmt)
    return result.scalars().all()

# 0:无参考文本，1:有参考文本
# 根据 datasetid 查询系统 ragas 指标（考虑 type 和 dataset.type）
async def get_system_ragas_metrics_by_datasetid(db: AsyncSession, datasetid: int):
    dataset = await db.get(RagasDataset, datasetid)
    if not dataset:
        return None

    if dataset.type == 0:
        allowed_ids = METRIC_ID_WITHOUT_REFERENCE_WITH_CONTEXT.keys()
    else:
        allowed_ids = METRIC_ID_WITH_REFERENCE_WITH_CONTEXT.keys()

    stmt = select(Metric).where(
        Metric.systype == 0,
        Metric.metricid.in_(allowed_ids)
    )
    result = await db.execute(stmt)
    return result.scalars().all()

# prompt 模板评估：根据 prompt dataset 判断指标
async def get_system_prompt_metrics_in_db(db: AsyncSession):
    allowed_ids = METRIC_ID_WITHOUT_REFERENCE_WITHOUT_CONTEXT.keys()
    print(f"✅ allowed_ids: {list(allowed_ids)}")  # 打印允许的指标 ID

    stmt = select(Metric).where(
        Metric.systype == 0,
        Metric.metricid.in_(allowed_ids),
    )
    print("✅ 构造的查询语句:", stmt)

    result = await db.execute(stmt)
    all_metrics = result.scalars().all()

    print("✅ 查询结果数量:", len(all_metrics))
    for m in all_metrics:
        print(f"📌 MetricID: {m.metricid}, Name: {m.metricname}")

    return all_metrics


# 删除自定义指标
async def delete_user_metric_if_unused(db: AsyncSession, metricid: int, user_id: int):
    stmt = select(Metric).where(
        Metric.metricid == metricid,
        Metric.userid == user_id,
        Metric.systype == 1
    )
    result = await db.execute(stmt)
    metric = result.scalar_one_or_none()
    if not metric:
        return False
    if metric.type==0:#ragas
        # 检查 RagasGeneralTask 表的 metric 列中是否包含该 metricid
        task_check_stmt = select(func.count(RagasGeneralTask.taskid)).where(
            RagasGeneralTask.metric.contains([metricid])  # 检查是否包含该 metricid
        )
        task_check_result = await db.execute(task_check_stmt)
        task_count = task_check_result.scalar() or 0

        # 如果该指标被使用，则返回 False，不删除
        if task_count > 0:
            return False

    await db.delete(metric)
    await db.commit()
    return True

# 获取当前用户的 prompt 自定义指标（分页）
async def get_user_prompt_metrics(db: AsyncSession, user_id: int, offset: int, limit: int):
    # 获取指标数据
    stmt = select(Metric).where(
        Metric.userid == user_id,
        Metric.type == 1,
        Metric.systype == 1
    ).offset(offset).limit(limit)
    result = await db.execute(stmt)
    metrics = result.scalars().all()

    # 获取每个指标在 PromptGeneralTask 中使用的任务数量
    for metric in metrics:
        # 计算使用该 metric 的任务数量
        task_count_stmt = select(func.count(PromptGeneralTask.taskid)).where(
            PromptGeneralTask.metricid == metric.metricid
        )
        task_count_result = await db.execute(task_count_stmt)
        task_count = task_count_result.scalar()
        task_count = task_count if task_count is not None else 0  # Ensure task_count is never None

        metric.numtasks = task_count  # 将任务数量作为指标的一个属性
        print(task_count)

    return metrics



# 获取当前用户的所有 prompt 自定义指标（不分页）
async def get_user_prompt_metrics_all(db: AsyncSession, user_id: int):
    stmt = select(Metric).where(
        Metric.userid == user_id,
        Metric.type == 1,
        Metric.systype == 1
    )
    result = await db.execute(stmt)
    metrics = result.scalars().all()

    # 获取每个指标在 PromptGeneralTask 中使用的任务数量
    for metric in metrics:
        # 计算使用该 metric 的任务数量
        task_count_stmt = select(func.count(PromptGeneralTask.taskid)).where(
            PromptGeneralTask.metricid == metric.metricid
        )
        task_count_result = await db.execute(task_count_stmt)
        task_count = task_count_result.scalar()
        task_count = task_count if task_count is not None else 0  # Ensure task_count is never None

        metric.numtasks = task_count  # 将任务数量作为指标的一个属性
        print(task_count)

    return metrics



# 获取当前用户的 ragas 自定义指标（分页）
from sqlalchemy import func

async def get_user_ragas_metrics(db: AsyncSession, user_id: int, offset: int, limit: int):
    # 获取指标数据
    stmt = select(Metric).where(
        Metric.userid == user_id,
        Metric.type == 0,
        Metric.systype == 1
    ).offset(offset).limit(limit)
    result = await db.execute(stmt)
    metrics = result.scalars().all()

    # 获取每个指标在 RagasGeneralTask 中使用的任务数量
    for metric in metrics:
        # 计算使用该 metric 的任务数量
        task_count_stmt = select(func.count(RagasGeneralTask.taskid)).where(
            RagasGeneralTask.metric.contains([metric.metricid])  # Use .any() to check if the metricid is in the list
        )
        task_count_result = await db.execute(task_count_stmt)
        task_count = task_count_result.scalar()
        task_count = task_count if task_count is not None else 0  # Ensure task_count is never None

        metric.numtasks = task_count  # 将任务数量作为指标的一个属性
        print(task_count)

    return metrics



# 获取当前用户的 ragas 自定义指标（不分页）
async def get_user_ragas_metrics_all(db: AsyncSession, user_id: int):
    stmt = select(Metric).where(
        Metric.userid == user_id,
        Metric.type == 0,
        Metric.systype == 1
    )
    result = await db.execute(stmt)
    metrics = result.scalars().all()

    # 获取每个指标在 RagasGeneralTask 中使用的任务数量
    for metric in metrics:
        # 计算使用该 metric 的任务数量
        task_count_stmt = select(func.count(RagasGeneralTask.taskid)).where(
            RagasGeneralTask.metric.contains([metric.metricid])   # Use .any() to check if the metricid is in the list
        )
        task_count_result = await db.execute(task_count_stmt)
        task_count = task_count_result.scalar()
        task_count = task_count if task_count is not None else 0  # Ensure task_count is never None

        metric.numtasks = task_count  # 将任务数量作为指标的一个属性
        print(task_count)

    return metrics


# 创建自定义 Prompt 指标
async def create_user_defined_prompt_metric(db: AsyncSession, user_id: int, data):
    # 名称冲突检查
    stmt = select(Metric).where(
        Metric.metricname == data.metricname,
        Metric.userid.in_([-1, user_id])
    )
    result = await db.execute(stmt)
    exists = result.scalar_one_or_none()
    if exists:
        return None

    metric = Metric(
        metricname=data.metricname,
        description=data.metricdescription,
        user_defined_type=data.user_defined_type,
        type=1,
        systype=1,
        userid=user_id,
        definition=data.definition,
        score1_description=data.score1_description,
        score2_description=data.score2_description,
        score3_description=data.score3_description,
        score4_description=data.score4_description,
        score5_description=data.score5_description,
    )
    db.add(metric)
    await db.commit()
    await db.refresh(metric)
    return metric

# 创建自定义 Ragas 指标（新增）
async def create_user_defined_ragas_metric(db: AsyncSession, user_id: int, data):
    stmt = select(Metric).where(
        Metric.metricname == data.metricname,
        Metric.userid.in_([-1, user_id])
    )
    result = await db.execute(stmt)
    exists = result.scalar_one_or_none()
    if exists:
        return None

    metric = Metric(
        metricname=data.metricname,
        description=data.metricdescription,
        user_defined_type=data.user_defined_type,
        type=0,
        systype=1,
        userid=user_id,
        definition=data.definition,
        score1_description=data.score1_description,
        score2_description=data.score2_description,
        score3_description=data.score3_description,
        score4_description=data.score4_description,
        score5_description=data.score5_description,

    )
    db.add(metric)
    await db.commit()
    await db.refresh(metric)
    return metric