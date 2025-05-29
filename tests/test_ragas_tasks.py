#python -m pytest tests/test_ragas_tasks.py -k test_full_flow -s

import pytest
from httpx import AsyncClient
from datetime import datetime
import os
import csv

BASE_URL = "http://127.0.0.1:8000"
USERNAME = "testuser_api"
PASSWORD = "securepass"
EMAIL = "testuser@example.com"

# 全局状态
auth_headers = {}
created_task_id = None
# MOCK_DATASET_FILENAME = "mock_dataset.csv"
# MOCK_DATASET_PATH = os.path.join("uploads", "ragas", MOCK_DATASET_FILENAME)
EXISTING_DATASET_ID = 122  # 我们将模拟数据库中存在 datasetid 为 1 的记录

# # 模拟数据集内容
# MOCK_DATASET_CONTENT = [
#     {"input": "What is the capital of France?", "output": "Paris is the capital of France.", "reference": "Paris"},
#     {"input": "Who wrote Hamlet?", "output": "William Shakespeare wrote Hamlet.", "reference": "William Shakespeare"},
#     {"input": "What is the highest mountain in the world?", "output": "Mount Everest is the highest mountain.", "reference": "Mount Everest"},
# ]

# # 确保 uploads\ragas 目录存在并创建模拟数据文件
# os.makedirs(os.path.dirname(MOCK_DATASET_PATH), exist_ok=True)
# with open(MOCK_DATASET_PATH, 'w', newline='', encoding='utf-8') as csvfile:
#     fieldnames = ["input", "output", "reference"]
#     writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
#     writer.writeheader()
#     writer.writerows(MOCK_DATASET_CONTENT)



@pytest.mark.asyncio
async def test_register_user():
    payload = {
        "username": USERNAME,
        "password": PASSWORD,
        "email": EMAIL
    }
    async with AsyncClient(base_url=BASE_URL) as ac:
        response = await ac.post("/auth/register", json=payload)

    if response.status_code == 409:
        print("用户已存在，跳过注册")
    else:
        assert response.status_code in (200, 201), f"注册失败: {response.status_code}, {response.text}"
        assert response.json()["message"] == "User created"

@pytest.mark.asyncio
async def test_login_user():
    global auth_headers
    async with AsyncClient(base_url=BASE_URL) as ac:
        response = await ac.post(
            "/auth/token",
            data={"username": USERNAME, "password": PASSWORD},
            headers={"Content-Type": "application/x-www-form-urlencoded"}
        )

    assert response.status_code in (200, 201), f"登录失败: {response.status_code}, {response.text} - {response.json()}" # 打印更详细的错误信息
    token = response.json()["data"]["access_token"]
    auth_headers = {"Authorization": f"Bearer {token}"}

@pytest.mark.asyncio
async def test_create_ragas_task():
    global created_task_id
    payload = {
        "taskname": "test-task",
        "datasetid": EXISTING_DATASET_ID,  # 假设数据库中存在 ID 为 1 的 dataset
        "metricids": [14,15],
        "description": "Testing task",
    }
    async with AsyncClient(base_url=BASE_URL, timeout=500) as ac: # 将超时时间设置为 60 秒
        response = await ac.post("/ragas/tasks", json=payload, headers=auth_headers)

    assert response.status_code in (200, 201), f"任务创建失败: {response.status_code}, {response.text}"
    created_task_id = response.json()["data"]["id"]
    print("test_create_ragas_task:")
    print(response.content)

@pytest.mark.asyncio
async def test_get_ragas_tasks():
    async with AsyncClient(base_url=BASE_URL) as ac:
        response = await ac.get("/ragas/tasks", headers=auth_headers)

    assert response.status_code == 200 or response.status_code == 201
    assert "tasks" in response.json()["data"]
    # print("test_get_ragas_tasks:")
    # print(response.content)

@pytest.mark.asyncio
async def test_get_task_detail():
    global created_task_id
    async with AsyncClient(base_url=BASE_URL) as ac:
        response = await ac.get(f"/ragas/tasks/{created_task_id}", headers=auth_headers)
        print("test_get_task_detail:")
        print(response.content)

    assert response.status_code == 200 or response.status_code == 201


