import logging
from logging.handlers import TimedRotatingFileHandler


def create_timed_rotating_file_handler(file_path: str, format_str: str, **handler_options) -> logging.StreamHandler:
    handler = TimedRotatingFileHandler(file_path, **handler_options)
    handler.setFormatter(logging.Formatter(format_str))
    return handler
