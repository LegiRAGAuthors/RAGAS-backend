# python -m pytest tests/test_full_ragas_flow.py -s

import pytest
import os
from httpx import AsyncClient
from datetime import datetime
from sqlalchemy import text

# 配置
BASE_URL = "http://localhost:8002"
USERNAME = "testuser_api_ragas"
PASSWORD = "securepass"
EMAIL = "testuser@example.com"

# 全局变量
auth_headers = {}
created_prompt_metric_id = None
created_ragas_metric_id = None
created_dataset_id = None
created_task_id = None

@pytest.mark.asyncio
async def test_full_flow():
    global auth_headers, created_prompt_metric_id, created_ragas_metric_id, created_dataset_id, created_task_id

    print("\n🛫 测试开始：RAGAS 全流程测试")

    # 注册
    print("📝 Step 1: 注册用户")
    async with AsyncClient(base_url=BASE_URL) as ac:
        payload = {"username": USERNAME, "password": PASSWORD, "email": EMAIL}
        response = await ac.post("/auth/register", json=payload)
    if response.status_code == 409:
        print("🟡 用户已存在，跳过注册")
    else:
        assert response.status_code in (200, 201)
        print("✅ 注册成功")

    # 登录
    print("🔐 Step 2: 登录获取 Token")
    async with AsyncClient(base_url=BASE_URL) as ac:
        response = await ac.post(
            "/auth/token",
            data={"username": USERNAME, "password": PASSWORD},
            headers={"Content-Type": "application/x-www-form-urlencoded"}
        )
    assert response.status_code in (200, 201)
    token = response.json()["data"]["access_token"]
    auth_headers = {"Authorization": f"Bearer {token}"}
    print("✅ 登录成功，Token 获取完成")

    # 创建自定义 Prompt 指标
    print("📏 Step 3: 创建自定义 Prompt 指标")
    payload = {
        "metricname": f"PromptTestMetric_{datetime.utcnow().isoformat()}",
        "metricdescription": "测试 Prompt 自定义指标",
        "user_defined_type": 0,
        "definition": "output should contain the answer"
    }
    async with AsyncClient(base_url=BASE_URL, headers=auth_headers) as ac:
        response = await ac.post("/metrics/user-defined/prompt", json=payload)
    assert response.status_code == 200
    created_prompt_metric_id = response.json()["data"]["metricid"]
    print(f"✅ 创建 Prompt 指标成功，ID={created_prompt_metric_id}")

    # 创建自定义 RAGAS 指标
    print("📏 Step 4: 创建自定义 RAGAS 指标")
    payload = {
        "metricname": f"RagasTestMetric_{datetime.utcnow().isoformat()}",
        "metricdescription": "测试 Ragas 自定义指标",
        "user_defined_type": 1,
        "score1_description": "极差",
        "score2_description": "较差",
        "score3_description": "一般",
        "score4_description": "良好",
        "score5_description": "优秀"
    }
    async with AsyncClient(base_url=BASE_URL, headers=auth_headers) as ac:
        response = await ac.post("/metrics/user-defined/ragas", json=payload)
    assert response.status_code == 200
    created_ragas_metric_id = response.json()["data"]["metricid"]
    print(f"✅ 创建 RAGAS 指标成功，ID={created_ragas_metric_id}")

    # 上传测试数据集
    print("📂 Step 5: 上传 RAGAS 测试数据集")
    test_csv_content = (
        "input,output,contexts\n"
        "What is the capital of France?,Paris is the capital of France.,Paris\n"
        "Who wrote Hamlet?,William Shakespeare wrote Hamlet.,William Shakespeare\n"
        "What is the highest mountain in the world?,Mount Everest is the highest mountain.,Mount Everest"
    )
    test_csv_path = "test_ragas.csv"
    with open(test_csv_path, "w", encoding="utf-8") as f:
        f.write(test_csv_content)

    with open(test_csv_path, "rb") as f:
        files = {"file": (test_csv_path, f, "text/csv")}
        data = {"name": "新版测试RAGAS数据集", "description": "用于RAGAS接口测试", "type": 1}
        async with AsyncClient(base_url=BASE_URL, headers=auth_headers) as ac:
            response = await ac.post("/ragas/createDataset", files=files, data=data)
    os.remove(test_csv_path)

    assert response.status_code == 200
    created_dataset_id = response.json()["data"]["id"]
    print(f"✅ 上传数据集成功，ID={created_dataset_id}")

    # 创建任务
    print("🛠️ Step 6: 创建 RAGAS 任务")
    payload = {
        "taskname": "test-task",
        "datasetid": created_dataset_id,
        "metricids": [created_prompt_metric_id, created_ragas_metric_id],
        "description": "Testing task",
    }
    async with AsyncClient(base_url=BASE_URL, headers=auth_headers, timeout=500) as ac:
        response = await ac.post("/ragas/tasks", json=payload)
    assert response.status_code in (200, 201)
    created_task_id = response.json()["data"]["id"]
    print(f"✅ 创建任务成功，ID={created_task_id}")

    # 查询任务列表
    print("📋 Step 7: 查询任务列表")
    async with AsyncClient(base_url=BASE_URL, headers=auth_headers) as ac:
        response = await ac.get("/ragas/tasks")
    assert response.status_code == 200
    assert "tasks" in response.json()["data"]
    print("✅ 查询任务列表成功")

    # 查询任务详情
    print("🔍 Step 8: 查询任务详情")
    async with AsyncClient(base_url=BASE_URL, headers=auth_headers) as ac:
        response = await ac.get(f"/ragas/tasks/{created_task_id}")
    assert response.status_code == 200
    print("✅ 查询任务详情成功")

    # 查询所有 epochs
    print("⏳ Step 9: 查询任务所有 Epochs")
    async with AsyncClient(base_url=BASE_URL, headers=auth_headers) as ac:
        response = await ac.get(f"/ragas/tasks/all/{created_task_id}")
    assert response.status_code == 200
    print("✅ 查询所有 Epochs 成功")

    # 添加新 epoch
    print("➕ Step 10: 给任务添加新 Epoch")
    payload = {
        "datasetid": created_dataset_id,
        "taskname": "原任务名",
        "description": "原描述"
    }
    async with AsyncClient(base_url=BASE_URL, headers=auth_headers, timeout=500) as ac:
        response = await ac.post(f"/ragas/newepoch/{created_task_id}", json=payload)
    assert response.status_code in (200, 201)
    print("✅ 添加新 Epoch 成功")

    # 查询 epoch 详情
    print("🔎 Step 11: 查询 Epoch 详情")
    async with AsyncClient(base_url=BASE_URL, headers=auth_headers) as ac:
        response = await ac.get(f"/ragas/tasks/{created_task_id}/epochs/1/details")
    assert response.status_code == 200
    print("✅ 查询 Epoch 详情成功")

    # 查询可用于新 epoch 的数据集
    print("📚 Step 12: 查询可用于新 Epoch 的数据集")
    async with AsyncClient(base_url=BASE_URL, headers=auth_headers) as ac:
        response = await ac.get(f"/datasets/ragas/newepoch/{created_task_id}/list")
    assert response.status_code == 200
    print("✅ 查询可用数据集成功")

    # 修改任务名称
    print("✏️ Step 13: 修改任务名称和描述")
    payload = {
        "taskname": "Updated Task Name",
        "description": "Updated description for the task."
    }
    async with AsyncClient(base_url=BASE_URL, headers=auth_headers) as ac:
        response = await ac.post(f"/ragas/rename/{created_task_id}", json=payload)
    assert response.status_code == 200
    print("✅ 修改任务名称成功")

    print("\n🎉✅ RAGAS 全流程测试全部通过！")
