# from fastapi import APIRouter, Depends, HTTPException, status, Query, Path, Body
# import random
# import json
# import csv
# from sqlalchemy import select, insert, update, delete  # 导入 insert 和 update
# from sqlalchemy import func  # 并且没有重复的导入
# from sqlalchemy.orm import joinedload
# from sqlalchemy.ext.asyncio import AsyncSession

# from typing import List, Optional, Dict
# from jose import jwt
# # Import JWTError and ExpiredSignatureError
# from jose.exceptions import JWTError, ExpiredSignatureError
# from app.db.database import SessionLocal, engine  # 导入 SessionLocal 和 engine
# from app.schemas.ragas_task import RagasTaskCreate, RagasTaskSimpleResponse, ErrorResponse, RagasTaskResponse, RagasEpochScore, RagasTaskItem, RagasTaskListResponse, RagasEpochDetailsResponse, RagasEpochDetailsResult, RagasTaskResponse, RagasEpochInfo, ErrorResponse
# from app.db import ragas_task as db_ragas_task
# from app.db import ragas_dataset as db_ragas_dataset
# from app.models.ragas_dataset import RagasDataset
# from app.models.ragas_task import RagasGeneralTask, RagasDetailTask, RagasDatasetDetailTask
# from app.schemas.ragas_task import RagasAllTaskResponse, RagasAllEpochInfo  # 导入模型
# from app.schemas.ragas_task import RagasNewEpochRequest, RagasNewEpochResponse, RagasNewEpochResponseData, RagasNewEpochResponseEpoch, ErrorResponse
# from app.schemas.ragas_task import GetEpochDetailsResponse, RagasEpochDetailsData, RagasResult, RagasScores
# from app.models.user import User
# from datetime import datetime
# from app.auth.jwt import create_access_token, decode_access_token  # 导入 jwt 相关函数
# from fastapi import Header

# # from langchain_community.chat_models import ChatZhipuAI
# # from langchain_community.embeddings import HuggingFaceBgeEmbeddings
# # from ragas.llms import LangchainLLMWrapper
# # from ragas.embeddings import LangchainEmbeddingsWrapper

# router = APIRouter()

# async def get_db() -> AsyncSession:
#     async with SessionLocal() as session:
#         try:
#             yield session
#             await session.commit()
#         except Exception as e:
#             await session.rollback()
#             raise
#         finally:
#             await session.close()

# async def get_current_user(
#     db: AsyncSession = Depends(get_db),
#     authorization: Optional[str] = Header(None),
# ) -> User:
#     credentials_exception = HTTPException(
#         status_code=status.HTTP_401_UNAUTHORIZED,
#         detail="Could not validate credentials",
#         headers={"WWW-Authenticate": "Bearer"},
#     )
#     if authorization is None or not authorization.startswith("Bearer "):
#         raise credentials_exception
#     token = authorization.split("Bearer ")[1]
#     try:
#         payload = decode_access_token(token)
#         username: str = payload.get("sub")
#         if username is None:
#             raise credentials_exception
#     except JWTError:
#         raise credentials_exception
#     user = await db_ragas_task.get_user_by_name(db, username=username)
#     if user is None:
#         raise credentials_exception
#     return user

# async def evaluate_ragas(
#     dataset_id: int,
#     metrics: List[str],
#     llm_config: Optional[Dict],
#     embedding_config: Optional[Dict],
#     datanums: int,
# ) -> Dict:
#     """
#     模拟 Ragas 评估函数，返回包含总体得分和模拟的样本得分。
#     """
#     print(
#         f"Simulating evaluation for dataset {dataset_id} with metrics {metrics}, LLM config: {llm_config}, datanums: {datanums}, Embedding config: {embedding_config}"
#     )

#     try:
#         # 1. 模拟样本得分
#         sample_scores: List[Dict[str, float]] = []
#         for _ in range(datanums):
#             sample_score = {metric: random.uniform(0.6, 0.98) for metric in metrics}
#             sample_scores.append(sample_score)

