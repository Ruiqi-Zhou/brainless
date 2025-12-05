import logging
from enum import Enum, IntEnum
from typing import Optional, List

logger = logging.getLogger(__name__)


class MessageLevel(IntEnum):
    TIP = 0  # 只是提示信息
    WARNING = 1  # 警告信息
    ERROR = 2  # 错误信息，程序需要终止


class Message:
    _level: MessageLevel
    _message: str
    _sub_messages: List['Message']

    @property
    def level(self):
        return self._level

    @property
    def message(self):
        return self._message

    @property
    def sub_messages(self) -> List:
        return self._sub_messages

    @sub_messages.setter
    def sub_messages(self, sub_messages: List['Message']):
        self._sub_messages = sub_messages

    def __init__(self,
                 message: str,
                 level: MessageLevel = None,
                 sub_messages: Optional[List] = None):
        if level is None:
            level = MessageLevel.TIP if sub_messages is None else Message.get_max_level(sub_messages, nested=True)
        self._level = level
        self._message = message
        self._sub_messages = sub_messages

    def __str__(self):
        return f"{self._level}: {self._message}"

    def __repr__(self):
        return f"Message(level={self._level}, message={self._message}, sub_messages={self._sub_messages})"

    @classmethod
    def tip(cls, message: str, sub_messages: List['Message'] = None) -> 'Message':
        return cls(message=message, level=MessageLevel.TIP, sub_messages=sub_messages)

    @classmethod
    def warning(cls, message: str, sub_messages: List['Message'] = None) -> 'Message':
        return cls(message=message, level=MessageLevel.WARNING, sub_messages=sub_messages)

    @classmethod
    def error(cls, message: str, sub_messages: List['Message'] = None) -> 'Message':
        return cls(message=message, level=MessageLevel.ERROR, sub_messages=sub_messages)

    @staticmethod
    def get_max_level(messages: List['Message'], nested: bool = True, indent: int = 0) -> MessageLevel:
        max_level = MessageLevel.TIP
        for message in messages:
            if message.level.value > max_level.value:
                max_level = message.level
            if nested and message.sub_messages is not None:
                sub_msg_max_lv = Message.get_max_level(messages=message.sub_messages, nested=nested, indent=indent + 1)
                if sub_msg_max_lv.value > max_level.value:
                    max_level = sub_msg_max_lv
        return max_level

    @staticmethod
    def print_messages(messages: List['Message'], indent: int = 0) -> MessageLevel:
        prefix = '\t' * indent
        max_level = MessageLevel.TIP
        for message in messages:
            msg = message.message
            if msg is not None:
                msg_lv = message.level
                if msg_lv == MessageLevel.TIP:
                    logger.info(f'{prefix}{msg}')
                elif msg_lv == MessageLevel.WARNING:
                    logger.warning(f'{prefix}{msg}')
                elif msg_lv == MessageLevel.ERROR:
                    logger.error(f'{prefix}{msg}')
                else:
                    logger.error(f'{prefix}{msg}')
                if msg_lv.value > max_level.value:
                    max_level = msg_lv
            if message.sub_messages is not None:
                sub_msg_max_lv = Message.print_messages(messages=message.sub_messages, indent=indent + 1)
                if sub_msg_max_lv.value > max_level.value:
                    max_level = sub_msg_max_lv
        return max_level
