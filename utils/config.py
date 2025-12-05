from typing import Optional, Union, Any, Generic, TypeVar
from flask import current_app

from ..definitions import ConfigName


def get_config(
        config: Union[str, ConfigName],
        default: Optional[Any] = None,
) -> Optional[Any]:
    """
    获取配置项的值
    :param config: 配置项名称
    :param default: （可选）默认值，如果配置项不存在则返回该值。注意此值将覆盖ConfigName的默认值，如果希望遵循ConfigName的默认值，请将default设置为None。
    :return: 配置项的值，如果不存在则返回None
    """
    default_value = default
    value_converter = None
    if isinstance(config, ConfigName):
        config_name_data: ConfigName = config
        config_name = config_name_data.name
        value_converter = config_name_data.value_converter
        if default_value is None:
            default_value = config_name_data.default_value
    elif isinstance(config, str):
        config_name = config
    else:
        raise TypeError(f"Unsupported config type: {type(config)}")
    value = current_app.config.get(config_name)
    if value is None:
        return default_value
    if value_converter is not None:
        value = value_converter(value)
    return value if value is not None else default_value


def require_config(
        config: Union[str, ConfigName],
        default: Optional[Any] = None,
        nullable: Optional[bool] = False,
        arg_name: Optional[str] = None):
    """
    装饰器，检查配置项是否存在，如果存在则将配置项传递给被装饰的函数。
    :param config: 配置项名称
    :param default: （可选）默认值，如果配置项不存在则使用该值。注意此值将覆盖ConfigName的默认值，如果希望遵循ConfigName的默认值，请将default设置为None。
    :param nullable: （可选）是否允许配置项为None
    :param arg_name: （可选）参数名称，将配置项传递给被装饰的函数时使用
    """
    def decorator(func):
        def wrapper(*args, **kwargs):
            cfg_value = get_config(config=config, default=default)
            if cfg_value is None and not nullable:
                raise ValueError(f"Missing required configuration: {config}")
            actual_arg_name = arg_name if arg_name is not None else (config.name.lower() if isinstance(config, ConfigName) else config.lower())
            kwargs[actual_arg_name] = cfg_value
            return func(*args, **kwargs)
        return wrapper
    return decorator