#         # 2. 计算总体得分 (平均分)
#         overall_scores: Dict[str, float] = {}
#         for metric in metrics:
#             metric_scores = [score[metric] for score in sample_scores]
#             overall_scores[metric] = sum(metric_scores) / len(metric_scores) if metric_scores else 0  # 避免除以零

#         # 3. 模拟原始样本数据 (可选)
#         results = []
#         for i in range(datanums):
#           results.append({
#               "input": f"Input data {i+1}",
#               "output": f"Output data {i+1}",
#               "reference": f"Reference data {i+1}",
#               "scores": sample_scores[i]
#           })


#         return {
#             "overall_scores": overall_scores,
#             "sample_scores": [[score for score in sample.values()] for sample in sample_scores], # 转换为列表的列表
#             "results": results # 可选
#         }

#     except Exception as e:
#         print(f"Error during Ragas evaluation: {e}")
#         raise  # 重新抛出异常，让 FastAPI 处理

# async def load_models(llm_config: Optional[Dict], embedding_config: Optional[Dict]):
#     if llm_config and llm_config.get("model") == "glm-4-flash":
#         llm = ChatZhipuAI(model="glm-4-flash", temperature=llm_config.get("temperature", 0.5))
#         evaluator_llm = LangchainLLMWrapper(llm)
#     else:
#         raise ValueError("Unsupported LLM configuration")

#     if embedding_config and embedding_config.get("model_name"):
#         embeddings = HuggingFaceBgeEmbeddings(model_name=embedding_config.get("model_name"))
#         wrapped_embeddings = LangchainEmbeddingsWrapper(embeddings)
#     else:
#         raise ValueError("Unsupported embedding configuration")

#     return evaluator_llm, wrapped_embeddings

# # async def evaluate_ragas(
# #     dataset_id: int,
# #     metrics: List[str],
# #     llm_config: Optional[Dict],
# #     embedding_config: Optional[Dict],
# #     datanums: int,
# # ) -> Dict:
# #     print(
# #         f"Simulating evaluation for dataset {dataset_id} with metrics {metrics}, LLM config: {llm_config}, datanums: {datanums}, Embedding config: {embedding_config}"
# #     )

# #     try:
# #         # Load models and embeddings
# #         evaluator_llm, wrapped_embeddings = await load_models(llm_config, embedding_config)

# #         # Load dataset (Assuming dataset is stored in a directory)
# #         loader = DirectoryLoader(f"datasets/{dataset_id}")
# #         documents = loader.load()

# #         # Generate testset
# #         generator = TestsetGenerator(llm=evaluator_llm, embedding_model=wrapped_embeddings)
# #         dataset = generator.generate_with_langchain_docs(documents, testset_size=datanums)

# #         # Define metrics
# #         metric_objects = []
# #         for metric in metrics:
# #             if metric == "LLMContextRecall":
# #                 metric_objects.append(LLMContextRecall(llm=evaluator_llm))
# #             elif metric == "Faithfulness":
# #                 metric_objects.append(Faithfulness(llm=evaluator_llm))
# #             elif metric == "FactualCorrectness":
# #                 metric_objects.append(FactualCorrectness(llm=evaluator_llm))
# #             elif metric == "SemanticSimilarity":
# #                 metric_objects.append(SemanticSimilarity(embeddings=wrapped_embeddings))
# #             else:
# #                 raise ValueError(f"Unsupported metric: {metric}")

# #         # Perform evaluation
# #         results = evaluate(dataset=dataset, metrics=metric_objects)

# #         # Convert results to desired format
# #         overall_scores = results.overall_scores
# #         sample_scores = results.sample_scores

