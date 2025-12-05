from typing import List, Dict, Any
from typing_extensions import TypeAlias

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


SheetName: TypeAlias = str


class WorkBookParseResult(ParseResult[Dict[SheetName, List[Any]]]):
    """
    数据Book校验结果
    """

    @property
    def sheet_data_list_map(self) -> Dict[SheetName, List[Any]]:
        return self._data

    def get_data_list(self, sheet_name: Optional[SheetName] = None) -> List[Any]:
        if sheet_name is None:
            if len(self.sheet_data_list_map) != 1:
                raise ValueError(f"sheet_name is None, but there are {len(self.sheet_data_list_map)} sheets")
            result = list(self.sheet_data_list_map.values())[0]
        else:
            result = self.sheet_data_list_map.get(sheet_name)
        return result
