# pytest app\unit_tests\unit_tests_db\unit_tests_db_ragas_task.py
import datetime
import pandas as pd
from unittest.mock import AsyncMock, MagicMock, patch

import pytest_asyncio
from sqlalchemy import select, update
from app.db.ragas_task import RagasDetailTask,AsyncSession,RagasGeneralTask,RagasDataset
from app.db.ragas_task import RagasDatasetDetailTask,get_ragas_epoch_detail,Metric
from app.db.ragas_task import get_ragas_task_list,RagasTaskListResponse,delete_ragas_task_by_id
from app.db.ragas_task import get_ragas_task_detail,get_all_ragas_task_detail
from app.db.ragas_task import RagasAddEpochRequest,add_new_epoch_for_ragas_task,get_available_datasets_for_new_epoch_by_taskid
import pytest
from app.db.ragas_task import rename_for_ragas_task, RagasRenameRequest, RagasRenameResponse
from app.models import RagasGeneralTask, RagasDetailTask, Metric
from app.db.ragas_task import get_ragas_general_task_by_id,update_ragas_general_task


# @pytest.mark.asyncio
# async def test_get_ragas_epoch_detail_success(mocker):
#     # Mocking db session
#     mock_db =  AsyncMock(spec=AsyncSession)
    
#     # Mocking the database query responses
#     mock_db.execute =  AsyncMock()
    
#     # Mock RagasDetailTask
#     mock_detail_task = RagasDetailTask(taskid=1, userid=1, taskepoch=1, datasetid=1, metricids=[1, 2])
#     mock_db.execute.return_value.scalar_one_or_none.return_value = mock_detail_task
    
#     # Mock RagasGeneralTask
#     mock_general_task = RagasGeneralTask(taskid=1, taskname="Test Task")
#     mock_db.execute.return_value.scalar_one_or_none.return_value = mock_general_task
    
#     # Mock RagasDataset
#     mock_dataset = RagasDataset(datasetid=1, path="test_dataset.csv")
#     mock_db.execute.return_value.scalar_one_or_none.return_value = mock_dataset
    
#     # Mock dataframe reading
#     mock_df = pd.DataFrame({
#         'input': ['input1', 'input2'],
#         'output': ['output1', 'output2'],
#         'reference': ['ref1', 'ref2'],
#         'contexts': ['context1', 'context2']
#     })
    
#     mock_read_csv = mocker.patch('pandas.read_csv', return_value=mock_df)
    
#     # Mock RagasDatasetDetailTask
#     mock_score_rows = [
#         RagasDatasetDetailTask(datasetindex=0, scores={1: 0.8, 2: 0.9}),
#         RagasDatasetDetailTask(datasetindex=1, scores={1: 0.7, 2: 0.85}),
#     ]
#     mock_db.execute.return_value.scalars.return_value.all.return_value = mock_score_rows
    
#     # Mock Metric
#     mock_metric = [AsyncMock(metricid=1, metricname="Metric 1"), AsyncMock(metricid=2, metricname="Metric 2")]
#     mock_db.execute.return_value.fetchall.return_value = [(1, "Metric 1"), (2, "Metric 2")]
    
#     # Call the function
#     response = await get_ragas_epoch_detail(mock_db, 1, 1, 1)

#     # Assertions to verify correctness
#     assert response.taskname == "Test Task"
#     assert response.epochid == 1
#     assert response.datasetname == "test_dataset.csv"
#     assert len(response.results) == 2
#     assert response.results[0].input == "input1"
#     assert response.results[0].scores == {"Metric 1": 0.8, "Metric 2": 0.9}
#     assert response.results[1].input == "input2"
#     assert response.results[1].scores == {"Metric 1": 0.7, "Metric 2": 0.85}

# @pytest.mark.asyncio
# async def test_get_ragas_task_list(mocker):
#     # Mocking db session
#     mock_db = AsyncMock()

