#python -m app.metric.evaluate
from datetime import datetime
import os
from typing import Dict, Any, Union
from ragas import SingleTurnSample, evaluate
from ragas.metrics import *
from app.metric.self_define_metric import AspectMetricHandler, RubricMetricHandler
from app.models.metric import Metric
from app.db.database import SessionLocal
from sqlalchemy.future import select
from app.metric import zhipu_llm,zhipu_embeddings,METRIC_ID_TO_CLASS,METRIC_ID_WITH_CONTEXTREFERENCE,METRIC_ID_WITH_REFERENCE_WITH_CONTEXT,METRIC_ID_WITH_REFERENCE_WITHOUT_CONTEXT,METRIC_ID_WITHOUT_REFERENCE_WITH_CONTEXT,METRIC_ID_WITHOUT_REFERENCE_WITHOUT_CONTEXT
from app.metric import client
from ragas.messages import AIMessage, HumanMessage, ToolCall, ToolMessage
from ragas.dataset_schema import (
    EvaluationDataset,
    EvaluationResult,
    MultiTurnSample,
    SingleTurnSample,
)
# 测试数据（该数据符合1-24个指标,25 26数据集需要reference_contexts,就是rag自己检索返回的上下文是context，真正的高质量的上下文是reference_contexts，需要我们自己构造这一列的数据）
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
sample = MultiTurnSample(
    user_input=[
        HumanMessage(content="我想知道离婚财产分割时房子怎么处理？"),
        AIMessage(content="根据《民法典》第1062条，夫妻共同财产包括婚后取得的房产，若无特别协议，应平均分割。"),
        HumanMessage(content="那如果房子是婚前我父母买的但写我名字呢？"),
        AIMessage(content="如果房产登记在你名下，虽为父母购买，仍视为婚前个人财产，依法不属于共同财产。")
    ]
)



# 示例对话样本（一个一致，一个不一致）
sample1 = MultiTurnSample(
    user_input=[
        HumanMessage(content="我在公司上班期间摔伤了，能申请工伤赔偿吗？"),
        AIMessage(content="可以。如果伤情发生在工作时间、工作地点，且与工作有关联，一般可以认定为工伤。"),
        HumanMessage(content="我是午休时出去买饭摔的，还能算工伤吗？"),
        AIMessage(content="午休外出就餐可能被视为个人行为，通常不认定为工伤。需视具体单位规定和地方政策而定。")
    ]
)

sample2 = MultiTurnSample(
    user_input=[
        HumanMessage(content="我被公司辞退了，他们不给我赔偿。"),
        AIMessage(content="如果是违法解除劳动合同，公司应支付赔偿金。"),
        HumanMessage(content="其实我主动签了协议离职。"),
        AIMessage(content="那公司仍需支付赔偿金，因你被违法解除劳动合同。")  # 与上一轮逻辑冲突
    ]
)



import pandas as pd
from datasets import Dataset


