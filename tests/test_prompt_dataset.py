#python -m pytest tests/test_prompt_dataset.py -s
import pytest
from httpx import AsyncClient
import os

BASE_URL = "http://localhost:8000"
USERNAME = "testuser_api"
PASSWORD = "securepass"
EMAIL = "testuser@example.com"

auth_headers = {}

@pytest.mark.asyncio
async def test_prompt_dataset_full_flow():
    # Step 1: 登录，获取 token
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

    # Step 2: 上传数据集
    test_csv_content = "口味,地方\n爱吃辣,江苏\n爱吃甜,湖北\n"
    with open("test_dataset.csv", "w", encoding="utf-8") as f:
        f.write(test_csv_content)

    with open("test_dataset.csv", "rb") as f:
        files = {
            "file": ("test_dataset.csv", f, "text/csv"),
            "name": (None, "口味"),
            "description": (None, "口味推荐美食数据集")
        }
        async with AsyncClient(base_url=BASE_URL, headers=auth_headers) as ac:
            response = await ac.post("/prompt/createDataset", files=files)

    os.remove("test_dataset.csv")

    assert response.status_code == 200
    data = response.json()["data"]
    dataset_id = data["id"]
    print(dataset_id)
    assert data["name"] == "口味"

    # Step 3: 查询所有数据集
    async with AsyncClient(base_url=BASE_URL, headers=auth_headers) as ac:
        response = await ac.get("/prompt/getAllDatasets?page=1&size=10")
    assert response.status_code == 200
    datasets = response.json()["data"]
    print(datasets)
    async with AsyncClient(base_url=BASE_URL, headers=auth_headers) as ac:
        response = await ac.get("/prompt_template/choose/allDatasets")
    assert response.status_code == 200
    datasets = response.json()["data"]
    print(datasets)

    # Step 4: 下载数据集
    async with AsyncClient(base_url=BASE_URL, headers=auth_headers) as ac:
        response = await ac.get(f"/prompt/downloadDataset/{dataset_id}")
        print(response.content)
    assert response.status_code == 200
    content_disp = response.headers.get("content-disposition", "")
    assert f"dataset_{dataset_id}.csv" in content_disp


    # # Step 5: 删除数据集
    # async with AsyncClient(base_url=BASE_URL, headers=auth_headers) as ac:
    #     response = await ac.delete(f"/prompt/{dataset_id}")
    # assert response.status_code == 200


