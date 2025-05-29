# 初始化 FastAPI 项目
from fastapi import FastAPI

# 导入各个子模块的 router
from .routes_auth import router as auth_router
from .routes_user import router as user_router
from .routes_metrics import router as metrics_router
from .routes_prompt_dataset import router as prompt_dataset_router
from .routes_prompt_task import router as prompt_task_router
from .routes_prompt_template import router as prompt_template_router
from .routes_ragas_dataset import router as ragas_dataset_router
from .routes_ragas_task import router as ragas_task_router

# 如果需要通过 import * 导入这些对象，设置 __all__
__all__ = [
    "auth_router",
    "user_router",
    "metrics_router",
    "prompt_dataset_router",
    "prompt_task_router",
    "prompt_template_router",
    "ragas_dataset_router",
    "ragas_task_router"
]
