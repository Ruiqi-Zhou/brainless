from datetime import datetime
from datetime import timezone
from typing import Union

import sqlalchemy.types as types
from sqlalchemy import TypeDecorator


# 时间戳类型，Mysql的timestamp类型
class Timestamp(TypeDecorator):
    """
    时间戳，使用datetime类型作为系统内的时间表示，存储和读取均使用UTC时间。
    支持传入整数和浮点数类型的毫秒时间戳，自动转换为UTC时间的datetime类型。
    """
    impl = types.TIMESTAMP
    cache_ok = True

    @staticmethod
    def parse_value_to_utc_datetime(value: Union[int, float, datetime, None]) -> Union[datetime, None]:
        """
        将整数或浮点数类型的毫秒时间戳转换为UTC时间的datetime类型。
        """
        if value is None:
            return None
        if isinstance(value, int) or isinstance(value, float):
            # 如果是整数，认为是毫秒时间戳
            value = datetime.fromtimestamp(int(value / 1000), tz=timezone.utc)
        return value

    def process_bind_param(self, value: Union[datetime, int, float], dialect) -> Union[datetime, None]:
        return self.parse_value_to_utc_datetime(value=value)

    def process_result_value(self, raw_value: datetime, dialect) -> Union[datetime, None]:
        """
        sqlalchemy默认从时间戳赚到datetime得到的是naive datetime，我们需要将其转换成utc time aware datetime，目前系统内所有时间均使用UTC时间存储和处理
        """
        if raw_value is None:
            return None
        # 强制设置为UTC时间，目前系统内除特殊情况外，所有时间均使用UTC时间存储和处理
        utc_datetime = raw_value.replace(tzinfo=timezone.utc)
        return utc_datetime

