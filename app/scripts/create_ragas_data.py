import os
import sys
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from sqlalchemy import select
from dotenv import load_dotenv
import asyncio
import datetime

# 获取当前脚本所在的目录
script_dir = os.path.dirname(os.path.abspath(__file__))
# 获取项目根目录 (假设 'app' 文件夹是根目录下的一个子文件夹)
project_root = os.path.dirname(os.path.dirname(script_dir))
# 将项目根目录添加到 Python 的模块搜索路径中
sys.path.insert(0, project_root)

from app.db.database import Base  # 假设你的 Base 在这里
from app.models.ragas_dataset import RagasDataset
from app.models.user import User  # 假设你也有 User 模型
from passlib.hash import bcrypt

# 加载 .env 文件中的环境变量
load_dotenv()

# 从环境变量中读取数据库配置
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT")
DB_NAME = os.getenv("DB_NAME")

DATABASE_URL = f"mysql+aiomysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

engine = create_async_engine(DATABASE_URL)
async_session_maker = sessionmaker(bind=engine, expire_on_commit=False, class_=AsyncSession)

async def create_fake_ragas_datasets():
    async with async_session_maker() as db:
        try:
            # 创建 testuser1
            result_user_1 = await db.execute(select(User).filter(User.id == 1))
            test_user_1 = result_user_1.scalar_one_or_none()
            if not test_user_1:
                hashed_password_1 = bcrypt.hash("testpassword1")  # 加密密码
                test_user_1 = User(id=1, username="testuser1", hashed_password=hashed_password_1, email="test1@example.com")
                db.add(test_user_1)
                await db.commit()
                await db.refresh(test_user_1)

            # 创建 testuser2
            result_user_2 = await db.execute(select(User).filter(User.id == 2))
            test_user_2 = result_user_2.scalar_one_or_none()
            if not test_user_2:
                hashed_password_2 = bcrypt.hash("testpassword2")  # 加密密码
                test_user_2 = User(id=2, username="testuser2", hashed_password=hashed_password_2, email="test2@example.com")
                db.add(test_user_2)
                await db.commit()
                await db.refresh(test_user_2)

            fake_datasets = [
                RagasDataset(
                    datasetid=107,
                    datasetname="My QA Dataset 1",
                    datanums=100,
                    tasknum=1,
                    userid=test_user_1.id,
                    path="app\\scripts\\My QA Dataset 1.csv",
                    description="A dataset for question answering evaluation.",
                    type=1,
                    createtime=datetime.datetime.strptime("2025-04-11 02:49:06", "%Y-%m-%d %H:%M:%S")
                ),
                RagasDataset(
                    datasetid=108,
                    datasetname="My Summarization Dataset",
                    datanums=50,
                    tasknum=2,
                    userid=test_user_2.id,
                    path="app\\scripts\\My QA Dataset 1.csv",
                    description="Dataset for evaluating summarization models.",
                    type=2,
                    createtime=datetime.datetime.strptime("2025-04-11 02:49:06", "%Y-%m-%d %H:%M:%S")
                ),
                RagasDataset(
                    datasetid=109,
                    datasetname="Another QA Set",
                    datanums=150,
                    tasknum=1,
                    userid=test_user_1.id,
                    path="app\\scripts\\My QA Dataset 1.csv",
                    description="Another set of question-answer pairs.",
                    type=1,
                    createtime=datetime.datetime.strptime("2025-04-11 02:49:06", "%Y-%m-%d %H:%M:%S")
                ),
                RagasDataset(
                    datasetid=103,
                    datasetname="Test Dataset for Ragas",
                    datanums=25,
                    tasknum=3,
                    userid=test_user_2.id,
                    path="app\\scripts\\My QA Dataset 1.csv",
                    description="A small dataset specifically for testing Ragas integration.",
                    type=2, # 注意这里原始数据是 type=2，但描述是 "testing Ragas integration"，你可能需要确认 type 的实际含义
                    createtime=datetime.datetime.strptime("2025-04-11 02:49:06", "%Y-%m-%d %H:%M:%S")
                ),
            ]


            for dataset in fake_datasets:
                db.add(dataset)
            await db.commit()

            print("Fake Ragas datasets created successfully (async).")

        except Exception as e:
            await db.rollback()
            print(f"An error occurred (async): {e}")
        finally:
            await db.close()

async def main():
    # 确保数据库表存在
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    await create_fake_ragas_datasets()

if __name__ == "__main__":
    import platform
    if platform.system() == "Windows":
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

    asyncio.run(main())
