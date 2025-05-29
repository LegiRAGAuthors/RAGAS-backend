# 需要设置之后再执行
# $env:PYTHONPATH = "D:\our_raga_project_iterate2_task2\iterate2_task2_backend"
# pytest app\unit_tests\unit_tests_metric\unit_tests_metric_self_defined_metric.py

import pytest
import pytest_asyncio
from fastapi import HTTPException, status
from httpx import AsyncClient
from unittest.mock import AsyncMock, patch
from app.models.metric import Metric
from app.schemas.metrics import MetricSystemResponse
from app.db.metric import (
    get_system_ragas_metrics_by_datasetid,
    get_system_prompt_metrics_in_db,
    get_user_prompt_metrics,

)
from datetime import datetime
from app.api.routes_metrics import get_current_user,get_current_user
from fastapi.testclient import TestClient
import pandas as pd
import tempfile

import pytest
from unittest.mock import AsyncMock, patch, MagicMock
from app.metric.evaluate import (
    evaluate_prompt_template_with_dataset,
    evaluate_prompt_template_auto_fill,
    evaluate_on_samples,
)
import os
from app.metric.evaluate import reformatting_dataset
from app.metric.optimize import optimize_basic,optimize_grade
from app.metric.self_define_metric import AspectMetricHandler,RubricMetricHandler

@pytest.mark.asyncio
async def test_handle_1():
    handler = AspectMetricHandler()

    metric_obj = Metric(
        metricname="aspect_quality",
        metricid=42,
        definition="评价输出内容是否覆盖了问题的关键信息。"
    )

    data = {
        "input": ["请介绍人工智能的定义。"],
        "output": ["人工智能是使机器模拟人类智能的技术。"],
        "reference": ["人工智能是研究和开发用于模拟、延伸和扩展人类智能的理论、方法、技术及应用系统的一门新的技术科学。"]
    }

    # 调用真正的方法
    result = await handler.handle(metric_obj, data)

    # 验证返回结果
    assert isinstance(result, list)
    assert all(isinstance(score, float) for score in result)
    assert len(result) == 1

@pytest.mark.asyncio
async def test_handle_2():
     # 1. 准备测试数据
    test_data = {
        "input": ["input1", "input2"],
        "output": ["output1", "output2"],
        "reference": ["ref1", "ref2"]
    }

    # 2. 创建一个Metric对象
    mock_metric_obj = Metric()
    mock_metric_obj.score1_description = "Score 1"
    mock_metric_obj.score2_description = "Score 2"
    mock_metric_obj.score3_description = "Score 3"
    mock_metric_obj.score4_description = "Score 4"
    mock_metric_obj.score5_description = "Score 5"
    mock_metric_obj.metricid = "123"

   
    handler = RubricMetricHandler()

    with patch('datetime.datetime') as mock_datetime:
        mock_datetime.now.return_value = datetime(2023, 1, 1, 12, 34)
        
        # 执行测试方法
        result = await handler.handle(mock_metric_obj, test_data)

    assert isinstance(result, list)
    assert len(result)==2 


    timestamp = datetime.now().strftime("%Y%m%d_%H%M")
    filename = f"./results/ragas_result_id_123_{timestamp}.csv"
    try:
        df = pd.read_csv(filename)
        assert df.shape[0] == 2
    except Exception as e:
        raise RuntimeError(f"CSV file was not saved correctly: {e}")
