from sqlalchemy import Column, Integer, String, Float, TIMESTAMP, ForeignKey,Text
from sqlalchemy.orm import relationship
from app.db.database import Base
import datetime



# Prompt Template模型
class PromptTemplate(Base):
    __tablename__ = 'prompttemplate'
    
    promptid = Column(Integer, primary_key=True, index=True,autoincrement=True)
    promptname = Column(String(64), unique=True, nullable=False)
    promptcontent = Column(Text,nullable=False)#可变长度、用于存储大文本内容
    isliked = Column(Integer,default=0)
    userid = Column(Integer, ForeignKey('users.id'),nullable=False)
    createtime = Column(TIMESTAMP, default=datetime.datetime.utcnow,nullable=False)

    user = relationship("User", back_populates="prompt_templates")

