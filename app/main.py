from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import logging
from fastapi.responses import JSONResponse
import asyncio
from sqlalchemy.exc import OperationalError
from sqlalchemy import inspect, text

from app.db.database import engine, Base
from app.api import *
from dotenv import load_dotenv
from app.core.logger import setup_logger
from app.scripts.insert_ragas_metrics import insert_admin_and_metrics

setup_logger()
logger = logging.getLogger(__name__)

load_dotenv()  # 可以保留，虽然 database.py 已经 load 过一遍

# Configure basic logging
logging.basicConfig(level=logging.ERROR)

# =====================
# 等待数据库就绪函数
# =====================
async def wait_for_database(max_retries: int = 10, delay_seconds: int = 5):
    retries = max_retries
    while retries > 0:
        try:
            async with engine.begin() as conn:
                await conn.execute(text('SELECT 1'))
            logger.info("✅ 成功连接到数据库！")
            return
        except Exception as e:
            logger.warning(f"❌ 数据库连接失败：{e}，重试剩余 {retries} 次...")
            retries -= 1
            await asyncio.sleep(delay_seconds)
    raise Exception("❌ 多次重试后仍无法连接到数据库！")

# =====================
# 应用生命周期
# =====================
@asynccontextmanager
async def lifespan(app: FastAPI):
    print("✅ 应用启动中...")

    # 1. 等待数据库就绪
    await wait_for_database()

    # 2. 创建所有表（建表）
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

        async def get_table_names(sync_conn):
            inspector = inspect(sync_conn)
            return inspector.get_table_names()

        table_names = await conn.run_sync(get_table_names)
        print("📋 当前数据库中已有表：", table_names)

    # 3. 插入管理员和默认指标（表创建好之后才能插）
    await insert_admin_and_metrics()

    yield

    print("🛑 应用即将关闭...")


# =====================
# FastAPI 实例 + CORS 支持
# =====================
app = FastAPI(
    title="RAG 评估平台",
    lifespan=lifespan
)


# 允许前端（如 Vite、React）跨域请求后端接口
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 替换为你的前端地址
    allow_methods=["*"],
    allow_headers=["*"],
    allow_credentials=True
)


@app.get("/")
async def root():
    return {"message": "Hello World"}

# 路由挂载
app.include_router(auth_router, prefix="/auth", tags=["auth"])
app.include_router(user_router, prefix="/users", tags=["users"])
# app.include_router(auth_router, tags=["auth"])
# app.include_router(user_router,  tags=["users"])
app.include_router(metrics_router, tags=["metrics"])
app.include_router(prompt_task_router, tags=["prompt-task"])
app.include_router(prompt_dataset_router,tags=["prompt-dataset"])
app.include_router(prompt_template_router, tags=["prompt-template"])
app.include_router(ragas_task_router, tags=["ragas-task"])#必须在前面，否则/ragas/tasks/1 和/ragas/1有问题
app.include_router(ragas_dataset_router, tags=["ragas-dataset"])




@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"[Unhandled Exception] {request.method} {request.url} -> {repr(exc)}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "code": 500,
            "message": "服务器内部错误，请联系管理员",
            "data": None
        }
    )


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    logger.warning(f"[HTTPException] {request.method} {request.url} -> {exc.status_code} {exc.detail}")
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "code": exc.status_code,
            "message": exc.detail,
            "data": None,
        },
    )



#例子：
#各个模块的错误只要写raise HTTPException(status_code=404, detail="用户未找到")就好，以上钩子函数会自动在content中加上"code": exc.status_code,"message": exc.detail,
#@router.get("/test")
#def test_user():
#    raise HTTPException(status_code=404, detail="用户未找到")

# if __name__ == '__main__':
#     import uvicorn
#     uvicorn.run(app, host="127.0.0.1", port=8002, log_config=None)

if __name__ == '__main__':
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8002, log_config=None)
