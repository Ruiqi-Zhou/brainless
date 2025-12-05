from typing import Optional
from flask_jwt_extended import jwt_required

from .auth_util import determine_should_auth
from .processor_definitions import ProcessorDecoratorType


def create_jwt_validate_processor(auth_required: Optional[bool] = None, *args, **options) -> ProcessorDecoratorType:
    """
    JWT认证处理器，仅校验JWT是否存在和有效，不处理权限
    :param auth_required: 是否需要认证，默认为None，表示使用默认配置
    :return: 装饰器
    """
    final_auth_required = determine_should_auth(auth_required=auth_required, **options)
    if final_auth_required:
        options['security'] = [{"jwt": []}]
        return jwt_required()
    else:
        return None

