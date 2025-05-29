import pandas as pd
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.metric import Metric
from app.models.ragas_task import RagasGeneralTask, RagasDetailTask, RagasDatasetDetailTask
from app.models.ragas_dataset import RagasDataset
from app.schemas.ragas_task import PageMeta, RagasAddEpochRequest, RagasAddEpochResponse, RagasDatasetResultItem, RagasEpochDetailResponse, RagasEpochInfo, RagasEpochScoreOnly, RagasRenameRequest, RagasRenameResponse, RagasSingleEpochResponse, RagasTaskAllDetailResponse, RagasTaskDetailResponse, RagasTaskListItem, RagasTaskListResponse
from datetime import datetime
from typing import Any, Dict
from app.models.user import User  # 确保你导入了 User 模型
from sqlalchemy import select, func, insert, update  # 确保你导入了 insert
from typing import Optional, List  # Add this import statement

from sqlalchemy.future import select
from app.models.ragas_task import RagasGeneralTask, RagasDetailTask, RagasDatasetDetailTask
from app.models.ragas_dataset import RagasDataset
from app.schemas.ragas_task import RagasTaskCreateRequest, RagasTaskCreateResponse, RagasEpochResponse
import datetime
import random
import csv
from app.metric.evaluate import METRIC_ID_TO_CLASS, METRIC_ID_WITH_REFERENCE_WITH_CONTEXT, METRIC_ID_WITHOUT_REFERENCE_WITH_CONTEXT, METRIC_ID_WITH_REFERENCE_WITHOUT_CONTEXT, METRIC_ID_WITHOUT_REFERENCE_WITHOUT_CONTEXT
from app.metric.evaluate import evaluate_on_samples

import traceback
from fastapi import HTTPException

from sqlalchemy.orm import selectinload 

