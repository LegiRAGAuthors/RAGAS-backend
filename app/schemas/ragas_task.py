from typing import List, Optional, Dict, Any, Union
from pydantic import BaseModel,Field, RootModel
from datetime import datetime
from typing import Any

from typing import List
from pydantic import BaseModel
from datetime import datetime

from pydantic import BaseModel

class SimpleRenameRequest(BaseModel):
    taskname: str
    description: str

class RagasTaskRenameRequest(BaseModel):
    taskname: str
    description: str

# 请求模型
class RagasTaskCreateRequest(BaseModel):
    taskname: str
    description: str
    metricids: List[int]
    datasetid: int

# 响应中每一轮的评估结果结构
class RagasEpochResponse(BaseModel):
    epochid: int
    datasetid: int
    datanums: int
    createTime: datetime
    scores: List[float]

# 总体任务响应结构
class RagasTaskCreateResponse(BaseModel):
    id: int
    taskname: str
    createTime: datetime
    taskepoch: int
    metric: List[int]
    description: str
    userId: int
    epochs: List[RagasEpochResponse]

class RagasDatasetResultItem(BaseModel):
    input: str
    output: str
    contexts:str
    reference: Union[str, None]
    scores: Dict[str, float]

class RagasEpochDetailResponse(BaseModel):
    taskname: str
    epochid: int
    datasetname: str
    results: List[RagasDatasetResultItem]

#
class RagasTaskListItem(BaseModel):
    id: int
    taskname: str
    createTime: datetime
    taskepoch: int
    metric: List[Union[int, str]]
    description: str
    userId: int


class PageMeta(BaseModel):
    total: int
    totalPages: int
    currentPage: int
    pageSize: int

    model_config = {
        "from_attributes": True  # 允许从对象直接构建，不报错
    }

class RagasTaskListResponse(BaseModel):
    tasks: List[RagasTaskListItem]
    meta: PageMeta

#
class RagasEpochInfo(BaseModel):
    epochid: int
    datasetname: str
    datanums: int
    createTime: datetime
    scores: List[float]

class PageMeta(BaseModel):
    total: int
    totalPages: int
    currentPage: int
    pageSize: int

class RagasTaskDetailResponse(BaseModel):
    id: int
    taskname: str
    createTime: datetime
    taskepoch: int
    metric: List[Union[str, int]]  # 支持展示指标名称或ID
    description: str
    userId: int
    epochs: List[RagasEpochInfo]
    meta: PageMeta

#用于画图
class RagasEpochScoreOnly(BaseModel):
    epochid: int
    datasetname: str
    scores: List[float]

class RagasTaskAllDetailResponse(BaseModel):
    id: int
    taskname: str
    createTime: datetime
    taskepoch: int
    metric: List[Union[int, str]]  # 可展示ID或名称
    description: str
    userId: int
    epochs: List[RagasEpochScoreOnly]


# 请求体
class RagasAddEpochRequest(BaseModel):
    taskname:str
    description:str
    datasetid: int

class RagasRenameRequest(BaseModel):
    taskname:str
    description:str


# 响应结构（单轮）
class RagasSingleEpochResponse(BaseModel):
    epochid: int
    datasetname: str
    datanums: int
    createTime: datetime
    scores: List[float]

# 响应结构（含任务信息）
class RagasAddEpochResponse(BaseModel):
    id: int
    taskname: str
    createTime: datetime
    taskepoch: int
    metric: List[Union[str, int]]
    description: str
    userId: int
    epochs: RagasSingleEpochResponse

class  RagasRenameResponse(BaseModel):
    id: int
    taskname: str
    createTime: datetime
    taskepoch: int
    metric: List[Union[str, int]]
    description: str
    userId: int

class RagasGeneralTaskResponse(BaseModel):
    id: int
    taskname: str
    createTime: datetime
    taskepoch: int
    metric: List[Union[str, int]]
    description: str
    userId: int