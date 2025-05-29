
# # python -m pytest tests/test_prompt_task.py -s
import pytest
from httpx import AsyncClient
from datetime import datetime

BASE_URL = "http://localhost:8000"
USERNAME = "testuser_api"
PASSWORD = "securepass"
EMAIL = "testuser@example.com"


@pytest.mark.asyncio
async def test_prompt_task_full_flow():
    auth_headers = {}
    created_task_id = None

    # Step 1: 登录
    async with AsyncClient(base_url=BASE_URL) as ac:
        response = await ac.post(
            "/auth/token",
            data={"username": USERNAME, "password": PASSWORD},
            headers={"Content-Type": "application/x-www-form-urlencoded"}
        )
    assert response.status_code in [200, 201]
    token = response.json()["data"]["access_token"]
    auth_headers = {"Authorization": f"Bearer {token}"}
    print("[Step 1] 登录成功")

    # Step 2: 创建任务
    payload = {
        "taskname": f"测试任务_{datetime.utcnow().isoformat()}",
        "filltype": 1,
        "fillnums": 5,
        "datasetid": 24,
        "promptid": 13,
        "metricid": 31
    }
    async with AsyncClient(base_url=BASE_URL, headers=auth_headers,timeout=3600.0) as ac:
        response = await ac.post("/prompt_template/createtask", json=payload)
    assert response.status_code in [200, 201]
    created_task_id = response.json()["data"]["taskid"]
    assert created_task_id is not None
    print(f"[Step 2] 创建任务成功：task_id={created_task_id}")
    print(response.content)

    # Step 3: 获取任务列表
    async with AsyncClient(base_url=BASE_URL, headers=auth_headers) as ac:
        response = await ac.get("/prompt_template/tasklist?page=1&size=10")
    assert response.status_code == 200
    tasks = response.json()["data"]
    assert any(task["taskid"] == created_task_id for task in tasks)
    print("[Step 3] 任务列表中存在创建的任务")
    print(response.content)

    # Step 4: 获取任务详情
    async with AsyncClient(base_url=BASE_URL, headers=auth_headers) as ac:
        response = await ac.get(f"/prompt_template/taskdetail/{created_task_id}")
    assert response.status_code == 200
    detail = response.json()["data"]
    assert isinstance(detail, list)
    print("[Step 4] 获取任务详情成功")
    print(response.content)

    # Step 5: 提交评估任务详情
    payload = {
        "type": "evaluate",
        "promptcontent": "I like to eat{口味}，recommend the food of {地方}",
    }
    async with AsyncClient(base_url=BASE_URL, headers=auth_headers,timeout=3600.0) as ac:
        response = await ac.post(f"/prompt_template/taskdetailnew/{created_task_id}", json=payload)
    assert response.status_code == 200
    print("[Step 5] 提交评估成功")
    print(response.content)

    # Step 6: 提交优化任务详情
    payload = {
        "type": "optimize",
        "promptcontent": "I like to eat{口味}，recommend the food of {地方}",
    }
    async with AsyncClient(base_url=BASE_URL, headers=auth_headers,timeout=3600.0) as ac:
        response = await ac.post(f"/prompt_template/taskdetailnew/{created_task_id}", json=payload)
    assert response.status_code == 200
    print("[Step 6] 提交优化成功")
    print(response.content)

    new_taskname = "Updated Task Name"
    payload = {
        "taskname": new_taskname
    }
    
    async with AsyncClient(base_url=BASE_URL, headers=auth_headers) as ac:
        response = await ac.post(
            f"/prompt_task/rename/{created_task_id}",
            json=payload,
            headers=auth_headers
        )

    # 检查任务重命名的响应
    assert response.status_code == 200, f"重命名任务失败: {response.status_code}, {response.text}"
    response_json = response.json()
    # 检查任务名称是否更新
    data = response_json["data"]
    assert data["taskname"] == new_taskname, f"任务名称未更新: {data['taskname']}"
    print("✅ 任务重命名成功，任务信息已更新")

    # Step 7: 删除任务
    async with AsyncClient(base_url=BASE_URL, headers=auth_headers) as ac:
        response = await ac.delete(f"/prompt_template/task/{created_task_id}")
    assert response.status_code == 200
    assert response.json()["message"] == "Task deleted successfully"
    print("[Step 7] 删除任务成功")
    print(response.content)
