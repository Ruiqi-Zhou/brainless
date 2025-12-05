import logging


def log_level_str_to_int(log_level: str) -> int:
    """
    将日志级别字符串转换为整数
    :param log_level: 日志级别字符串
    :return: 对应的整数日志级别
    """
    log_levels = {
        'DEBUG': logging.DEBUG,
        'INFO': logging.INFO,
        'WARNING': logging.WARNING,
        'ERROR': logging.ERROR,
        'CRITICAL': logging.CRITICAL
    }
    return log_levels.get(log_level.upper(), logging.NOTSET)
