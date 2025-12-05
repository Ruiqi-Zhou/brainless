from typing import Optional

from flask_jwt_extended import JWTManager, create_access_token as jwt_create_access_token
from flask import g
from dataclasses import dataclass
from datetime import timedelta

from werkzeug.local import LocalProxy

from brainless.utils.config import get_config
from brainless.definitions.config_name import DefaultConfigName
from brainless.definitions.login_method import LoginMethod


JWT_USER_ID_KEY = 'sub'
JWT_LOGIN_METHOD_KEY = 'l'  # 在JWT载荷中登录方式的key

jwt = JWTManager()


@dataclass
class UserIdentity:
    user_id: int
    login_method: LoginMethod


@jwt.user_lookup_loader
def user_lookup_callback(_jwt_header, jwt_data):
    user_id = int(jwt_data[JWT_USER_ID_KEY])
    login_method = LoginMethod(jwt_data[JWT_LOGIN_METHOD_KEY])
    return UserIdentity(user_id=user_id, login_method=login_method)


def create_access_token(user_id: int, login_method: int) -> str:
    expires_delta_seconds = get_config(DefaultConfigName.JWT_EXPIRES_DELTA)
    expires_delta = timedelta(seconds=expires_delta_seconds) if expires_delta_seconds else None
    return jwt_create_access_token(
        identity=f'{user_id}',
        expires_delta=expires_delta,
        additional_claims={JWT_LOGIN_METHOD_KEY: login_method})


def get_current_user_identity() -> Optional[UserIdentity]:
    """
    获取当前的用户信息
    """
    jwt_user_dict = g.get("_jwt_extended_jwt_user", None)
    if jwt_user_dict is None:
        return None  # 如果没有JWT用户信息，则返回None
    return jwt_user_dict["loaded_user"]


user_identity: Optional[UserIdentity] = LocalProxy(get_current_user_identity)