# #         # Simulate results for demonstration
# #         results = []
# #         for i in range(datanums):
# #             results.append({
# #                 "input": f"Input data {i+1}",
# #                 "output": f"Output data {i+1}",
# #                 "reference": f"Reference data {i+1}",
# #                 "scores": sample_scores[i]
# #             })

# #         return {
# #             "overall_scores": overall_scores,
# #             "sample_scores": sample_scores,
# #             "results": results
# #         }

# #     except Exception as e:
# #         print(f"Error during Ragas evaluation: {e}")
# #         raise  # Re-raise the exception for FastAPI to handle


# @router.post("/ragas/tasks", response_model=RagasTaskSimpleResponse,
#              responses={400: {"model": ErrorResponse}, 401: {"model": ErrorResponse},
#                         404: {"model": ErrorResponse}})
# async def create_new_ragas_task(
#     task_in: RagasTaskCreate,
#     db: AsyncSession = Depends(get_db),
#     current_user: User = Depends(get_current_user),
# ):
#     """
#     Creates a new ragas task and starts the evaluation.
#     """
#     try:
#         # Validate input
#         if not task_in.taskname:
#             raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
#                                 detail="Invalid input: taskname is required")

#         # Check if dataset exists
#         db_dataset = await db_ragas_dataset.get_ragas_dataset_by_id(db, task_in.datasetid)
#         if not db_dataset:
#             raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
#                                 detail=f"Dataset with id {task_in.datasetid} not found")

#         # Create the Ragas task in the database
#         db_task = await db_ragas_task.create_ragas_task(db, current_user.id, task_in)

#         # 获取 datanums
#         datanums = db_dataset.datanums if db_dataset else 0

#         # Trigger Ragas evaluation (This should ideally be an asynchronous task)
#         evaluation_results = await evaluate_ragas(
#             task_in.datasetid, task_in.metrics, task_in.llm_config, task_in.embedding_config, datanums
#         )

#         # Create the first epoch with the evaluation scores
#         db_epoch = await db_ragas_task.create_ragas_epoch(db, db_task.taskid, task_in.datasetid,
#                                                           evaluation_results["overall_scores"])

#         # 更新 RagasGeneralTask 的 taskepoch
#         db_task.taskepoch = 1
#         await db.commit()
#         await db.refresh(db_task)

#         # Insert data into ragasdatasetdetailtask
#         dataset_details = []
#         for index, sample_scores in enumerate(evaluation_results.get("sample_scores", [])):
#             dataset_details.append({
#                 "taskid": db_task.taskid,
#                 "taskepoch": db_epoch.taskepoch,
#                 "taskname": db_task.taskname,
#                 "metricids": task_in.metrics,
#                 "datasetid": task_in.datasetid,
#                 "datasetindex": index,
#                 "scores": sample_scores,
#                 "userid": current_user.id
#             })
#         await db_ragas_task.create_ragas_dataset_details(db, dataset_details)

#         # Format the response
#         response_data = RagasTaskResponse(
#             id=db_task.taskid,
#             taskname=db_task.taskname,
#             createTime=db_task.createTime.isoformat(),  # 确保格式化为字符串
#             datasetId=task_in.datasetid,
#             metrics=task_in.metrics,
#             description=db_task.description,
#             userId=db_task.userid,
#             taskepoch=db_task.taskepoch,  # 确保包含 taskepoch
#             metric=task_in.metrics,      # 再次确认这个字段的含义，并包含它
#             epochs=[
#                 RagasEpochInfo(
#                     epochid=db_epoch.taskepoch,
#                     datasetid=db_epoch.datasetid,
#                     datanums=db_dataset.datanums if db_dataset else 0,
#                     createTime=db_epoch.createTime.isoformat(),  # 确保格式化为字符串
#                     scores=list(evaluation_results["overall_scores"].values())
#                 )
#             ]
#         )
#         return {"code": status.HTTP_201_CREATED, "message": "Ragas task created and evaluation started successfully",
#                 "data": response_data}

