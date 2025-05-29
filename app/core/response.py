from fastapi.responses import JSONResponse
from fastapi.encoders import jsonable_encoder

class CustomResponse(JSONResponse): 
    def __init__(self, code=200, message="success", data=None, **kwargs):
        content = {
            "code": code,
            "message": message,
            "data": jsonable_encoder(data)
        }
        super().__init__(content=content, **kwargs)


# 使用示例：
# @router.get("/demo")
# def demo():
#     data = {"name": "张三", "age": 18}
#     return CustomResponse(code=200, message="获取成功", data=data)

