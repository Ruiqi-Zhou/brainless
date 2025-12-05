from sqlalchemy.orm import Mapped, mapped_column


class ModelIdMixin:
    """
    用于模型的ID Mixin
    """
    id: Mapped[int] = mapped_column(primary_key=True)