#     except HTTPException as e:
#         await db.rollback()
#         raise e
#     except Exception as e:
#         await db.rollback()
#         raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
#                             detail=f"Error creating Ragas task: {str(e)}")

# @router.get("/ragas/tasks", response_model=RagasTaskListResponse, dependencies=[Depends(get_current_user)],
#             responses={401: {"model": ErrorResponse}})
# async def get_ragas_tasks(
#     db: AsyncSession = Depends(get_db),
#     userId: Optional[int] = Query(None, description="Filter by user ID"),
#     page: int = Query(1, ge=1, description="Page number"),
#     size: int = Query(20, ge=1, le=100, description="Items per page"),
# ):
#     try:
#         total, tasks = await db_ragas_task.get_all_ragas_tasks(db, user_id=userId, page=page, size=size)
#         total_pages = (total + size - 1) // size
#         task_list = []
#         for task in tasks:
#             task_list.append(RagasTaskItem(
#                 id=task.taskid,
#                 taskname=task.taskname,
#                 createTime=task.createTime,
#                 taskepoch=task.taskepoch,
#                 metric=task.metric if isinstance(
#                     # 处理 metric 类型
#                     task.metric, list) else task.metric.split(','),
#                 description=task.description,
#                 userId=task.userid
#             ))

#         return {
#             "code": status.HTTP_200_OK,
#             "data": {
#                 "tasks": task_list,
#                 "meta": {
#                     "total": total,
#                     "totalPages": total_pages,
#                     "currentPage": page,
#                     "pageSize": size,
#                 }
#             }
#         }
#     except Exception as e:
#         raise HTTPException(
#             status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))

# @router.delete("/ragas/tasks/{taskid}",
#                responses={
#                    status.HTTP_200_OK: {"description": "Task deleted successfully", "model": None},
#                    status.HTTP_401_UNAUTHORIZED: {"description": "Not authenticated", "model": ErrorResponse},
#                    status.HTTP_404_NOT_FOUND: {"description": "Task not found", "model": ErrorResponse},
#                    status.HTTP_500_INTERNAL_SERVER_ERROR: {"description": "Internal server error", "model": ErrorResponse},
#                })
# async def delete_ragas_task(
#     taskid: int = Path(..., title="The ID of the task to delete"),
#     db: AsyncSession = Depends(get_db),
#     current_user: User = Depends(get_current_user),
# ):
#     """
#     Deletes a ragas evaluation task by its ID.
#     """
#     try:
#         # Check if the task exists
#         db_task = await db_ragas_task.get_ragas_task_by_id(db, taskid)
#         if not db_task:
#             raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
#                                 detail=f"Task with id {taskid} not found")

#         # Optional: Add permission check here if needed
#         # For example, ensure the current_user owns the task
#         if db_task.userid != current_user.id:
#             raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
#                                 detail="Not authorized to delete this task")

#         # Delete the task
#         await db_ragas_task.delete_ragas_task(db, db_task)
#         return {"code": status.HTTP_200_OK, "message": "Task deleted successfully"}

#     except HTTPException as e:
#         raise e
#     except Exception as e:
#         await db.rollback()
#         raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
#                             detail=f"Failed to delete task: {str(e)}")

# @router.get("/ragas/tasks/{taskid}",
#             response_model=RagasTaskResponse,
#             responses={
#                 status.HTTP_200_OK: {"description": "Task details retrieved successfully"},
#                 status.HTTP_401_UNAUTHORIZED: {"description": "Not authenticated", "model": ErrorResponse},
#                 status.HTTP_404_NOT_FOUND: {"description": "Task not found", "model": ErrorResponse},
#                 status.HTTP_500_INTERNAL_SERVER_ERROR: {"description": "Internal server error", "model": ErrorResponse},
#             })
# async def get_ragas_task_details(
#     taskid: int = Path(..., title="The ID of the task to retrieve"),
#     db: AsyncSession = Depends(get_db),
#     current_user: User = Depends(get_current_user),
# ):
#     """
#     Retrieves the details of a specific ragas evaluation task by its ID.
#     """
#     try:
#         # Get the RagasGeneralTask
#         result_task = await db.execute(select(RagasGeneralTask).filter(RagasGeneralTask.taskid == taskid))
#         db_task = result_task.scalar_one_or_none()

