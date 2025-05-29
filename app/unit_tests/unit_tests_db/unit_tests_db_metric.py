# 需要设置之后再执行
# $env:PYTHONPATH = "D:\our_raga_project_iterate2_task2\iterate2_task2_backend"
# pytest app\unit_tests\unit_tests_db\unit_tests_db_metric.py

import pytest
from unittest.mock import MagicMock
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.metric import Metric
from app.db.metric import get_all_system_metrics,get_system_ragas_metrics_by_datasetid,get_system_prompt_metrics_in_db  
from unittest.mock import AsyncMock
from sqlalchemy.future import select
from app.models.ragas_dataset import RagasDataset
from unittest.mock import patch

@pytest.mark.asyncio
async def test_get_all_system_metrics(mocker):

    mock_metrics = [MagicMock(id=1, systype=0, value=10), MagicMock(id=2, systype=0, value=20)]

    mock_db = MagicMock(AsyncSession)

    mock_result = MagicMock()
    mock_result.scalars.return_value.all.return_value = mock_metrics
    mock_db.execute.return_value = mock_result

    result = await get_all_system_metrics(mock_db)


    mock_db.execute.assert_called_once()

    assert result == mock_metrics

@pytest.mark.asyncio
async def test_get_system_ragas_metrics_by_datasetid(mocker):
    METRIC_ID_WITHOUT_REFERENCE_WITH_CONTEXT = {1, 2, 3}  
    METRIC_ID_WITH_REFERENCE_WITH_CONTEXT = {4, 5, 6}  

    mock_dataset = MagicMock(RagasDataset)
    mock_dataset.type = 0 

    mock_metrics = [MagicMock(id=1, systype=0, metricid=1, value=10),
                    MagicMock(id=2, systype=0, metricid=2, value=20)]

    mock_db = MagicMock(AsyncSession)

    mock_db.get.return_value = mock_dataset
    mock_result = MagicMock()
    mock_result.scalars.return_value.all.return_value = mock_metrics
    mock_db.execute.return_value = mock_result

    datasetid = 1  
    result = await get_system_ragas_metrics_by_datasetid(mock_db, datasetid)

    mock_db.get.assert_called_once_with(RagasDataset, datasetid)

    mock_db.execute.assert_called_once()

    assert result == mock_metrics

@pytest.mark.asyncio
async def test_get_system_prompt_metrics_in_db(mocker):
   METRIC_ID_WITHOUT_REFERENCE_WITHOUT_CONTEXT = {1, 2, 3} 
   mock_metrics = [
        MagicMock(metricid=1, metricname="Metric 1", systype=0),
        MagicMock(metricid=2, metricname="Metric 2", systype=0),
        MagicMock(metricid=3, metricname="Metric 3", systype=0),
    ]

   mock_db = MagicMock(AsyncSession)

   mock_result = MagicMock()
   mock_result.scalars.return_value.all.return_value = mock_metrics
   mock_db.execute.return_value = mock_result

   result = await get_system_prompt_metrics_in_db(mock_db)

   mock_db.execute.assert_called_once()

   assert result == mock_metrics