async def reformatting_dataset(metricid: int,task_type:int,dataset_type:int,data: Dict[str, list[str]]):
    """
    :param metricid: 指标id，1~26 为内置系统指标，其余为数据库中的自定义指标
    :param task_type: 0 表示RAG的数据集（列名为input,output,contexts），1 表示LLM回答数据集（input,output）
    :param dataset_type: 0 表示无参考文本，1 表示有参考文本
    :param data: 存放了数据集的字典
    """
    try:
        df = pd.DataFrame(data)
        evalsets=[]
        if metricid ==27:
            evalsets = [
                {
                    "user_input": row["input"],
                    "query": row["input"],
                    "answer": row["output"],
                    "chat":row.get("chat")
                }
                for index, row in df.iterrows()
            ]
            return evalsets
        if metricid in METRIC_ID_TO_CLASS:
            if  task_type==1 and dataset_type==1:
                evalsets = [
                {
                    "user_input": row["input"],
                    "reference": row['reference'],
                    "query": row["input"],
                    "answer": row["output"],
                    "retrieved_contexts": [row["contexts"]]
                }
                for index, row in df.iterrows()
                ]
            
            elif task_type==1 and dataset_type==0:
                evalsets = [
                {
                    "user_input": row["input"],
                    "query": row["input"],
                    "answer": row["output"],
                    "retrieved_contexts": [row["contexts"]]
                }
                for index, row in df.iterrows()
                ]
        #elif metricid in METRIC_ID_WITH_REFERENCE_WITHOUT_CONTEXT and task_type==0 and dataset_type==1:
            elif  task_type==0 and dataset_type==1:
                evalsets = [
                {
                    "user_input": row["input"],
                    "query": row["input"],
                    "answer": row["output"],
                    "reference": row['reference'],
                }
                for index, row in df.iterrows()
                ]
            
        #elif metricid in METRIC_ID_WITHOUT_REFERENCE_WITHOUT_CONTEXT and task_type==0 and dataset_type==0:
            elif task_type==0 and dataset_type==0:
                evalsets = [
                {
                    "user_input": row["input"],
                    "query": row["input"],
                    "answer": row["output"],
                }
                for index, row in df.iterrows()
                ]
            return evalsets
        

    except Exception as e:
        raise RuntimeError(f"Error in reformatting_dataset: {e}") from e

METRIC_HANDLER_REGISTRY = {
    0: AspectMetricHandler(),
    1: RubricMetricHandler()
}
from collections import defaultdict
def convert_evalsets_to_multiturn(evalsets: list[dict]) -> list[MultiTurnSample]:
    """
    将 evalsets 构造成 MultiTurnSample 列表：
    - 所有 chat 相同的样本合并成一个 MultiTurnSample。
    - 所有没有 chat 的样本合并成一个 MultiTurnSample。
    """
    grouped = defaultdict(list)
    no_chat_items = []

    for item in evalsets:
        chat_id = item.get("chat")
        if chat_id:
            grouped[chat_id].append(item)
        else:
            no_chat_items.append(item)

    samples = []

    # 处理 chat 分组
    for chat_id, turns in grouped.items():
        messages = []
        for turn in turns:
            user_msg = turn.get("user_input") or turn.get("input")
            ai_msg = turn.get("answer") or turn.get("output")
            if not user_msg or not ai_msg:
                continue
            messages.append(HumanMessage(content=user_msg))
            messages.append(AIMessage(content=ai_msg))
        if messages:
            samples.append(MultiTurnSample(user_input=messages))

    # 所有没有 chat 的合并成一个对话
    if no_chat_items:
        messages = []
        for turn in no_chat_items:
            user_msg = turn.get("user_input") or turn.get("input")
            ai_msg = turn.get("answer") or turn.get("output")
            if not user_msg or not ai_msg:
                continue
            messages.append(HumanMessage(content=user_msg))
            messages.append(AIMessage(content=ai_msg))
        if messages:
            samples.append(MultiTurnSample(user_input=messages))

    return samples


