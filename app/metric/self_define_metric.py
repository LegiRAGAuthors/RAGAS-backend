#python -m app.metric.self_define_metric
import asyncio
from datetime import datetime
from typing import Dict

import pandas as pd
from ragas import evaluate
from ragas.metrics import AspectCritic,RubricsScore
from app.models.metric import Metric
from abc import ABC, abstractmethod
from datasets import Dataset
from langchain_community.chat_models import ChatZhipuAI
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
import os
from ragas.llms import LangchainLLMWrapper
from langchain_community.chat_models import ChatZhipuAI
from langchain_community.embeddings import ZhipuAIEmbeddings
from ragas.embeddings import LangchainEmbeddingsWrapper
from app.metric import zhipu_llm,zhipu_embeddings

ASPECT=0
RUBIC=1

class UserDefinedMetricHandler(ABC):
    @abstractmethod
    async def handle(self, metric_obj: Metric, data: Dict[str, list[str]]) -> list[float]:
        pass


class AspectMetricHandler(UserDefinedMetricHandler): 
    async def handle(self, metric_obj: Metric, data: Dict[str, list[str]]) -> list[float]:
        try:
            df = pd.DataFrame(data)
            evalsets = []
            print(f"✅ {metric_obj.definition}")
            for _, row in df.iterrows():
                item = {
                    "user_input": row.get("input", None),
                    "query": row.get("input", None),
                    "answer": row.get("output", None),
                    "definition": metric_obj.definition,
                }
                if "reference" in row:
                    item["reference"] = row.get("reference", None)
                if "contexts" in row:
                    ctx = row.get("contexts", None)
                    if isinstance(ctx, str):
                        # 比如以中文逗号或英文逗号分割
                        item["retrieved_contexts"] = [s.strip() for s in ctx.split(",")]  # 或 ctx.split(",") 看你数据情况
                    elif isinstance(ctx, list):
                        item["retrieved_contexts"] = ctx
                    else:
                        item["retrieved_contexts"] = []
                evalsets.append(item)

            evalsets = Dataset.from_list(evalsets)
            metric = AspectCritic(name=metric_obj.metricname + str(metric_obj.metricid), definition=metric_obj.definition)

            if hasattr(metric, "llm"):
                metric.llm = zhipu_llm
            if hasattr(metric, "embeddings"):
                metric.embeddings = zhipu_embeddings

            result = evaluate(evalsets, metrics=[metric])
            df = result.to_pandas()

            timestamp = datetime.now().strftime("%Y%m%d_%H%M")
            filename = f"./results/ragas_result_id_{metric_obj.metricid}_{timestamp}.csv"
            df.to_csv(filename, index=False)

            last_column = df.iloc[:, -1].fillna(0.0).astype(float).tolist()
            return last_column

        except Exception as e:
            raise RuntimeError(f"Error in AspectMetricHandler: {e}") from e


class RubricMetricHandler(UserDefinedMetricHandler):
    async def handle(self, metric_obj: Metric, data: Dict[str, list[str]]) -> list[float]:
        try:
            df = pd.DataFrame(data)
            evalsets = []
            for _, row in df.iterrows():
                item = {
                    "user_input": row.get("input", None),
                    "query": row.get("input", None),
                    "answer": row.get("output", None),
                    "score1_description": metric_obj.score1_description,
                    "score2_description": metric_obj.score2_description,
                    "score3_description": metric_obj.score3_description,
                    "score4_description": metric_obj.score4_description,
                    "score5_description": metric_obj.score5_description,
                }
                if "reference" in row:
                    item["reference"] = row.get("reference", None)
                if "contexts" in row:
                    ctx = row.get("contexts", None)
                    if isinstance(ctx, str):
                        # 比如以中文逗号或英文逗号分割
                        item["retrieved_contexts"] = [s.strip() for s in ctx.split(",")]  # 或 ctx.split(",") 看你数据情况
                    elif isinstance(ctx, list):
                        item["retrieved_contexts"] = ctx
                    else:
                        item["retrieved_contexts"] = []
                evalsets.append(item)

            evalsets = Dataset.from_list(evalsets)
            metric = RubricsScore()

            if hasattr(metric, "llm"):
                metric.llm = zhipu_llm
            if hasattr(metric, "embeddings"):
                metric.embeddings = zhipu_embeddings

            result = evaluate(evalsets, metrics=[metric])
            df = result.to_pandas()

            timestamp = datetime.now().strftime("%Y%m%d_%H%M")
            filename = f"./results/ragas_result_id_{metric_obj.metricid}_{timestamp}.csv"
            df.to_csv(filename, index=False)

            last_column = df.iloc[:, -1].fillna(0.0).astype(float).tolist()
            return last_column

        except Exception as e:
            raise RuntimeError(f"Error in RubricMetricHandler: {e}") from e


