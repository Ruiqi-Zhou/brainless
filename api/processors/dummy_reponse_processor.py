import dataclasses
from functools import wraps
from typing import Any

from flask import Response


@dataclasses.dataclass
class WrappedResult:
    raw: Any


def create_wrap_result_processor(*no_use_options, **no_use_kwargs):
    """
    创建一个结果包装器，主要是放在flask-pydantic里面，把结果包装一下免得结果被这个傻屌库给序列化了。
    :return: 装饰器
    """
    def wrap_dummy_response_decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            result = f(*args, **kwargs)
            wrapped_result = WrappedResult(result)
            return wrapped_result
        return wrapper
    return wrap_dummy_response_decorator


def create_unwrap_result_processor(*no_use_options, **no_use_kwargs):
    """
    与上面的对应
    """
    def unwrap_dummy_response_decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            wrapped_result = f(*args, **kwargs)
            if not isinstance(wrapped_result, WrappedResult):
                if isinstance(wrapped_result, Response):
                    # 如果是Response类型，直接返回
                    return wrapped_result
                raise ValueError("Expected WrappedResult type")
            result = wrapped_result.raw
            return result
        return wrapper
    return unwrap_dummy_response_decorator
