from datetime import datetime
import math
from fastapi import HTTPException
from sqlalchemy.future import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.metric.evaluate import evaluate_prompt_template_auto_fill, evaluate_prompt_template_with_dataset
from app.models.prompt_dataset import PromptDataset
from app.models.prompt_task import PromptGeneralTask,PromptDetailTask
from app.models.metric import Metric
from app.models.prompt_template import PromptTemplate
from app.schemas.prompt_task import PromptDetailTaskItem, PromptDetailTaskNewRequest, PromptDetailTaskNewResponse, PromptGeneralTaskCreateRequest, PromptGeneralTaskCreateResponse, RenameRequest, RenameResponse
from sqlalchemy.orm import selectinload
from app.schemas.prompt_task import PromptGeneralTaskListItem
import random  # 模拟分数
from app.metric.optimize import optimize_basic, optimize_grade


async def get_prompt_task_by_name(db: AsyncSession, name: str, user_id: int):
    stmt = select(PromptGeneralTask).where(
        PromptGeneralTask.taskname == name,
        PromptGeneralTask.userid == user_id
    )
    result = await db.execute(stmt)
    return result.scalar_one_or_none()

async def create_prompt_general_task(
    db: AsyncSession,
    data:PromptGeneralTaskCreateRequest,
    user_id: int
) -> PromptGeneralTaskCreateResponse:  #添加返回类型注解
    fillpath=f""#自动填充无路径
    if data.filltype == 1:#手动
        stmt = select(PromptDataset.path).where(PromptDataset.datasetid == data.datasetid)
        result = await db.execute(stmt)
        fillpath = result.scalar_one_or_none()
        if fillpath is None:
            raise HTTPException(status_code=404, detail=f"数据集 ID {data.datasetid} 不存在")

    task = PromptGeneralTask(
        taskname=data.taskname,
        promptid=data.promptid,
        metricid=data.metricid,
        userid=user_id,
        fillnums=data.fillnums,
        filltype="auto" if data.filltype == 0 else "manual",
        fillpath=fillpath,
        totalepoch=1
    )

    db.add(task)
    await db.commit()
    await db.refresh(task)

    prompt = await db.get(PromptTemplate, data.promptid)
    metric = await db.get(Metric, data.metricid)

    score= 0.0
    if data.filltype==1:
        #手动填充
        score,_ = await evaluate_prompt_template_with_dataset(metric.metricid,task.fillpath,prompt.promptcontent)
        print(f"🧠 {score}")
    else:
        #自动填充
        score,_ = await evaluate_prompt_template_auto_fill(metric.metricid,prompt.promptcontent)
    if math.isnan(score):
        score = 0.0
    
    detail = PromptDetailTask(
        taskid=task.taskid,
        taskepoch=1,
        userid=user_id,
        type=0,
        promptcontent=prompt.promptcontent,
        optimizereason="",
        metricid=task.metricid,
        score=score
        )

    db.add(detail)
    await db.commit()
    await db.refresh(detail)

    return PromptGeneralTaskCreateResponse(  #直接返回模型实例
        taskid=task.taskid,
        taskname=task.taskname,
        createTime=task.createtime,
        taskepoch=task.totalepoch,
        metricname=metric.metricname if metric else "unknown",
        promptname=prompt.promptname if prompt else "unknown"
    )

async def get_prompt_task_list_by_user(
    db: AsyncSession,
    user_id: int,
    offset: int = 0,
    limit: int = 20
) -> list[PromptGeneralTaskListItem]:
    stmt = (
        select(PromptGeneralTask)
        .where(PromptGeneralTask.userid == user_id)
        .options(selectinload(PromptGeneralTask.metric), selectinload(PromptGeneralTask.prompt))
        .order_by(PromptGeneralTask.createtime.desc())
        .offset(offset)
        .limit(limit)
    )
    result = await db.execute(stmt)
    tasks = result.scalars().all()

    # 封装为响应模型列表
    return [
        PromptGeneralTaskListItem(
            taskid=t.taskid,
            taskname=t.taskname,
            createTime=t.createtime,
            taskepoch=t.totalepoch,
            metricname=t.metric.metricname if t.metric else "unknown",
            promptname=t.prompt.promptname if t.prompt else "unknown"
        )
        for t in tasks
    ]