#         if not db_task:
#             raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Task with id {taskid} not found")

#         # Get all RagasDetailTask for this taskid
#         result_epochs = await db.execute(
#             select(RagasDetailTask)
#             .options(joinedload(RagasDetailTask.dataset))  # 使用 joinedload 预加载 dataset 关系
#             .filter(RagasDetailTask.taskid == taskid)
#         )
#         db_epochs = result_epochs.scalars().all()  # 获取所有结果

#         epochs_response = []
#         for db_epoch in db_epochs:
#             datanums = db_epoch.dataset.datanums if db_epoch.dataset else 0
#             # 处理 scores
#             scores = []
#             if db_epoch.scores:
#                 if isinstance(db_epoch.scores, str):
#                     try:
#                         scores = json.loads(db_epoch.scores)
#                         if not isinstance(scores, list):
#                             scores = []
#                         else:
#                             scores = [float(score) for score in scores]
#                     except json.JSONDecodeError:
#                         scores = []
#                 elif isinstance(db_epoch.scores, list):
#                     scores = [float(score) for score in db_epoch.scores]

#             epochs_response.append(RagasEpochInfo(
#                 epochid=db_epoch.taskepoch,
#                 datasetid=db_epoch.datasetid,
#                 datanums=datanums,
#                 createTime=db_epoch.createTime.isoformat() if db_epoch.createTime else None,
#                 scores=scores
#             ))

#         # 处理 metric
#         metric = []
#         if db_task.metric:
#             if isinstance(db_task.metric, str):
#                 try:
#                     metric = json.loads(db_task.metric)
#                     if not isinstance(metric, list):
#                         metric = []
#                 except json.JSONDecodeError:
#                     metric = []
#             elif isinstance(db_task.metric, list):
#                 metric = [str(m) for m in db_task.metric] # 确保 metric 是字符串列表

#         response_data = RagasTaskResponse(
#             id=db_task.taskid,
#             taskname=db_task.taskname,
#             createTime=db_task.createTime.isoformat() if db_task.createTime else None,
#             taskepoch=db_task.taskepoch,
#             metric=metric,
#             description=db_task.description,
#             userId=db_task.userid,
#             epochs=epochs_response,
#             meta=None  # 在这个接口中可能不需要分页元数据
#         )
#         return response_data  # Directly return the RagasTaskResponse object

#     except HTTPException as e:
#         raise e
#     except Exception as e:
#         raise HTTPException(
#             status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
#             detail=f"Failed to retrieve task details: {str(e)}",
#         )
    
# @router.get("/ragas/tasks/all/{taskid}",
#             response_model=RagasAllTaskResponse,  # 使用新的 response_model
#             responses={
#                 status.HTTP_200_OK: {"description": "Task details retrieved successfully"},
#                 status.HTTP_401_UNAUTHORIZED: {"description": "Not authenticated"},
#                 status.HTTP_404_NOT_FOUND: {"description": "Task not found"},
#                 status.HTTP_500_INTERNAL_SERVER_ERROR: {"description": "Internal server error"},
#             })
# async def get_ragas_task_details_for_all_epochs(
#     taskid: int = Path(..., title="The ID of the task to retrieve"),
#     db: AsyncSession = Depends(get_db),
#     current_user: User = Depends(get_current_user),
# ):
#     """
#     Retrieves all details of a specific ragas evaluation task by its ID (for plotting).
#     """
#     try:
#         # Get the RagasGeneralTask
#         result_task = await db.execute(select(RagasGeneralTask).filter(RagasGeneralTask.taskid == taskid))
#         db_task = result_task.scalar_one_or_none()

