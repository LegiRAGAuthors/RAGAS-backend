from sqlalchemy import Column, Integer, String, Float, TIMESTAMP, ForeignKey, Index,Text
from sqlalchemy.orm import relationship
from app.db.database import Base
import datetime

# Prompt General Task模型
class PromptGeneralTask(Base):
    __tablename__ = 'promptgeneraltask'

    taskid = Column(Integer, primary_key=True, index=True,autoincrement=True)
    taskname = Column(String(100),nullable=False)
    createtime = Column(TIMESTAMP, default=datetime.datetime.utcnow,nullable=False)
    metricid = Column(Integer, ForeignKey('metric.metricid'),nullable=False)
    promptid = Column(Integer, ForeignKey('prompttemplate.promptid'),nullable=False)
    userid = Column(Integer, ForeignKey('users.id'),nullable=False)
    fillnums = Column(Integer,nullable=False)
    fillpath = Column(String(255),nullable=False)
    filltype = Column(String(255),nullable=False)#自动0，手动1
    totalepoch = Column(Integer,nullable=False)
    prompt = relationship("PromptTemplate")
    user = relationship("User", back_populates="prompt_tasks")
    metric = relationship("Metric", back_populates="prompt_general_tasks")  # 添加这行
    detail_tasks = relationship("PromptDetailTask", back_populates="task")
    # 新增状态字段
    # status = Column(String(20), nullable=False, default="processing")  # 任务状态：processing, completed, failed

# 运行以下在表里加上新增字段
# use ragas_db;
# ALTER TABLE PromptGeneralTask 
# ADD COLUMN status VARCHAR(20) DEFAULT 'processing';
# UPDATE PromptDetailTask 
# SET status = 'completed'
# WHERE status = 'processing';

    # 联合索引：根据 taskid 和 userid 查询时优化
    # __table_args__ = (
    #     Index('idx_prompt_general_task_taskid_userid', 'taskname', 'userid'),  # 联合索引
    # )

# Prompt Detail Task模型


class PromptDetailTask(Base):
    __tablename__ = 'promptdetailtask'
    
    taskid = Column(Integer, ForeignKey('promptgeneraltask.taskid'), primary_key=True)
    taskepoch = Column(Integer, primary_key=True,nullable=False)
    userid = Column(Integer, ForeignKey('users.id'),nullable=False)

    createtime = Column(TIMESTAMP, default=datetime.datetime.utcnow,nullable=False)
    type = Column(Integer,nullable=False)  # 0 for evaluate, 1 for optimize
    promptcontent = Column(Text,nullable=False)
    optimizereason = Column(Text,nullable=True)
    
    metricid = Column(Integer, ForeignKey('metric.metricid'),nullable=False)  # 注意这里是 metric.metricid
    score = Column(Float,nullable=True)

    # 设置关系
    task = relationship("PromptGeneralTask", back_populates="detail_tasks")
    user = relationship("User", back_populates="prompt_detail_tasks")
    metric = relationship("Metric", back_populates="prompt_detail_tasks")  # 🔥 与 Metric 的关联

    # 新增状态字段
    # status = Column(String(20), nullable=False, default="processing")  # 任务状态：processing, completed, failed

# 运行以下在表里加上新增字段
# use ragas_db;
# ALTER TABLE PromptGeneralTask 
# ADD COLUMN status VARCHAR(20) DEFAULT 'processing';
# UPDATE PromptDetailTask 
# SET status = 'completed'
# WHERE status = 'processing';

    # 添加复合索引
    __table_args__ = (
        Index('idx_prompt_detail_task_user_task', 'userid', 'taskid', 'taskepoch'),
    )


# 结合你的需求：
# 如果你确实只按 datasetid 定位数据，单独的索引就已经足够了。
# 如果你还经常按其他列（如 userid）联合查询，创建一个复合索引是提高效率的有效手段。

# 复合索引（Composite Index）：

# 我们在每个模型中使用__table_args__属性来定义复合索引。

# 例如，在RagasGeneralTask模型中，创建了一个复合索引：Index('idx_ragas_task_user', 'userid', 'taskname')，这个索引会对userid和taskname列组合进行索引优化。

# 复合索引的选择：

# 复合索引是根据常见查询模式来创建的。你可以根据具体的查询需求，选择合适的列组合进行索引。例如，如果你频繁按userid和taskname查询RagasGeneralTask表，那就会在这两列上创建复合索引。

# 数据库性能优化：

# 复合索引可以显著提升基于多个列的查询性能。通过合理创建索引，能够加速查询操作，尤其是对于数据量较大的表。