from functools import wraps
from typing import Callable, Optional

from brainless.api.processors.auth_util import determine_should_auth
from brainless.permission.permission_schema import UserPermissionAssignments
from brainless.permission.utils import apply_permission_dataset_to_schema
from brainless.schemas import BaseSchema


def create_permission_dataset_processor(get_user_permission: Callable[[], UserPermissionAssignments], auth_required: Optional[bool] = None, *no_use_args, **options):
    """
    创建一个结果包装器，主要是放在flask-pydantic里面，把结果包装一下免得结果被这个傻屌库给序列化了。
    :return: 装饰器
    """
    final_auth_required = determine_should_auth(auth_required=auth_required, **options)
    if not final_auth_required:
        return None

    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            body = kwargs.get('body')
            user_perms = get_user_permission()
            if isinstance(body, BaseSchema):
                # 如果请求体是BaseSchema的子类，则进行权限数据集处理
                apply_permission_dataset_to_schema(user_permissions=user_perms, schema=body)
            result = f(*args, **kwargs)
            if isinstance(result, BaseSchema):
                apply_permission_dataset_to_schema(user_permissions=user_perms, schema=result)
            return result
        return wrapper
    return decorator
