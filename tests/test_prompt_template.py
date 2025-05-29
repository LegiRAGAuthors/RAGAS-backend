#python -m pytest tests/test_prompt_template.py -s
import pytest
from httpx import AsyncClient
from datetime import datetime

BASE_URL = "http://localhost:8000"
USERNAME = "testuser_api"
PASSWORD = "securepass"
EMAIL = "testuser@example.com"

auth_headers = {}
created_prompt_id = None

@pytest.mark.asyncio
async def test_register_user():
    payload = {"username": USERNAME, "password": PASSWORD, "email": EMAIL}
    async with AsyncClient(base_url=BASE_URL) as ac:
        response = await ac.post("/auth/register", json=payload)
    if response.status_code == 409:
        print("🟡 用户已存在，跳过注册")
    else:
        assert response.status_code in [200, 201]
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
    assert response.status_code in [200, 201]
    token = response.json()["data"]["access_token"]
    auth_headers = {"Authorization": f"Bearer {token}"}

@pytest.mark.asyncio
async def test_create_prompt_template():
    global created_prompt_id
    payload = {
        "name": f"test_prompt_{datetime.utcnow().isoformat()}",
        "content": "I like to eat{口味}，recommend the food of {地方}"
    }
    async with AsyncClient(base_url=BASE_URL, headers=auth_headers) as ac:
        response = await ac.post("/prompt_templates", json=payload)
    assert response.status_code == 200
    result = response.json()["data"]
    created_prompt_id = result["promptid"]
    assert result["promptname"] == payload["name"]

@pytest.mark.asyncio
async def test_list_prompt_templates():
    async with AsyncClient(base_url=BASE_URL, headers=auth_headers) as ac:
        response = await ac.get("/prompt_template/list?page=1&size=10")
    assert response.status_code == 200
    templates = response.json()["data"]
    assert isinstance(templates, list)

@pytest.mark.asyncio
async def test_like_prompt_template():
    global created_prompt_id
    payload = {"action": "like"}
    async with AsyncClient(base_url=BASE_URL, headers=auth_headers) as ac:
        response = await ac.put(f"/prompt_template/like/{created_prompt_id}", json=payload)
    assert response.status_code == 200
    assert response.json()["message"] == "模板已收藏"

@pytest.mark.asyncio
async def test_get_liked_prompt_templates():
    async with AsyncClient(base_url=BASE_URL, headers=auth_headers) as ac:
        response = await ac.get("/prompt_template/likelist?page=1&size=10")
    assert response.status_code == 200
    liked_templates = response.json()["data"]
    assert isinstance(liked_templates, list)

@pytest.mark.asyncio
async def test_unlike_prompt_template():
    global created_prompt_id
    payload = {"action": "unlike"}
    async with AsyncClient(base_url=BASE_URL, headers=auth_headers) as ac:
        response = await ac.put(f"/prompt_template/like/{created_prompt_id}", json=payload)
    assert response.status_code == 200
    assert response.json()["message"] == "模板已取消收藏"

print(created_prompt_id)
# @pytest.mark.asyncio
# async def test_delete_prompt_template():
#     global created_prompt_id
#     async with AsyncClient(base_url=BASE_URL, headers=auth_headers) as ac:
#         response = await ac.delete(f"/prompt_template/{created_prompt_id}")
#     assert response.status_code == 200
#     assert response.json()["message"] == "Task deleted successfully"

@pytest.mark.asyncio
async def test_rename_prompt_template():
    global created_prompt_id
    new_taskname = "Updated Task Name"
    new_content = "I like to eat{口味}，recommend the food of {地方}"
    
    payload = {
        "name": new_taskname,
        "content": new_content
    }

    async with AsyncClient(base_url=BASE_URL, headers=auth_headers) as ac:
        response = await ac.post(
            f"/prompt_template/rename/{created_prompt_id}",
            json=payload,
            headers=auth_headers
        )

    # 检查重命名操作的响应
    assert response.status_code == 200, f"重命名模板失败: {response.status_code}, {response.text}"
    response_json = response.json()
    assert response_json["code"] == 200
    assert response_json["message"] == "Prompt模板修改成功"

    # 确保返回的 taskname 和 content 被更新
    data = response_json["data"]
    assert data["promptname"] == new_taskname, f"任务名称未更新: {data['promptname']}"
    assert data["promptcontent"] == new_content, f"任务内容未更新: {data['promptcontent']}"
    print("模板修改成功，任务信息已更新")

@pytest.mark.asyncio
async def test_rename_prompt_template_not_found():
    # 尝试重命名一个不存在的模板
    non_existent_prompt_id = 99999  # 假设该 promptid 不存在
    payload = {
        "name": "Updated Task Name",
        "content": "Updated template content"
    }
    
    async with AsyncClient(base_url=BASE_URL, headers=auth_headers) as ac:
        response = await ac.post(
            f"/prompt_template/rename/{non_existent_prompt_id}",
            json=payload,
            headers=auth_headers
        )
    
    # 检查模板未找到时返回的错误码
    assert response.status_code == 404, f"预期 404 错误，但返回了: {response.status_code}"
    response_json = response.json()
    assert response_json["message"] == "Prompt模板未找到", f"错误信息: {response_json['message']}"
