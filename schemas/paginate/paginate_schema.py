from typing import TypeVar, Generic, List, Optional, Type, Annotated, Unpack, Union, Callable
from dataclasses import dataclass
from typing import Dict, get_args
from inspect import get_annotations
from flask_sqlalchemy.pagination import Pagination
from pydantic import ConfigDict
from sqlalchemy.orm import Query, InstrumentedAttribute

from .annotations import FieldName, FilterOperation, NotQueryField
from brainless.db import BaseModel
from brainless.schemas import BaseSchema

_TFieldOptionType = TypeVar("_TFieldOptionType")
TModelType = TypeVar("TModelType", bound=BaseModel)
TResultItem = TypeVar('TResultItem')


class PaginateResultMeta(BaseSchema):
    limit: int  # 当前请求的分页每页多少个元素
    offset: int  # 当前属于第几页
    count: int  # 当前页有几个元素
    total: int  # 总共有多少条记录


class PaginateResultSchema(BaseSchema, Generic[TResultItem]):
    """
    分页查询的结果
    """
    meta: PaginateResultMeta  # 分页元数据
    items: List[TResultItem]  # 分页数据


class _FieldOption:
    field_name: str


@dataclass
class _FilterFieldOption(_FieldOption):
    operation: FilterOperation.Impl = None


@dataclass
class _SortFieldOption(_FieldOption):
    field_name: str = None