#         if not db_task:
#             raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Task with id {taskid} not found")

#         # Get all RagasDetailTask for this taskid
#         result_epochs = await db.execute(
#             select(RagasDetailTask).filter(RagasDetailTask.taskid == taskid)
#         )
#         db_epochs = result_epochs.scalars().all()

#         epochs_response = []
#         for db_epoch in db_epochs:
#             # 处理 scores
#             scores = []
#             if db_epoch.scores:
#                 if isinstance(db_epoch.scores, str):
#                     try:
#                         scores = json.loads(db_epoch.scores)
#                         if not isinstance(scores, list):
#                             scores = []
#                         else:
#                             scores = [float(score) for score in scores]
#                     except json.JSONDecodeError:
#                         scores = []
#                 elif isinstance(db_epoch.scores, list):
#                     scores = [float(score) for score in db_epoch.scores]

#             epochs_response.append(RagasAllEpochInfo(  # 使用 RagasAllEpochInfo
#                 epochid=db_epoch.taskepoch,
#                 datasetid=db_epoch.datasetid,
#                 scores=scores
#             ))

#         # 处理 metric
#         metric = []
#         if db_task.metric:
#             if isinstance(db_task.metric, str):
#                 try:
#                     metric = json.loads(db_task.metric)
#                     if not isinstance(metric, list):
#                         metric = []
#                 except json.JSONDecodeError:
#                     metric = []
#             elif isinstance(db_task.metric, list):
#                 metric = [str(m) for m in db_task.metric]  # 确保 metric 是字符串列表

#         response_data = RagasAllTaskResponse(  # 使用 RagasAllTaskResponse
#             id=db_task.taskid,
#             taskname=db_task.taskname,
#             createTime=db_task.createTime.isoformat() if db_task.createTime else None,
#             taskepoch=db_task.taskepoch,
#             metric=metric,
#             description=db_task.description,
#             userId=db_task.userid,
#             epochs=epochs_response
#         )
#         return response_data

#     except HTTPException as e:
#         raise e
#     except Exception as e:
#         raise HTTPException(
#             status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
#             detail=f"Failed to retrieve task details: {str(e)}",
#         )
    
# @router.post("/ragas/newepoch/{taskid}",
#             response_model=RagasNewEpochResponse,
#             responses={
#                 status.HTTP_201_CREATED: {"description": "Task epoch added/updated successfully"},
#                 status.HTTP_401_UNAUTHORIZED: {"description": "Not authenticated", "model": ErrorResponse},
#                 status.HTTP_404_NOT_FOUND: {"description": "Dataset not found", "model": ErrorResponse},
#                 status.HTTP_500_INTERNAL_SERVER_ERROR: {"description": "Internal server error", "model": ErrorResponse},
#             })
# async def add_new_epoch_to_task(
#     taskid: int = Path(..., title="The ID of the task to add a new epoch to"),
#     request_body: RagasNewEpochRequest = Body(..., embed=False),
#     db: AsyncSession = Depends(get_db),
#     current_user: User = Depends(get_current_user),
# ):
#     """
#     Adds a new evaluation epoch to a specific ragas task.
#     """
#     datasetid = request_body.datasetid

#     try:
#         # 1. 验证 taskid 是否存在
#         result_task = await db.execute(select(RagasGeneralTask).filter(RagasGeneralTask.taskid == taskid))
#         db_task = result_task.scalar_one_or_none()

#         if not db_task:
#             raise HTTPException(
#                 status_code=status.HTTP_404_NOT_FOUND,
#                 detail="Task not found",
#                 headers={"X-Error": "Task not found"},
#             )

#         # 2. 验证 datasetid 是否存在
#         result_dataset = await db.execute(select(RagasDataset).filter(RagasDataset.datasetid == datasetid))
#         db_dataset = result_dataset.scalar_one_or_none()