async def delete_prompt_task_by_id(db: AsyncSession, taskid: int, user_id: int) -> bool:
    # 查找主任务
    stmt = select(PromptGeneralTask).where(
        PromptGeneralTask.taskid == taskid,
        PromptGeneralTask.userid == user_id
    )
    result = await db.execute(stmt)
    task = result.scalar_one_or_none()

    if not task:
        return False
    
    # 删除所有 detail task（如果有外键约束未启用级联删除）
    await db.execute(
        PromptDetailTask.__table__.delete().where(
            PromptDetailTask.taskid == taskid,
            PromptDetailTask.userid == user_id
        )
    )

    await db.delete(task)
    await db.commit()
    return True


async def get_task_detail_by_taskid(db: AsyncSession, taskid: int, user_id: int) -> list[PromptDetailTaskItem]:
    stmt = (
        select(PromptDetailTask)
        .where(
            PromptDetailTask.taskid == taskid,
            PromptDetailTask.userid == user_id
        )
        .order_by(PromptDetailTask.taskepoch.asc())
    )
    result = await db.execute(stmt)
    details = result.scalars().all()

    metric_ids = list(set(t.metricid for t in details if t.metricid is not None))
    if metric_ids:
        stmt_metric = select(Metric.metricid, Metric.metricname).where(Metric.metricid.in_(metric_ids))
        result_metric = await db.execute(stmt_metric)
        metric_id_to_name = dict(result_metric.fetchall())
    else:
        metric_id_to_name = {}



    return [
        PromptDetailTaskItem(
            taskid=t.taskid,
            taskepoch=t.taskepoch,
            createTime=t.createtime,
            type="evaluate" if t.type == 0 else "optimize",
            promptcontent=t.promptcontent,
            optimizereason=t.optimizereason or "",
            metricname=metric_id_to_name.get(t.metricid, f"未知指标:{t.metricid}"),
            score=t.score
        )
        for t in details
    ]


#TODO:计算评估分数
async def create_prompt_detail_task(
    db: AsyncSession,
    taskid: int,
    user_id: int,
    request: PromptDetailTaskNewRequest
) -> PromptDetailTaskNewResponse:

    # 获取总任务（用于确定 metricid, filltype, datasetpath）
    stmt = select(PromptGeneralTask).where(
        PromptGeneralTask.taskid == taskid,
        PromptGeneralTask.userid == user_id
    )
    result = await db.execute(stmt)
    general_task = result.scalar_one_or_none()

    if not general_task:
        print("General Task 查询失败：无权限或不存在")
        raise ValueError("任务不存在或无权限")

    print(f"获取 General Task 成功: metricid={general_task.metricid}, filltype={general_task.filltype}, fillpath={general_task.fillpath}")

    # 获取当前轮次最大值，确定下一个 epoch
    current_max_stmt = select(PromptDetailTask).where(
        PromptDetailTask.taskid == taskid,
        PromptDetailTask.userid == user_id
    ).order_by(PromptDetailTask.taskepoch.desc()).limit(1)

    result = await db.execute(current_max_stmt)
    nearest_detail_task=result.scalar_one_or_none() 
    current_max = nearest_detail_task.taskepoch
    next_epoch = current_max + 1

    print(f"当前最大轮次为 {current_max}，即将创建第 {next_epoch} 轮")
    
    optimizereason = ""
    score=0
    promptcontent = request.promptcontent
    filltype = general_task.filltype
    datasetpath = general_task.fillpath
    metricid=general_task.metricid
    if request.type=="optimize":
        # 获取原始 prompt content
        promptcontent=nearest_detail_task.promptcontent
        print(f"🧠 开始优化内容: filltype={filltype}, fillnum={general_task.fillnums}, prompt原始内容长度={len(promptcontent) if promptcontent else 0}")
        optimized_content, optimize_aspects ,score = await optimize_grade(
            metricid,promptcontent, filltype, general_task.fillnums, datasetpath
        )
        optimizereason = optimize_aspects
        promptcontent = optimized_content
        print(f"优化完成，优化方面：{optimize_aspects}")

    elif request.type=="evaluate":
        if filltype==1:
            #手动填充
            score,_ = await evaluate_prompt_template_with_dataset(metricid,datasetpath,promptcontent)
        else:
            #自动填充
            score,_ = await evaluate_prompt_template_auto_fill(metricid,promptcontent)

    else:
        raise ValueError("任务类型出错")

    # 插入记录
    detail = PromptDetailTask(
        taskid=taskid,
        taskepoch=next_epoch,
        userid=user_id,
        type=0 if request.type == "evaluate" else 1,
        promptcontent=promptcontent,
        optimizereason=optimizereason,
        metricid=general_task.metricid,
        score=score
        )

    db.add(detail)
    await db.commit()
    await db.refresh(detail)
    metric = await db.get(Metric, detail.metricid)

    print(f"子任务记录插入成功: taskepoch={detail.taskepoch}, type={detail.type}, score={detail.score}")

    return PromptDetailTaskNewResponse(
        taskid=detail.taskid,
        taskepoch=detail.taskepoch,
        createTime=detail.createtime,
        type=request.type,
        promptcontent=detail.promptcontent,
        optimizereason=detail.optimizereason,
        metricname=metric.metricname,
        score=detail.score
    )


