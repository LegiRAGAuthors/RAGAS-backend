from langchain_community.chat_models import ChatZhipuAI
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
import os
from ragas.llms import LangchainLLMWrapper
from langchain_community.chat_models import ChatZhipuAI
from langchain_community.embeddings import ZhipuAIEmbeddings
from ragas.embeddings import LangchainEmbeddingsWrapper
from ragas.metrics import *
from zhipuai import ZhipuAI
os.environ["PYARROW_IGNORE_TIMEZONE"] = "1"

os.environ["ZHIPUAI_API_KEY"] = "6fa52f87aaf04789be8f7acedcc40a1a.jEvNMaKPXdw1XQhW"

zhipu_chat = ChatZhipuAI(model='glm-4-flash')
zhipu_embedding = ZhipuAIEmbeddings(model="embedding-3")

zhipu_llm = LangchainLLMWrapper(zhipu_chat)
zhipu_embeddings = LangchainEmbeddingsWrapper(zhipu_embedding)

client = ZhipuAI(api_key="6fa52f87aaf04789be8f7acedcc40a1a.jEvNMaKPXdw1XQhW") 

class LogicConsistency:
    name:"LogicConsistency"

# 系统内置指标映射
METRIC_ID_TO_CLASS = {
    1: LLMContextPrecisionWithReference,
    2: ContextRecall,
    3: ContextEntityRecall,
    4: NoiseSensitivity,
    5: ResponseRelevancy,
    6: Faithfulness,
    7: MultiModalFaithfulness,
    8: MultiModalRelevance,
    9: AnswerAccuracy,
    10: ContextRelevance,
    11: ResponseGroundedness,
    12: AnswerSimilarity,
    13: AnswerCorrectness,
    14: AnswerRelevancy,
    15: RubricsScore,
    16: FactualCorrectness,
    17: SemanticSimilarity,
    18: NonLLMStringSimilarity,
    19: BleuScore,
    20: RougeScore,
    21: StringPresence,
    22: ExactMatch,
    23: ContextUtilization,
    24: LLMContextPrecisionWithoutReference,
    25: NonLLMContextPrecisionWithReference,
    26: SummarizationScore,
}

#有reference和contexts列的数据集能选的指标：
METRIC_ID_WITH_REFERENCE_WITH_CONTEXT={
    1: LLMContextPrecisionWithReference,
    2: ContextRecall,
    3: ContextEntityRecall,
    4: NoiseSensitivity,
    9: AnswerAccuracy,
    12: AnswerSimilarity,
    13: AnswerCorrectness,
    16: FactualCorrectness,
    17: SemanticSimilarity,
    18: NonLLMStringSimilarity,
    19: BleuScore,
    20: RougeScore,
    21: StringPresence,
    22: ExactMatch,
    27: LogicConsistency
}

#没有reference但有contexts列的数据集能选的指标：
METRIC_ID_WITHOUT_REFERENCE_WITH_CONTEXT={
    5: ResponseRelevancy,
    6: Faithfulness,
    7: MultiModalFaithfulness,
    8: MultiModalRelevance,
    10: ContextRelevance,
    11: ResponseGroundedness,
    14: AnswerRelevancy,
    15: RubricsScore,
    23: ContextUtilization,
    24: LLMContextPrecisionWithoutReference,
    27: LogicConsistency
}


#有reference和contexts和reference_contexts【这是优质的检索信息】列的数据集能选的指标：
METRIC_ID_WITH_CONTEXTREFERENCE={
    25: NonLLMContextPrecisionWithReference,
    26: SummarizationScore,
    27: LogicConsistency
}


#有reference但没有contexts列的数据集能选的指标：
METRIC_ID_WITH_REFERENCE_WITHOUT_CONTEXT={
    5: ResponseRelevancy,
    9: AnswerAccuracy,
    12: AnswerSimilarity,
    13: AnswerCorrectness,
    14: AnswerRelevancy,
    15: RubricsScore,
    16: FactualCorrectness,
    17: SemanticSimilarity,
    18: NonLLMStringSimilarity,
    19: BleuScore,
    20: RougeScore,
    21: StringPresence,
    22: ExactMatch,
    27: LogicConsistency
}


#没有reference也没有contexts列的数据集能选的指标：
METRIC_ID_WITHOUT_REFERENCE_WITHOUT_CONTEXT={
    5: ResponseRelevancy,
    14: AnswerRelevancy,
    15: RubricsScore,
    27: LogicConsistency
}
