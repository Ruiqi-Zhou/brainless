from typing import Dict, Callable, Optional

from flask_migrate import Migrate
from sqlalchemy import MetaData
from sqlalchemy.orm import DeclarativeBase, InstrumentedAttribute
from flask_sqlalchemy import SQLAlchemy

from .types import Timestamp
from ...utils import snowflake_factory, Snowflake


# 全局的metadata，包含命名规范等

metadata = MetaData(
  naming_convention={
    'pk': 'pk_%(table_name)s',
    'fk': 'fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s',
    'ix': 'ix_%(table_name)s_%(column_0_name)s',
    'uq': 'uq_%(table_name)s_%(column_0_name)s',
    'ck': 'ck_%(table_name)s_%(constraint_name)s',
    }
)


class _SqlModel(DeclarativeBase):
    metadata = metadata


sql: SQLAlchemy = SQLAlchemy(model_class=_SqlModel)


class BaseModel(sql.Model):
    __abstract__ = True

    __type_parser_map = {
        Timestamp: Timestamp.parse_value_to_utc_datetime,
    }

    __field_parser_map: Dict[str, Callable]
    __id_generator: Optional[Snowflake]  # ID生成器，如果为空表示不自动生成ID

    @classmethod
    def create_id_generator(cls) -> Optional[Snowflake]:
        """子类默认的ID生成器，子类可以覆写此方法改变ID生成器，如果返回空表示此模型不自动生成ID"""
        return snowflake_factory.create_millisecond_timestamp_id_generator()

    @classmethod
    def get_id_generator(cls) -> Optional[Snowflake]:
        """获取绑定到当前Model的ID生成器"""
        return cls.__id_generator

    @classmethod
    def _get_field_types(cls):
        """获取当前模型所有字段及其数据库类型"""
        field_types = {}
        # 遍历当前类的所有属性
        for name, attr in vars(cls).items():
            if name.startswith('_'):
                continue
            if isinstance(attr, InstrumentedAttribute) and hasattr(attr, 'type'):  # relationship这些是没有type的
                field_types[name] = attr.type
        return field_types

    @classmethod
    def _generate_field_value_convertors(cls):
        field_types = cls._get_field_types()
        field_parser_map: Dict[str, Callable] = {}
        for name, attr in field_types.items():
            meta_type = type(attr)
            converter = cls.__type_parser_map.get(meta_type)
            if converter is None:
                continue
            field_parser_map[name] = converter
        return field_parser_map

    def __init_subclass__(cls, **kwargs):
        super().__init_subclass__(**kwargs)
        cls.__field_parser_map = cls._generate_field_value_convertors()
        cls.__id_generator = cls.create_id_generator()

    def __init__(self, **kwargs):
        processed_kwargs = {}
        for column_name, column_value in kwargs.items():
            parser = self.__field_parser_map.get(column_name)
            value = column_value
            if parser is not None:
                value = parser(column_value)
            processed_kwargs[column_name] = value
        # 自动填充ID
        id_generator = self.get_id_generator()
        if id_generator and 'id' not in processed_kwargs:
            processed_kwargs['id'] = id_generator.get_id()
        super().__init__(**processed_kwargs)


migrate = Migrate(db=sql)
