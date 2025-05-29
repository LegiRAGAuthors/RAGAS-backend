# test_metrics.py
# 运行方式：python -m pytest tests/test_metrics.py -s

import pytest
from httpx import AsyncClient
from datetime import datetime

BASE_URL = "http://localhost:8000"
USERNAME = "testuser_api"
PASSWORD = "securepass"
auth_headers = {}
created_prompt_metric_id = None
created_ragas_metric_id = None

@pytest.mark.asyncio
async def test_login_user():
    global auth_headers
    async with AsyncClient(base_url=BASE_URL) as ac:
        response = await ac.post(
            "/auth/token",
            data={"username": USERNAME, "password": PASSWORD},
            headers={"Content-Type": "application/x-www-form-urlencoded"}
        )
    assert response.status_code in [200, 201]
    token = response.json()["data"]["access_token"]
    auth_headers = {"Authorization": f"Bearer {token}"}
    print(auth_headers)

# @pytest.mark.asyncio
# async def test_get_system_metrics():
#     async with AsyncClient(base_url=BASE_URL, headers=auth_headers) as ac:
#         response = await ac.get("/metrics/system/list")
#     assert response.status_code == 200
#     assert isinstance(response.json()["data"], list)

@pytest.mark.asyncio
async def test_get_system_prompt_metrics():
    async with AsyncClient(base_url=BASE_URL, headers=auth_headers) as ac:
        response = await ac.get("/metrics/system/prompt/list")
    print(response)
    assert response.status_code == 200
    assert isinstance(response.json()["data"], list)

@pytest.mark.asyncio
async def test_get_system_ragas_metrics_by_datasetid():
    test_dataset_id = 111  # 替换为数据库中存在的合法 ID
    async with AsyncClient(base_url=BASE_URL, headers=auth_headers) as ac:
        response = await ac.get(f"/metrics/system/ragas/{test_dataset_id}/list")
    assert response.status_code == 200
    assert isinstance(response.json()["data"], list)

@pytest.mark.asyncio
async def test_create_prompt_metric():
    global created_prompt_metric_id
    payload = {
        "metricname": f"PromptTestMetric_{datetime.utcnow().isoformat()}",
        "metricdescription": "测试 Prompt 自定义指标",
        "user_defined_type": 0,
        "definition": "output should contain the answer"
    }
    async with AsyncClient(base_url=BASE_URL, headers=auth_headers) as ac:
        response = await ac.post("/metrics/user-defined/prompt", json=payload)
    # print("response.status_code:", response.status_code)
    # print("response.json():", response.json())

    assert response.status_code == 200
    data = response.json()["data"]
    created_prompt_metric_id = data["metricid"]
    assert data["metricname"].startswith("PromptTestMetric")

@pytest.mark.asyncio
async def test_create_ragas_metric():
    global created_ragas_metric_id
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
    print("response.status_code:", response.status_code)
    print("response.json():", response.json())

    assert response.status_code == 200
    data = response.json()["data"]
    created_ragas_metric_id = data["metricid"]
    assert data["metricname"].startswith("RagasTestMetric")

@pytest.mark.asyncio
async def test_get_user_prompt_metrics():
    async with AsyncClient(base_url=BASE_URL, headers=auth_headers) as ac:
        response = await ac.get("/metrics/user-defined/prompt/list?page=1&size=10")
    assert response.status_code == 200
    assert isinstance(response.json()["data"], list)

@pytest.mark.asyncio
async def test_get_user_ragas_metrics():
    async with AsyncClient(base_url=BASE_URL, headers=auth_headers) as ac:
        response = await ac.get("/metrics/user-defined/ragas/list?page=1&size=10")
    assert response.status_code == 200
    assert isinstance(response.json()["data"], list)

@pytest.mark.asyncio
async def test_get_all_user_prompt_metrics():
    async with AsyncClient(base_url=BASE_URL, headers=auth_headers) as ac:
        response = await ac.get("/metrics/user-defined/prompt/listall")
    assert response.status_code == 200
    assert isinstance(response.json()["data"], list)

@pytest.mark.asyncio
async def test_get_all_user_ragas_metrics():
    async with AsyncClient(base_url=BASE_URL, headers=auth_headers) as ac:
        response = await ac.get("/metrics/user-defined/ragas/listall")
    assert response.status_code == 200
    assert isinstance(response.json()["data"], list)

@pytest.mark.asyncio
async def test_delete_prompt_metric():
    async with AsyncClient(base_url=BASE_URL, headers=auth_headers) as ac:
        response = await ac.delete(f"/metrics/{created_prompt_metric_id}")
    assert response.status_code == 200
   
@pytest.mark.asyncio
async def test_delete_ragas_metric():
    async with AsyncClient(base_url=BASE_URL, headers=auth_headers) as ac:
        response = await ac.delete(f"/metrics/{created_ragas_metric_id}")
    assert response.status_code == 200
   