# #->list[float]
async def evaluate_on_samples(metricid: int,task_type:int,dataset_type:int,data: Dict[str, list[str]]):
    """
    :param metricid: 指标id，1~26 为内置系统指标，其余为数据库中的自定义指标
    :param task_type: 0 表示RAG的数据集（列名为input,output,contexts），1 表示LLM回答数据集（input,output）
    :param dataset_type: 0 表示无参考文本，1 表示有参考文本
    :param data: 存放了数据集的字典
    """
    try:
        print(f"✅{metricid}")
        print(data)
        evalsets = await reformatting_dataset(metricid=metricid, task_type=task_type, dataset_type=dataset_type, data=data)
        evalsets = Dataset.from_list(evalsets)

        if metricid in METRIC_ID_TO_CLASS:
            metric_class = METRIC_ID_TO_CLASS[metricid]
            metric = metric_class()

            if hasattr(metric, "llm"):
                metric.llm = zhipu_llm
            if hasattr(metric, "embeddings"):
                metric.embeddings = zhipu_embeddings

            result = evaluate(evalsets, metrics=[metric])
            df = result.to_pandas()

            timestamp = datetime.now().strftime("%Y%m%d_%H%M")
            filename = f"./results/ragas_result_id_{metricid}_{timestamp}.csv"
            df.to_csv(filename, index=False)

            last_column = df.iloc[:, -1].fillna(0.0).astype(float).tolist()
            return last_column
        
        
        elif metricid ==27 :
            # 定义逻辑一致性指标
            logic_consistency_definition = (
                "Return 1 if the AI responses across multiple turns are logically consistent "
                "with previous user inputs and its own prior replies, without contradiction or misinterpretation; otherwise, return 0."
            )

            logic_consistency_metric = AspectCritic(
                name="multi_turn_logic_consistency",
                definition=logic_consistency_definition,
                llm=zhipu_llm,
                )
            if hasattr(logic_consistency_metric, "llm"):
                logic_consistency_metric.llm = zhipu_llm
            if hasattr(logic_consistency_metric, "embeddings"):
                logic_consistency_metric.embeddings = zhipu_embeddings
                # 构建数据集
            print(f"evalsets: {evalsets}")
            sample = convert_evalsets_to_multiturn(evalsets)
            print(f"multi-turn samples: {sample}")

            dataset = EvaluationDataset(samples=sample)
            result = evaluate(
                dataset=dataset,
                metrics=[logic_consistency_metric],
            )
            
            df = result.to_pandas()
            print(df)
            last_column = df.iloc[:, -1].fillna(0.0).astype(float).tolist()
            # 以 chat 分组扩展打分结果
            chat_ids = data['chat']
            unique_chat_order = []
            seen = set()
            for cid in chat_ids:
                if cid not in seen:
                    unique_chat_order.append(cid)
                    seen.add(cid)
            chat_id_to_score = dict(zip(unique_chat_order, last_column))
            expanded_scores = [chat_id_to_score[cid] for cid in chat_ids]
            print(f"✅{expanded_scores}")

            return expanded_scores
        
        else:
            async with SessionLocal() as session:
                result = await session.execute(select(Metric).where(Metric.metricid == metricid))
                metric_obj: Metric | None = result.scalar_one_or_none()

                if not metric_obj:
                    raise ValueError(f"Metric with ID {metricid} not found in database.")
                else:
                    handler = METRIC_HANDLER_REGISTRY.get(metric_obj.user_defined_type)
                    if handler is None:
                        raise ValueError(f"Unsupported user_defined_type: {metric_obj.user_defined_type}")
                    score=await handler.handle(metric_obj, data)
                    print(score)
                    return score  # await 调用
                
    except Exception as e:
        raise RuntimeError(f"Error in evaluate_on_samples: {e}") from e

async def evaluate_prompt_template_with_dataset(metricid: int, dataset_path: str, original_prompt: str) -> tuple[float, Dict[str, list[str]]]:
    """
    填充 prompt 模板并返回 inputs 和 outputs 列表
    :param metricid: 指标ID
    :param dataset_path: CSV 数据集路径
    :param original_prompt: 包含占位符的 prompt 模板（例如："{口味}", "{region}"）
    :return: 评分（默认 0.0）和 {'input': [...], 'output': [...]}
    """
    try:
        # 检查文件是否存在
        if not os.path.exists(dataset_path):
            raise FileNotFoundError(f"Dataset file not found: {dataset_path}")
        
        # 读取 CSV 为 DataFrame
        df = pd.read_csv(dataset_path)
        # print(df)

        # 使用模板生成 inputs
        inputs = []
        outputs = []
        for _, row in df.iterrows():
            try:
                filled_prompt = original_prompt.format(**row.to_dict())
                inputs.append(filled_prompt)
            except KeyError as ke:
                raise KeyError(f"模板中使用了列中不存在的字段: {ke}")
        
        for input_ in inputs:
            response = client.chat.completions.create(
            model="glm-4-flash", 
            messages=[
                {"role": "user", 
                 "content": input_,
                }
<<<<<<< HEAD
            ],temperature=0,)
=======
            ],
            temperature=0
            )
