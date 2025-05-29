from fastapi import APIRouter, Depends, HTTPException, status
from app.core.response import CustomResponse
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi.security import OAuth2PasswordRequestForm
from app.db.database import SessionLocal
from app.schemas.user import UserCreate, UserLogin
from app.db.user import get_user_by_name, create_user
from passlib.hash import bcrypt
from app.auth.jwt import create_access_token

router = APIRouter()

async def get_db():
    async with SessionLocal() as db:
        yield db

@router.post("/register")
async def register(user: UserCreate, db: AsyncSession = Depends(get_db)):
    try:
        if await get_user_by_name(db, user.username):
            raise HTTPException(status_code=409, detail="Username already registered")
        new_user = await create_user(db, user)
        return CustomResponse(message="User created", data={"id": new_user.id})
    except HTTPException as he:
        raise he
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@router.post("/token")
async def login(form_data: OAuth2PasswordRequestForm = Depends(), db: AsyncSession = Depends(get_db)):
    try:
        user = await get_user_by_name(db, form_data.username)
        if not user or not bcrypt.verify(form_data.password, user.hashed_password):
            raise HTTPException(status_code=409, detail="Invalid credentials")
        token = create_access_token({"sub": user.username})
        return CustomResponse(code=201, data={"access_token": token, "token_type": "bearer"})
    except HTTPException as he:
        raise he
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

# 运行后，你可以测试这些接口：

# ✅ 注册：POST /auth/register

# ✅ 登录：POST /auth/token（返回 JWT）

# ✅ 获取当前用户信息：GET /users/me（需要 Authorization Bearer token）