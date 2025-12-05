from datetime import datetime
from typing import Any, Optional
from decimal import Decimal
import pytz

from app.modules.temu.definition import CurrencyType

china_timezone = pytz.timezone('Asia/Shanghai')  # 中国时区

datetime_format_1 = '%Y-%m-%d %H:%M:%S'


class ValueConverter:
    """
    各种通用的类型转换器
    """

    @staticmethod
    def any_to_str(value: Any) -> str:
        """
        任何类型转成String
        """
        if isinstance(value, float):
            if value.is_integer():
                return str(int(value)).strip()
        return str(value).strip()

    @staticmethod
    def any_to_int(value: Any) -> int:
        """
        任何类型转成int
        :return:
        """
        return int(value)

    @staticmethod
    def any_to_bool(value: Any) -> bool:
        """
        任何类型转成Boolean
        """
        if isinstance(value, int) or isinstance(value, float):
            return value > 0
        if isinstance(value, str):
            return value.lower() == 'true' or value.lower() == 'yes' or value == '是'
        return bool(value)

    @staticmethod
    def number_to_decimal(value: Any) -> Decimal:
        """
        任何数值类型（int, float)转成Decimal
        """
        return Decimal(value)

    @staticmethod
    def str_to_decimal(value: Any) -> Decimal:
        """
        字符串转成Decimal
        :param value:
        :return:
        """
        if value == '/':
            return Decimal(0.00)
        return Decimal(str(value))

    @staticmethod
    def negative_value(func):
        def wrapper(value: Any):
            result = func(value)
            return -result
        return wrapper

    @staticmethod
    def str_to_datetime(datetime_format: str):
        def parse_to_datetime(value: Any) -> datetime:
            return datetime.strptime(value, datetime_format)

    @staticmethod
    def datetime_str_to_datetime(date_format: str, timezone: Optional[pytz.timezone]):
        def parse_to_datetime(value: Any) -> datetime:
            if isinstance(value, datetime):
                return value
            if value == '--':
                return None
            non_localized_datetime = datetime.strptime(value, date_format)
            if timezone is not None:
                localized_datetime = timezone.localize(non_localized_datetime)
                utc_datetime = localized_datetime.astimezone(pytz.utc)
                return utc_datetime
            return non_localized_datetime
        return parse_to_datetime

    @staticmethod
    def excel_datetime_str_to_datetime(value: Any) -> datetime:
        if isinstance(value, datetime):
            return value
        if value == '--':
            return None
        return datetime.strptime(value, '%Y/%m/%d %H:%M:%S')

    @staticmethod
    def timestamp_to_datetime(value: Any) -> datetime:
        return datetime.fromtimestamp(value)

    @staticmethod
    def millisecond_timestamp_to_datetime(value: Any) -> datetime:
        return datetime.fromtimestamp(value / 1000)

    @staticmethod
    def money_str_to_decimal(value: str) -> Decimal:
        price_str = value[1:] if value.startswith('￥') else value
        return Decimal(price_str)

    @staticmethod
    def currency_str_to_type(value: str) -> CurrencyType:
        result = CurrencyType.from_temu_currency(value)
        if result is None:
            raise ValueError(f'Unknown currency type: {value}')
        return result
