
from zhipuai import ZhipuAI
from app.metric.evaluate import evaluate_prompt_template_with_dataset,evaluate_prompt_template_auto_fill
from app.metric import client

#prompt模板优化
# async def optimize_reverse(metricid:int,original_prompt:str,filltype:int,fillnum:int,datapath:str):
    
#     score_before=0
#     original_prompt_first=original_prompt
#     if filltype==1:
#              #手动填充
#             score_before,_ = await evaluate_prompt_template_with_dataset(metricid,datapath,original_prompt)
#     else:
#             #自动填充
#             score_before,_ = await evaluate_prompt_template_auto_fill(metricid,original_prompt)
#     #自动填充
#     if filltype==1:
#         response = client.chat.completions.create(
#             model="glm-4-flash", 
#             messages=[
#                 {"role": "user", "content": "请为一个提示模板生成1个填充版本,结果包含填充版本和填充的词和填充的变量的名称,分别占一行。"+
#                  "如果填充的词有多个，用逗号分隔填充的词，用逗号分隔填充的变量"
#                  "不需要给出回答，直接填充就可以，需要填充的变量数量为:"
#                  +str(fillnum)+"需要被填充的模板如下："+original_prompt},
#             ],)
#         filled_prompt_and_fill_word_and_vars = response.choices[0].message.content
#         filled_prompt=filled_prompt_and_fill_word_and_vars.split("\n")[0]  

        
#         fill_words = filled_prompt_and_fill_word_and_vars[1].split(",")  
#         vars_names = filled_prompt_and_fill_word_and_vars[2].split(",") 
        
#         #给出填充后模板的回答
#         response = client.chat.completions.create(
#             model="glm-4-flash", 
#             messages=[
#                 {"role": "user", "content": "请给出下面这个prompt的回答:"+filled_prompt},
#             ],)
#         response_text = response.choices[0].message.content
#         print("填充后模板:", filled_prompt)
#         print("填充后模板的回答:", response_text)
#         print("填充的词:", fill_words)
#         print("填充的变量名称:", vars_names)

#         #根据回答得到原来的prompt
#         response = client.chat.completions.create(
#             model="glm-4-flash", 
#             messages=[
#                 {"role": "user", "content": "请根据回答,给出五个不同的原来的prompt,每个占一行,不需要带有序号多余信息,直接给出prompt的值即可，回答如下:"+response_text},
#             ],)
#         optimized_prompts = response.choices[0].message.content.split("\n")  
#         print("原来的prompt:", original_prompt)
#         print("生成得新的模板",optimized_prompts)

#         scores=[]
        
#         #评分，得到优化后的prompt
#         for i in range(5):
#             #恢复成原来的模板
#             response = client.chat.completions.create(
#             model="glm-4-flash", 
#             messages=[
#                 {"role": "user", 
#                  "content": "把下面这个prompt恢复成原来的模板,只需要给出恢复后的模板，不需要给出回答，"+optimized_prompts[i]+"，"+fill_words+"是填充的词,"+vars_names+"是填充的变量名称"},
#             ],)
#             optimized_prompt_temp = response.choices[0].message.content
#             print("恢复后的模板:", optimized_prompt_temp)
#             score,_=evaluate_prompt_template_auto_fill(metricid,optimized_prompt_temp)
#             scores.append(score)
#         max_index=scores.index(max(scores))
#         if(max(scores)>score_before):
#             optimized_prompt=optimized_prompts[max_index]
#         else:
#             optimized_prompt=original_prompt_first
#     else:


       

        # #优化的方面有哪些
        # response = client.chat.completions.create(
        #     model="glm-4-flash", 
        #     messages=[
        #         {"role": "user", 
        #          "content": "请给出下面这个prompt"+optimized_prompt+"相较于原来的prompt"+original_prompt+"，优化的方面有哪些，请回答得简单一些"},
        #     ],)
        # optimized_aspects = response.choices[0].message.content
        # print("优化的方面:", optimized_aspects)
    
        # return optimized_prompt,optimized_aspects

        
async def optimize(original_prompt:str,filltype:int,fillnum:int,datasetid:int):
    optimized_prompt=""
    optimized_aspects=[]
    return optimized_prompt,optimized_aspects

async def optimize_basic(metricid:int,original_prompt:str,filltype:int,fillnum:int,datapath:str):
    
    score_before=0
    original_prompt_first=original_prompt
    if filltype==1:
        #手动填充
        score_before,_ = await evaluate_prompt_template_with_dataset(metricid,datapath,original_prompt)
    else:
        #自动填充
        score_before,_ = await evaluate_prompt_template_auto_fill(metricid,original_prompt,fillnum)
    
    optimized_prompts=[]
    #直接对模板进行优化
    for i in range(5):
        response = client.chat.completions.create(
            model="glm-4-flash", 
            messages=[
                {"role": "user", "content": "请通过给括号外的描述增加各种细致的说明或定语等方式给出下面的prompt模板的一个优化版本。一定不要修改大括号中的内容、不要新增新的大括号！直接给出优化后的prompt模板结果，不要额外的输出:"+original_prompt},
            ],temperature=0,)
        optimized_prompts.append(response.choices[0].message.content)

    scores=[]
    for i in range(len(optimized_prompts)):
        if filltype==1:
            #手动填充
            score,_ = await evaluate_prompt_template_with_dataset(metricid,datapath,optimized_prompts[i])
        else:    
            #自动填充
            score,_ = await evaluate_prompt_template_auto_fill(metricid,optimized_prompts[i],fillnum)
        scores.append(score)
    max_index=scores.index(max(scores))
    score_final=max(scores)
    optimized_prompt=optimized_prompts[max_index]
    
    # if(max(scores)>=score_before):
    #     optimized_prompt=optimized_prompts[max_index]
    #     score_final=max(scores)
    # else:
    #     optimized_prompt=original_prompt
    #     score_final=score_before
    #优化的方面有哪些
    response = client.chat.completions.create(
            model="glm-4-flash", 
            messages=[
                {"role": "user", 
                 "content": "请给出下面这个prompt"+optimized_prompt+"相较于原来的prompt"+original_prompt_first+"，优化的方面有哪些，请回答得简单一些"},
            ],temperature=0,)
    optimized_aspects = "优化前，在“填充该prompt模板得到的问题与llm做出的相应回答”上的评分为"+f"{score_before}\n"+"优化后，在“填充该prompt模板得到的问题与llm做出的相应回答”上的评分为"+f"{score_final}\n"+response.choices[0].message.content
    print("原来的prompt:", original_prompt)
    print("优化的方面:", optimized_aspects)
    print("优化后的模板:",optimized_prompt)
    print("分数是:",score_final)


    return optimized_prompt,optimized_aspects,score_final
        
