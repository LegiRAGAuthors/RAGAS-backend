# scripts/seed.py
from app.db.database import SessionLocal
from app.models import RagasGeneralTask, RagasDetailTask, RagasDatasetDetailTask, User

async def seed_data():
    async with SessionLocal() as db:
        try:
            # 插入用户数据
            user1 = User(username="Alice", email="alice@example.com")
            user2 = User(username="Bob", email="bob@example.com")
            db.add(user1)
            db.add(user2)
            await db.commit()

            # 插入 RAGAS 评估任务数据
            task1 = RagasGeneralTask(
                taskname="Example Task 1",
                description="This is an example task 1",
                metric=[1, 2],
                userid=user1.id
            )
            task2 = RagasGeneralTask(
                taskname="Example Task 2",
                description="This is an example task 2",
                metric=[3, 4],
                userid=user2.id
            )
            db.add(task1)
            db.add(task2)
            await db.commit()

            # 插入 RAGAS 详细任务数据
            epoch1 = RagasDetailTask(
                taskid=task1.taskid,
                taskname=task1.taskname,
                metricids=task1.metric,
                datasetid=101,
                scores=[0.8, 0.9],
                userid=task1.userid,
                taskepoch=1
            )
            epoch2 = RagasDetailTask(
                taskid=task1.taskid,
                taskname=task1.taskname,
                metricids=task1.metric,
                datasetid=102,
                scores=[0.7, 0.8],
                userid=task1.userid,
                taskepoch=2
            )
            epoch3 = RagasDetailTask(
                taskid=task2.taskid,
                taskname=task2.taskname,
                metricids=task2.metric,
                datasetid=103,
                scores=[0.6, 0.7],
                userid=task2.userid,
                taskepoch=1
            )
            db.add(epoch1)
            db.add(epoch2)
            db.add(epoch3)
            await db.commit()
        finally:
            await db.close()

if __name__ == "__main__":
    import asyncio
    asyncio.run(seed_data())