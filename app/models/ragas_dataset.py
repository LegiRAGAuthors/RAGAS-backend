# models/ragas_dataset.py
from sqlalchemy import Column, Integer, String, Float, TIMESTAMP, ForeignKey, Index
from sqlalchemy.orm import relationship
from app.db.database import Base
import datetime

class RagasDataset(Base):
    __tablename__ = 'ragasdataset'
    
    datasetid = Column(Integer, primary_key=True, index=True,autoincrement=True)
    datasetname = Column(String(100),nullable=False)
    datanums = Column(Integer,nullable=False)
    createtime = Column(TIMESTAMP, default=datetime.datetime.utcnow,nullable=False)
    tasknum = Column(Integer,nullable=False)
    userid = Column(Integer, ForeignKey('users.id'),nullable=False)
    path = Column(String(255),nullable=False)
    description = Column(String(255),nullable=True)
    type = Column(Integer,nullable=False)#0 表示无参考文本，1 表示有参考文本
    
    user = relationship("User", back_populates="datasets")
    detail_tasks = relationship("RagasDetailTask", back_populates="dataset", cascade="all, delete-orphan")
    dataset_detail_tasks = relationship("RagasDatasetDetailTask", back_populates="dataset", cascade="all, delete-orphan")
    
    __table_args__ = (
        Index('idx_ragas_dataset_user', 'userid', 'datasetname'),  # 复合索引
    )