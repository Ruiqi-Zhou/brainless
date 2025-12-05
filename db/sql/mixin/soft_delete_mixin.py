from sqlalchemy.orm import Mapped, mapped_column


class SoftDeleteMixin:
    """
    用于模型的软删除Mixin
    """
    is_deleted: Mapped[bool] = mapped_column(default=False, nullable=False, index=True, comment='是否已删除')
