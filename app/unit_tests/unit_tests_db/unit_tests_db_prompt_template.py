# pytest app\unit_tests\unit_tests_db\unit_tests_db_prompt_template.py

import pytest
from unittest import mock
from sqlalchemy.ext.asyncio import AsyncSession
from app.models import PromptTemplate
from app.db.prompt_template import get_template_by_name, create_prompt_template,get_templates_by_user
from app.db.prompt_template import update_prompt_like_status,get_liked_templates_by_user
from app.db.prompt_template import delete_prompt_template_by_id,edit_prompt_template,PromptTemplateResponse

@pytest.mark.asyncio
async def test_get_template_by_name():

    db = mock.MagicMock(AsyncSession)
    mock_template = mock.MagicMock(PromptTemplate)
    mock_template.promptname = "Test Template"
    mock_template.userid = 1

    result = mock.MagicMock()
    result.scalar_one_or_none.return_value = mock_template
    db.execute.return_value = result

    name = "Test Template"
    user_id = 1
    template = await get_template_by_name(db, name, user_id)

    assert template == mock_template
    assert template.promptname == "Test Template"
    assert template.userid == 1

    db.execute.assert_called_once()

    db.execute.assert_called_once_with(mock.ANY)  

@pytest.mark.asyncio
async def test_create_prompt_template():
    db = mock.MagicMock(AsyncSession)

    name = "Test Template"
    content = "This is a test template content."
    userid = 1

    mock_new_template = mock.MagicMock(PromptTemplate)
    mock_new_template.promptname = name
    mock_new_template.promptcontent = content
    mock_new_template.userid = userid

    db.add.return_value = None
    db.commit.return_value = None
    db.refresh.return_value = None 

    new_template = await create_prompt_template(db, name, content, userid)

    assert new_template.promptname == name
    assert new_template.promptcontent == content
    assert new_template.userid == userid

@pytest.mark.asyncio
async def test_get_templates_by_user():
    # 模拟数据库会话
    db = mock.MagicMock(AsyncSession)

    # 准备模拟数据
    mock_template_1 = mock.MagicMock(PromptTemplate)
    mock_template_1.promptname = "Template 1"
    mock_template_1.createtime = "2025-04-22T12:00:00"
    mock_template_1.userid = 1

    mock_template_2 = mock.MagicMock(PromptTemplate)
    mock_template_2.promptname = "Template 2"
    mock_template_2.createtime = "2025-04-23T12:00:00"
    mock_template_2.userid = 1

    # 模拟数据库查询结果
    result = mock.MagicMock()
    result.scalars.return_value.all.return_value = [mock_template_1, mock_template_2]
    db.execute.return_value = result

    # 设置查询参数
    user_id = 1
    offset = 0
    limit = 20

    # 调用 get_templates_by_user 函数
    templates = await get_templates_by_user(db, user_id, offset, limit)

    # 验证返回的模板列表
    assert len(templates) == 2
    assert templates[0].promptname == "Template 1"
    assert templates[1].promptname == "Template 2"

@pytest.mark.asyncio
async def test_update_prompt_like_status():
    db = mock.MagicMock(AsyncSession)

    mock_prompt = mock.MagicMock(PromptTemplate)
    mock_prompt.promptid = 1
    mock_prompt.userid = 1
    mock_prompt.isliked = 0 

    result = mock.MagicMock()
    result.scalar_one_or_none.return_value = mock_prompt 
    db.execute.return_value = result

    promptid = 1
    user_id = 1
    isliked = 1  

    updated_prompt = await update_prompt_like_status(db, promptid, user_id, isliked)

    assert updated_prompt == mock_prompt
    assert updated_prompt.isliked == 1 
    db.commit.assert_called_once()
    db.refresh.assert_called_once_with(mock_prompt)

@pytest.mark.asyncio
async def test_get_liked_templates_by_user():
    db = mock.MagicMock(AsyncSession)

    mock_template_1 = mock.MagicMock(PromptTemplate)
    mock_template_1.promptname = "Template 1"
    mock_template_1.createtime = "2025-04-22T12:00:00"
    mock_template_1.userid = 1
    mock_template_1.isliked = 1

    mock_template_2 = mock.MagicMock(PromptTemplate)
    mock_template_2.promptname = "Template 2"
    mock_template_2.createtime = "2025-04-23T12:00:00"
    mock_template_2.userid = 1
    mock_template_2.isliked = 1

    mock_template_3 = mock.MagicMock(PromptTemplate)
    mock_template_3.promptname = "Template 3"
    mock_template_3.createtime = "2025-04-23T12:00:00"
    mock_template_3.userid = 2 
    mock_template_3.isliked = 1

    result = mock.MagicMock()
    result.scalars.return_value.all.return_value = [mock_template_1, mock_template_2]  
    db.execute.return_value = result

    user_id = 1
    offset = 0
    limit = 20

    liked_templates = await get_liked_templates_by_user(db, user_id, offset, limit)

    assert len(liked_templates) == 2
    assert liked_templates[0].promptname == "Template 1"
    assert liked_templates[1].promptname == "Template 2"

    db.execute.assert_called_once_with(mock.ANY) 
    stmt = db.execute.call_args[0][0] 
    assert "SELECT" in str(stmt)  

@pytest.mark.asyncio
async def test_delete_prompt_template_by_id():

    db = mock.MagicMock(AsyncSession)
    mock_template = mock.MagicMock(PromptTemplate)
    mock_template.promptid = 1
    mock_template.userid = 1

    result = mock.MagicMock()
    result.scalar_one_or_none.return_value = mock_template
    db.execute.return_value = result
    db.delete.return_value = None
    db.commit.return_value = None

    promptid = 1
    user_id = 1

    result = await delete_prompt_template_by_id(db, promptid, user_id)

    assert result is True

    db.delete.assert_called_once_with(mock_template)
    db.commit.assert_called_once()


# @pytest.mark.asyncio
# async def test_edit_prompt_template():

#     db = mock.MagicMock(AsyncSession)

#     mock_template = mock.MagicMock(PromptTemplate)
#     mock_template.promptid = 1
#     mock_template.promptname = "Old Name"
#     mock_template.promptcontent = "Old Content"
#     db.execute.return_value.scalar_one_or_none.return_value = mock_template

#     db.commit.return_value = None

#     mock_response = mock.MagicMock(PromptTemplateResponse)
#     mock_response.model_validate.return_value = mock_response

#     new_name = "New Name"
#     new_content = "New Content"
#     promptid = 1
#     userid = 1

#     response = await edit_prompt_template(db, new_name, new_content, userid, promptid)

#     assert response.promptname == new_name
#     assert response.promptcontent == new_content

#     db.execute.assert_called_once()
#     db.commit.assert_called_once()
