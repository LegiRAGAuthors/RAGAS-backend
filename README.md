# Iterate3_task2_backend——评估平台

一个前后端分离的评估系统，用于量化分析RAG应用和Prompt模板的表现



## 目录

- [创建目的](#创建目的)

- [上手指南](#上手指南)

  - [开发前的配置要求](#开发前的配置要求)
  - [安装步骤](#安装步骤)

- [文件目录说明](#文件目录说明)

- [部署](#部署)

- [使用到的框架](#使用到的框架)

  

### 创建目的

1. 对rag应用评估和优化

   - 量化rag应用的核心性能指标（如生成相关性等）
   - 利用可视化展示多轮优化之间的指标变化趋势，帮助用户决策，方便迭代优化rag应用

2. 对prompt模板评估优化

   - 评估prompt模板在各个指标（包含自定义指标）上的表现

   - 根据评估结果自动迭代优化prompt模板，使得prompt产生更稳定的效果，提升大模型应用中prompt的管理能力

     

### 上手指南

###### 开发前的配置要求

1. python  3.11+

1. MySQL 8.0+

   

###### **安装步骤**

Clone the repo

```sh
http://172.29.4.49/2025seiii-102-IterateX/iterate3_ragas_backend.git
cd iterate2_task2_backend
```



### 文件目录说明

```
├── README.md
├── project_structure.txt
├── requirements.txt
├── /results/
├── /tests/
├── /uploads
├── /swark-output
├── /app/
│  ├── /api/
|  ├── /auth
|  ├── /core
|  ├── /db
|  ├── /metric
|  ├── /models
|  ├── /schemas
|  ├── /uploads
|  └── /scripts
├── .env
├── docker-compose.yml
└── Dockerfile

```

关键目录说明：

- /app/api 实现所有接口

- /app/metric 实现评估和优化功能

  

### 部署

1. 按照requirements.txt安装所需依赖

   ```
   pip install --no-cache-dir -r requirements.txt
   ```

2. 创建数据库：

   ```
   CREATE DATABASE ragas_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
   SHOW DATABASES;
   USE ragas_db;
   CREATE USER 'ragasuser'@'localhost' IDENTIFIED BY '123456';
   GRANT ALL PRIVILEGES ON ragas_db.* TO 'ragasuser'@'localhost';
   FLUSH PRIVILEGES;
   ```

3. 修改app.metric.\_\_init\_\_中ZhipuAI对应的apikey

4. 运行main文件

   ```
   python -m app.main
   ```

   

### 使用到的框架

- FastAPI 
- LangChain







