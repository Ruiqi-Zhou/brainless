import logging
from flask import current_app, Flask, g
from flask.logging import default_handler
from werkzeug.local import LocalProxy
from brainless.definitions import DefaultConfigName
from .utils import log_level_str_to_int
from .fomatter import request_context_format, raw_message_format
from .filters import RequestContextFilter
from ..utils import get_config


def init_app(app: Flask) -> None:
    """
    初始化日志记录器
    :param app: Flask应用实例
    :return:
    """
    with app.app_context():
        app_logger = app.logger
        if app_logger is None:
            raise RuntimeError("Logger not initialized")
        # 移除默认的日志处理器
        if default_handler in app_logger.handlers:
            app_logger.removeHandler(default_handler)

        enable_access_log = app.config.get(DefaultConfigName.ENABLE_ACCESS_LOG.name, False)
        if not enable_access_log:
            # 关闭不必要的日志
            log = logging.getLogger('werkzeug')
            log.disabled = True

        # 设置日志等级
        log_level = log_level_str_to_int(app.config.get('LOG_LEVEL', 'DEBUG').upper())
        app_logger.setLevel(log_level)
        # 设置用于注入请求上下文的过滤器
        RequestContextFilter.config_app(app=app)
        app_logger.addFilter(RequestContextFilter())

        # 文件日志处理器
        log_file = get_config(DefaultConfigName.LOG_TO_FILE.name)
        if log_file is not None and len(log_file) > 0:
            from .handlers.timed_rotating_file_handler import create_timed_rotating_file_handler
            handler = create_timed_rotating_file_handler(
                file_path=log_file,
                format_str=request_context_format,
                when='D',
                interval=1,
                backupCount=14,
                encoding='utf-8',
                delay=False)
            app_logger.addHandler(handler)

        # 控制台日志处理器
        log_console = get_config(DefaultConfigName.LOG_TO_CONSOLE)
        if log_console:
            from .handlers.console_handler import create_console_handler
            handler = create_console_handler(format_str=request_context_format)
            app_logger.addHandler(handler)

        log_sls = get_config(DefaultConfigName.LOG_TO_SLS)
        if log_sls:
            from .handlers.sls_handler import create_sls_handler
            handler = create_sls_handler(format_str=raw_message_format)
            app_logger.addHandler(handler)

        app_logger.info('logging successfully initialized')


def get_logger() -> logging.Logger:
    return current_app.logger


# 当前应用的日志记录器，注意AccessLog的Logger不在这里
logger: logging.Logger = LocalProxy(get_logger)
