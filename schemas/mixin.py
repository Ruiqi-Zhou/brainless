from datetime import datetime
from .base import Timestamp


class SchemaTimestampMixin:
    """
    用于Schema的时间戳Mixin，包含创建和更新时间
    """
    created_at: Timestamp
    updated_at: Timestamp


class SchemaIdMixin:
    """
    用于Schema的ID Mixin，包含ID字段
    """
    id: int