#     # Mock data for RagasGeneralTask
#     mock_tasks = [
#         RagasGeneralTask(
#             taskid=1, taskname="Task 1", createTime="2021-01-01", taskepoch=1,
#             metric=[1, 2], description="Task 1 description", userid=1
#         ),
#         RagasGeneralTask(
#             taskid=2, taskname="Task 2", createTime="2021-02-01", taskepoch=2,
#             metric=[2, 3], description="Task 2 description", userid=1
#         )
#     ]

#     # Mocking total count query result
#     mock_db.execute.return_value.scalar.return_value = 2

#     # Mocking query for tasks (pagination and filtering by user_id)
#     mock_scalars = AsyncMock()
#     mock_scalars.all.return_value = mock_tasks
#     mock_db.execute.return_value.scalars.return_value = mock_scalars

#     # Mocking Metric query
#     mock_metrics = [
#         Metric(metricid=1, metricname="Metric 1"),
#         Metric(metricid=2, metricname="Metric 2"),
#         Metric(metricid=3, metricname="Metric 3")
#     ]
#     mock_db.execute.return_value.fetchall.return_value = [(m.metricid, m.metricname) for m in mock_metrics]

#     # Call the function
#     response = await get_ragas_task_list(mock_db, user_id=1, page=1, size=10)

#     # Assert the response structure
#     assert isinstance(response, RagasTaskListResponse)
#     assert len(response.tasks) == 2
#     assert response.meta.total == 2
#     assert response.meta.totalPages == 1
#     assert response.meta.currentPage == 1
#     assert response.meta.pageSize == 10

#     # Assert the content of the first task
#     task = response.tasks[0]
#     assert task.id == 1
#     assert task.taskname == "Task 1"
#     assert task.createTime == "2021-01-01"
#     assert task.metric == ["Metric 1", "Metric 2"]

#     # Assert the content of the second task
#     task = response.tasks[1]
#     assert task.id == 2
#     assert task.taskname == "Task 2"
#     assert task.createTime == "2021-02-01"
#     assert task.metric == ["Metric 2", "Metric 3"]

@pytest.mark.asyncio
async def test_delete_ragas_task_by_id_success(mocker):
    mock_db = AsyncMock()

    mock_task = RagasGeneralTask(
        taskid=1, taskname="Task 1", createTime="2021-01-01", taskepoch=1,
        metric=[1, 2], description="Task 1 description", userid=1
    )

    mock_db.execute.return_value.scalar_one_or_none.return_value = mock_task

    mock_db.delete = AsyncMock()
    mock_db.commit = AsyncMock()


    result = await delete_ragas_task_by_id(mock_db, taskid=1, user_id=1)

    assert result is True

# @pytest.mark.asyncio
# async def test_get_ragas_task_detail(mocker):
#     # Mocking db session
#     mock_db = AsyncMock()

#     # Mock RagasGeneralTask
#     mock_task = RagasGeneralTask(
#         taskid=1,
#         taskname="Task 1",
#         createTime="2021-01-01",
#         taskepoch=5,
#         metric=[1, 2],
#         description="Task 1 description",
#         userid=1
#     )
#     mock_db.execute.return_value.scalar_one_or_none.return_value = mock_task

#     # Mock RagasDetailTask
#     mock_detail_task = RagasDetailTask(
#         taskid=1,
#         taskepoch=1,
#         userid=1,
#         datasetid=10,
#         createTime="2021-01-01",
#         scores={"score": 95}
#     )
#     # Ensure mock_scalars is an AsyncMock and can await
#     mock_scalars = AsyncMock()
#     mock_scalars.all.return_value = [mock_detail_task]
#     mock_db.execute.return_value.scalars.return_value = mock_scalars

#     # Mock dataset information
#     mock_db.execute.return_value.all.return_value = [(10, "Dataset 10")]

#     # Mock Metric information
#     mock_db.execute.return_value.all.return_value = [(1, "Metric 1"), (2, "Metric 2")]

#     # Mock total count query
#     mock_db.execute.return_value.scalar.return_value = 1

#     # Call the function
#     response = await get_ragas_task_detail(mock_db, taskid=1, user_id=1)