class PaginateQuerySchema(BaseSchema):
    __filter_field_options__: Dict[str, _FilterFieldOption]
    __sort_field_options__: Dict[str, _SortFieldOption]

    offset: Annotated[int, NotQueryField()]
    limit: Annotated[int, NotQueryField()]

    @staticmethod
    def __ensure_field_option_type(
            field_name: str,
            field_option: Optional[_FieldOption],
            option_type: Type[_TFieldOptionType]) -> _TFieldOptionType:
        opt = field_option
        if opt is None:
            opt = option_type()
        elif not isinstance(opt, option_type):
            raise ValueError(f"Field '{field_name}' has multiple incompatible annotations.")
        return opt

    def __init_subclass__(cls, **kwargs: Unpack[ConfigDict]):
        super().__init_subclass__(**kwargs)
        # 遍历所有的成员变量，检查是否有注解
        filter_field_opts: Dict[str, _FilterFieldOption] = {}
        sort_field_opts: Dict[str, _SortFieldOption] = {}
        for field_name, field_annotations in get_annotations(cls).items():
            if field_name.startswith("_"):
                continue  # 跳过私有成员变量
            field_option: Optional[_FieldOption] = None
            final_field_name = field_name
            skip_cur_field = False
            for annotation in get_args(field_annotations):
                if isinstance(annotation, NotQueryField):
                    # 此字段不是查询字段，不解析
                    skip_cur_field = True
                    break
                if isinstance(annotation, FieldName):
                    final_field_name = annotation.name
                    continue
                if isinstance(annotation, FilterOperation.Impl):
                    field_option = cls.__ensure_field_option_type(
                        field_name=field_name,
                        field_option=field_option,
                        option_type=_FilterFieldOption)
                    field_option.operation = annotation
            if skip_cur_field:
                continue
            if field_option is None:
                # 如果没有任何有特征的查询注解，则认为是排序，因为排序确实可以只申明不带任何规则
                field_option = _SortFieldOption()
            field_option.field_name = final_field_name
            if isinstance(field_option, _FilterFieldOption):
                filter_field_opts[field_name] = field_option
            elif isinstance(field_option, _SortFieldOption):
                sort_field_opts[field_name] = field_option
        cls.__filter_field_options__ = filter_field_opts
        cls.__sort_field_options__ = sort_field_opts

    def apply_filter_query(
            self,
            model_class: Type[TModelType],
            query: Optional[Query[TModelType]] = None) -> Query[TModelType]:
        """
        将当前的过滤条件应用到查询中。
        :param model_class: 目标查询的模型类。
        :param query: 如果提供了查询对象，则在此基础上进行过滤，否则使用模型类的默认查询。
        :return: 返回应用了过滤条件的查询对象。
        """
        if query is None:
            query = model_class.query
        filter_field_opts: Dict[str, _FilterFieldOption] = self.__filter_field_options__
        for name, opt in filter_field_opts.items():
            value = getattr(self, name, None)
            if value is None:
                continue
            field_column: InstrumentedAttribute = getattr(model_class, opt.field_name)
            if field_column is None:
                raise ValueError(f"Field '{opt.field_name}' does not exist in model '{model_class.__name__}'.")
            query = opt.operation.execute_query(query, field_column, value)
        return query

    def apply_sort_query(
            self,
            model_class: Type[TModelType],
            query: Optional[Query[TModelType]] = None) -> Query[TModelType]:
        """
        将当前的排序条件应用到查询中。
        :param model_class: 目标查询的模型类。
        :param query: 如果提供了查询对象，则在此基础上进行排序，否则使用模型类的默认查询。
        :return: 返回应用了排序条件的查询对象。
        """
        if query is None:
            query = model_class.query
        sort_field_opts: Dict[str, _SortFieldOption] = self.__sort_field_options__
        for name, opt in sort_field_opts.items():
            value = getattr(self, name, None)
            if value is None:
                continue
            field_column: InstrumentedAttribute = getattr(model_class, opt.field_name)
            if field_column is None:
                raise ValueError(f"Field '{opt.field_name}' does not exist in model '{model_class.__name__}'.")
            if value:
                query = query.order_by(field_column.asc())
            else:
                query = query.order_by(field_column.desc())
        return query

    def apply_pagination_query(
            self,
            model_class: Type[TModelType],
            dest_schema_type: Optional[Type[TResultItem]] = None,
            max_limit: Optional[int] = None,
            query: Optional[Query[TModelType]] = None,
            transform_model_result: Optional[Callable[[List[TModelType]], List[TModelType]]] = None,
    ) -> PaginateResultSchema[TResultItem]:
        """
        将当前的分页条件应用到查询中。
        :param model_class: 目标查询的模型类。
        :param dest_schema_type: 目标结果的 schema 类型，用于转换结果。
        :param max_limit: 最大限制的每页数量，如果为 None，则不限制。
        :param query: 如果提供了查询对象，则在此基础上进行分页，否则使用模型类的默认查询。
        :param transform_model_result: 在Model变为Schema前被执行，可以对Model进行变更
        :return: 返回应用了分页条件的查询对象。
        """
        if query is None:
            query = model_class.query
        offset = max(self.offset, 1)  # SQLAlchemy 的分页从 1 开始
        limit = max(self.limit, 1)
        if max_limit is not None:
            limit = min(limit, max_limit)
        pagination_result: Pagination = query.paginate(
            page=offset,
            per_page=limit,
            error_out=False,
            count=True)

        meta = PaginateResultMeta(
            limit=pagination_result.per_page,
            offset=pagination_result.page,
            count=len(pagination_result.items),
            total=pagination_result.total
        )
        items: Union[TResultItem, TModelType] = pagination_result.items
        if transform_model_result is not None:
            items = transform_model_result(items)
        if dest_schema_type is not None:
            items = [dest_schema_type.from_model(model=item) for item in items]
        result = PaginateResultSchema(
            meta=meta,
            items=items
        )
        return result

    def paginate(
            self,
            model_class: Type[TModelType],
            dest_schema_type: Optional[Type[TResultItem]] = None,
            max_limit: Optional[int] = None,
            query: Optional[Query[TModelType]] = None,
            transform_model_result: Optional[Callable[[List[TModelType]], List[TModelType]]] = None,
    ) -> PaginateResultSchema[TResultItem]:
        query = self.apply_filter_query(model_class=model_class, query=query)
        query = self.apply_sort_query(model_class=model_class, query=query)
        result = self.apply_pagination_query(
            model_class=model_class,
            dest_schema_type=dest_schema_type,
            max_limit=max_limit,
            query=query,
            transform_model_result=transform_model_result,
        )
        return result


class PaginateIdQuerySchema(PaginateQuerySchema):
    id: Annotated[int, FilterOperation.Equal]
