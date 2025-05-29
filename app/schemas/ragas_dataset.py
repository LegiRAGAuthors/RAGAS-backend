from pydantic import BaseModel
from datetime import datetime
from typing import List, Literal

class RagasDatasetCreateResponse(BaseModel):
    id: int
    name: str
    description: str
    type: int


class RagasDatasetListItem(BaseModel):
    id: int
    name: str
    datanums: int
    createtime: datetime
    tasknum: int
    type: Literal["with reference", "without reference"]

class RagasDatasetListResponse(BaseModel):
    datasets: List[RagasDatasetListItem]


class RagasDatasetDetailItem(BaseModel):
    index:int
    input:str
    output:str
    contexts:str
    reference:str
    createtime:str

from typing import List, Dict, Any, Optional

class RagasDatasetDetailResponse(BaseModel):
    class DatasetInfo(BaseModel):
        datasetid: int
        datasetname: str
        datanums: int
        createtime: datetime
        tasknum: int
        type: int
        description: Optional[str] = None

    dataset_info: DatasetInfo
    data: List[RagasDatasetDetailItem]

