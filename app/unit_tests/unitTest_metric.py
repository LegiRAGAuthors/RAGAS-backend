# tests/test_metrics_router.py
import pytest
import pytest_asyncio
from fastapi import HTTPException, status
from httpx import AsyncClient
from unittest.mock import AsyncMock, patch
from app.main import app  
from app.models.metric import Metric
from app.schemas.metrics import MetricSystemResponse
from app.db.metric import (
    get_system_ragas_metrics_by_datasetid,
    get_system_prompt_metrics_in_db,
    get_user_prompt_metrics,

)
from app.api.routes_metrics import get_current_user,get_current_user
from fastapi.testclient import TestClient

@pytest.fixture
def client():
    return TestClient(app)

def create_mock_metric(id=1, name="test_metric", description="Test metric", is_system=False):
    return Metric(
        metricid=id,
        metricname=name,
        description=description,
        systype=1 if is_system else 0,  
        type=0,  
        createtime="2023-10-01T00:00:00",
    )

# def test_get_ragas_metrics_by_datasetid_success(client, mocker):
#     mock_metrics = [create_mock_metric(is_system=True)]
#     mocker.patch(
#         "app.api.routes_metrics.get_system_ragas_metrics_by_datasetid",
#         new=AsyncMock(return_value=mock_metrics)
#     )
#     response = client.get("/metrics/system/ragas/1/list")
    
#     assert response.status_code == 200
#     assert response.json()["code"] == 200

@pytest.mark.asyncio
async def test_get_ragas_metrics_by_datasetid_not_found(client, mocker):

    mocker.patch(
        "app.api.routes_metrics.get_system_ragas_metrics_by_datasetid",
        new=AsyncMock(return_value=None)
    )
    

    response =client.get("/metrics/system/ragas/999/list")
    assert response.status_code == 404

# @pytest.mark.asyncio
# async def test_get_system_prompt_metrics_success(client, mocker):
#     mock_metrics = [create_mock_metric(is_system=True)]

#     async def override_get_current_user():
#         return {"id": 1, "username": "testuser"}

#     app.dependency_overrides[get_current_user] = override_get_current_user
  
#     mocker.patch(
#         "app.api.routes_metrics.get_system_prompt_metrics_in_db",
#         new=AsyncMock(return_value=mock_metrics)
#     )
#     response = client.get("/metrics/system/prompt/list")
#     response = client.get("/metrics/system/prompt/list")

  
#     app.dependency_overrides.clear()

#     assert response.status_code == 200
#     assert len(response.json()["data"]) > 0


# @pytest.mark.asyncio
# async def test_get_user_prompt_metrics_list(client, mocker):
#     mock_metrics = [create_mock_metric() for _ in range(5)]

#     async def override_get_current_user():
#         return {"id": 1, "username": "testuser"}

#     app.dependency_overrides[get_current_user] = override_get_current_user
    
#     mocker.patch(
#         "app.db.metric.get_user_prompt_metrics",
#         new=AsyncMock(return_value=mock_metrics)
#     )

#     app.dependency_overrides.clear()

    
    
#     assert response.status_code == 200
#     assert len(response.json()["data"]) == 5


# @pytest.mark.asyncio
# async def test_list_all_user_prompt_metrics(client, mocker):
#     mock_metrics = [create_mock_metric(id=i) for i in range(1, 4)]
    
#     mocker.patch(
#         "app.db.metric.get_user_prompt_metrics_all",
#         new=AsyncMock(return_value=mock_metrics)
#     )
    
#     with patch("app.auth.jwt.get_current_user", return_value={"id": 1}):
#         response =client.get("/metrics/user-defined/prompt/listall")
    
#     assert response.status_code == 200
#     assert len(response.json()["data"]) == 3

# @pytest.mark.asyncio
# async def test_get_user_ragas_metrics_list(client,mocker):
#     mock_metrics = [create_mock_metric(id=i, name=f"metric_{i}") for i in range(1, 6)]
#     mocker.patch(
#         "app.db.metric.get_user_ragas_metrics",
#         new=AsyncMock(return_value=mock_metrics)
#     )
#     with patch("app.auth.jwt.get_current_user", return_value={"id": 1}):
  
#         response = client.get("/metrics/user-defined/ragas/list?page=1&size=5")

