import logging
from colorlog import ColoredFormatter


def create_console_handler(format_str: str) -> logging.StreamHandler:
    handler = logging.StreamHandler()
    handler.setFormatter(ColoredFormatter(fmt='%(log_color)s' + format_str))
    return handler