async def optimize_grade(metricid:int,original_prompt:str,filltype:int,fillnum:int,datapath:str):

    score_before=0
    original_prompt_first=original_prompt
    if filltype==1:
        #手动填充
        score_before,_ = await evaluate_prompt_template_with_dataset(metricid,datapath,original_prompt)
    else:
        #自动填充
        score_before,_ = await evaluate_prompt_template_auto_fill(metricid,original_prompt)
    score_original=score_before
    #直接对模板进行优化
    response = client.chat.completions.create(
        model="glm-4-flash", 
        messages=[
            {"role": "user", "content": "一定不要修改大括号中的内容、不要新增新的大括号！如果模板中的定语或细致描述比较多就适当删除一些，否则就增加一些，请通过使用小括号在合适的地方加上诸如“细致”等有利于得到更好回答的词语，再结合你自己的思考，给出下面的prompt模板的一个优化版本，一定不要修改大括号中的内容、不要新增新的大括号！不要写额外的信息，直接给出优化的结果:"+original_prompt},
        ],temperature=0,)
    optimized_prompt = response.choices[0].message.content
    print("原来的prompt:", original_prompt)
    print("生成的新的模板",optimized_prompt)

    if filltype==1:
            #手动填充
        score,_ = await evaluate_prompt_template_with_dataset(metricid,datapath,optimized_prompt)
    else:
         #自动填充
        score,_ = await evaluate_prompt_template_auto_fill(metricid,optimized_prompt)
    if score< score_original:
        iter_nums=2
        while iter_nums>0:
            if score>=score_original:
                break
            if score>score_before:
                response= client.chat.completions.create(
                    model="glm-4-flash", 
                    messages=[
                        {"role": "user", "content": "模板优化版本相较于之前的版本，分数上升了，之前的分数是:"
                        +str(score_before)+"之后的分数是"+str(score)+"优化前的版本是"
                        +original_prompt+"优化之后的版本是"+optimized_prompt+
                        "请基于两个模板的差别，比如细致程度，请给出能够提高分数的模板的优化版本。一定不要修改大括号中的内容、不要新增新的大括号！只需要给出新的优化版本，不要输出别的信息"+
                        optimized_prompt},
                    ],temperature=0,)
                original_prompt=optimized_prompt
                optimized_prompt = response.choices[0].message.content
            elif score<=score_before:
                    response= client.chat.completions.create(
                        model="glm-4-flash", 
                        messages=[
                            {"role": "user", "content": "模板优化版本相较于之前的版本，分数比之前下降了，之前的分数是:"
                             +str(score_before)+"之后的分数是"+str(score)+"优化前的版本是"
                             +original_prompt+"优化之后的版本是"+optimized_prompt+
                             "请基于两个模板的差别，比如细致程度，请给出能够提高分数的模板的优化版本。一定不要修改大括号中的内容、不要新增新的大括号！只需要给出新的优化版本，不要输出别的信息"+
                             optimized_prompt},
                        ],temperature=0,)
                    original_prompt=optimized_prompt
                    optimized_prompt = response.choices[0].message.content

            iter_nums-=1
            score_before=score

            if filltype==1:
                    #手动填充
                score,_ =await evaluate_prompt_template_with_dataset(metricid,datapath,optimized_prompt)
            else:
                    #自动填充
                score,_ =await evaluate_prompt_template_auto_fill(metricid,optimized_prompt)
    #优化的方面有哪些
    response = client.chat.completions.create(
            model="glm-4-flash", 
            messages=[
                {"role": "user", 
                 "content": "请给出下面这个prompt"+optimized_prompt+"相较于原来的prompt"+original_prompt_first+"，优化的方面有哪些，请回答得简单一些"},
            ],temperature=0,)
    optimized_aspects = "优化后，在填充该prompt模板得到的问题与llm做出的相应回答上的平均评分为"+f"{score}\n\n"+response.choices[0].message.content
    print("原来的prompt:", original_prompt_first)
    print("优化的方面:", optimized_aspects)
    print("优化后的模板:",optimized_prompt)
    print("分数是:",score)

    return optimized_prompt,optimized_aspects,score

# import asyncio
# # import asyncio
# metricid=14
# original_prompt="我是一个{口味}的人，现在去到{region}旅游，为我推荐这里的美食"
# dataset_path="D:\\VS\\seiii\\iterate2\\ragas_backend\\task2_backend\\iterate2_task2_backend_my_all\\uploads\\prompt_datasets\\test_prompt_template_nedd.csv"
        

# if __name__ == "__main__":
#     try:
#         score,_,_=asyncio.run(optimize_grade(metricid=metricid,original_prompt=original_prompt,filltype=1,fillnum=2,datapath=dataset_path))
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