#     # Assertions
#     assert response.id == 1
#     assert response.taskname == "Task 1"
#     assert response.createTime == "2021-01-01"
#     assert response.taskepoch == 5
#     assert response.metric == ["Metric 1", "Metric 2"]
#     assert response.description == "Task 1 description"
#     assert response.userId == 1
#     assert len(response.epochs) == 1
#     assert response.epochs[0].epochid == 1
#     assert response.epochs[0].datasetname == "Dataset 10"
#     assert response.epochs[0].datanums == 0  # 因为没有找到对应的 DatasetDetailTask
#     assert response.epochs[0].scores == [95]

#     # Check pagination info
#     assert response.meta.total == 1
#     assert response.meta.totalPages == 1
#     assert response.meta.currentPage == 1
#     assert response.meta.pageSize == 5


# @pytest.mark.asyncio
# async def test_get_all_ragas_task_detail(mocker):
#     # Mocking db session
#     mock_db = AsyncMock()

#     # Mock RagasGeneralTask
#     mock_task = RagasGeneralTask(
#         taskid=1,
#         taskname="Task 1",
#         createTime="2021-01-01",
#         taskepoch=5,
#         metric=[1, 2],
#         description="Task 1 description",
#         userid=1
#     )
#     mock_db.execute.return_value.scalar_one_or_none.return_value = mock_task

#     # Mock RagasDetailTask (multiple epochs)
#     mock_detail_task_1 = RagasDetailTask(
#         taskid=1,
#         taskepoch=1,
#         userid=1,
#         datasetid=10,
#         createTime="2021-01-01",
#         scores={"score": 95}
#     )
#     mock_detail_task_2 = RagasDetailTask(
#         taskid=1,
#         taskepoch=2,
#         userid=1,
#         datasetid=20,
#         createTime="2021-01-02",
#         scores={"score": 90}
#     )
#     mock_scalars = AsyncMock()
#     mock_scalars.all.return_value = [mock_detail_task_1, mock_detail_task_2]
#     mock_db.execute.return_value.scalars.return_value = mock_scalars

#     # Mock dataset information
#     mock_db.execute.return_value.all.return_value = [(10, "Dataset 10"), (20, "Dataset 20")]

#     # Mock Metric information
#     mock_db.execute.return_value.all.return_value = [(1, "Metric 1"), (2, "Metric 2")]

#     # Mock total count query (assuming it's used in the function)
#     mock_db.execute.return_value.scalar.return_value = 2

#     # Call the function
#     response = await get_all_ragas_task_detail(mock_db, taskid=1, user_id=1)

#     # Assertions
#     assert response.id == 1
#     assert response.taskname == "Task 1"
#     assert response.createTime == "2021-01-01"
#     assert response.taskepoch == 5
#     assert response.metric == ["Metric 1", "Metric 2"]
#     assert response.description == "Task 1 description"
#     assert response.userId == 1
#     assert len(response.epochs) == 2
#     assert response.epochs[0].epochid == 1
#     assert response.epochs[0].datasetname == "Dataset 10"
#     assert response.epochs[0].scores == [95]
#     assert response.epochs[1].epochid == 2
#     assert response.epochs[1].datasetname == "Dataset 20"
#     assert response.epochs[1].scores == [90]

#     # Check pagination info
#     assert response.meta.total == 2
#     assert response.meta.totalPages == 1
#     assert response.meta.currentPage == 1
#     assert response.meta.pageSize == 5

# @pytest.mark.asyncio
# async def test_add_new_epoch_for_ragas_task(mocker):
#     # 模拟数据库会话（AsyncSession）
#     db = AsyncMock()

#     # 模拟查询任务
#     mock_task = MagicMock()
#     mock_task.taskid = 1
#     mock_task.userid = 1
#     mock_task.taskname = "Test Task"
#     mock_task.description = "Test Description"
#     mock_task.metric = [101, 102]
#     mock_task.createTime = datetime.datetime.utcnow()
#     mock_task.taskepoch = 1

#     # 模拟查询数据集
#     mock_dataset = MagicMock()
#     mock_dataset.datasetid = 1
#     mock_dataset.datasetname = "Test Dataset"
#     mock_dataset.path = "/path/to/dataset.csv"

