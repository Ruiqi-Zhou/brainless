import datetime
from sqlalchemy import text
from sqlalchemy.orm import Mapped, mapped_column
from ..types import Timestamp


class ModelTimestampMixin:
    """
    用于模型的时间戳Mixin
    """
    created_at: Mapped[datetime.datetime] = mapped_column(Timestamp(), server_default=text('CURRENT_TIMESTAMP'))
    updated_at: Mapped[datetime.datetime] = mapped_column(Timestamp(), server_default=text('CURRENT_TIMESTAMP'), onupdate=text('CURRENT_TIMESTAMP'))