async def create_ragas_task(
    db: AsyncSession,
    data: RagasTaskCreateRequest,
    user_id: int
) -> RagasTaskCreateResponse:
    print(f"开始创建 Ragas 任务，用户 ID: {user_id}, 请求数据: {data}")

    # 检查数据集是否存在
    print(f"查询数据集，ID: {data.datasetid}")
    result = await db.execute(select(RagasDataset).where(RagasDataset.datasetid == data.datasetid))
    dataset = result.scalar_one_or_none()
    if not dataset:
        print(f"数据集未找到，ID: {data.datasetid}")
        raise ValueError("数据集未查询到")
    print(f"数据集查询成功，路径: {dataset.path}")

    now = datetime.datetime.utcnow()

    # 创建 GeneralTask
    general_task = RagasGeneralTask(
        taskname=data.taskname,
        createTime=now,
        taskepoch=1,
        metric=data.metricids,
        description=data.description,
        userid=user_id
    )
    db.add(general_task)
    await db.flush()  # 先获取 taskid
    print(f"GeneralTask 创建成功，ID: {general_task.taskid}")

    evaluation_samples: List[Dict[str, Any]] = []
    print(f"开始读取数据集文件: {dataset.path}")
    try:
        with open(dataset.path, 'r', encoding='utf-8') as csvfile:
            reader = csv.DictReader(csvfile)
            for i, row in enumerate(reader):
                sample = {
                    "input": row.get("input"),
                    "output": row.get("output"),
                    "datasetindex": i
                }
                if "reference" in row:
                    sample["reference"] = row.get("reference")
                if "chat" in row:
                    sample["chat"] = row.get("chat")
                if "contexts" in row:
                    sample["contexts"] = row.get("contexts")
                evaluation_samples.append(sample)
        print(f"成功读取数据集文件，共 {len(evaluation_samples)} 条数据")
        for sample in evaluation_samples:
            print(sample)
    except Exception as e:
        error_message = f"读取数据集文件失败: {e}"
        print(error_message)
        raise ValueError(error_message)

    if not evaluation_samples:
        error_message = f"数据集文件 {dataset.path} 中没有评估数据"
        print(error_message)
        raise ValueError(error_message)

    all_scores: Dict[int, Dict[str, float]] = {}
    print(f"开始评估指标: {data.metricids}")
    for metric_id in data.metricids:
        print(f"开始评估指标 ID: {metric_id}")
        evaluation_data_for_metric: Dict[str, List[str]] = {
            "input": [sample["input"] for sample in evaluation_samples],
            "output": [sample["output"] for sample in evaluation_samples],
        }
        if "reference" in evaluation_samples[0]:
            evaluation_data_for_metric["reference"] = [
                sample.get("reference") for sample in evaluation_samples]
        if "contexts" in evaluation_samples[0]:
            evaluation_data_for_metric["contexts"] = [
                sample.get("contexts") for sample in evaluation_samples]
        if "chat" in evaluation_samples[0]:
            evaluation_data_for_metric["chat"] = [
                 sample.get("chat") for sample in evaluation_samples]
        print(evaluation_data_for_metric)

        # 确定 task_type 和 dataset_type
        has_reference = "reference" in evaluation_data_for_metric
        has_context = "contexts" in evaluation_data_for_metric
        task_type = 1 if has_context else 0  # 假设有 context 就是 RAG
        dataset_type = 1 if has_reference else 0

        print(
            f"调用评估函数 evaluate_on_samples，指标 ID: {metric_id}, task_type: {task_type}, dataset_type: {dataset_type}, 数据量: {len(evaluation_samples)}")
        try:
            scores = await evaluate_on_samples(
                metricid=metric_id,
                task_type=task_type,
                dataset_type=dataset_type,
                data=evaluation_data_for_metric
            )
            print(f"评估完成，指标 ID: {metric_id}, 获得分数: {scores}")

            for i, score in enumerate(scores):
                dataset_index = evaluation_samples[i]["datasetindex"]
                if dataset_index not in all_scores:
                    all_scores[dataset_index] = {}
                all_scores[dataset_index][str(
                    metric_id)] = round(float(score), 4)

        except ValueError as e:
            print(f"评估指标 {metric_id} 时发生 ValueError: {e}")
        except Exception as e:
            print(f"评估指标 {metric_id} 时发生未知异常: {e}")

    # 计算每个指标的平均分
    metric_averages: Dict[str, float] = {}
    for metric_id_str in data.metricids:
        metric_id = str(metric_id_str)
        total_score = 0
        count = 0
        for dataset_index in all_scores:
            if metric_id in all_scores[dataset_index]:
                total_score += all_scores[dataset_index][metric_id]
                count += 1
        if count > 0:
            metric_averages[metric_id] = round(total_score / count, 4)
        else:
            metric_averages[metric_id] = 0.0

    print(f"每个指标的平均分: {metric_averages}")

    # 创建第 1 轮 DetailTask
    detail_task = RagasDetailTask(
        taskid=general_task.taskid,
        taskepoch=1,
        taskname=data.taskname,
        createTime=now,
        metricids=data.metricids,
        datasetid=data.datasetid,
        scores=metric_averages,
        userid=user_id
    )
    db.add(detail_task)
    print(f"DetailTask 创建成功，ID: {detail_task.taskid}")

    # 创建 DetailTask 的详细数据
    print(f"创建 RagasDatasetDetailTask 前，all_scores 的内容: {all_scores}")

    datanums = len(evaluation_samples)
    print(f"创建 RagasDatasetDetailTask 前，evaluation_samples 的长度: {datanums}")

    for sample in evaluation_samples:
        detail = RagasDatasetDetailTask(
            taskid=general_task.taskid,
            taskepoch=1,
            taskname=data.taskname,
            metricids=data.metricids,
            datasetid=data.datasetid,
            datasetindex=sample["datasetindex"],
            scores=all_scores.get(sample["datasetindex"], {}),
            userid=user_id
        )
        db.add(detail)
    print(f"创建了 {datanums} 条 RagasDatasetDetailTask")

    print("尝试提交数据库事务")
    try:
        await db.commit()
        print("数据库事务提交成功")
    except Exception as e:
        print(f"数据库事务提交失败: {e}")
        raise

    response = RagasTaskCreateResponse(
        id=general_task.taskid,
        taskname=data.taskname,
        createTime=now,
        taskepoch=1,
        metric=data.metricids,
        description=data.description,
        userId=user_id,
        epochs=[
            RagasEpochResponse(
                epochid=1,
                datasetid=data.datasetid,
                datanums=datanums,
                createTime=now,
                scores=list(metric_averages.values())
            )
        ]
    )
    print(f"Ragas 任务创建完成，返回响应: {response}")
    return response


