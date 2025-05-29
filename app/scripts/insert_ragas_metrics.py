#python -m app.scripts.insert_ragas_metrics
import datetime
import asyncio
from sqlalchemy.future import select
from app.models.metric import Metric
from app.models.user import User
from app.db.database import SessionLocal, get_db
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text  # ✅ 添加这行

RAGAS_ALL_METRIC_NAMES = [ 
     "LLMContextPrecisionWithReference",
     "ContextRecall",
     "ContextEntityRecall",
     "NoiseSensitivity",
     "ResponseRelevancy",
     "Faithfulness",
     "MultiModalFaithfulness",
     "MultiModalRelevance",
     "AnswerAccuracy",
     "ContextRelevance",
     "ResponseGroundedness",
     "AnswerSimilarity",
     "AnswerCorrectness",
     "AnswerRelevancy",
     "RubricsScore",
     "FactualCorrectness",
     "SemanticSimilarity",
     "NonLLMStringSimilarity",
     "BleuScore",
     "RougeScore",
     "StringPresence",
     "ExactMatch",
     "ContextUtilization",
     "LLMContextPrecisionWithoutReference",
     "NonLLMContextPrecisionWithReference",
     "SummarizationScore",
     "LogicConsistency",
]



async def insert_admin_and_metrics():
    async with SessionLocal() as db:
        # 1. 检查管理员是否存在
        user_stmt = select(User).where(User.id == -1)
        result = await db.execute(user_stmt)
        admin_user = result.scalar_one_or_none()

        if not admin_user:
            admin = User(
                id=-1,
                username='admin',
                hashed_password='admin',  # ⚠️ 建议换成哈希
                email='admin@example.com'
            )
            db.add(admin)
            print("✅ 管理员账户已插入")

                    # 替换旧的 raw SQL 语句
        metric_query = await db.execute(select(Metric.metricname).where(Metric.userid == -1))

        existing_names = {name for (name,) in metric_query.fetchall()}

        insert_count = 0
        for name in RAGAS_ALL_METRIC_NAMES:
            if name not in existing_names:
                metric = Metric(
                    metricname=name,
                    userid=-1,
                    type=2,
                    systype=0,
                    createtime=datetime.datetime.utcnow()
                )
                db.add(metric)
                insert_count += 1

        await db.commit()
        print(f"✅ 插入指标 {insert_count} 条")

        # 3. 打印所有 ragas 指标的 ID 与名称
        print("\n📌 当前系统中注册的 RAGAS 指标：")
        metric_query = await db.execute(
            select(Metric).where(Metric.userid == -1, Metric.type == 0).order_by(Metric.metricid)
        )
        metrics = metric_query.scalars().all()
        for m in metrics:
            print(f"[{m.metricid}] {m.metricname}")
        print("✅ 指标插入完毕")
        await db.close()  # ✅ 显式关闭连接

# 直接运行
if __name__ == "__main__":
    asyncio.run(insert_admin_and_metrics())
