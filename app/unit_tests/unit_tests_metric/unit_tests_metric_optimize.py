# 需要设置之后再执行
# $env:PYTHONPATH = "D:\our_raga_project_iterate2_task2\iterate2_task2_backend"
# pytest app\unit_tests\unit_tests_metric\unit_tests_metric_optimize.py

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
from app.metric.optimize import optimize_basic,optimize_grade

@pytest.mark.asyncio
async def test_optimize_basic():

    metricid = 5
    original_prompt = "请推荐一个适合冬天的娱乐活动"
    filltype = 0  
    fillnum = 2
    datapath = "mock/path/to/dataset"

    optimized_prompt, optimized_aspects, score_final = await optimize_basic(
        metricid=metricid,
        original_prompt=original_prompt,
        filltype=filltype,
        fillnum=fillnum,
        datapath=datapath
    )
    assert isinstance(score_final, float)
    assert isinstance(optimized_prompt, str)
    assert isinstance(optimized_aspects, str)

@pytest.mark.asyncio
async def test_optimize_grade():

    metricid = 5
    original_prompt = "请推荐一个适合冬天的娱乐活动"
    filltype = 0
    fillnum = 2
    datapath = "mock/path/to/dataset"

    optimized_prompt, optimized_aspects, score_final = await optimize_grade(
        metricid=metricid,
        original_prompt=original_prompt,
        filltype=filltype,
        fillnum=fillnum,
        datapath=datapath
    )
    assert isinstance(score_final, float)
    assert isinstance(optimized_prompt, str)
    assert isinstance(optimized_aspects, str)