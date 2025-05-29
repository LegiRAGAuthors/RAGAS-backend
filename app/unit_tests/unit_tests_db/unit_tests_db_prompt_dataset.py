
# pytest app\unit_tests\unit_tests_db\unit_tests_db_prompt_dataset.py
import pytest
import datetime
from unittest import mock
from app.models.prompt_dataset import PromptDataset
from app.models.prompt_task import PromptGeneralTask
from app.schemas.prompt_dataset import PromptDatasetCreateResponse
from app.db.prompt_dataset import create_prompt_dataset,get_prompt_datasets_by_user,delete_prompt_dataset_by_id 
from sqlalchemy.ext.asyncio import AsyncSession


@pytest.mark.asyncio
async def test_create_prompt_dataset():

    db = mock.MagicMock(AsyncSession)
    file_bytes = b"col1,col2\nvalue1,value2\nvalue3,value4\n" 
    filename = "test_dataset.csv"
    name = "Test Dataset"
    description = "A test dataset"
    user_id = 1

    mock_dataset = mock.MagicMock(spec=PromptDataset)
    mock_dataset.datasetid = 123  
    db.refresh.return_value = mock_dataset  

    db.add = mock.MagicMock()
    db.commit = mock.AsyncMock()
    db.refresh = mock.AsyncMock()

  
    db.refresh.side_effect = lambda dataset: setattr(dataset, 'datasetid', 123)  

    response = await create_prompt_dataset(
        db=db,
        file_bytes=file_bytes,
        filename=filename,
        name=name,
        description=description,
        user_id=user_id
    )


    assert isinstance(response, PromptDatasetCreateResponse)
    assert response.name == name
    assert response.description == description
    assert response.id == 123 


    db.add.assert_called_once()
    db.commit.assert_called_once()


    dataset_instance = db.add.call_args[0][0]
    assert dataset_instance.datasetname == name
    assert dataset_instance.datanums == 2  
    assert dataset_instance.userid == user_id
    assert dataset_instance.description == description

# @pytest.mark.asyncio
# async def test_get_prompt_datasets_by_user(mocker):
#     # 模拟数据库 session 和返回值
#     mock_db = mock.MagicMock(AsyncSession)

#     # 让 execute 支持异步
#     mock_db.execute = mock.AsyncMock()

#     # 假设数据库中有两个数据集
#     mock_datasets = [
#         PromptDataset(datasetid=1, datasetname="Dataset 1", datanums=100, createtime="2024-01-01", userid=1),
#         PromptDataset(datasetid=2, datasetname="Dataset 2", datanums=200, createtime="2024-02-01", userid=1),
#     ]

#     # 修改这里，模拟查询 PromptDataset 和 PromptGeneralTask 任务数量的结果
#     mock_db.execute.return_value.all.return_value = [
#         (mock_datasets[0], 2),  # Dataset 1 has 2 tasks
#         (mock_datasets[1], 1),  # Dataset 2 has 1 task
#     ]

#     # 模拟计算总记录数
#     mock_total_count = mock.AsyncMock()
#     mock_total_count.scalar_one.return_value = 2  # 模拟异步返回 2
#     mock_db.execute.return_value = mock_total_count

#     # 运行函数
#     result = await get_prompt_datasets_by_user(mock_db, user_id=1, page=1, size=20)

#     # 验证查询的结果
#     assert result["meta"]["total"] == 2
#     assert result["meta"]["total_pages"] == 1
#     assert result["meta"]["current_page"] == 1
#     assert len(result["items"]) == 2

#     # 检查返回的数据集
#     assert result["items"][0].id == 1
#     assert result["items"][0].tasknum == 2
#     assert result["items"][1].id == 2
#     assert result["items"][1].tasknum == 1

# @pytest.mark.asyncio
# async def test_delete_prompt_dataset_by_id_success():
#     # 模拟数据库会话
#     db = mock.MagicMock(AsyncSession)

#     # 模拟数据集
#     dataset = PromptDataset(datasetid=1, userid=1, path="/fake/path/to/dataset")
    
#     # 模拟数据库查询返回数据集
#     db.execute.return_value.scalar_one_or_none.return_value = dataset
    
#     # 模拟查询任务表
#     db.execute.return_value.scalar_one.return_value = 0  # 关联任务数量为 0

#     # 模拟 os.remove 成功
#     with mock.patch("os.remove") as mock_remove:
#         result = await delete_prompt_dataset_by_id(db, datasetid=1, user_id=1)
        
#         # 验证文件删除
#         mock_remove.assert_called_once_with(dataset.path)
        
#         # 验证返回结果
#         assert result == (True, "data deleted successfully")
#         db.delete.assert_called_once_with(dataset)
#         db.commit.assert_called_once()
