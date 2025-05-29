from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional

class MetricSystemResponse(BaseModel):
    metricid: int
    metricname: str
    description: str | None
    type: int
    systype: int
    numtasks:int
    createtime: datetime
    model_config = {
        "from_attributes": True
    }
class MetricSelfResponse(BaseModel):
    metricid: int
    metricname: str
    description: str | None
    type: int
    systype: int
    numtasks:int
    createtime: datetime
    user_defined_type: int
    definition: Optional[str] = None
    score1_description: Optional[str] = None
    score2_description: Optional[str] = None
    score3_description: Optional[str] = None
    score4_description: Optional[str] = None
    score5_description: Optional[str] = None
    model_config = {
        "from_attributes": True
    }


class CreatePromptMetricRequest(BaseModel):
    metricname: str = Field(..., min_length=2, max_length=255)
    metricdescription: str
    user_defined_type: int
    definition: Optional[str] = None
    score1_description: Optional[str] = None
    score2_description: Optional[str] = None
    score3_description: Optional[str] = None
    score4_description: Optional[str] = None
    score5_description: Optional[str] = None

CreateRagasMetricRequest = CreatePromptMetricRequest