#     # 模拟查询 RagasGeneralTask
#     db.execute = AsyncMock(return_value=AsyncMock(scalar_one_or_none=mock_task))

#     # 模拟查询 RagasDataset
#     db.execute = AsyncMock(return_value=AsyncMock(scalar_one_or_none=mock_dataset))

#     # 模拟 evaluate_on_samples 函数
#     mock_evaluate = mocker.patch('app.metric.evaluate.evaluate_on_samples', return_value=[0.8, 0.7, 0.9])

#     # 模拟文件读取
#     mock_open = mocker.patch('builtins.open', mocker.mock_open(read_data='input,output,reference,contexts\nq1,a1,r1,c1\nq2,a2,r2,c2\n'))

#     # 构造请求体
#     body = RagasAddEpochRequest(
#         taskname="New Task",
#         description="New Description",
#         datasetid=1
#     )

#     # 调用被测试函数
#     response = await add_new_epoch_for_ragas_task(db=db, taskid=1, user_id=1, body=body)

#     # 验证返回值
#     assert response.id == 1
#     assert response.taskname == "New Task"
#     assert len(response.epochs.scores) == 3  # 3个指标的分数
#     assert response.epochs.datanums == 2  # 文件中的2条数据
#     assert response.epochs.epochid == 2  # 下一个epoch是 1 + 1

#     # 验证数据库调用（例如：提交插入）
#     db.execute.assert_called()
#     db.commit.assert_called()

#     # 验证文件读取
#     mock_open.assert_called_once_with("/path/to/dataset.csv", 'r', encoding='utf-8')

#     # 验证评估函数的调用
#     mock_evaluate.assert_called_with(
#         metricid=101, 
#         task_type=0, 
#         dataset_type=1, 
#         data={'input': ['q1', 'q2'], 'output': ['a1', 'a2'], 'reference': ['r1', 'r2'], 'contexts': ['c1', 'c2']}
#     )

# async def db():
#     # 创建一个异步数据库会话的模拟对象
#     mock_db = AsyncMock(spec=AsyncSession)
#     return mock_db

# @pytest.mark.asyncio
# async def test_get_available_datasets_for_new_epoch_by_taskid(db: AsyncSession):
#     # 模拟数据库查询参数
#     taskid = 123
#     user_id = 456

#     # 模拟 RagasDatasetDetailTask 第一轮查询返回的数据
#     first_round_detail_mock = MagicMock()
#     first_round_detail_mock.dataset.type = 1  # 模拟数据集类型为 1 (with reference)

#     # 模拟查询 RagasDatasetDetailTask，返回模拟数据
#     db.execute = AsyncMock()
#     db.execute.return_value.scalars.return_value.first.return_value = first_round_detail_mock

#     # 模拟查询到的可用数据集
#     dataset_mock = MagicMock()
#     dataset_mock.datasetid = 1
#     dataset_mock.datasetname = "Dataset 1"
#     dataset_mock.type = 1  # with reference

#     dataset_mock_2 = MagicMock()
#     dataset_mock_2.datasetid = 2
#     dataset_mock_2.datasetname = "Dataset 2"
#     dataset_mock_2.type = 1  # with reference

#     # 模拟执行查询并返回多个数据集
#     db.execute.return_value.scalars.return_value.all.return_value = [dataset_mock, dataset_mock_2]

#     # 调用目标函数
#     data = await get_available_datasets_for_new_epoch_by_taskid(db, taskid, user_id)

#     # 断言返回数据是否符合预期
#     assert len(data) == 2
#     assert data[0]["id"] == 1
#     assert data[0]["name"] == "Dataset 1"
#     assert data[0]["type"] == "with reference"

#     assert data[1]["id"] == 2
#     assert data[1]["name"] == "Dataset 2"
#     assert data[1]["type"] == "with reference"



