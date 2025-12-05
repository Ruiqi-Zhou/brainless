from functools import wraps
from typing import Optional, Any, Type, Generic, TypeVar

from flask import Response
from flask_jwt_extended.exceptions import NoAuthorizationError, InvalidHeaderError
from jwt import ExpiredSignatureError

from ...definitions import BizCode, DefaultBizCode
from ...error import BizError, BizErrorSchema, InternalError
from ...logging import logger
from ...schemas import BaseSchema

# 对于一些异常要处理为特定错误码的映射
ERROR_CODE_MAP: dict[Type[Exception], BizCode] = {
    NoAuthorizationError: DefaultBizCode.INVALID_TOKEN,
    ExpiredSignatureError: DefaultBizCode.TOKEN_EXPIRED,
    InvalidHeaderError: DefaultBizCode.INVALID_TOKEN,
}

T = TypeVar('T')


class JsonApiResponseSchema(BaseSchema, Generic[T]):
    success: bool  # 此次请求是否成功
    data: Optional[T]  # 请求成功返回的数据
    error: Optional[BizErrorSchema]  # 如果请求失败，这里将会包含错误信息

    @classmethod
    def make_api_response(cls, success: bool, data: Optional[Any] = None, error: Optional[BizError] = None) -> dict[str, Any]:
        resp = cls(success=success, data=data, error=error.to_schema() if error is not None else None)
        resp_dump = resp.model_dump()
        return resp_dump


def json_api_processor(f):
    """
    返回统一的JSON结构的装饰器
    """
    @wraps(f)
    def wrapper(*args, **kwargs):
        try:
            result = f(*args, **kwargs)
            if isinstance(result, Response):
                return result  # 如果返回的是Response类型，则直接返回
            return JsonApiResponseSchema.make_api_response(success=True, data=result)
        except Exception as e:
            logger.exception('encountered an error during request')
            if isinstance(e, BizError):  # 捕获业务异常
                return JsonApiResponseSchema.make_api_response(success=False, error=e)
            error_type = type(e)
            error_code = ERROR_CODE_MAP.get(error_type)
            if error_code is not None:
                return JsonApiResponseSchema.make_api_response(success=False, error=BizError(code=error_code, nested_error=e))
            return JsonApiResponseSchema.make_api_response(success=False, error=InternalError)
    return wrapper


def create_json_api_processor(*args, **kwargs):
    """
    创建一个JSON API处理器，返回统一的JSON结构
    :return: 装饰器
    """
    return json_api_processor