#         if not db_dataset:
#             raise HTTPException(
#                 status_code=status.HTTP_404_NOT_FOUND,
#                 detail="Dataset not found",
#                 headers={"X-Error": "Dataset not found"},
#             )

#         # 3. 确定下一个 epochid
#         result_max_epoch = await db.execute(
#             select(func.max(RagasDetailTask.taskepoch)).filter(RagasDetailTask.taskid == taskid)
#         )
#         max_epoch = result_max_epoch.scalar_one_or_none()
#         next_epochid = 1 if max_epoch is None else max_epoch + 1

#         # 4.  模拟评估过程，生成每个样本的评估分数 (实际应用中你需要调用评估服务)
#         #   这里为了演示，模拟生成一些随机分数
#         import random

#         metric_ids = json.loads(db_task.metric) if isinstance(db_task.metric, str) else db_task.metric
#         num_metrics = len(metric_ids)
#         all_sample_scores: List[List[float]] = []  # 存储所有样本的每个指标的分数

#         for i in range(db_dataset.datanums):
#             sample_scores = [random.random() for _ in range(num_metrics)]  # 为每个样本的每个指标生成分数
#             all_sample_scores.append(sample_scores)

#             new_dataset_detail = RagasDatasetDetailTask(
#                 taskid=taskid,
#                 taskepoch=next_epochid,
#                 taskname=db_task.taskname,
#                 metricids=metric_ids,
#                 datasetid=datasetid,
#                 datasetindex=i,
#                 scores=sample_scores,
#                 userid=current_user.id,
#             )
#             db.add(new_dataset_detail)
#         await db.commit()

#         # 5.  计算每个指标的平均分
#         average_scores: List[float] = []
#         for j in range(num_metrics):  # 遍历每个指标
#             metric_scores: List[float] = [sample_scores[j] for sample_scores in all_sample_scores]
#             average_score = sum(metric_scores) / len(metric_scores) if metric_scores else 0  # 避免除以零
#             average_scores.append(average_score)

#         # 6.  创建新的 RagasDetailTask 记录
#         new_epoch = RagasDetailTask(
#             taskid=taskid,
#             taskepoch=next_epochid,
#             taskname=db_task.taskname,
#             datasetid=datasetid,
#             scores=average_scores,
#             metricids=metric_ids,
#             userid=current_user.id,
#         )
#         db.add(new_epoch)
#         await db.commit()

#         # 7.  构造响应数据
#         response_epoch_data = RagasNewEpochResponseEpoch(
#             epochid=next_epochid,
#             datasetid=datasetid,
#             datanums=db_dataset.datanums,
#             createTime=new_epoch.createTime.isoformat() if new_epoch.createTime else None,
#             scores=average_scores,
#         )

#         response_data = RagasNewEpochResponseData(
#             id=db_task.taskid,
#             taskname=db_task.taskname,
#             createTime=db_task.createTime.isoformat() if db_task.createTime else None,
#             taskepoch=next_epochid,
#             metric=json.loads(db_task.metric) if isinstance(db_task.metric, str) else db_task.metric,
#             description=db_task.description,
#             userId=db_task.userid,
#             epochs=response_epoch_data,
#         )

#         return RagasNewEpochResponse(
#             code=status.HTTP_201_CREATED,
#             message="Task epoch added/updated successfully",
#             data=response_data,
#         )

#     except HTTPException as e:
#         await db.rollback()
#         raise e
#     except Exception as e:
#         await db.rollback()
#         raise HTTPException(
#             status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
#             detail=f"Failed to add new epoch to task: {str(e)}",
#             headers={"X-Error": "Internal Server Error"},
#         )