@pytest.mark.asyncio
async def test_rename_for_ragas_task_success():
    # 模拟数据库会话
    db = AsyncMock(spec=AsyncSession)
    
    # 假设请求体
    body = RagasRenameRequest(taskname="New Task Name", description="New Description")
    
    # 模拟任务查询结果
    task_mock = MagicMock(spec=RagasGeneralTask)
    task_mock.taskid = 123
    task_mock.userid = 456
    task_mock.taskname = "Old Task Name"
    task_mock.description = "Old Description"
    task_mock.createTime = "2025-01-01"
    task_mock.taskepoch = 1
    task_mock.metric = {1, 2}  # 假设任务关联了指标 ID 1 和 2

    # 模拟数据库查询返回的任务
    execute_mock = MagicMock()
    execute_mock.scalar_one_or_none.return_value = task_mock  # 让 scalar_one_or_none 返回任务对象
    execute_mock.all.return_value = [(1, "Metric 1"), (2, "Metric 2")]  # 模拟 Metric 查询结果
    
    # 将 db.execute 模拟成返回 execute_mock
    db.execute.return_value = execute_mock

    # 模拟 Metric 查询结果
    metric_mock_1 = MagicMock(spec=Metric)
    metric_mock_1.metricid = 1
    metric_mock_1.metricname = "Metric 1"
    metric_mock_2 = MagicMock(spec=Metric)
    metric_mock_2.metricid = 2
    metric_mock_2.metricname = "Metric 2"
    db.execute.return_value.all.return_value = [(1, "Metric 1"), (2, "Metric 2")]

    # 执行函数
    response = await rename_for_ragas_task(db, 123, 456, body)


    # 断言函数返回的响应
    assert response.taskname == "New Task Name"
    assert response.description == "New Description"
    assert len(response.metric) == 2
    assert response.metric[0] == "Metric 1"
    assert response.metric[1] == "Metric 2"

@pytest.mark.asyncio
async def test_get_ragas_general_task_by_id_success():
    # 模拟数据库会话
    db = AsyncMock(spec=AsyncSession)

    # 假设任务对象
    task_mock = MagicMock(spec=RagasGeneralTask)
    task_mock.taskid = 123
    task_mock.userid = 456
    task_mock.taskname = "Task Name"
    task_mock.description = "Task Description"

    # 模拟 db.execute 返回的对象（通过 MagicMock）
    execute_mock = MagicMock()
    execute_mock.scalar_one_or_none.return_value = task_mock  # 返回模拟的任务对象

    # 将 db.execute 模拟成返回 execute_mock
    db.execute.return_value = execute_mock

    # 提取 SQL 查询部分
    stmt = select(RagasGeneralTask).where(
        RagasGeneralTask.taskid == 123,
        RagasGeneralTask.userid == 456
    )

    # 执行函数
    result = await get_ragas_general_task_by_id(db, 123, 456)

    # 断言返回值
    assert result is not None
    assert result.taskid == 123
    assert result.userid == 456
    assert result.taskname == "Task Name"
    assert result.description == "Task Description"

@pytest.mark.asyncio
async def test_update_ragas_general_task():
    # 模拟数据库会话
    db = AsyncMock(spec=AsyncSession)

    # 模拟一个现有的任务对象
    task_mock = MagicMock(spec=RagasGeneralTask)
    task_mock.taskid = 123
    task_mock.taskname = "Old Task Name"
    task_mock.description = "Old Description"

    # 准备要更新的任务名称和描述
    new_taskname = "Updated Task Name"
    new_description = "Updated Description"

    # 模拟 db.commit() 和 db.refresh() 的行为
    db.commit = AsyncMock()
    db.refresh = AsyncMock()

    # 调用函数进行更新
    updated_task = await update_ragas_general_task(db, task_mock, new_taskname, new_description)

    # 断言更新后的任务对象属性
    assert updated_task.taskname == new_taskname
    assert updated_task.description == new_description

    # 断言 db.commit() 和 db.refresh() 被调用
    db.commit.assert_called_once()
    db.refresh.assert_called_once_with(updated_task)

    # 断言任务对象被正确更新
    assert task_mock.taskname == new_taskname
    assert task_mock.description == new_description