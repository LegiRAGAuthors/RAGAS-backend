#SQLAlchemy 模型（即数据库中的表的定义）
# app/models/__init__.py

from .ragas_task import RagasGeneralTask, RagasDetailTask, RagasDatasetDetailTask
from .prompt_dataset import PromptDataset
from .prompt_task import PromptDetailTask, PromptGeneralTask
from .prompt_template import PromptTemplate
from .ragas_dataset import RagasDataset
from .user import User
from .metric import Metric

# 导出所有需要在外部使用的模型类
__all__ = [
    "RagasGeneralTask",
    "RagasDetailTask",
    "RagasDatasetDetailTask",
    "RagasDataset",
    "PromptDataset",
    "PromptDetailTask",
    "PromptGeneralTask",
    "PromptTemplate",
    "User",
    "Metric",
]
