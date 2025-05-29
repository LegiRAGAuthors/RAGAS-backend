from sqlalchemy import Column, Integer, String, Float, TIMESTAMP, ForeignKey,Index
from sqlalchemy.orm import relationship
from app.db.database import Base
import datetime

# Prompt Dataset模型
class PromptDataset(Base):
    __tablename__ = 'promptdataset'
    
    datasetid = Column(Integer, primary_key=True, index=True,autoincrement=True)
    datasetname = Column(String(100),nullable=False)
    datanums = Column(Integer,nullable=False)
    createtime = Column(TIMESTAMP, default=datetime.datetime.utcnow,nullable=False)
    tasknum = Column(Integer,nullable=False)
    userid = Column(Integer, ForeignKey('users.id'),nullable=False)
    path = Column(String(255),nullable=False, unique=True)
    description = Column(String(255),nullable=True)
    
    user = relationship("User", back_populates="prompt_datasets")
    # 添加复合索引
    __table_args__ = (
        Index('idx_prompt_dataset_user', 'userid', 'datasetname'),  # 复合索引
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