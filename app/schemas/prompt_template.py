from pydantic import BaseModel, Field
from datetime import datetime
from typing import Annotated
from pydantic import StringConstraints


class PromptTemplateCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=64)
    content: str = Field(..., max_length=10000)

class PromptTemplateResponse(BaseModel):
    promptid: int
    promptname: str
    promptcontent: str
    isliked: int
    createtime: datetime

    model_config = {
        "from_attributes": True  # ✅ 取代 orm_mode
    }

class LikeActionRequest(BaseModel):
    action: Annotated[
        str,
        StringConstraints(pattern="^(like|unlike)$")
    ] = Field(..., description="操作类型，只能是 like 或 unlike")
