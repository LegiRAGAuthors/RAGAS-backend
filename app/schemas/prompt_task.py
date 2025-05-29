from pydantic import BaseModel, Field
from datetime import datetime
from typing import Literal


class PromptGeneralTaskCreateRequest(BaseModel):
    taskname: str
    promptid: int
    metricid: int
    filltype: int  # 0 = 自动，1 = 手动
    fillnums: int
    datasetid: int  # -1 表示自动填充时不指定数据集


class PromptGeneralTaskCreateResponse(BaseModel):
    taskid: int
    taskname: str
    createTime: datetime
    taskepoch: int
    metricname: str
    promptname: str


class PromptGeneralTaskListItem(BaseModel):
    taskid: int
    taskname: str
    createTime: datetime
    taskepoch: int
    metricname: str
    promptname: str


class PromptDetailTaskItem(BaseModel):
    taskid: int
    taskepoch: int
    createTime: datetime
    type: Literal["evaluate", "optimize"]
    promptcontent: str
    optimizereason: str
    metricname: str
    score: float | None  # 支持评估中还没有分数的情况


class PromptDetailTaskNewRequest(BaseModel):
    promptcontent: str
    type: Literal["evaluate", "optimize"]

class PromptDetailTaskNewResponse(BaseModel):
    taskid: int
    taskepoch: int
    createTime: datetime
    type: Literal["evaluate", "optimize"]
    promptcontent: str
    optimizereason: str
    metricname: str
    score: float

class RenameRequest(BaseModel):
    taskname:str

class RenameResponse(BaseModel):
    id:int
    taskname:str