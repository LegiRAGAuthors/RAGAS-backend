# pytest app\unit_tests\unit_tests_db\unit_tests_db_prompt_task.py
import datetime
import pytest
from unittest import mock
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.prompt_task import get_prompt_task_by_name, PromptGeneralTask,PromptGeneralTaskCreateResponse,Metric
from app.db.prompt_task import create_prompt_general_task,PromptGeneralTaskCreateRequest, PromptDataset,PromptTemplate
from app.db.prompt_task import get_prompt_task_list_by_user,delete_prompt_task_by_id,get_task_detail_by_taskid,PromptDetailTask
from app.db.prompt_task import rename_prompt_task_by_id,RenameRequest
import asyncio
from unittest import mock
import pandas as pd
from unittest.mock import mock_open


@pytest.mark.asyncio
async def test_get_prompt_task_by_name():

    db = mock.MagicMock(AsyncSession)

    task = PromptGeneralTask(taskname="test_task", userid=1, taskid=123)

    mock_execute_result = mock.MagicMock()
    mock_execute_result.scalar_one_or_none.return_value = task

    db.execute.return_value = mock_execute_result


    result = await get_prompt_task_by_name(db, name="test_task", user_id=1)

    assert result == task
    db.execute.assert_called_once()  
def mock_os_path_exists(path):
    print(f"Checking if path exists: {path}")
    return True
from unittest.mock import mock_open

mock_csv_content = """column1,column2
value1,value2
value3,value4
"""

# @pytest.mark.asyncio
# async def test_create_prompt_general_task():
#     # 模拟数据库会话
#     db = mock.MagicMock(AsyncSession)

#     # 模拟数据输入
#     data = PromptGeneralTaskCreateRequest(
#         taskid=1,
#         createTime="2025-04-22T12:00:00",
#         taskname="Test Task",
#         promptid=1,
#         metricid=5,
#         datasetid=1,
#         fillnums=10,
#         filltype=1,  # 手动填充
#     )
#     user_id = 1

#     # 模拟 PromptDataset 查询返回值
#     mock_execute_result = mock.MagicMock()
#     mock_execute_result.scalar_one_or_none.return_value = "/fake/path/to/dataset"
#     db.execute.return_value = mock_execute_result

#     # 模拟 PromptTemplate 和 Metric 查询返回值
#     mock_prompt = PromptTemplate(promptid=1, promptcontent="Test prompt content", promptname="Test Prompt")
#     mock_metric = Metric(metricid=5, metricname="Test Metric")

#     db.get.side_effect = [mock_prompt, mock_metric]
 
#     # 模拟外部函数
#     async def mock_evaluate_prompt_template_with_dataset(*args, **kwargs):
#         return 0.8, "details"

#     async def mock_evaluate_prompt_template_auto_fill(*args, **kwargs):
#         return 0.9, "details"

#     # 替换原函数为模拟函数
#     with mock.patch("os.path.exists", mock_os_path_exists), \
#         mock.patch("builtins.open", mock_open(read_data=mock_csv_content)), \
#         mock.patch("app.metric.evaluate.evaluate_prompt_template_with_dataset", mock_evaluate_prompt_template_with_dataset), \
#         mock.patch("app.metric.evaluate.evaluate_prompt_template_auto_fill", mock_evaluate_prompt_template_auto_fill):

#         # 调用创建任务的函数
#         result = await create_prompt_general_task(db, data, user_id)

#         # 断言返回的任务是否符合预期
#         assert isinstance(result, PromptGeneralTaskCreateResponse)
#         assert result.taskname == "Test Task"
#         assert result.taskid > 0  # 确保 taskid 被正确生成
#         assert result.metricname == "Test Metric"
#         assert result.promptname == "Test Prompt"

#         # 验证数据库交互
#         db.add.assert_any_call(mock.ANY)  # 确保有添加任务到数据库
#         db.commit.assert_any_call()  # 确保提交事务
#         db.refresh.assert_any_call(mock.ANY)  # 确保刷新数据库中的任务对象

#         # 验证 evaluate_prompt_template_with_dataset 被正确调用
#         mock_evaluate_prompt_template_with_dataset.assert_called_once_with(mock_metric.metricid, "/fake/path/to/dataset", mock_prompt.promptcontent)

#     # 模拟自动填充，改变 filltype 为 0（自动填充）
#     data.filltype = 0
#     with mock.patch("app.metric.evaluate.evaluate_prompt_template_auto_fill", mock_evaluate_prompt_template_auto_fill):
#         result = await create_prompt_general_task(db, data, user_id)

#         # 断言返回值符合预期
#         assert result.taskname == "Test Task"
#         assert result.taskid > 0
#         assert result.metricname == "Test Metric"
#         assert result.promptname == "Test Prompt"

#         # 验证 evaluate_prompt_template_auto_fill 被正确调用
#         mock_evaluate_prompt_template_auto_fill.assert_called_once_with(mock_metric.metricid, mock_prompt.promptcontent)

