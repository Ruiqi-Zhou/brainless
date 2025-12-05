import functools
from typing import Optional, TypeVar
from brainless.definitions import BizCode, DefaultBizCode
from brainless.schemas import BaseSchema


class BizErrorDataSchema(BaseSchema):
    pass


TBizErrorDataSchema = TypeVar('TBizErrorDataSchema', bound=BizErrorDataSchema)


class BizErrorSchema(BaseSchema):
    code: int
    msg: Optional[str] = None
    data: Optional[TBizErrorDataSchema] = None
    underlying_error: Optional['BizErrorSchema'] = None


class BizError(RuntimeError):
    """
    标准的应用业务错误，即业务层抛出的各类错误
    """
    _code: int  # 错误码
    _msg: Optional[str] = None  # 错误消息
    _data: Optional[BizErrorDataSchema] = None  # 自定义信息对象
    _nested_error: Optional[BaseException] = None  # 嵌套的错误，即源错误

    def __init__(
            self,
            code: BizCode,
            msg: Optional[str] = None,
            data: Optional[BizErrorDataSchema] = None,
            nested_error: Optional[BaseException] = None):
        final_msg = msg if msg else code.msg
        super().__init__(f'code={code.code}, msg={final_msg}')
        self._code = code.code
        self._msg = final_msg
        self._data = data
        self._nested_error = nested_error

    def __repr__(self):
        return "<BizError(code='%d')>:%s" % (self.code, self.message or '<No Message>')

    @property
    def code(self) -> int:
        return self._code

    @property
    def message(self) -> Optional[str]:
        return self._msg

    @property
    def data(self) -> Optional[BizErrorDataSchema]:
        return self._data

    @property
    def nested_error(self) -> Optional[BaseException]:
        return self._nested_error

    def to_schema(self) -> BizErrorSchema:
        return BizErrorSchema(
            code=self.code,
            msg=self.message,
            data=self.data,
            underlying_error=self._nested_error.to_schema() if isinstance(self._nested_error, BizError) else None  # 非业务错误不要带出去
        )


def fallback_exception(code: BizCode, wrap_biz_error: bool = True, msg: Optional[str] = None):
    """
    装饰器，将函数内的非 BizError 错误，转换为 BizError 抛出
    :param code: 遇到非 BizError 错误时，转换为 BizError 时使用的错误码
    :param wrap_biz_error:  是否包装已经是 BizError 的错误 默认不包装，即透传
    :param msg: 遇到非 BizError 错误时，转换为 BizError 时使用的错误消息
    """
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kw):
            try:
                return func(*args, **kw)
            except BizError as e:
                if not wrap_biz_error:
                    raise e
                raise BizError(
                    code=code,
                    msg=msg,
                    nested_error=e,
                    data=None)
            except BaseException as e:
                raise BizError(
                    code=code,
                    msg=msg,
                    nested_error=e,
                    data=None)
        return wrapper
    return decorator


InternalError = BizError(DefaultBizCode.INTERNAL_ERROR)  # 服务器内部错误
