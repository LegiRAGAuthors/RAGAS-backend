# pytest app\unit_tests\unit_tests_db\unit_tests_db_user.py

import bcrypt
import pytest
from unittest.mock import AsyncMock, MagicMock, patch

from sqlalchemy import select
from app.db.user import AsyncSession,get_user_by_name,User,create_user,UserCreate

@pytest.mark.asyncio
async def test_get_user_by_name_success():
    # 模拟数据库会话
    db = AsyncMock(spec=AsyncSession)

    # 模拟一个存在的用户对象
    user_mock = MagicMock(spec=User)
    user_mock.username = "testuser"
    user_mock.userid = 1
    user_mock.email = "testuser@example.com"

    # 模拟 db.execute 返回的对象
    execute_mock = MagicMock()
    execute_mock.scalars().first.return_value = user_mock  # 模拟查询返回的用户对象

    # 将 db.execute 模拟为返回 execute_mock
    db.execute.return_value = execute_mock

    # 调用函数
    result = await get_user_by_name(db, "testuser")

    # 断言返回值
    assert result is not None
    assert result.username == "testuser"
    assert result.userid == 1
    assert result.email == "testuser@example.com"

@pytest.mark.asyncio
async def test_create_user():
    # 模拟数据库会话
    db = AsyncMock(spec=AsyncSession)

    # 模拟 UserCreate 对象
    user_create = UserCreate(username="newuser", password="password123", email="newuser@example.com")

    # 模拟 bcrypt.hash 函数
    with patch.object(bcrypt, 'hash', return_value="hashedpassword123") as mock_hash:
        # 模拟 User 对象
        db_user = MagicMock(spec=User)
        db_user.username = user_create.username
        db_user.email = user_create.email
        db_user.hashed_password = "hashedpassword123"

        # 模拟 db.add(), db.commit() 和 db.refresh()
        db.add = AsyncMock()
        db.commit = AsyncMock()
        db.refresh = AsyncMock()

        result = await create_user(db, user_create)


        assert result.username == "newuser"
        assert result.email == "newuser@example.com"
