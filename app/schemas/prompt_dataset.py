from pydantic import BaseModel
from datetime import datetime

class PromptDatasetCreateResponse(BaseModel):
    id: int
    name: str
    description: str

class PromptDatasetListItem(BaseModel):
    id: int
    name: str
    datanums: int
    createtime: datetime
    tasknum: int


