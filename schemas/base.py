import decimal
from inspect import get_annotations

import pytz
from sqlalchemy import Row
from flask_openapi3 import FileStorage
from pydantic import BaseModel, ConfigDict, PlainSerializer, AfterValidator, WithJsonSchema, RootModel
from pydantic_core import core_schema
from typing import Type, TypeVar, Annotated, Optional, Any, Self, get_args, Dict, Set, List
from datetime import datetime

from brainless.permission.permission_dataset.plain_permission_dataset import PlainPermissionDataset

# 这里是一些基础的Schema定义。

TModel = TypeVar('TModel', bound='BaseModel')


def validate_timestamp(value: any) -> datetime:
    """
    验证时间戳，支持int、float（认为是毫秒时间戳）和datetime类型
    """
    if isinstance(value, int) or isinstance(value, float):
        return datetime.fromtimestamp(value / 1000, tz=pytz.UTC)
    elif isinstance(value, datetime):
        return value
    raise ValueError(f"Invalid value type: {type(value)}")


# 时间戳，精确到毫秒
Timestamp = Annotated[
    datetime,
    PlainSerializer(func=lambda value: int(value.timestamp() * 1000), return_type=int),
    AfterValidator(func=lambda value: validate_timestamp(value=value)),
    WithJsonSchema(
        json_schema={"type": "integer", "examples": [1748402066650, 1748402077649], "example": 1748402077649},
        mode="serialization",
    ),
]


def validate_decimal(value: any) -> decimal.Decimal:
    if isinstance(value, int) or isinstance(value, float):
        return decimal.Decimal(value)
    elif isinstance(value, decimal.Decimal):
        return value
    raise ValueError(f"Invalid value type: {type(value)}")


# 精确小数
PreciseNum = Annotated[
    decimal.Decimal,
    PlainSerializer(func=lambda value: float(value), return_type=float),
    AfterValidator(func=lambda value: validate_decimal(value=value)),
    WithJsonSchema(
        json_schema={"type": "number", "examples": [2.23, 3.1415926], "example": 12.32},
        mode="serialization",
    ),
]
# 货币
Currency = PreciseNum
# 百分比
Percentage = PreciseNum


class BaseSchema(BaseModel):
    model_config = ConfigDict(
        from_attributes=True,  # 允许从属性创建模型
        json_encoders={
            Timestamp: lambda v: int(v.timestamp() * 1000) if v else None
        }
    )

    __permission_datasets__: Dict[PlainPermissionDataset, Set[str]] = {}
    __plain_fields__: Set[str] = set()
    __all_fields__: Set[str] = set()

    @classmethod
    def __pydantic_init_subclass__(cls, **kwargs: Any) -> None:
        super().__init_subclass__(**kwargs)
        # 初始化阶段构造权限可见数据集
        all_annotations: Dict[str, Any] = {}
        for base in cls.__mro__:
            # 跳过object类，避免获取无关注解
            if base is object:
                continue
            # 合并当前基类的注解，子类注解会覆盖父类同名注解
            base_annotations = get_annotations(base)
            all_annotations.update(base_annotations)

        permission_datasets: Dict[PlainPermissionDataset, Set[str]] = {}
        plain_fields: Set[str] = set()
        all_fields: Set[str] = set()
        for field_name, field_annotations in all_annotations.items():
            if field_name.startswith("_"):
                continue  # 跳过私有成员变量
            is_plain_field = True
            all_fields.add(field_name)

            for annotation in get_args(field_annotations):
                if isinstance(annotation, PlainPermissionDataset):
                    fields_set = permission_datasets.setdefault(annotation, set())
                    fields_set.add(field_name)
                    is_plain_field = False
            if is_plain_field:
                plain_fields.add(field_name)
        cls.__permission_datasets__ = permission_datasets
        cls.__plain_fields__ = plain_fields
        cls.__all_fields__ = all_fields


    def to_model(
            self,
            model_type: Type[TModel],
            **extra_fields) -> TModel:
        """
        将schema转换为model
        :param model_type: 需要为BaseModel的子类
        :return: 返回model对象
        """
        schema_dump = self.model_dump()
        if extra_fields is not None:
            schema_dump.update(extra_fields)
        model = model_type(**schema_dump)
        return model

    @classmethod
    def from_model(
            cls,
            model: TModel,
    ) -> Self:
        """
        将model转换为schema
        :param model: 需要为BaseModel的子类
        :return: 返回schema对象
        """
        value: Any = model
        if isinstance(model, Row):
            # 如果是SQLAlchemy的Row对象，直接转换为字典
            value = model._asdict()
        schema = cls.model_validate(value)
        return schema


class IdSchema(BaseSchema):
    id: int


class StringIdSchema(BaseSchema):
    id: str


class IdListSchema(BaseSchema):
    ids: list[int] = []  # ID列表，默认为空列表


class OptionalIdSchema(BaseSchema):
    id: Optional[int] = None


class UploadFileSchema(BaseSchema):
    file: FileStorage


def validate_timezone_valid(tz_str: str) -> str:
    if tz_str not in pytz.common_timezones_set:
        raise ValueError(f"Invalid timezone info: {tz_str}")
    return tz_str


TimeZoneStr = Annotated[str, core_schema.no_info_after_validator_function(validate_timezone_valid, core_schema.str_schema())]
