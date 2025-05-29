from typing import List
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi.security import OAuth2PasswordBearer
from app.core.response import CustomResponse
from app.db.database import get_db
from app.schemas.prompt_template import PromptTemplateCreate, PromptTemplateResponse
from app.db.prompt_template import delete_prompt_template_by_id, edit_prompt_template, get_template_by_name, create_prompt_template, get_templates_by_user, update_prompt_like_status,get_liked_templates_by_user
from app.auth.jwt import get_current_user  # 假设你有此依赖项做 token 验证
from fastapi import Path, Body
from app.schemas.prompt_template import LikeActionRequest


router = APIRouter()

@router.post(
    "/prompt_templates",
    summary="创建新的Prompt模板"
)
async def create_template(
    data: PromptTemplateCreate,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user)
):
    try:
        existing = await get_template_by_name(db, data.name, current_user.id)
        if existing:
            raise HTTPException(
                status_code=409,
                detail=f"你已经创建过名为 '{data.name}' 的模板"
            )
        prompt = await create_prompt_template(
            db, data.name, data.content, current_user.id
        )
        return CustomResponse(
            code=200,
            message="模板创建成功",
            data=PromptTemplateResponse.model_validate(prompt)
        )

    except HTTPException as he:
        raise he
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"创建模板时发生错误: {str(e)}"
        )

# 获取我的模板列表（分页）
@router.get(
    "/prompt_template/list",
    summary="获取当前用户的Prompt模板列表"
)
async def list_prompt_templates(
    page: int = Query(1, ge=1, description="页码"),
    size: int = Query(20, ge=1, le=100, description="每页大小"),
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user)
):
    try:
        offset = (page - 1) * size
        templates = await get_templates_by_user(db, current_user.id, offset, size)
        data = [PromptTemplateResponse.model_validate(t) for t in templates]
        return CustomResponse(code=200, message="查询成功", data=data)

    except HTTPException as he:
        raise he
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"服务器内部错误: {str(e)}")

    

# 收藏/取消收藏模板
@router.put(
    "/prompt_template/like/{promptid}",
    summary="收藏或取消收藏模板"
)
async def like_prompt_template(
    promptid: int = Path(..., description="模板ID"),
    action_data: LikeActionRequest = Body(...),
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user)
):
    try:
        action = action_data.action
        if action not in {"like", "unlike"}:
            raise HTTPException(status_code=400, detail="参数错误: action只能为like或unlike")
        isliked = 1 if action == "like" else 0
        updated = await update_prompt_like_status(db, promptid, current_user.id, isliked)
        if not updated:
            raise HTTPException(status_code=404, detail="指定模板不存在或已被删除")
        return CustomResponse(
            code=200,
            message="模板已收藏" if isliked else "模板已取消收藏",
            data=PromptTemplateResponse.model_validate(updated)
        )
    except HTTPException as he:
        raise he
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"服务器内部错误: {str(e)}")


# 获取我的收藏模板列表（分页）
@router.get(
    "/prompt_template/likelist",
    summary="获取我的收藏模板列表"
)
async def get_liked_prompt_templates(
    page: int = Query(1, ge=1, description="页码"),
    size: int = Query(20, ge=1, le=100, description="每页大小"),
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user)
):
    try:
        if page < 1:
            page = 1  # 或 raise ValueError
        offset = (page - 1) * size
        templates = await get_liked_templates_by_user(db, current_user.id, offset, size)
        data = [PromptTemplateResponse.model_validate(t) for t in templates]
        return CustomResponse(
            code=200,
            message="success",
            data=data
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"服务器内部错误: {str(e)}")

@router.delete(
    "/prompt_template/{promptid}",
    summary="删除指定ID的Prompt模板"
)
async def delete_prompt_template(
    promptid: int = Path(..., description="要删除的模板ID"),
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user)
):
    try:
        success = await delete_prompt_template_by_id(db, promptid, current_user.id)
        if not success:
            raise HTTPException(status_code=404, detail="模板不存在或你无权删除该模板")
        return CustomResponse(
            code=200,
            message="模板删除成功"
        )
    except HTTPException as he:
        raise he
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"服务器内部错误: {str(e)}")

@router.post(
    "/prompt_template/rename/{promptid}",
    summary="修改Prompt模板"
)
async def rename_prompt_template(
    promptid: int,
    data: PromptTemplateCreate,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user)
):
    try:
        # 查找现有的 PromptTemplate
        result=await edit_prompt_template(db, data.name, data.content, current_user.id,promptid )
       
        # 返回更新后的模板信息
        return {"code": 200, "message": "Prompt模板修改成功", "data": result}

    except HTTPException as he:
        # 如果是 HTTPException，直接抛出
        raise he
    except Exception as e:
        # 捕获其他异常并返回 500 错误
        raise HTTPException(
            status_code=500,
            detail=f"修改模板时发生错误: {str(e)}"
        )