# @router.get(
#     "/ragas/tasks/{taskid}/epochs/{epochid}/details",
#     response_model=GetEpochDetailsResponse,
#     responses={
#         status.HTTP_200_OK: {"description": "Epoch details retrieved successfully"},
#         status.HTTP_401_UNAUTHORIZED: {"description": "Not authenticated"},
#         status.HTTP_404_NOT_FOUND: {"description": "Task or epoch not found"},
#         status.HTTP_500_INTERNAL_SERVER_ERROR: {"description": "Internal server error"},
#     },
# )
# async def get_epoch_details(
#     taskid: int = Path(..., title="The ID of the task"),
#     epochid: int = Path(..., title="The ID of the epoch"),
#     db: AsyncSession = Depends(get_db),
#     current_user: User = Depends(get_current_user),
# ):
#     """
#     Retrieves the detailed evaluation results for a specific epoch of a ragas task.
#     """

#     try:
#         general_task = await db.get(RagasGeneralTask, taskid)
#         if not general_task:
#             raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")

#         # 查询与当前 taskid 和 epochid 关联的第一个 RagasDetailTask 记录，获取 datasetid
#         first_detail = await db.scalar(
#             select(RagasDetailTask).where(RagasDetailTask.taskid == taskid, RagasDetailTask.taskepoch == epochid).limit(1)
#         )
#         if not first_detail:
#             raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No details found for this task and epoch")

#         db_dataset = await db.scalar(
#             select(RagasDataset).where(RagasDataset.datasetid == first_detail.datasetid)
#         )
#         if not db_dataset:
#             raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Dataset not found")

#         db_dataset_details = await db.scalars(
#         select(RagasDatasetDetailTask)
#         .where(RagasDatasetDetailTask.taskid == taskid, RagasDatasetDetailTask.taskepoch == epochid)
#         .order_by(RagasDatasetDetailTask.datasetindex)
#         )
#         dataset_details_list = list(db_dataset_details)

#         csv_file_path = db_dataset.path
#         results: List[RagasResult] = []
#         try:
#             with open(csv_file_path, 'r', encoding='ascii') as csvfile:
#                 reader = csv.reader(csvfile)
#                 header = next(reader) if db_dataset.type == 1 else None

#                 for detail in dataset_details_list:
#                     row_number = detail.datasetindex + (1 if header else 0)
#                     csvfile.seek(0)
#                     row = None
#                     for i, r in enumerate(reader):
#                         if i == row_number:
#                             row = r
#                             break

#                     input_data = row[0] if row and len(row) > 0 else None
#                     output_data = row[1] if row and len(row) > 1 else None
#                     reference_data = row[2] if row and len(row) > 2 else None

#                     scores: RagasScores = RagasScores(detail.scores)

#                     results.append(
#                         RagasResult(
#                             input=input_data,
#                             output=output_data,
#                             reference=reference_data,
#                             scores=scores,
#                         )
#                     )
#         except FileNotFoundError:
#             raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="CSV file not found")
#         except Exception as e:
#             raise HTTPException(
#                 status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
#                 detail=f"Error reading CSV: {str(e)}",
#             )

#         # # 查询与当前 taskid 和 epochid 关联的 detail 条数
#         # total_items = await db.scalar(
#         #     select(func.count(RagasDetailTask.taskid))
#         #     .where(RagasDetailTask.taskid == taskid, RagasDetailTask.taskepoch == epochid)
#         # )

#         response_data = RagasEpochDetailsData(
#             taskname=general_task.taskname,
#             epochid=epochid,
#             datasetid=db_dataset.datasetid,
#             results=results,
#         )

#         return GetEpochDetailsResponse(
#             code=status.HTTP_200_OK,
#             message="Epoch details retrieved successfully",
#             data=response_data,
#             total=len(results),  # 返回结果的数量
#         )

#     except HTTPException as e:
#         raise e
#     except Exception as e:
#         raise HTTPException(
#             status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
#             detail=f"Internal server error: {str(e)}",
#         )