async def get_ragas_epoch_detail(
    db: AsyncSession,
    taskid: int,
    epochid: int,
    user_id: int
) -> RagasEpochDetailResponse:
    print(f"🧪【调用】get_ragas_epoch_detail(taskid={taskid}, epochid={epochid}, user_id={user_id})")

    # 获取 RagasDetailTask
    try:
        stmt = select(RagasDetailTask).where(
            RagasDetailTask.taskid == taskid,
            RagasDetailTask.userid == user_id,
            RagasDetailTask.taskepoch == epochid
        )
        result = await db.execute(stmt)
        detail_task = result.scalar_one_or_none()
        print("✅ detail_task 查询成功:", detail_task)
        if not detail_task:
            raise ValueError("任务不存在或无权限")
    except Exception as e:
        print("❌ 获取 detail_task 失败:", traceback.format_exc())
        raise HTTPException(status_code=500, detail=f"获取任务失败: {str(e)}")

    # 获取 general_task
    try:
        stmt = select(RagasGeneralTask).where(
            RagasGeneralTask.taskid == taskid
        )
        result = await db.execute(stmt)
        general_task = result.scalar_one_or_none()
        print("✅ general_task 查询成功:", general_task)
        if not general_task:
            raise ValueError("任务总表不存在")
        print("🧾 taskname =", general_task.taskname)
    except Exception as e:
        print("❌ 获取 general_task 失败:", traceback.format_exc())
        raise HTTPException(status_code=500, detail=f"获取总任务失败: {str(e)}")

    # 获取 dataset_path
    try:
        stmt = select(RagasDataset).where(
            RagasDataset.datasetid == detail_task.datasetid
        )
        result = await db.execute(stmt)
        dataset = result.scalar_one_or_none()
        if not dataset:
            raise ValueError("数据集记录不存在")
        dataset_path = dataset.path
        print("🗂️ dataset_path =", dataset_path)
    except Exception as e:
        print("❌ 获取数据集路径失败:", traceback.format_exc())
        raise HTTPException(status_code=500, detail=f"获取数据集路径失败: {str(e)}")

    # 读取数据文件
    try:
        if dataset_path.endswith(".csv"):
            df = pd.read_csv(dataset_path)
            if 'contexts' in df.columns:
                df['contexts'] = df['contexts'].apply(
                    lambda x: str(x) if pd.isna(x) or not isinstance(x, list) else [str(i) for i in x]
                )
        elif dataset_path.endswith(".json"):
            df = pd.read_json(dataset_path)
        else:
            raise ValueError("不支持的数据格式")
        print(f"✅ 数据集读取成功，共 {len(df)} 条记录")
    except Exception as e:
        print("❌ 数据集读取失败:", traceback.format_exc())
        raise HTTPException(status_code=500, detail=f"数据集读取失败: {str(e)}")

    if df.empty:
        print("⚠️ 数据集内容为空")
        raise HTTPException(status_code=500, detail="数据集为空")

    # 获取评分信息
    try:
        stmt = select(RagasDatasetDetailTask).where(
            RagasDatasetDetailTask.taskid == taskid,
            RagasDatasetDetailTask.taskepoch == epochid,
            RagasDatasetDetailTask.userid == user_id
        ).order_by(RagasDatasetDetailTask.datasetindex)
        result = await db.execute(stmt)
        score_rows = result.scalars().all()  # ✅ 现在 row 就是 ORM 实体了
        print(f"✅ 成功获取评分记录: {len(score_rows)} 条")
    except Exception as e:
        print("❌ 获取评分记录失败:", traceback.format_exc())
        raise HTTPException(status_code=500, detail=f"获取评分失败: {str(e)}")

    # 构建返回结果
    try:
        index_to_scores = {row.datasetindex: row.scores for row in score_rows}
        # 获取指标名称映射
        stmt = select(Metric.metricid, Metric.metricname).where(
            Metric.metricid.in_(detail_task.metricids)
        )
        result = await db.execute(stmt)
        metric_id_name_map = dict(result.fetchall())
        print("✅ 指标名映射获取成功:", metric_id_name_map)


        results = []
        for idx, row in df.iterrows():
            scores = index_to_scores.get(idx, {})
            scores = {
            metric_id_name_map.get(int(metric_id), f"metric_{metric_id}"): score
            for metric_id, score in scores.items()
            }
            result_item = RagasDatasetResultItem(
                input=row.get("input", f"输入{idx}"),
                output=row.get("output", f"输出{idx}"),
                reference=row.get("reference", "*"),
                contexts=row.get("contexts", "*"),
                scores=scores
            )
            results.append(result_item)

        print(f"✅ 构建返回结果完成，共 {len(results)} 条")
    except Exception as e:
        print("❌ 构建返回结果失败:", traceback.format_exc())
        raise HTTPException(status_code=500, detail=f"构建结果失败: {str(e)}")
    

    # 返回封装结果
    try:
        stmt = select(RagasDataset.datasetname).where(RagasDataset.datasetid==detail_task.datasetid)
        result = await db.execute(stmt)
        datasetname = result.scalar_one_or_none()  # ✅ 提取真正的字符串值
        response = RagasEpochDetailResponse(
            taskname=general_task.taskname,
            epochid=epochid,
            datasetname=datasetname,
            results=results
        )
        print("✅ 返回结果封装成功")
        return response
    except Exception as e:
        print("❌ 最终封装失败:", traceback.format_exc())
        raise HTTPException(status_code=500, detail=f"封装返回结果失败: {str(e)}")