#     assert response.status_code == 200
#     assert len(response.json()["data"]) == 5
#     assert response.json()["data"][0]["name"] == "metric_1"
#     assert response.json()["data"][4]["name"] == "metric_5"

# @pytest.mark.asyncio
# async def test_list_all_user_prompt_metrics(client, mocker):
#     mock_metrics = [create_mock_metric(id=i, name=f"metric_{i}") for i in range(1, 4)]
 
#     mocker.patch(
#         "app.db.metric.get_user_ragas_metrics_all",
#         new=AsyncMock(return_value=mock_metrics)
#     )
    
 
#     with patch("app.auth.jwt.get_current_user", return_value={"id": 1}):
   
#         response = client.get("/metrics/user-defined/ragas/listall")
    
#     assert response.status_code == 200
#     assert len(response.json()["data"]) == 3
#     assert response.json()["data"][0]["name"] == "metric_1"
#     assert response.json()["data"][2]["name"] == "metric_3"

# @pytest.mark.asyncio
# async def test_create_prompt_metric_success(client, mocker):
#     test_data = {
#         "name": "new_metric",
#         "description": "Test metric",
#         "user_defined_type": 0,
#         "definition": "Test definition",
#     }
    
#     mock_metric = create_mock_metric(**test_data)
    
#     mocker.patch(
#         "app.db.metric.create_user_defined_prompt_metric",
#         new=AsyncMock(return_value=mock_metric)
#     )
    
#     with patch("app.auth.jwt.get_current_user", return_value={"id": 1}):
#         response =client.post(
#             "/metrics/user-defined/prompt",
#             json=test_data
#         )
    
#     assert response.status_code == 200
#     assert response.json()["data"]["name"] == "new_metric"

# @pytest.mark.asyncio
# async def test_create_prompt_metric_missing_definition(client, mocker):
#     test_data = {
#         "name": "invalid_metric",
#         "user_defined_type": 0,
#     }
    
#     with patch("app.auth.jwt.get_current_user", return_value={"id": 1}):
#         response =  client.post(
#             "/metrics/user-defined/prompt",
#             json=test_data
#         )
    
#     assert response.status_code == 400


# @pytest.mark.asyncio
# async def test_create_ragas_metric_success(client, mocker):
#     test_data = {
#         "name": "new_ragas_metric",
#         "description": "Test Ragas metric",
#         "user_defined_type": 0,
#         "definition": "Test definition",
#     }
#     mock_metric = create_mock_metric(**test_data)
    
#     mocker.patch(
#         "app.db.metric.create_user_defined_ragas_metric",
#         new=AsyncMock(return_value=mock_metric)
#     )
    
#     with patch("app.auth.jwt.get_current_user", return_value={"id": 1}):
#         response =  client.post(
#             "/metrics/user-defined/ragas",
#             json=test_data
#         )
#     assert response.status_code == 200
#     assert response.json()["data"]["name"] == "new_ragas_metric"

# @pytest.mark.asyncio
# async def test_create_ragas_metric_missing_definition(client, mocker):
#     # 测试数据：缺少 definition 字段
#     test_data = {
#         "name": "invalid_ragas_metric",
#         "user_defined_type": 0,
#     }
    
#     # Mock 当前用户
#     with patch("app.auth.jwt.get_current_user", return_value={"id": 1}):
#         # 发起 POST 请求
#         response =  client.post(
#             "/metrics/user-defined/ragas",
#             json=test_data
#         )
    
#     # 断言响应状态码
#     assert response.status_code == 400
#     # 断言错误信息
#     assert response.json()["detail"] == "Aspect 类型必须提供 definition"


# @pytest.mark.asyncio
# async def test_delete_metric_success(client, mocker):
#     mocker.patch(
#         "app.db.metric.delete_user_metric_if_unused",
#         new=AsyncMock(return_value=True)
#     )
    
#     with patch("app.auth.jwt.get_current_user", return_value={"id": 1}):
#         response =  client.delete("/metrics/1")
    
#     assert response.status_code == 200

# @pytest.mark.asyncio
# async def test_delete_metric_failure(client, mocker):
#     mocker.patch(
#         "app.db.metric.delete_user_metric_if_unused",
#         new=AsyncMock(return_value=False)
#     )
    
#     with patch("app.auth.jwt.get_current_user", return_value={"id": 1}):
#         response =  client.delete("/metrics/1")
    
#     assert response.status_code == 409

