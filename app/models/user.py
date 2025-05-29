from sqlalchemy import Column, Integer, String, Float, TIMESTAMP, ForeignKey,Index
from sqlalchemy.orm import relationship
from app.db.database import Base
import datetime

class User(Base):
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True, index=True,autoincrement=True)#管理员是-1，用于插入公共metric
    username = Column(String(50), unique=True, index=True,nullable=False)
    hashed_password = Column(String(128),nullable=False)
    email = Column(String(100),nullable=False)

    # 定义与 PromptGeneralTask 的关系
    prompt_tasks = relationship("PromptGeneralTask", back_populates="user")
    # 定义与 PromptDetailTask 的关系
    prompt_detail_tasks = relationship("PromptDetailTask", back_populates="user")
    # 定义与 RagasGeneralTask 的关系
    tasks = relationship("RagasGeneralTask", back_populates="user")
    # 定义与 RagasDetailTask 的关系
    detail_tasks = relationship("RagasDetailTask", back_populates="user")
    # 定义与 RagasDataset 的关系
    datasets = relationship("RagasDataset", back_populates="user")
    # 定义与 RagasDatasetDetailTask 的关系
    dataset_detail_tasks = relationship("RagasDatasetDetailTask", back_populates="user")
    # 添加与 PromptTemplate 的关系
    prompt_templates = relationship("PromptTemplate", back_populates="user")
    # 添加与 PromptDataset 的关系
    prompt_datasets = relationship("PromptDataset", back_populates="user")
    
    metrics = relationship("Metric", back_populates="user")