async def get_ragas_task_list(
    db: AsyncSession,
    user_id: int,
    page: int = 1,
    size: int = 10
) -> RagasTaskListResponse:
    if page < 1:
        page = 1  # 或 raise ValueError
    offset = (page - 1) * size

    # 获取总数
    total_stmt = select(func.count()).select_from(
        select(RagasGeneralTask).where(
            RagasGeneralTask.userid == user_id).subquery()
    )
    total = (await db.execute(total_stmt)).scalar()

    # 查询分页内容
    stmt = select(RagasGeneralTask).where(
        RagasGeneralTask.userid == user_id 
    ).order_by(RagasGeneralTask.createTime.desc()).offset(offset).limit(size)

    result = await db.execute(stmt)
    tasks = result.scalars().all()
    all_metric_ids = set()
    for t in tasks:
        all_metric_ids.update(t.metric)

    # 查询数据库中这些 ID 对应的名字
    stmt = select(Metric.metricid, Metric.metricname).where(Metric.metricid.in_(all_metric_ids))
    result = await db.execute(stmt)
    metric_id_to_name = dict(result.all())

    task_items = [
    RagasTaskListItem(
        id=t.taskid,
        taskname=t.taskname,
        createTime=t.createTime,
        taskepoch=t.taskepoch,
        metric=[metric_id_to_name.get(mid, f"未知指标:{mid}") for mid in t.metric],
        description=t.description,
        userId=t.userid
    )
    for t in tasks
    ]
    # print("指标名称+++++++++++++++++++++++++++++++++")
    # print(task_items)

    return RagasTaskListResponse(
        tasks=task_items,
        meta=PageMeta(
            total=total,
            totalPages=(total + size - 1) // size,
            currentPage=page,
            pageSize=size
        )
    )

async def delete_ragas_task_by_id(
    db: AsyncSession,
    taskid: int,
    user_id: int
) -> bool:
    stmt = select(RagasGeneralTask).where(
        RagasGeneralTask.taskid == taskid,
        RagasGeneralTask.userid == user_id
    )
    result = await db.execute(stmt)
    task = result.scalar_one_or_none()

    if not task:
        return False
    
    await db.delete(task)  # 触发 detail_tasks 和 dataset_detail_tasks 的级联删除
    await db.commit()
    return True

