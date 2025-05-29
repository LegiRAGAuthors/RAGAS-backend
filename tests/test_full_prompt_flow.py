# python -m pytest tests/test_full_prompt_flow.py -s
import pytest
import os
from httpx import AsyncClient
from datetime import datetime

BASE_URL = "http://localhost:8002"
USERNAME = "testuser_api_prompt"
PASSWORD = "securepass"
EMAIL = "testuser@example.com"

# 全局变量
auth_headers = {}
created_prompt_id = None
created_dataset_id = None
created_metric_id = None
created_task_id = None

@pytest.mark.asyncio
async def test_full_prompt_flow():
    global auth_headers, created_prompt_id, created_dataset_id, created_metric_id, created_task_id

    print("\n🛫 测试开始：Prompt 全流程测试")

    # Step 1. 注册
    print("📝 Step 1: 注册用户")
    async with AsyncClient(base_url=BASE_URL) as ac:
        payload = {"username": USERNAME, "password": PASSWORD, "email": EMAIL}
        response = await ac.post("/auth/register", json=payload)
    if response.status_code == 409:
        print("🟡 用户已存在，跳过注册")
    else:
        assert response.status_code in [200, 201]
        print("✅ 注册成功")

    # Step 2. 登录
    print("🔐 Step 2: 登录获取 Token")
    async with AsyncClient(base_url=BASE_URL) as ac:
        response = await ac.post(
            "/auth/token",
            data={"username": USERNAME, "password": PASSWORD},
            headers={"Content-Type": "application/x-www-form-urlencoded"}
        )
    assert response.status_code in [200, 201]
    token = response.json()["data"]["access_token"]
    auth_headers = {"Authorization": f"Bearer {token}"}
    print("✅ 登录成功，Token 获取完成")

    # Step 3. 创建 Prompt 模板
    print("🧩 Step 3: 创建 Prompt 模板")
    payload = {
        "name": f"test_prompt_{datetime.utcnow().isoformat()}",
        "content": "I like to eat{口味}，recommend the food of {地方}"
    }
    async with AsyncClient(base_url=BASE_URL, headers=auth_headers) as ac:
        response = await ac.post("/prompt_templates", json=payload)
    assert response.status_code == 200
    created_prompt_id = response.json()["data"]["promptid"]
    print(f"✅ 创建 Prompt 模板成功，ID={created_prompt_id}")

    # Step 4. 创建自定义指标
    print("📏 Step 4: 创建自定义指标")
    payload = {
        "metricname": f"PromptTestMetric_{datetime.utcnow().isoformat()}",
        "metricdescription": "测试 Prompt 自定义指标",
        "user_defined_type": 0,
        "definition": "output should contain the answer"
    }
    async with AsyncClient(base_url=BASE_URL, headers=auth_headers) as ac:
        response = await ac.post("/metrics/user-defined/prompt", json=payload)
    assert response.status_code == 200
    created_metric_id = response.json()["data"]["metricid"]
    print(f"✅ 创建自定义指标成功，ID={created_metric_id}")

    # Step 5. 上传 Prompt 数据集
    print("📂 Step 5: 上传 Prompt 数据集")
    test_csv_content = "口味,地方\n爱吃辣,江苏\n爱吃甜,湖北\n"
    with open("test_prompt_dataset.csv", "w", encoding="utf-8") as f:
        f.write(test_csv_content)

    with open("test_prompt_dataset.csv", "rb") as f:
        files = {
            "file": ("test_prompt_dataset.csv", f, "text/csv"),
            "name": (None, "口味"),
            "description": (None, "口味推荐美食数据集")
        }
        async with AsyncClient(base_url=BASE_URL, headers=auth_headers) as ac:
            response = await ac.post("/prompt/createDataset", files=files)
    os.remove("test_prompt_dataset.csv")

    assert response.status_code == 200
    created_dataset_id = response.json()["data"]["id"]
    print(f"✅ 上传数据集成功，ID={created_dataset_id}")

    # Step 6. 创建 Prompt 任务
    print("🛠️ Step 6: 创建 Prompt 任务")
    payload = {
        "taskname": f"测试任务_{datetime.utcnow().isoformat()}",
        "filltype": 1,
        "fillnums": 5,
        "datasetid": created_dataset_id,
        "promptid": created_prompt_id,
        "metricid": created_metric_id
    }
    async with AsyncClient(base_url=BASE_URL, headers=auth_headers, timeout=3600.0) as ac:
        response = await ac.post("/prompt_template/createtask", json=payload)
    assert response.status_code in [200, 201]
    created_task_id = response.json()["data"]["taskid"]
    print(f"✅ 创建任务成功，ID={created_task_id}")

    # Step 7. 提交评估/优化任务
    print("📈 Step 7: 提交评估与优化任务")
    for task_type in ["evaluate", "optimize"]:
        print(f"🔎 提交 {task_type} 请求")
        payload = {"type": task_type, "promptcontent": "I like to eat{口味}，recommend the food of {地方}"}
        async with AsyncClient(base_url=BASE_URL, headers=auth_headers, timeout=3600.0) as ac:
            response = await ac.post(f"/prompt_template/taskdetailnew/{created_task_id}", json=payload)
        assert response.status_code == 200
        print(f"✅ {task_type} 请求成功")

    # Step 8. 任务改名
    print("✏️ Step 8: 修改任务名称")
    payload = {"taskname": "Updated Task Name"}
    async with AsyncClient(base_url=BASE_URL, headers=auth_headers) as ac:
        response = await ac.post(f"/prompt_task/rename/{created_task_id}", json=payload)
    assert response.status_code == 200
    assert response.json()["data"]["taskname"] == "Updated Task Name"
    print("✅ 任务改名成功")

    # Step 9. 删除任务
    print("🗑️ Step 9: 删除任务")
    async with AsyncClient(base_url=BASE_URL, headers=auth_headers) as ac:
        response = await ac.delete(f"/prompt_template/task/{created_task_id}")
    assert response.status_code == 200
    print("✅ 删除任务成功")

    # Step 10. 喜欢/取消喜欢模板
    print("❤️ Step 10: 点赞与取消点赞 Prompt 模板")
    for action in ["like", "unlike"]:
        print(f"🔄 执行 {action} 操作")
        payload = {"action": action}
        async with AsyncClient(base_url=BASE_URL, headers=auth_headers) as ac:
            response = await ac.put(f"/prompt_template/like/{created_prompt_id}", json=payload)
        assert response.status_code == 200
        print(f"✅ {action} 操作成功")

    # Step 11. 重命名 Prompt 模板
    print("📝 Step 11: 修改 Prompt 模板名称与内容")
    payload = {
        "name": "Updated Prompt Template Name",
        "content": "Updated content with {口味} and {地方}"
    }
    async with AsyncClient(base_url=BASE_URL, headers=auth_headers) as ac:
        response = await ac.post(f"/prompt_template/rename/{created_prompt_id}", json=payload)
    assert response.status_code == 200
    assert response.json()["data"]["promptname"] == "Updated Prompt Template Name"
    print("✅ 修改 Prompt 模板成功")

    # Step 12. 测试重命名不存在的 Prompt 模板
    print("🚫 Step 12: 测试重命名不存在的 Prompt 模板")
    non_existent_prompt_id = 99999
    payload = {
        "name": "NonExistTemplate",
        "content": "NonExistContent"
    }
    async with AsyncClient(base_url=BASE_URL, headers=auth_headers) as ac:
        response = await ac.post(f"/prompt_template/rename/{non_existent_prompt_id}", json=payload)
    assert response.status_code == 404
    print("✅ 测试重命名不存在的模板返回 404 成功")

    print("\n🎉✅ 全流程测试全部通过！")

