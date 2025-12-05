from typing import Callable, Any, Tuple, List, Union

from sqlalchemy import or_
from sqlalchemy.orm import Query, InstrumentedAttribute
from dataclasses import dataclass


class NotQueryField:
    """
    标记该字段不参与查询。
    """
    def __init__(self):
        pass


class FieldName:
    """
    指定对应的字段名称，如果未指定，将会默认使用属性对应的名称。
    """
    name: str

    def __init__(self, name: str):
        self.name = name


class FilterOperation:
    """
    （过滤专用）此注解用于指定过滤操作的类型。
    """

    @dataclass
    class Impl:
        name: str
        execute_query: Callable[[Query, InstrumentedAttribute, Any], None]

    @staticmethod
    def __equal(query: Query, column: InstrumentedAttribute, value: Any) -> Query:
        return query.filter(column == value)
    Equal = Impl(name='Equal', execute_query=__equal)

    @staticmethod
    def __not_equal(query: Query, column: InstrumentedAttribute, value: Any) -> Query:
        return query.filter(column != value)
    NotEqual = Impl(name='NotEqual', execute_query=__not_equal)

    @staticmethod
    def __greater_than(query: Query, column: InstrumentedAttribute, value: Any) -> Query:
        return query.filter(column > value)
    GreaterThan = Impl(name='GreaterThan', execute_query=__greater_than)

    @staticmethod
    def __greater_than_or_equal(query: Query, column: InstrumentedAttribute, value: Any) -> Query:
        return query.filter(column >= value)
    GreaterThanOrEqual = Impl(name='GreaterThanOrEqual', execute_query=__greater_than_or_equal)

    @staticmethod
    def __less_than(query: Query, column: InstrumentedAttribute, value: Any) -> Query:
        return query.filter(column < value)
    LessThan = Impl(name='LessThan', execute_query=__less_than)

    @staticmethod
    def __less_than_or_equal(query: Query, column: InstrumentedAttribute, value: Any) -> Query:
        return query.filter(column <= value)
    LessThanOrEqual = Impl(name='LessThanOrEqual', execute_query=__less_than_or_equal)

    @staticmethod
    def __like(query: Query, column: InstrumentedAttribute, value: Any) -> Query:
        if isinstance(value, list):
            conditions = [column.like(f'%{v}%') for v in value]
            return query.filter(or_(*conditions))
        else:
            return query.filter(column.like(f'%{value}%'))
    Like = Impl(name='Like', execute_query=__like)

    @staticmethod
    def __in_(query: Query, column: InstrumentedAttribute, value: Any) -> Query:
        if isinstance(value, (list, tuple)):
            return query.filter(column.in_(value))
        raise ValueError("Value for 'In' operation must be a list or tuple.")
    In = Impl(name='In', execute_query=__in_)

    @staticmethod
    def __not_in_(query: Query, column: InstrumentedAttribute, value: Any) -> Query:
        if isinstance(value, (list, tuple)):
            return query.filter(column.not_in(value))
        raise ValueError("Value for 'NotIn' operation must be a list or tuple.")
    NotIn = Impl(name='NotIn', execute_query=__not_in_)

    @staticmethod
    def __between(query: Query, column: InstrumentedAttribute, value: Union[List[Any], Tuple[Any]]) -> Query:
        return query.filter(column.between(value[0], value[1]))
    Between = Impl(name='Between', execute_query=__between)
