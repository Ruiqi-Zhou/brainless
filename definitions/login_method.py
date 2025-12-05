from enum import IntEnum


class LoginMethod(IntEnum):
    """
        登录方式
        """
    QUICK_LOGIN_DEV = 0  # 测试使用，快速登录
    MOBILE_PHONE = 1  # 手机号登录
    FEISHU_OAUTH = 2  # 飞书登录