@pytest.mark.asyncio
async def test_get_prompt_task_list_by_user():
    db = mock.MagicMock(AsyncSession)

    mock_task = mock.MagicMock(PromptGeneralTask)
    mock_task.taskid = 1
    mock_task.taskname = "Test Task"
    mock_task.createtime = "2025-04-22T12:00:00"
    mock_task.totalepoch = 10

    mock_metric = mock.MagicMock(Metric)
    mock_metric.metricname = "Test Metric"

    mock_prompt = mock.MagicMock(PromptTemplate)
    mock_prompt.promptname = "Test Prompt"


    mock_task.metric = mock_metric
    mock_task.prompt = mock_prompt

    result = mock.MagicMock()
    result.scalars.return_value.all.return_value = [mock_task]
    db.execute.return_value = result

    user_id = 1
    offset = 0
    limit = 20
    tasks = await get_prompt_task_list_by_user(db, user_id, offset, limit)

    assert len(tasks) == 1
    task = tasks[0]
    assert task.taskid == 1
    assert task.taskname == "Test Task"
    assert task.createTime == datetime.datetime(2025, 4, 22, 12, 0)
    assert task.taskepoch == 10
    assert task.metricname == "Test Metric"
    assert task.promptname == "Test Prompt"

    db.execute.assert_called_once()
    result.scalars.return_value.all.assert_called_once()

@pytest.mark.asyncio
async def test_delete_prompt_task_by_id():

    db = mock.MagicMock(AsyncSession)

    mock_task = mock.MagicMock(PromptGeneralTask)
    mock_task.taskid = 1
    mock_task.userid = 1

    result = mock.MagicMock()
    result.scalar_one_or_none.return_value = mock_task
    db.execute.return_value = result

    db.delete.return_value = None
    db.commit.return_value = None


    taskid = 1
    user_id = 1
    result = await delete_prompt_task_by_id(db, taskid, user_id)


    assert result is True

    db.execute.assert_any_call(mock.ANY)  
    db.execute.assert_any_call(mock.ANY)  

    db.delete.assert_called_once_with(mock_task) 
    db.commit.assert_called_once() 

    db.execute.assert_any_call(mock.ANY) 

    result = mock.MagicMock()
    result.scalar_one_or_none.return_value = None
    db.execute.return_value = result

    result = await delete_prompt_task_by_id(db, taskid, user_id)
    assert result is False  

@pytest.mark.asyncio
async def test_get_task_detail_by_taskid():
    db = mock.MagicMock(AsyncSession)

    mock_task_1 = mock.MagicMock(PromptDetailTask)
    mock_task_1.taskid = 1
    mock_task_1.taskepoch = 0
    mock_task_1.createtime = "2025-04-22T12:00:00"
    mock_task_1.type = 0  # 0 表示 "evaluate"
    mock_task_1.promptcontent = "Test Prompt 1"
    mock_task_1.optimizereason = None
    mock_task_1.metricid = 101
    mock_task_1.score = 0.85

    mock_task_2 = mock.MagicMock(PromptDetailTask)
    mock_task_2.taskid = 1
    mock_task_2.taskepoch = 1
    mock_task_2.createtime = "2025-04-22T12:05:00"
    mock_task_2.type = 1  # 1 表示 "optimize"
    mock_task_2.promptcontent = "Test Prompt 2"
    mock_task_2.optimizereason = "Improve performance"
    mock_task_2.metricid = 102
    mock_task_2.score = 0.90

    result_task = mock.MagicMock()
    result_task.scalars.return_value.all.return_value = [mock_task_1, mock_task_2]
    db.execute.return_value = result_task

    mock_metric_1 = mock.MagicMock(Metric)
    mock_metric_1.metricid = 101
    mock_metric_1.metricname = "Accuracy"

    mock_metric_2 = mock.MagicMock(Metric)
    mock_metric_2.metricid = 102
    mock_metric_2.metricname = "Precision"

    result_metric = mock.MagicMock()
    result_metric.fetchall.return_value = [(101, "Accuracy"), (102, "Precision")]
    db.execute.side_effect = [result_task, result_metric] 
    taskid = 1
    user_id = 1
    details = await get_task_detail_by_taskid(db, taskid, user_id)

    assert len(details) == 2  

    task_1 = details[0]
    assert task_1.taskid == 1
    assert task_1.taskepoch == 0      
    assert task_1.createTime == datetime.datetime(2025,4,22,12,0)
    assert task_1.type == "evaluate"
    assert task_1.promptcontent == "Test Prompt 1"
    assert task_1.optimizereason == ""
    assert task_1.metricname == "Accuracy"
    assert task_1.score == 0.85

    task_2 = details[1]
    assert task_2.taskid == 1
    assert task_2.taskepoch == 1
    assert task_2.createTime == datetime.datetime(2025,4,22,12,5)
    assert task_2.type == "optimize"
    assert task_2.promptcontent == "Test Prompt 2"
    assert task_2.optimizereason == "Improve performance"
    assert task_2.metricname == "Precision"
    assert task_2.score == 0.90

@pytest.mark.asyncio
async def test_rename_prompt_task_by_id():
    db = mock.MagicMock(AsyncSession)
    mock_task = mock.MagicMock(PromptGeneralTask)
    mock_task.taskid = 1
    mock_task.userid = 1
    mock_task.taskname = "Old Task Name"

    result = mock.MagicMock()
    result.scalar_one_or_none.return_value = mock_task
    db.execute.return_value = result

    body = RenameRequest(taskname="New Task Name")

    taskid = 1
    user_id = 1
    response = await rename_prompt_task_by_id(db, taskid, user_id, body)

    assert mock_task.taskname == "New Task Name"
    assert response.id == 1
    assert response.taskname == "New Task Name"
    db.commit.assert_called_once() 

    db.execute.assert_called_once_with(mock.ANY) 
