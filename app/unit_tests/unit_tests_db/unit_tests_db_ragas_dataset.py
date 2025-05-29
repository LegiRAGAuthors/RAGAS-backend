# pytest app\unit_tests\unit_tests_db\unit_tests_db_ragas_dataset.py

import pytest
from unittest import mock
from app.db.ragas_dataset import create_ragas_dataset,RagasDataset,RagasDatasetCreateResponse
from app.db.ragas_dataset import get_all_ragas_datasets,RagasDatasetListItem,get_ragas_dataset_by_id_and_user
from app.db.ragas_dataset import delete_ragas_dataset_by_id,get_ragas_dataset_detail
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import func
import datetime
import os

# # 假设UPLOAD_DIR是一个常量，指向文件保存目录
# UPLOAD_DIR = "test_upload_dir"

# @pytest.mark.asyncio
# async def test_create_ragas_dataset(mocker):
#     # 模拟文件内容
#     file_bytes = b"col1,col2,col3\n1,2,3\n4,5,6\n"
#     filename = "test_file.csv"
#     name = "Test Dataset"
#     description = "A test dataset"
#     type = 1
#     user_id = 1

#     # 模拟db会话
#     mock_db = mock.MagicMock()
    
#     # 确保 commit 是异步的
#     mock_db.commit = mock.AsyncMock()
#     mock_db.refresh = mock.AsyncMock()

#     # Mock文件操作，避免实际写入文件系统
#     mock_open = mock.mock_open()
#     mocker.patch("builtins.open", mock_open)

#     # Mock datetime
#     mocker.patch("datetime.datetime", mock.Mock(utcnow=mock.Mock(return_value=datetime.datetime(2025, 1, 1))))

#     # Mock CSV读取
#     mock_csv_reader = mock.MagicMock()
#     mock_csv_reader.return_value = iter([["col1", "col2", "col3"], [1, 2, 3], [4, 5, 6]])
#     mocker.patch("csv.reader", mock_csv_reader)

#     # 创建RagasDataset对象的返回值
#     mock_dataset = RagasDataset(
#         datasetid=1,
#         datasetname=name,
#         datanums=2,
#         createtime=datetime.datetime.utcnow(),
#         tasknum=0,
#         userid=user_id,
#         path=os.path.join(UPLOAD_DIR, f"{user_id}_1_{filename}"),
#         description=description,
#         type=type
#     )

#     # Mock db.add(), db.commit(), db.refresh()
#     mock_db.add.return_value = mock_dataset 
#     mock_db.commit.return_value = None
#     mock_db.refresh.return_value = None

#     # 调用要测试的函数
#     response = await create_ragas_dataset(
#         db=mock_db,
#         file_bytes=file_bytes,
#         filename=filename,
#         name=name,
#         description=description,
#         type=type,
#         user_id=user_id
#     )

#     # 检查文件保存路径是否正确
#     save_path = os.path.join(UPLOAD_DIR, f"{user_id}_1_{filename}")
#     mock_open.assert_called_with(save_path, "wb")
    
#     # 检查CSV读取是否正常工作
#     mock_csv_reader.assert_called_once()

#     # 检查db操作是否被正确调用
#     mock_db.add.assert_called_once_with(mock_dataset)
#     mock_db.commit.assert_called_once()
#     mock_db.refresh.assert_called_once()

#     # 检查返回值
#     assert response.id == mock_dataset.datasetid
#     assert response.name == mock_dataset.datasetname
#     assert response.description == mock_dataset.description
#     assert response.type == mock_dataset.type
# class MockRagasDataset:
#     datasetid = 1
#     datasetname = "Test Dataset"
#     datanums = 10
#     createtime = "2025-01-01"
#     type = 1
#     userid = 1

# class MockRagasDetailTask:
#     taskid = 1
#     datasetid = 1

# @pytest.mark.asyncio
# async def test_get_all_ragas_datasets(mocker):
#     # Mock the db session and query results
#     mock_db = mock.MagicMock(AsyncSession)
    
#     # Mock the results of the subquery (task_count)
#     mock_subquery_result = [1]  # Mock a task count of 1 for this dataset
#     mock_db.execute.return_value.scalars.return_value.all.return_value = [
#         (MockRagasDataset(), mock_subquery_result)
#     ]
    
#     # Mock the total count query (total number of datasets for user)
#     mock_db.execute.return_value.scalar_one.return_value = 1  # Only 1 dataset for the user
    
#     # Mock RagasDatasetListItem creation
#     mocker.patch("app.db.ragas_dataset.RagasDatasetListItem", RagasDatasetListItem)
    
#     # Call the function to test
#     response = await get_all_ragas_datasets(
#         db=mock_db,
#         user_id=1,
#         page=1,
#         size=20
#     )

#     # Check the response structure and content
#     assert "items" in response
#     assert "meta" in response
#     assert len(response["items"]) == 1  # Should be one dataset
#     assert response["meta"]["total"] == 1  # Total count should be 1
#     assert response["meta"]["total_pages"] == 1  # Total pages should be 1
#     assert response["meta"]["current_page"] == 1  # Current page is 1
#     assert response["meta"]["page_size"] == 20  # Page size is 20