@pytest.mark.asyncio
async def test_get_task_all_epochs():
    global created_task_id
    async with AsyncClient(base_url=BASE_URL) as ac:
        response = await ac.get(f"/ragas/tasks/all/{created_task_id}", headers=auth_headers)
        # print("test_get_task_all_epochs:")
        # print(response.content)

    assert response.status_code == 200 or response.status_code == 201


# @pytest.mark.asyncio
# async def test_delete_ragas_task():
#     global created_task_id
#     assert created_task_id is not None, "未创建有效的任务"

#     assert auth_headers, "未设置 auth_headers，请先登录获取 token"

#     async with AsyncClient(base_url=BASE_URL) as ac:
#         url = f"/ragas/tasks/{created_task_id}"
#         response = await ac.delete(url, headers=auth_headers)

#     assert response.status_code in (200, 201)


@pytest.mark.asyncio
async def test_add_epoch_to_task():
    global created_task_id
    assert created_task_id is not None, "未创建有效的任务"
    print(f"尝试向任务 ID: {created_task_id} 添加新轮次")
    print(f"使用的认证 headers: {auth_headers}") # 打印认证 headers

    payload = {
        "datasetid": EXISTING_DATASET_ID, # 再次使用相同的 dataset ID
        "taskname":"原任务名",
        "description":"原描述"
    }

    async with AsyncClient(base_url=BASE_URL, timeout=10000) as ac:
        response = await ac.post(
            f"/ragas/newepoch/{created_task_id}",
            json=payload,
            headers=auth_headers
        )

    assert response.status_code in (200, 201), f"添加新轮次失败: {response.status_code}, {response.text}"
    print("\n\ntest_add_epoch_to_task:")
    print(response.content)
    # print("✅ 成功添加新epoch:", response.json())


@pytest.mark.asyncio
async def test_get_epoch_detail():
    global created_task_id
    epoch_id = 1

    async with AsyncClient(base_url=BASE_URL) as ac:
        response = await ac.get(
            f"/ragas/tasks/{created_task_id}/epochs/{epoch_id}/details",
            headers=auth_headers
        )

    assert response.status_code in (200, 201), f"获取失败: {response.status_code}, {response.text}"
    # print("test_get_epoch_detail")
    # print(response.content)
    # print("✅ 获取 epoch 详情:", response.json())

@pytest.mark.asyncio
async def test_get_available_datasets_for_new_epoch():
    global created_task_id
    assert created_task_id is not None, "未创建有效的任务"

    async with AsyncClient(base_url=BASE_URL) as ac:
        response = await ac.get(
            f"/datasets/ragas/newepoch/{created_task_id}/list",
            headers=auth_headers
        )

    assert response.status_code in (200, 201), f"获取可用于新轮次的数据集失败: {response.status_code}, {response.text}"
    data = response.json()["data"]
    assert isinstance(data, list), "返回的数据应为列表"
    for item in data:
        assert "id" in item and "name" in item and "type" in item, "数据字段缺失"
        print(f"可选数据集: ID={item['id']} 名称={item['name']} 类型={item['type']}")

@pytest.mark.asyncio
async def test_rename_task():
    global created_task_id
    assert created_task_id is not None, "未创建有效的任务"
    print(f"尝试重命名任务 ID: {created_task_id}")

    # 新任务名称和描述
    new_taskname = "Updated Task Name"
    new_description = "Updated description for the task."

    # 请求体
    payload = {
        "taskname": new_taskname,
        "description": new_description
    }

    # 测试：尝试重命名任务
    async with AsyncClient(base_url=BASE_URL) as ac:
        response = await ac.post(
            f"/ragas/rename/{created_task_id}",
            json=payload,
            headers=auth_headers
        )

    # 检查响应码
    assert response.status_code in (200, 201), f"重命名任务失败: {response.status_code}, {response.text}"

    # 检查响应内容
    response_json = response.json()
    assert response.status_code in (200, 201), f"错误的返回代码: {response_json}"
   
    # 确认数据部分
    data = response_json["data"]
    print("✅ 任务重命名成功，任务信息已更新")



@pytest.mark.asyncio
async def test_full_flow():
    await test_register_user()
    await test_login_user()
    await test_create_ragas_task()
    await test_get_ragas_tasks()
    await test_get_task_detail()
    await test_get_task_all_epochs()
    await test_add_epoch_to_task()
    await test_get_epoch_detail()
    await test_rename_task()
    await test_get_available_datasets_for_new_epoch()
    
   # await test_delete_ragas_task()
