from sqlalchemy import Numeric


DB_CURRENCY_SMALL = Numeric(precision=8, scale=2)  # 小货币类型，精度为10位，小数点后2位，最高到十万，一般用于物品单价等
DB_CURRENCY = Numeric(precision=10, scale=2)  # 普通货币类型，精度为10位，小数点后2位，最高到千万，一般用于金额等
DB_CURRENCY_BIG = Numeric(precision=14, scale=2)  # 大货币类型，精度为10位，小数点后2位，最高到千亿，一般用于统计