>>>>>>> ca7f39706b30ea35166533c508f5288f4693ac6f
            response = response.choices[0].message.content
            # print(response)
            outputs.append(response)
        data={
            "input":inputs,
            "output":outputs
        }
        scores=await evaluate_on_samples(metricid=metricid,task_type=0,dataset_type=0,data=data)
        average = sum(scores) / len(scores)
        
        
        return average, {"input": inputs[0], "output": outputs[0]}

    except Exception as e:
        raise RuntimeError(f"Error in evaluate_prompt_template_with_dataset: {e}") from e


async def evaluate_prompt_template_auto_fill(metricid: int,original_prompt:str,num_auto_fill=2):
    try:
        inputs=[]
        outputs=[]
        response_output=""
        for _ in range(num_auto_fill):
            response = client.chat.completions.create(
            model="glm-4-flash", 
            messages=[
                {"role": "user", 
                 "content": f"请你自己生成关键词,填充以下模板中用大括号括起来的地方并直接返回填充后的一个完整内容给我，内容要与{response_output}不一样，模板如下：{original_prompt}",
                }
<<<<<<< HEAD
            ],temperature=0,)
=======
            ],
            temperature=0
            )
>>>>>>> ca7f39706b30ea35166533c508f5288f4693ac6f
            input_ = response.choices[0].message.content
            inputs.append(input_)
            response_output = client.chat.completions.create(
            model="glm-4-flash", 
            messages=[
                {"role": "user", 
                 "content": input_,
                }
<<<<<<< HEAD
            ],temperature=0,)
=======
            ],
            temperature=0
            )
>>>>>>> ca7f39706b30ea35166533c508f5288f4693ac6f
            response_output = response_output.choices[0].message.content
            # print(response_output)
            outputs.append(response_output)

        data={
            "input":inputs,
            "output":outputs
        }
        scores=await evaluate_on_samples(metricid=metricid,task_type=0,dataset_type=0,data=data)
        average = sum(scores) / len(scores)
        
        return average, {"input": inputs[0], "output": outputs[0]}
    
    except Exception as e:
        raise RuntimeError(f"Error in evaluate_prompt_template_auto_fill: {e}") from e


# metricid=15
# original_prompt="如果我是一个{口味}的人，现在去到{region}旅游，帮我推荐这里的美食"
# dataset_path="D:\\VS\\seiii\\iterate2\\ragas_backend\\task2_backend\\iterate2_task2_backend_my_all\\uploads\\prompt_datasets\\test_prompt_template_nedd.csv"
        

# import asyncio

# if __name__ == "__main__":
#     try:
#         score,data=asyncio.run(evaluate_prompt_template_with_dataset(metricid=metricid,dataset_path=dataset_path,original_prompt=original_prompt))
#         print(score)
#         score,data=asyncio.run(evaluate_prompt_template_auto_fill(metricid=metricid,original_prompt=original_prompt))
#         print(score)
#         # print(data)
#         #for i in range(1,27):
#         # 指标 ID 例如 6 代表 Faithfulness
#             # if i in METRIC_ID_WITH_REFERENCE_WITH_CONTEXT:
#             #     result =asyncio.run(evaluate_on_samples(metricid=i,task_type=1, dataset_type=1,data=data_with_reference_with_context))
#             #     print(result)
#             # if i in METRIC_ID_WITHOUT_REFERENCE_WITH_CONTEXT:
#             #     result =asyncio.run(evaluate_on_samples(metricid=i,task_type=1, dataset_type=0,data=data_without_reference_with_context))
#             #     print(result)
#             # if i in METRIC_ID_WITH_REFERENCE_WITHOUT_CONTEXT:
#             #     result =asyncio.run(evaluate_on_samples(metricid=i,task_type=0, dataset_type=1,data=data_with_reference_without_context))
#             #     print(result)
#             # if i in METRIC_ID_WITHOUT_REFERENCE_WITHOUT_CONTEXT:
#             #     result =asyncio.run(evaluate_on_samples(metricid=i,task_type=0, dataset_type=0,data=data_without_reference_without_context))
#             #     print(result)
#     except Exception as e:
#         print(f"{e}")


