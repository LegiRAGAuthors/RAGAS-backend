from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from app.auth.jwt import decode_access_token
from app.db.user import get_user_by_name
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.database import SessionLocal
from app.schemas.user import UserOut
from app.core.response import CustomResponse

router = APIRouter()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/token")

async def get_db():
    async with SessionLocal() as db:
        yield db

async def get_current_user(token: str = Depends(oauth2_scheme), db: AsyncSession = Depends(get_db)):
    try:
        payload = decode_access_token(token)
        username: str = payload.get("sub")
        if username is None:
            raise HTTPException(status_code=401)
    except:
        raise HTTPException(status_code=401)
    user = await get_user_by_name(db, username)
    if user is None:
        raise HTTPException(status_code=404)
    return user

@router.get("/me", response_model=UserOut)
async def read_current_user(current_user = Depends(get_current_user)):
    
    return CustomResponse(code=201,data={"id": current_user.id,"username": current_user.username,"email": current_user.email})

# 运行后，你可以测试这些接口：

# ✅ 注册：POST /auth/register

# ✅ 登录：POST /auth/token（返回 JWT）

# ✅ 获取当前用户信息：GET /users/me（需要 Authorization Bearer token）