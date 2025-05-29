from fastapi import HTTPException
from sqlalchemy.future import select
from sqlalchemy.exc import IntegrityError
from app.models.prompt_template import PromptTemplate

from sqlalchemy.ext.asyncio import AsyncSession

from app.schemas.prompt_template import PromptTemplateResponse


async def get_template_by_name(db: AsyncSession, name: str, user_id: int):
    stmt = select(PromptTemplate).where(
        PromptTemplate.promptname == name,
        PromptTemplate.userid == user_id
    )
    result = await db.execute(stmt)
    return result.scalar_one_or_none()

async def create_prompt_template(db, name: str, content: str, userid: int):
    new_prompt = PromptTemplate(
        promptname=name,
        promptcontent=content,
        userid=userid
    )
    db.add(new_prompt)
    await db.commit()
    await db.refresh(new_prompt)
    return new_prompt

async def get_templates_by_user(db: AsyncSession, user_id: int, offset: int = 0, limit: int = 20):
    stmt = select(PromptTemplate).where(
        PromptTemplate.userid == user_id
    ).order_by(PromptTemplate.createtime.desc()).offset(offset).limit(limit)
    result = await db.execute(stmt)
    return result.scalars().all()

async def update_prompt_like_status(db: AsyncSession, promptid: int, user_id: int, isliked: int):
    stmt = select(PromptTemplate).where(
        PromptTemplate.promptid == promptid,
        PromptTemplate.userid == user_id
    )
    result = await db.execute(stmt)
    prompt = result.scalar_one_or_none()
    if not prompt:
        return None
    
    prompt.isliked = isliked
    await db.commit()
    await db.refresh(prompt)
    return prompt

async def get_liked_templates_by_user(db: AsyncSession, user_id: int, offset: int = 0, limit: int = 20):
    stmt = select(PromptTemplate).where(
        PromptTemplate.userid == user_id,
        PromptTemplate.isliked == 1
    ).order_by(PromptTemplate.createtime.desc()).offset(offset).limit(limit)
    result = await db.execute(stmt)
    return result.scalars().all()

async def delete_prompt_template_by_id(db: AsyncSession, promptid: int, user_id: int):
    # 查询是否存在该模板
    stmt = select(PromptTemplate).where(
        PromptTemplate.promptid == promptid,
        PromptTemplate.userid == user_id
    )
    result = await db.execute(stmt)
    prompt = result.scalar_one_or_none()

    if not prompt:
        return False

    try:
        # 删除该模板
        await db.delete(prompt)
        await db.commit()
        return True
    except IntegrityError as e:
        # 捕获外键约束错误并抛出HTTP 400错误
        await db.rollback()  # 回滚事务
        raise HTTPException(
            status_code=400,
            detail="Cannot delete prompt template due to foreign key constraints. It may be in use."
        )
    
async def edit_prompt_template(db: AsyncSession, name: str, content: str, userid: int, promptid: int) -> PromptTemplateResponse:
    try:
        # 查找现有的 PromptTemplate
        stmt = select(PromptTemplate).where(PromptTemplate.promptid == promptid)
        result = await db.execute(stmt)
        existing_template = result.scalar_one_or_none()

        # 如果没有找到模板，抛出 404 异常
        if not existing_template:
            raise HTTPException(status_code=404, detail="Prompt模板未找到")

        # 更新模板信息
        existing_template.promptname = name
        existing_template.promptcontent = content
        # 你可以根据需要添加其他字段的更新操作

        # 提交更改到数据库
        await db.commit()

        # 返回更新后的模板响应
        return PromptTemplateResponse.model_validate(existing_template)

    except HTTPException as he:
        # 如果是 HTTPException，直接抛出
        raise he
    except Exception as e:
        # 捕获其他异常并返回 500 错误
        raise HTTPException(
            status_code=500,
            detail=f"修改模板时发生错误: {str(e)}"
        )