#     # Validate the dataset in the response
#     dataset_item = response["items"][0]
#     assert dataset_item.id == 1  # datasetid from MockRagasDataset
#     assert dataset_item.name == "Test Dataset"  # datasetname from MockRagasDataset
#     assert dataset_item.datanums == 10  # datanums from MockRagasDataset
#     assert dataset_item.createtime == "2025-01-01"  # createtime from MockRagasDataset
#     assert dataset_item.tasknum == 1  # task_count from mock_subquery_result
#     assert dataset_item.type == "with reference"  # type from MockRagasDataset
    
#     # Ensure the database methods were called correctly
#     mock_db.execute.assert_any_call(select(func.count(RagasDataset.datasetid)).where(RagasDataset.userid == 1))
#     mock_db.execute.assert_any_call(
#         select(RagasDataset, mocker.ANY).where(RagasDataset.userid == 1).order_by(RagasDataset.createtime.desc())
#     )
# @pytest.mark.asyncio
# async def test_get_ragas_dataset_by_id_and_user(mocker):
#     # Mock the db session and query results
#     mock_db = mock.MagicMock(AsyncSession)

#     # Mock dataset object
#     mock_dataset = mock.MagicMock(spec=RagasDataset)
#     mock_dataset.datasetid = 1
#     mock_dataset.userid = 1
#     mock_dataset.datasetname = "Test Dataset"
#     mock_dataset.datanums = 10
#     mock_dataset.createtime = "2025-01-01"
    
#     # Mock the subquery result (task count)
#     mock_task_count = 5  # Assume there are 5 tasks in the dataset

#     # Mock the result of the query, where dataset is returned with the task count
#     mock_result = mock.AsyncMock()
#     mock_result.first.return_value = (mock_dataset, mock_task_count)
#     mock_db.execute.return_value = mock_result

#     # Call the function to test
#     result = await get_ragas_dataset_by_id_and_user(mock_db, datasetid=1, user_id=1)

#     # Assertions
#     assert result is not None
#     assert result.datasetid == 1
#     assert result.userid == 1
#     assert result.tasknum == 5  # The mocked task count should be assigned here
#     assert result.datasetname == "Test Dataset"
#     assert result.datanums == 10
#     assert result.createtime == "2025-01-01"

def mock_remove(path):
    pass

@pytest.mark.asyncio
async def test_delete_ragas_dataset_by_id(mocker):
    mock_db = mock.MagicMock(AsyncSession)

    mock_dataset = mock.MagicMock(spec=RagasDataset)
    mock_dataset.datasetid = 1
    mock_dataset.userid = 1
    mock_dataset.tasknum = 0
    mock_dataset.path = "/mock/path/to/file"

    mock_result = mock.MagicMock()
    mock_result.scalar_one_or_none = mock.MagicMock(return_value=mock_dataset)
    mock_db.execute.return_value = mock_result

    mocker.patch("os.remove", mock_remove)

    success, message = await delete_ragas_dataset_by_id(mock_db, datasetid=1, user_id=1)

    assert success is True
    assert message == "data deleted successfully"

mock_dataset = RagasDataset(
    datasetid=1,
    userid=1,
    path="/mock/path/to/file.csv",
    createtime=datetime.datetime(2022, 1, 1, 0, 0, 0),
)

# 模拟 CSV 文件内容
mock_csv_data = [
    {"input": "input1", "output": "output1", "contexts": "context1", "reference": "ref1", "createtime": "2022-01-01T00:00:00"},
    {"input": "input2", "output": "output2", "contexts": "context2", "reference": "ref2", "createtime": "2022-01-01T00:00:00"},
    {"input": "input3", "output": "output3", "contexts": "context3", "reference": "ref3", "createtime": "2022-01-01T00:00:00"},
    # Add more rows if needed
]

@pytest.mark.asyncio
async def test_get_ragas_dataset_detail_success(mocker):
    # Mock the db session
    mock_db = mock.MagicMock(AsyncSession)

    # Mock the result of the query (dataset found)
    mock_result = mock.MagicMock()
    mock_result.scalar_one_or_none = mock.MagicMock(return_value=mock_dataset)
    mock_db.execute.return_value = mock_result

    # Mock os.path.exists to return True (simulate the file exists)
    mocker.patch("os.path.exists", return_value=True)

    # Mock open to simulate reading the CSV file
    mocker.patch("builtins.open", mock.mock_open(read_data="input,output,contexts,reference,createtime\n" +
                                                  "\n".join([f"{row['input']},{row['output']},{row['contexts']},{row['reference']},{row['createtime']}" for row in mock_csv_data])))

    # Call the function to test with page=1 and size=2 (simulating pagination)
    page = 1
    size = 2
    result = await get_ragas_dataset_detail(mock_db, datasetid=1, user_id=1, page=page, size=size)

    # Assertions
    assert len(result) == 2  # Should return 2 items based on the page size
    assert result[0].input == "input1"
    assert result[1].input == "input2"
    assert result[0].index == 1
    assert result[1].index == 2
  
