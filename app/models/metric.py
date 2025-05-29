# models/metric.py
from sqlalchemy import Column, Integer, String, TIMESTAMP, ForeignKey, Text
from sqlalchemy.orm import relationship
import datetime

from app.db.database import Base

class Metric(Base):
    __tablename__ = 'metric'

    metricid = Column(Integer, primary_key=True, autoincrement=True)
    metricname = Column(String(100), nullable=False)
    createtime = Column(TIMESTAMP, default=datetime.datetime.utcnow)
    userid = Column(Integer, ForeignKey('users.id'), nullable=False)#创建者
    type = Column(Integer, nullable=False)  # 0: ragas, 1: prompt
    systype=Column(Integer, default=1,nullable=False)# 0:系统自带的（所有用户通用的），1：用户自定义的
    numtasks= Column(Integer,default=0,nullable=False)
    description= Column(Text,nullable=True)
    user_defined_type=Column(Integer, nullable=True)  # 0：Aspect;1:Rubic
    definition= Column(Text,nullable=True)
    score1_description= Column(Text,nullable=True)
    score2_description= Column(Text,nullable=True)
    score3_description= Column(Text,nullable=True)
    score4_description= Column(Text,nullable=True)
    score5_description= Column(Text,nullable=True)

    user = relationship("User", back_populates="metrics")
    prompt_detail_tasks = relationship("PromptDetailTask", back_populates="metric")
    prompt_general_tasks = relationship("PromptGeneralTask", back_populates="metric")  # 添加这行

    def __repr__(self):
        return f"<Metric(id={self.metricid}, name='{self.metricname}', type={self.type})>"

#运行以下在表里加上自定义指标需要的内容
#use ragas_db;
# ALTER TABLE metric ADD COLUMN systype INT DEFAULT 1;
# ALTER TABLE metric
# ADD COLUMN numtasks INT DEFAULT 0 NOT NULL,
# ADD COLUMN description TEXT,
# ADD COLUMN user_defined_type INT,
# ADD COLUMN definition TEXT,
# ADD COLUMN score1_description TEXT,
# ADD COLUMN score2_description TEXT,
# ADD COLUMN score3_description TEXT,
# ADD COLUMN score4_description TEXT,
# ADD COLUMN score5_description TEXT;