async def get_ragas_task_detail(
    db: AsyncSession,
    taskid: int,
    user_id: int,
    page: int = 1,
    size: int = 5
) -> RagasTaskDetailResponse:
    if page < 1:
        page = 1  # 或 raise ValueError
    # 获取总任务信息
    stmt = select(RagasGeneralTask).where(
        RagasGeneralTask.taskid == taskid,
        RagasGeneralTask.userid == user_id
    )
    result = await db.execute(stmt)
    task = result.scalar_one_or_none()

    if not task:
        raise ValueError("任务不存在或无权限")

    # 查询轮次总数
    count_stmt = select(func.count()).select_from(
        select(RagasDetailTask).where(
            RagasDetailTask.taskid == taskid,
            RagasDetailTask.userid == user_id
        ).subquery()
    )
    total = (await db.execute(count_stmt)).scalar()

    # 查询分页轮次详情
    offset = (page - 1) * size
    stmt_detail_tasks = select(RagasDetailTask).where(
        RagasDetailTask.taskid == taskid,
        RagasDetailTask.userid == user_id
    ).order_by(RagasDetailTask.taskepoch.asc()).offset(offset).limit(size)

    result_detail_tasks = await db.execute(stmt_detail_tasks)
    detail_tasks = result_detail_tasks.scalars().all()
    # 收集所有需要查找的数据集 ID
    dataset_ids = list(set(t.datasetid for t in detail_tasks))

    # 查询数据集名字映射 {id: name}
    stmt = select(RagasDataset.datasetid, RagasDataset.datasetname).where(RagasDataset.datasetid.in_(dataset_ids))
    result = await db.execute(stmt)
    dataset_id_to_name = dict(result.all())
    all_metric_ids = set()
    all_metric_ids.update(task.metric)

    # 查询数据库中这些 ID 对应的名字
    stmt = select(Metric.metricid, Metric.metricname).where(Metric.metricid.in_(all_metric_ids))
    result = await db.execute(stmt)
    metric_id_to_name = dict(result.all())


    epochs = []
    for t in detail_tasks:
        # 统计当前轮次的数据样本数量
        count_dataset_detail_stmt = select(func.count(RagasDatasetDetailTask.datasetindex)).where(
            RagasDatasetDetailTask.taskid == t.taskid,
            RagasDatasetDetailTask.taskepoch == t.taskepoch,
            RagasDatasetDetailTask.userid == user_id
        )
        datanums = (await db.execute(count_dataset_detail_stmt)).scalar_one_or_none() or 0
        print("✅scores")
        print(t.scores)
        print(task.metric)
        scores = [t.scores.get(str(mid), None) if isinstance(t.scores, dict) else None for mid in task.metric]
         # ✅ 打印一下
        print("✅mapped scores")
        print(scores)

        epochs.append(
            RagasEpochInfo(
                epochid=t.taskepoch,
                datasetname=dataset_id_to_name.get(t.datasetid, f"dataset_{t.datasetid}"),
                datanums=datanums,
                createTime=t.createTime,
                scores = scores
            )
        )
        
     # 查询分页内容
    
    
    
    return RagasTaskDetailResponse(
        id=task.taskid,
        taskname=task.taskname,
        createTime=task.createTime,
        taskepoch=task.taskepoch,
        metric=[metric_id_to_name.get(mid, f"未知指标:{mid}") for mid in task.metric],
        description=task.description,
        userId=task.userid,
        epochs=epochs,
        meta=PageMeta(
            total=total,
            totalPages=(total + size - 1) // size,
            currentPage=page,
            pageSize=size
        )
    )

async def get_all_ragas_task_detail(
    db: AsyncSession,
    taskid: int,
    user_id: int
) -> RagasTaskAllDetailResponse:
    # 查询任务主信息
    stmt = select(RagasGeneralTask).where(
        RagasGeneralTask.taskid == taskid,
        RagasGeneralTask.userid == user_id
    )
    result = await db.execute(stmt)
    task = result.scalar_one_or_none()
    if not task:
        raise ValueError("任务不存在或无权限")

    # 查询所有轮次详情
    stmt = select(RagasDetailTask).where(
        RagasDetailTask.taskid == taskid,
        RagasDetailTask.userid == user_id
    ).order_by(RagasDetailTask.taskepoch.asc())
    result = await db.execute(stmt)
    detail_tasks = result.scalars().all()
    
    # 收集所有需要查找的数据集 ID
    dataset_ids = list(set(t.datasetid for t in detail_tasks))

    # 查询数据集名字映射 {id: name}
    stmt = select(RagasDataset.datasetid, RagasDataset.datasetname).where(RagasDataset.datasetid.in_(dataset_ids))
    result = await db.execute(stmt)
    dataset_id_to_name = dict(result.all())
    
    all_metric_ids = set()
    all_metric_ids.update(task.metric)

    # 查询数据库中这些 ID 对应的名字
    stmt = select(Metric.metricid, Metric.metricname).where(Metric.metricid.in_(all_metric_ids))
    result = await db.execute(stmt)
    metric_id_to_name = dict(result.all())


    epochs = [
        RagasEpochScoreOnly(
            epochid=t.taskepoch,
            datasetname=dataset_id_to_name.get(t.datasetid, f"dataset_{t.datasetid}"),
            createTime=t.createTime,
            scores = [t.scores.get(str(mid), None) if isinstance(t.scores, dict) else None for mid in task.metric]
        )
        for t in detail_tasks
    ]
    print("++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++")
    print(epochs)

   
    return RagasTaskAllDetailResponse(
        id=task.taskid,
        taskname=task.taskname,
        createTime=task.createTime,
        taskepoch=task.taskepoch,
        metric=[metric_id_to_name.get(mid, f"未知指标:{mid}") for mid in task.metric],
        description=task.description,
        userId=task.userid,
        epochs=epochs
    )

