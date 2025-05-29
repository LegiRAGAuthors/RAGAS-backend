# 需要设置之后再执行
# $env:PYTHONPATH = "D:\our_raga_project_iterate2_task2\iterate2_task2_backend"
# pytest app\unit_tests\unit_tests_metric\unit_tests_metric_evaluate.py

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


data_with_reference_with_context = {
    "input":["中国的成立时间？","中国的成立时间？","中国的成立时间？"],
    "output":["中国成立于1949年10月1日","中国成立于1949年10月3日","成立于1949年,是社会主义国家"],
    "contexts":["中华人民共和国，简称“中国”，成立于1949年10月1日，是工人阶级领导的的社会主义国家"] * 3,
    "reference":["中国成立于1949年10月1日"] * 3
}

data_without_reference_with_context = {
    "input":["中国的成立时间？"] * 3,
    "output":["中国成立于1949年10月1日", "中国成立于1949年10月3日", "成立于1949年,是社会主义国家"],
    "contexts":["中华人民共和国，简称“中国”，成立于1949年10月1日，是工人阶级领导的的社会主义国家"] * 3
}

data_with_reference_without_context = {
    "input":["中国的成立时间？"] * 3,
    "output":["中国成立于1949年10月1日", "中国成立于1949年10月3日", "成立于1949年,是社会主义国家"],
    "reference":["中国成立于1949年10月1日"] * 3
}

data_without_reference_without_context = {
    "input":["中国的成立时间？"] * 3,
    "output":["中国成立于1949年10月1日", "中国成立于1949年10月3日", "成立于1949年,是社会主义国家"]
}


@pytest.mark.asyncio
async def test_with_reference_with_context():
    result = await reformatting_dataset(1, task_type=1, dataset_type=1, data=data_with_reference_with_context)
    assert len(result) == 3
    assert "reference" in result[0]
    assert "retrieved_contexts" in result[0]
    assert isinstance(result[0]["retrieved_contexts"], list)


@pytest.mark.asyncio
async def test_without_reference_with_context():
    result = await reformatting_dataset(1, task_type=1, dataset_type=0, data=data_without_reference_with_context)
    assert len(result) == 3
    assert "reference" not in result[0]
    assert "retrieved_contexts" in result[0]


@pytest.mark.asyncio
async def test_with_reference_without_context():
    result = await reformatting_dataset(1, task_type=0, dataset_type=1, data=data_with_reference_without_context)
    assert len(result) == 3
    assert "reference" in result[0]
    assert "retrieved_contexts" not in result[0]


@pytest.mark.asyncio
async def test_without_reference_without_context():
    result = await reformatting_dataset(1, task_type=0, dataset_type=0, data=data_without_reference_without_context)
    assert len(result) == 3
    assert "reference" not in result[0]
    assert "retrieved_contexts" not in result[0]


#2
@pytest.mark.asyncio
async def test_evaluate_on_samples():
    metricid = 2
    task_type = 1  
    dataset_type = 1  

    # 构造一个最小数据样例
    data = data_with_reference_with_context

    # 调用真实 evaluate_on_samples（它会走 ragas）
    result = await evaluate_on_samples(metricid, task_type, dataset_type, data)

    assert isinstance(result, list)
    assert all(isinstance(score, float) for score in result)

#3
@pytest.mark.asyncio
async def test_evaluate_prompt_template_with_dataset():

    df = pd.DataFrame([
        {"region": "四川", "口味": "麻辣"},
        {"region": "广东", "口味": "清淡"},
    ])
    with tempfile.NamedTemporaryFile(mode='w+', suffix=".csv", delete=False) as tmpfile:
        df.to_csv(tmpfile.name, index=False)
        csv_path = tmpfile.name

    prompt_template = "请推荐一道{region}风味且{口味}的菜。"

    average_score, result_data = await evaluate_prompt_template_with_dataset(
        metricid=5,
        dataset_path=csv_path,
        original_prompt=prompt_template
    )

    assert isinstance(average_score, float)
    assert "input" in result_data and "output" in result_data
    assert result_data["input"].startswith("请推荐一道")
    assert isinstance(result_data["output"], str)
    assert len(result_data["output"]) > 0


    os.remove(csv_path)

#4
@pytest.mark.asyncio
async def test_evaluate_prompt_template_auto_fill_real_call():
    metricid = 5  
    original_prompt = "今天我想吃{食物}，你推荐我怎么做？"

    average, example = await evaluate_prompt_template_auto_fill(
        metricid=metricid,
        original_prompt=original_prompt,
        num_auto_fill=2
    )

    assert isinstance(average, float)
    assert "input" in example and "output" in example
    assert isinstance(example["input"], str)
    assert isinstance(example["output"], str)