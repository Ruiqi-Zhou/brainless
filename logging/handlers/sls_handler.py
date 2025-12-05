import logging
try:
    import uwsgi # 先尝试加载uwsgi模块，如果加载失败则提前暴露没有uWsgi的问题
    from aliyun.log import UwsgiQueuedLogHandler as TheQueuedLogHandler
    print('Load UwsgiQueuedLogHandler success, it means app is running in uWsgi context, using UwsgiQueuedLogHandler')
except ModuleNotFoundError:
    print('Load UwsgiQueuedLogHandler failed, it means app is not running in uWsgi context, using standard QueuedLogHandler')
    from aliyun.log import QueuedLogHandler as TheQueuedLogHandler

from brainless.definitions import DefaultConfigName
from brainless.utils import get_config


def create_sls_handler(format_str: str, **handler_options) -> logging.StreamHandler:
    handler = TheQueuedLogHandler(
        end_point=get_config(DefaultConfigName.ALIYUN_SLS_ENDPOINT),
        access_key_id=get_config(DefaultConfigName.ALIYUN_ACCESS_KEY_ID),
        access_key=get_config(DefaultConfigName.ALIYUN_ACCESS_KEY_SECRET),
        project=get_config(DefaultConfigName.ALIYUN_SLS_PROJECT),
        log_store=get_config(DefaultConfigName.ALIYUN_SLS_LOG_STORE),
        **handler_options)
    handler.setFormatter(logging.Formatter(format_str))
    return handler
