# python -m pytest tests/test_ragas_dataset.py -s
import pytest
import os
from httpx import AsyncClient
from datetime import datetime

BASE_URL = "http://localhost:8000"  # 替换为你的实际服务地址
USERNAME = "testuser_api"
PASSWORD = "securepass"

auth_headers = {}

@pytest.mark.asyncio
async def test_ragas_dataset_full_flow():
    global auth_headers

    # Step 1: 登录获取 token
    async with AsyncClient(base_url=BASE_URL) as ac:
        response = await ac.post(
            "/auth/token",
            data={"username": USERNAME, "password": PASSWORD},
            headers={"Content-Type": "application/x-www-form-urlencoded"}
        )
    assert response.status_code == 200
    token = response.json()["data"]["access_token"]
    auth_headers = {"Authorization": f"Bearer {token}"}

    # Step 2: 上传 RAGAS 数据集
    test_csv_content = (
        "input,output,contexts\n"
        "What is the capital of France?,Paris is the capital of France.,Paris\n"
        "Who wrote Hamlet?,William Shakespeare wrote Hamlet.,William Shakespeare\n"
        "What is the highest mountain in the world?,Mount Everest is the highest mountain.,Mount Everest"
    )
    with open("test_ragas.csv", "w", encoding="utf-8") as f:
        f.write(test_csv_content)

    with open("test_ragas.csv", "rb") as f:
        files = {
            "file": ("test_ragas.csv", f, "text/csv")
        }
        data = {
            "name": "新版测试RAGAS数据集",
            "description": "用于RAGAS接口测试",
            "type": 1
        }
        async with AsyncClient(base_url=BASE_URL, headers=auth_headers) as ac:
            response = await ac.post("/ragas/createDataset", files=files, data=data)

    os.remove("test_ragas.csv")
    assert response.status_code == 200
    response_data = response.json()["data"]
    dataset_id = response_data["id"]
    assert dataset_id is not None

    # Step 3: 查询所有 RAGAS 数据集
    async with AsyncClient(base_url=BASE_URL, headers=auth_headers) as ac:
        response = await ac.get("/ragas/allDatasets?page=1&size=10")
    assert response.status_code == 200
    datasets = response.json()["data"]
    async with AsyncClient(base_url=BASE_URL, headers=auth_headers) as ac:
        response = await ac.get("/ragas/choose/allDatasets")
    assert response.status_code == 200
    datasets = response.json()["data"]

    if isinstance(datasets, dict) and "items" in datasets:
        datasets = datasets["items"]
    assert any(d.get("id") == dataset_id for d in datasets if isinstance(d, dict))

    # Step 4: 删除某一行数据（比如第1行）
    async with AsyncClient(base_url=BASE_URL, headers=auth_headers) as ac:
        response = await ac.delete(f"/ragas/{dataset_id}/1")
    assert response.status_code == 200
    assert response.json()["message"] == "data deleted successfully"

    # Step 5: 查询数据详情分页接口
    async with AsyncClient(base_url=BASE_URL, headers=auth_headers) as ac:
        response = await ac.get(f"/ragas/datasetDetail/{dataset_id}?page=1&size=2")
    assert response.status_code == 200
    data = response.json()["data"]
    assert len(data["data"]) <= 2
    for item in data["data"]:
        assert "index" in item
        assert "input" in item
        assert "output" in item
        assert "contexts" in item
        assert "reference" in item
        assert "createtime" in item
    

    # Step 6: （可选）删除整个数据集（如需清理）
    # async with AsyncClient(base_url=BASE_URL, headers=auth_headers) as ac:
    #     response = await ac.delete(f"/ragas/{dataset_id}")
    # assert response.status_code == 200
