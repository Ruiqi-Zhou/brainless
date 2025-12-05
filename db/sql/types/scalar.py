from sqlalchemy import String, Integer, JSON

from .mysql_dialect import UNSIGNED_BIGINT, UNSIGNED_INTEGER
from .timestamp import Timestamp


class FieldLength:
    SHORT_NAME = 16  # 短名称长度
    MIDDLE_NAME = 32  # 中等名称长度
    LONG_NAME = 128  # 长名称长度
    DESCRIPTION = 255  # 描述长度
    PHONE = 13  # 电话号码长度
    EMAIL = 255  # 邮箱长度
    URL = 2083  # URL长度
    LOCATION = 128  # 位置地址长度
    TAXPAYER_ID = 20  # 纳税人识别号长度，包括身份证号18位，统一社会信用代码20位
    BANK_ACCOUNT_NUMBER = 32  # 银行账户号码长度


# URL的最大长度为2083字符
DB_SHORT_NAME = String(FieldLength.SHORT_NAME)
DB_MIDDLE_NAME = String(FieldLength.MIDDLE_NAME)
DB_LONG_NAME = String(FieldLength.LONG_NAME)
DB_DESCRIPTION = String(FieldLength.DESCRIPTION)
DB_PHONE = String(FieldLength.PHONE)
DB_EMAIL = String(FieldLength.EMAIL)
DB_URL = String(FieldLength.URL)
DB_LOCATION = String(FieldLength.LOCATION)
DB_TAXPAYER_ID = String(FieldLength.TAXPAYER_ID)
DB_BANK_ACCOUNT_NUMBER = String(FieldLength.BANK_ACCOUNT_NUMBER)

DB_ID = UNSIGNED_BIGINT
DB_INTERNAL_ID = Integer
DB_COLOR_ARGB = UNSIGNED_INTEGER
DB_TIMESTAMP = Timestamp()
DB_HASH = UNSIGNED_BIGINT
DB_JSON = JSON