async def add_new_epoch_for_ragas_task(
    db: AsyncSession,
    taskid: int,
    user_id: int,
    body: RagasAddEpochRequest
) -> RagasAddEpochResponse:
    print(f"开始为任务 ID {taskid} 添加新 epoch，用户 ID: {user_id}, 请求体: {body}")
    try:
        # 校验任务
        print(f"校验任务是否存在，ID: {taskid}, 用户 ID: {user_id}")
        stmt = select(RagasGeneralTask).where(
            RagasGeneralTask.taskid == taskid,
            RagasGeneralTask.userid == user_id
        )
        result = await db.execute(stmt)
        task = result.scalar_one_or_none()


        if not task:
            error_message = f"任务不存在或无权限，ID: {taskid}, 用户 ID: {user_id}"
            print(error_message)
            raise ValueError(error_message)
        
        task.taskname=body.taskname
        task.description=body.description

        update_stmt = update(RagasDetailTask).where(
        RagasDetailTask.taskid == taskid).values(taskname=body.taskname)

        # 执行更新操作
        await db.execute(update_stmt)
        await db.commit()# 提交修改到数据库

        # 校验数据集
        print(f"校验数据集是否存在，ID: {body.datasetid}")
        stmt = select(RagasDataset).where(
            RagasDataset.datasetid == body.datasetid)
        result = await db.execute(stmt)
        dataset = result.scalar_one_or_none()
        if not dataset:
            error_message = f"数据集未查询到，ID: {body.datasetid}"
            print(error_message)
            raise ValueError(error_message)
        print(f"数据集校验成功，路径: {dataset.path}")

        # 计算下一个 epoch id
        result = await db.execute(
            select(func.max(RagasDetailTask.taskepoch)).where(
                RagasDetailTask.taskid == taskid,
                RagasDetailTask.userid == user_id
            )
        )

        max_epoch = result.scalar_one_or_none() or 0
        next_epoch = max_epoch + 1
        now = datetime.datetime.utcnow()
        print(f"下一个 Epoch ID 将是: {next_epoch}")

        evaluation_samples = []
        print(f"开始读取数据集文件: {dataset.path}")
        try:
            with open(dataset.path, 'r', encoding='utf-8') as csvfile:
                reader = csv.DictReader(csvfile)
                for i, row in enumerate(reader):
                    evaluation_samples.append({
                        "question": row.get("input"),
                        "answer": row.get("output"),
                        "reference": row.get("reference"),
                        "chat" :row.get("chat"),
                        "contexts": row.get("contexts"),  # 确保读取了 contexts
                        "datasetindex": i
                    })
            print(f"成功读取数据集文件，共 {len(evaluation_samples)} 条数据")
        except Exception as e:
            error_message = f"读取数据集文件失败: {e}"
            print(error_message)
            raise ValueError(error_message)

        if not evaluation_samples:
            error_message = f"数据集文件 {dataset.path} 中没有评估数据"
            print(error_message)
            raise ValueError(error_message)

        all_scores = {}
        print(f"开始评估指标: {task.metric}")
        for metric_id in task.metric:
            print(f"开始使用新的 evaluate_on_samples 评估指标 ID: {metric_id}")
            try:
                # 确定 task_type 和 dataset_type
                has_reference = any(sample.get("reference")
                                    is not None for sample in evaluation_samples)
                has_context = any(sample.get("contexts")
                                  is not None for sample in evaluation_samples)

                task_type = 0 if has_context else 1
                dataset_type = 1 if has_reference else 0

                # 准备传递给 evaluate_on_samples 的数据
                evaluation_data_for_metric: Dict[str, List[str]] = {
                    "input": [sample["question"] for sample in evaluation_samples],
                    "output": [sample["answer"] for sample in evaluation_samples],
                }
                if has_reference:
                    evaluation_data_for_metric["reference"] = [
                        sample["reference"] for sample in evaluation_samples]
                if has_context:
                    evaluation_data_for_metric["contexts"] = [
                        sample["contexts"] for sample in evaluation_samples]
                if "chat" in evaluation_samples[0]:
                    evaluation_data_for_metric["chat"] = [
                        sample.get("chat") for sample in evaluation_samples]

                # 确定 task_type 和 dataset_type
                has_reference = "reference" in evaluation_data_for_metric
                has_context = "contexts" in evaluation_data_for_metric
                task_type = 1 if has_context else 0  # 假设有 context 就是 RAG
                dataset_type = 1 if has_reference else 0

                scores = await evaluate_on_samples(
                    metricid=metric_id,
                    task_type=task_type,
                    dataset_type=dataset_type,
                    data=evaluation_data_for_metric
                )
                print(
                    f"使用 evaluate_on_samples 完成评估，指标 ID: {metric_id}, 获得 {len(scores)} 个分数")

                for i, score in enumerate(scores):
                    dataset_index = evaluation_samples[i]["datasetindex"]
                    if dataset_index not in all_scores:
                        all_scores[dataset_index] = {}
                    all_scores[dataset_index][str(metric_id)] = round(score, 4)

            except Exception as e:
                print(f"评估指标 {metric_id} 时发生异常: {e}")

        # 计算每个指标的平均分
        metric_averages: Dict[str, float] = {}
        for metric_id_str in task.metric:
            metric_id = str(metric_id_str)
            total_score = 0
            count = 0
            for dataset_index in all_scores:
                if metric_id in all_scores[dataset_index]:
                    total_score += all_scores[dataset_index][metric_id]
                    count += 1
            if count > 0:
                metric_averages[metric_id] = round(total_score / count, 4)
            else:
                metric_averages[metric_id] = 0.0

        print(f"每个指标的平均分: {metric_averages}")
        datanums = len(evaluation_samples)

        # 插入 detail task
        detail = RagasDetailTask(
            taskid=task.taskid,
            taskepoch=next_epoch,
            taskname=body.taskname,
            createTime=now,
            metricids=task.metric,
            datasetid=body.datasetid,
            scores=metric_averages,
            userid=user_id
        )
        db.add(detail)
        print(f"创建 RagasDetailTask，任务 ID: {task.taskid}, Epoch: {next_epoch}")

        for i in range(datanums):
            db.add(RagasDatasetDetailTask(
                taskid=task.taskid,
                taskepoch=next_epoch,
                taskname=body.taskname,
                metricids=task.metric,
                datasetid=body.datasetid,
                datasetindex=i,
                scores=all_scores.get(i, {}),
                userid=user_id
            ))
        print(
            f"创建了 {datanums} 条 RagasDatasetDetailTask，任务 ID: {task.taskid}, Epoch: {next_epoch}")

        # 更新主任务轮数
        task.taskepoch += 1
        print(f"更新任务 ID {task.taskid} 的 epoch 计数为: {task.taskepoch}")
        await db.commit()
        print(f"成功提交数据库事务，任务 ID: {task.taskid}, Epoch: {next_epoch}")
        all_metric_ids = set()
        all_metric_ids.update(task.metric)

        # 查询数据库中这些 ID 对应的名字
        stmt = select(Metric.metricid, Metric.metricname).where(Metric.metricid.in_(all_metric_ids))
        result = await db.execute(stmt)
        metric_id_to_name = dict(result.all())

        # 查询数据集名字
        stmt = select(RagasDataset.datasetname).where(RagasDataset.datasetid==detail.datasetid)
        result = await db.execute(stmt)
        datasetname = result.scalar_one_or_none()  # 提取真正的字符串值

        return RagasAddEpochResponse(
            id=task.taskid,
            taskname=task.taskname,
            createTime=task.createTime,
            taskepoch=task.taskepoch,
            metric=[metric_id_to_name.get(mid, f"未知指标:{mid}") for mid in task.metric],
            description=task.description,
            userId=task.userid,
            epochs=RagasSingleEpochResponse(
                epochid=next_epoch,
                datasetname=datasetname,
                datanums=datanums,
                createTime=now,
                scores=list(metric_averages.values())
            )
        )
    except ValueError as e:
        error_message = f"add_new_epoch_for_ragas_task 抛出 ValueError: {e}"
        print(error_message)
        raise
    except Exception as e:
        error_message = f"add_new_epoch_for_ragas_task 抛出 Exception: {e}"
        print(f"发生未知异常: {error_message}")
        raise

