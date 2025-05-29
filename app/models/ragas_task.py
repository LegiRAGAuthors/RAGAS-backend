from sqlalchemy import Column, Integer, String, Float, TIMESTAMP, ForeignKey, Index, JSON
from sqlalchemy.orm import relationship
from app.db.database import Base
import datetime

class RagasGeneralTask(Base):
    __tablename__ = 'ragasgeneraltask'

    taskid = Column(Integer, primary_key=True, index=True,autoincrement=True)
    taskname = Column(String(100),nullable=False)
    createTime = Column(TIMESTAMP, default=datetime.datetime.utcnow,nullable=False)
    taskepoch = Column(Integer,nullable=False)
    metric = Column(JSON,nullable=False)  # 使用 JSONType 存储 JSON 格式的指标 ID 列表
    description = Column(String(255),nullable=True)
    userid = Column(Integer, ForeignKey('users.id'),nullable=False)

    user = relationship("User", back_populates="tasks")
    # 删除 RagasGeneralTask 会级联删除相关的 RagasDetailTask 和 RagasDatasetDetailTask
    detail_tasks = relationship("RagasDetailTask", back_populates="task", cascade="all, delete-orphan")
    dataset_detail_tasks = relationship("RagasDatasetDetailTask", back_populates="task", cascade="all, delete-orphan")

class RagasDetailTask(Base):
    __tablename__ = 'ragasdetailtask'

    taskid = Column(Integer, ForeignKey('ragasgeneraltask.taskid', ondelete='CASCADE'), primary_key=True)
    taskepoch = Column(Integer, primary_key=True)
    taskname = Column(String(100),nullable=False)
    createTime = Column(TIMESTAMP, default=datetime.datetime.utcnow,nullable=False)
    metricids = Column(JSON,nullable=False)  # 使用 JSONType 存储 JSON 格式的指标 ID 列表
    datasetid = Column(Integer, ForeignKey('ragasdataset.datasetid', ondelete='RESTRICT'), nullable=False)
    scores = Column(JSON,nullable=True)  # 使用 JSONType 存储 JSON 格式的分数列表
    userid = Column(Integer, ForeignKey('users.id'),nullable=False)

    task = relationship("RagasGeneralTask", back_populates="detail_tasks")
    dataset = relationship("RagasDataset", back_populates="detail_tasks")
    user = relationship("User", back_populates="detail_tasks")

class RagasDatasetDetailTask(Base):
    __tablename__ = 'ragasdatasetdetailtask'

    taskid = Column(Integer, ForeignKey('ragasgeneraltask.taskid', ondelete='CASCADE'), primary_key=True)
    taskepoch = Column(Integer, primary_key=True)
    taskname = Column(String(100),nullable=False)
    metricids = Column(JSON,nullable=False)
    datasetid = Column(Integer, ForeignKey('ragasdataset.datasetid'), primary_key=True)
    datasetindex = Column(Integer, primary_key=True)  # 数据集中的下标
    scores = Column(JSON,nullable=True)#下标对应的某条数据的各指标分数
    userid = Column(Integer, ForeignKey('users.id'),nullable=False)

    task = relationship("RagasGeneralTask", back_populates="dataset_detail_tasks")
    dataset = relationship("RagasDataset", back_populates="dataset_detail_tasks")
    user = relationship("User", back_populates="dataset_detail_tasks")