metric_a= Metric(
    metricname="测试指标",
    userid=1,  # 假设用户ID为1
    type=0,    # 0表示ragas类型,1:prompt
    systype=1,  # 用户自定义
    numtasks=0,
    description="这是一个测试用的指标",
    user_defined_type=0,  # Aspect类型
    definition="Did the model hallucinate or add any information that was not present in the retrieved context?",
    score1_description="分数1描述",
    score2_description="分数2描述",
    score3_description="分数3描述",
    score4_description="分数4描述",
    score5_description="分数5描述",
)
metric_b= Metric(
    metricname="测试指标",
    userid=1,  # 假设用户ID为1
    type=1,    # 0表示ragas类型,1:prompt
    systype=1,  # 用户自定义
    numtasks=0,
    description="这是一个测试用的指标",
    user_defined_type=1,  # RUBIC类型
    definition="Did the model hallucinate or add any information that was not present in the retrieved context?",
    score1_description="分数1描述",
    score2_description="分数2描述",
    score3_description="分数3描述",
    score4_description="分数4描述",
    score5_description="分数5描述",
)
data_with_reference_with_context = {
    "input":["中国的成立时间？","中国的成立时间？","中国的成立时间？"],
    "output":["中国成立于1949年10月1日","中国成立于1949年10月3日","成立于1949年,是社会主义国家"],
    "contexts":["中华人民共和国，简称“中国”，成立于1949年10月1日，是工人阶级领导的的社会主义国家","中华人民共和国，简称“中国”，成立于1949年10月1日，是工人阶级领导的的社会主义国家","中华人民共和国，简称“中国”，成立于1949年10月1日，是工人阶级领导的的社会主义国家"],
    "reference":["中国成立于1949年10月1日","中国成立于1949年10月1日","中国成立于1949年10月1日"]
}
data_without_reference_with_context = {
    "input":["中国的成立时间？","中国的成立时间？","中国的成立时间？"],
    "output":["中国成立于1949年10月1日","中国成立于1949年10月3日","成立于1949年,是社会主义国家"],
    "contexts":["中华人民共和国，简称“中国”，成立于1949年10月1日，是工人阶级领导的的社会主义国家","中华人民共和国，简称“中国”，成立于1949年10月1日，是工人阶级领导的的社会主义国家","中华人民共和国，简称“中国”，成立于1949年10月1日，是工人阶级领导的的社会主义国家"],
}
data_with_reference_without_context= {
    "input":["中国的成立时间？","中国的成立时间？","中国的成立时间？"],
    "output":["中国成立于1949年10月1日","中国成立于1949年10月3日","成立于1949年,是社会主义国家"],
    "reference":["中国成立于1949年10月1日","中国成立于1949年10月1日","中国成立于1949年10月1日"]
}
data_without_reference_without_context= {
    "input":["中国的成立时间？","中国的成立时间？","中国的成立时间？"],
    "output":["中国成立于1949年10月1日","中国成立于1949年10月3日","成立于1949年,是社会主义国家"],
}




# async def run_tests():
#     # 创建 handler 实例
#     aspectcritic_handler = AspectMetricHandler()
#     rubriccritic_handler = RubricMetricHandler()

#     # 执行异步 handle
#     aspectcritic = await aspectcritic_handler.handle(metric_a, data_with_reference_with_context)
#     print("Aspect 评分结果：", aspectcritic)

#     rubriccritic = await rubriccritic_handler.handle(metric_b, data_without_reference_with_context)
#     print("Rubric 评分结果：", rubriccritic)

# # 异步运行入口
# if __name__ == "__main__":
#     asyncio.run(run_tests())