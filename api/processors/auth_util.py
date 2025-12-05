from typing import Optional

from brainless.definitions import DefaultConfigName
from brainless.utils import get_config


def determine_should_auth(auth_required: Optional[bool], **options) -> bool:
    final_auth_required = auth_required
    if final_auth_required is None:
        default_auth_required_config = get_config(DefaultConfigName.AUTH_REQUIRE_DEFAULT)
        final_auth_required = bool(default_auth_required_config) if default_auth_required_config is not None else True
    access_option = options.get('access')
    if access_option is not None:
        final_auth_required = True  # 如果有access参数，则强制开启认证
    return final_auth_required