async def get_available_datasets_for_new_epoch_by_taskid(
    db: AsyncSession,
    taskid: int,
    user_id: int,
):
    try:
        print(f"[INFO] 查询可用数据集：taskid={taskid}, user_id={user_id}")

        # 使用 selectinload 提前加载 dataset 关系，防止懒加载出错
        stmt = select(RagasDatasetDetailTask).options(
            selectinload(RagasDatasetDetailTask.dataset)
        ).where(
            RagasDatasetDetailTask.taskid == taskid,
            RagasDatasetDetailTask.taskepoch == 1
        )
        result = await db.execute(stmt)
        first_round_detail = result.scalars().first()

        if not first_round_detail:
            print(f"[WARN] 未找到 taskid={taskid} 的第一轮 RagasDatasetDetailTask")
            raise HTTPException(status_code=404, detail="file not found")

        dataset_type = first_round_detail.dataset.type  # 现在可以安全访问
        
        # 查询当前用户的所有匹配类型的数据集，一开始是1就必须是1，一开始是0可以是1
        stmt = select(RagasDataset).where(
            RagasDataset.userid == user_id,
            RagasDataset.type >= dataset_type
        )
        result = await db.execute(stmt)
        datasets = result.scalars().all()

        print(f"[INFO] 查询到符合条件的数据集数量: {len(datasets)}")

        data = [
            {
                "id": ds.datasetid,
                "name": ds.datasetname,
                "type": "with reference" if ds.type == 1 else "without reference"
            }
            for ds in datasets
        ]
        print("[INFO] 可用数据集列表:")
        for d in data:
            print(f"  - id={d['id']}, name={d['name']}, type={d['type']}")

        return data

    except HTTPException as http_exc:
        print(f"[HTTPException] {http_exc.detail}")
        raise
    except Exception as e:
        print(f"[ERROR] 查询可用数据集失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"服务器内部错误: {str(e)}")

async def rename_for_ragas_task(
    db: AsyncSession,
    taskid: int,
    user_id: int,
    body: RagasRenameRequest
) -> RagasRenameResponse:
    print(f"开始为任务 ID {taskid} 修改任务名称和描述，用户 ID: {user_id}, 请求体: {body}")

    try:
        # 校验任务
        print(f"校验任务是否存在，ID: {taskid}, 用户 ID: {user_id}")
        stmt = select(RagasGeneralTask).where(
            RagasGeneralTask.taskid == taskid,
            RagasGeneralTask.userid == user_id
        )
        print(f"执行 SQL 查询: {stmt}")
        result = await db.execute(stmt)
        task = result.scalar_one_or_none()

        if not task:
            error_message = f"任务不存在或无权限，ID: {taskid}, 用户 ID: {user_id}"
            print(error_message)
            raise ValueError(error_message)
        
        print(f"任务 {taskid} 找到，准备更新任务名称和描述")
        task.taskname = body.taskname
        task.description = body.description

        # 更新 RagasDetailTask 中的 taskname
        update_stmt = update(RagasDetailTask).where(
            RagasDetailTask.taskid == taskid).values(taskname=body.taskname)
        
        print(f"执行更新 RagasDetailTask 语句: {update_stmt}")
        await db.execute(update_stmt)
        
        # 提交更改
        await db.commit()
        print(f"任务 {taskid} 更新成功，提交到数据库")

        # 查询所有与任务相关的 metric 信息
        all_metric_ids = set(task.metric)
        print(f"查询相关的指标 ID: {all_metric_ids}")
        
        stmt = select(Metric.metricid, Metric.metricname).where(Metric.metricid.in_(all_metric_ids))
        print(f"执行 SQL 查询: {stmt}")
        result = await db.execute(stmt)
        metric_id_to_name = dict(result.all())
        print(f"查询到的指标名称映射: {metric_id_to_name}")

        # 返回修改后的任务信息
        return RagasRenameResponse(
            id=task.taskid,
            taskname=task.taskname,
            createTime=task.createTime,
            taskepoch=task.taskepoch,
            metric=[metric_id_to_name.get(mid, f"未知指标:{mid}") for mid in task.metric],
            description=task.description,
            userId=task.userid
        )

    except ValueError as e:
        error_message = f"rename_for_ragas_task 抛出 ValueError: {e}"
        print(error_message)
        raise
    except Exception as e:
        error_message = f"rename_for_ragas_task 抛出 Exception: {e}"
        print(f"发生未知异常: {error_message}")
        raise



async def get_ragas_general_task_by_id(db: AsyncSession, taskid: int, user_id: int) -> RagasGeneralTask | None:
    stmt = select(RagasGeneralTask).where(
        RagasGeneralTask.taskid == taskid,
        RagasGeneralTask.userid == user_id
    )
    result = await db.execute(stmt)
    return result.scalar_one_or_none()

async def update_ragas_general_task(db: AsyncSession, task: RagasGeneralTask, taskname: str, description: str) -> RagasGeneralTask:
    task.taskname = taskname
    task.description = description
    await db.commit()
    await db.refresh(task)
    return task