async def rename_prompt_task_by_id (db: AsyncSession, taskid: int, user_id: int,body:RenameRequest) ->RenameResponse:
    stmt = select(PromptGeneralTask).where(
        PromptGeneralTask.taskid == taskid,
        PromptGeneralTask.userid == user_id
    )
    result = await db.execute(stmt)
    general_task = result.scalar_one_or_none()
    general_task.taskname=body.taskname
    await db.commit()

    return RenameResponse(id=general_task.taskid,taskname=general_task.taskname)




# import asyncio

# async def create_prompt_general_task(
#     db: AsyncSession,
#     data: PromptGeneralTaskCreateRequest,
#     user_id: int
# ) -> PromptGeneralTaskCreateResponse:
#     fillpath = ""

#     if data.filltype == 1:  # 手动填充
#         stmt = select(PromptDataset.path).where(PromptDataset.datasetid == data.datasetid)
#         result = await db.execute(stmt)
#         fillpath = result.scalar_one_or_none()
#         if fillpath is None:
#             raise HTTPException(status_code=404, detail=f"数据集 ID {data.datasetid} 不存在")

#     # 创建任务并先提交占位符任务
#     task = PromptGeneralTask(
#         taskname=data.taskname,
#         promptid=data.promptid,
#         metricid=data.metricid,
#         userid=user_id,
#         fillnums=data.fillnums,
#         filltype="auto" if data.filltype == 0 else "manual",
#         fillpath=fillpath,
#         totalepoch=1,
#         status="processing"  # 新增字段，用于表示任务正在进行中
#     )
#     db.add(task)
#     await db.commit()
#     await db.refresh(task)

#     # 创建占位符的 PromptDetailTask 任务，并设置状态为“processing”
#     detail_task = PromptDetailTask(
#         taskid=task.taskid,
#         taskepoch=1,
#         userid=user_id,
#         type=0,  # 0 for evaluate
#         promptcontent="",
#         optimizereason="",
#         metricid=task.metricid,
#         score=None,
#         status="processing"  # 设置状态为处理中
#     )
#     db.add(detail_task)
#     await db.commit()
#     await db.refresh(detail_task)

#     # 立即返回一个“正在计算中”的响应
#     prompt = await db.get(PromptTemplate, data.promptid)
#     metric = await db.get(Metric, data.metricid)
#     response = PromptGeneralTaskCreateResponse(
#         taskid=task.taskid,
#         taskname=task.taskname,
#         createTime=task.createtime,
#         taskepoch=task.totalepoch,
#         metricname=metric.metricname if metric else "unknown",
#         promptname=prompt.promptname if prompt else "unknown",
#         status=task.status  # 返回当前状态
#     )

#     # 异步计算任务
#     asyncio.create_task(process_task(db, task, data, user_id, prompt, metric, detail_task))

#     return response

# # 新的异步任务处理函数
# async def process_task(
#     db: AsyncSession,
#     task: PromptGeneralTask,
#     data: PromptGeneralTaskCreateRequest,
#     user_id: int,
#     prompt: PromptTemplate,
#     metric: Metric,
#     detail_task: PromptDetailTask
# ):
#     try:
#         score = 0.0
#         if data.filltype == 1:
#             # 手动填充
#             score, _ = await evaluate_prompt_template_with_dataset(metric.metricid, task.fillpath, prompt.promptcontent)
#         else:
#             # 自动填充
#             score, _ = await evaluate_prompt_template_auto_fill(metric.metricid, prompt.promptcontent)

#         # 更新任务和详细任务
#         task.status = "completed"  # 更新状态为已完成
#         db.add(task)
#         await db.commit()

#         detail_task.status = "completed"  # 更新 detail_task 状态为完成
#         detail_task.score = score  # 设置计算结果
#         db.add(detail_task)
#         await db.commit()
#         await db.refresh(detail_task)

#     except Exception as e:
#         # 如果计算失败，撤销任务
#         task.status = "failed"
#         detail_task.status = "failed"
#         db.add(task)
#         db.add(detail_task)
#         await db.commit()
#         raise HTTPException(status_code=500, detail=f"任务失败: {str(e)}")
