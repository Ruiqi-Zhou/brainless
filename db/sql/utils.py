from datetime import datetime
from .db import BaseModel
from .types import Timestamp


def model_to_dict(model: BaseModel) -> dict:
    """
    将SQLAlchemy模型转换为字典。
    """
    result = {}
    for col in model.__table__.columns:
        value = getattr(model, col.name)
        if value is not None:
            if isinstance(col.type, Timestamp):  # DateTime需要转时间戳
                datetime_value: datetime = value
                value = int(datetime_value.timestamp() * 1000)  # 转成毫秒，这是和客户端的约定
        result[col.name] = value
    return result
