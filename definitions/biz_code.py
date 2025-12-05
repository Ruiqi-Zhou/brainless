from typing import Optional, Dict


class BizCode:
    _registry: Dict[int, 'BizCode'] = {}

    code: int
    msg: str

    def __init__(self, code: int, msg: Optional[str] = None):
        if code in self._registry:
            raise ValueError(f"BizCode with code {code} already exists, registered bizCode:{self._registry[code]}")
        self.code = code
        self.msg = msg
        self._registry[code] = self

    def __repr__(self):
        return f"BizCode(code={self.code}, msg={self.msg})"


class DefaultBizCode:
    OK = BizCode(0, 'comm.ok')  # 成功
    BAD_REQUEST = BizCode(3, 'comm.bad_request')  # 错误的请求
    PERMISSION_DENIED = BizCode(4, 'comm.permission_denied')  # 没有权限
    INTERNAL_ERROR = BizCode(5, 'comm.internal_err')  # 系统内部错误
    TOKEN_EXPIRED = BizCode(6, 'comm.token_expired')  # Token已过期，需要重新请求
    INVALID_TOKEN = BizCode(7, 'comm.invalid_token')  # 非法的Token
    USER_BANNED = BizCode(9, 'comm.user_banned')  # 用户被封禁

    PERMISSION_CONSTRAINT_OPTIONS_INVALID = BizCode(8, 'comm.permission_constraint_options_invalid')  # 权限约束选项不合法
    INVALID_WORKBOOK = BizCode(10, 'comm.invalid_workbook')  # 工作簿不合法
