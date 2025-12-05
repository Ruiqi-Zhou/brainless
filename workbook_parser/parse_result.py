from typing import List, Optional, Generic, TypeVar

from .message import Message, MessageLevel

T = TypeVar('T')


class ParseResult(Generic[T]):
    _file: str
    _data: Optional[T]
    _error_messages: List[Message]

    @property
    def error_messages(self) -> List[Message]:
        return self._error_messages

    @property
    def file(self) -> str:
        return self._file

    @property
    def data(self) -> T:
        return self._data

    def __init__(self,
                 file: str,
                 data: Optional[T],
                 error_messages: List[Message] = None):
        self._file = file
        self._data = data
        self._error_messages = error_messages if error_messages else list()

    @property
    def has_error_message(self) -> bool:
        """
        是否有致命错误信息
        :return:
        """
        def has_error_message_in_list(messages: List[Message]) -> bool:
            for message in messages:
                if message.level >= MessageLevel.ERROR:
                    return True
                sub_msg = message.sub_messages
                if sub_msg is not None and has_error_message_in_list(sub_msg):
                    return True
            return False
        return has_error_message_in_list(messages=self.error_messages)
