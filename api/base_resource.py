from typing import TypeVar, Dict, Any, Type, Optional, Iterable, List, Union

from flask_sqlalchemy.query import Query
from sqlalchemy.orm import SessionTransaction
from typing_extensions import Generic

from ..db import BaseModel, sql
from ..schemas import BaseSchema, PaginateQuerySchema, PaginateResultSchema

ModelType = TypeVar('ModelType', bound=BaseModel)
ResourceSchema = TypeVar('ResourceSchema', bound=BaseSchema)
CreateSchema = TypeVar('CreateSchema', bound=BaseSchema)
UpdateSchema = TypeVar('UpdateSchema', bound=BaseSchema)
ListQuerySchema = TypeVar('ListQuerySchema', bound=PaginateQuerySchema)


class BaseResource(Generic[ModelType, ResourceSchema]):
    """
    资源基类
    """

    model_type: Type[ModelType]  # 模型类型
    resource_schema_type: Type[ResourceSchema]  # 资源Schema类型
    is_soft_delete_resource: bool

    def __init__(self,
                 model_type: Type[ModelType],
                 resource_schema_type: Type[ResourceSchema],
                 is_soft_delete_resource: bool = False
                 ):
        self.model_type = model_type
        self.resource_schema_type = resource_schema_type
        self.is_soft_delete_resource = is_soft_delete_resource

    # ======== 生命周期 ========

    def generate_create_args(self,
                             create_schema: CreateSchema) -> Dict[str, Any]:
        """生成创建资源的额外参数，子类可以重写此方法以提供额外的创建参数"""
        pass

    def on_resource_create_before_commit(
            self,
            model: ModelType,
            create_schema: CreateSchema,
    ) -> None:
        """资源创建前的钩子函数，子类可以重写此方法以处理资源创建前的逻辑"""
        pass

    def on_resource_create_after_commit(
            self,
            model: ModelType,
            resource_schema: ResourceSchema
    ) -> None:
        """
        资源创建后的钩子函数，子类可以重写此方法以处理资源创建后的逻辑
        """
        pass

    def generate_update_query(
            self,
            update_schema: UpdateSchema,
    ) -> Query:
        if self.is_soft_delete_resource:
            query = self.model_type.query.filter_by(id=update_schema.id, is_deleted=False)
        else:
            query = self.model_type.query.filter_by(id=update_schema.id)
        return query

    def on_resource_update_before_commit(
            self,
            model: ModelType,
            update_schema: UpdateSchema
    ) -> None:
        """资源更新前的钩子函数，子类可以重写此方法以处理资源更新前的逻辑"""
        update_args = update_schema.model_dump(exclude_unset=True)
        for key, value in update_args.items():
            setattr(model, key, value)

    def on_resource_update_after_commit(
            self,
            model: ModelType,
            resource_schema: ResourceSchema
    ) -> None:
        """
        资源更新后的钩子函数，子类可以重写此方法以处理资源更新后的逻辑
        """
        pass

    def generate_delete_query(
            self,
            resource_id: int,
            session: SessionTransaction
    ) -> Query:
        if self.is_soft_delete_resource:
            query = self.model_type.query.filter_by(id=resource_id, is_deleted=False)
        else:
            query = self.model_type.query.filter_by(id=resource_id)
        return query

    def on_resource_delete_before_commit(
            self,
            model: ModelType
    ) -> None:
        """资源删除前的钩子函数，子类可以重写此方法以处理资源删除前的逻辑"""
        pass

    def on_resource_delete_after_commit(
            self,
            model: ModelType
    ) -> None:
        """
        资源删除后的钩子函数，子类可以重写此方法以处理资源删除后的逻辑
        """
        pass

    def generate_get_query(self,
                           resource_id: Union[int, Iterable[int]],
                           session: SessionTransaction) -> Query:
        """生成获取资源的查询"""
        if self.is_soft_delete_resource:
            if isinstance(resource_id, int):
                query = self.model_type.query.filter_by(id=resource_id, is_deleted=False)
            else:
                query = self.model_type.query.filter(self.model_type.id.in_(resource_id), is_deleted=False)
        else:
            if isinstance(resource_id, int):
                query = self.model_type.query.filter_by(id=resource_id)
            else:
                query = self.model_type.query.filter(self.model_type.id.in_(resource_id))
        return query

    #  ======= CRUD 操作 ========

    def create(
            self,
            create_schema: CreateSchema,
            auto_commit: bool = True,
    ) -> ResourceSchema:
        create_args = self.generate_create_args(create_schema=create_schema) or {}
        model = create_schema.to_model(
            model_type=self.model_type,
            **create_args,
        )
        self.on_resource_create_before_commit(model=model, create_schema=create_schema)
        session = sql.session
        session.add(model)
        session.flush()
        resource_schema = self.resource_schema_type.from_model(model=model)
        self.on_resource_create_after_commit(model=model, resource_schema=resource_schema)
        if auto_commit:
            session.commit()
        return resource_schema

    def get(
            self,
            resource_id: int,
            allows_none: bool = False,
    ) -> Optional[ResourceSchema]:
        """获取资源"""
        session = sql.session
        query = self.generate_get_query(resource_id=resource_id, session=session)
        model: ModelType = query.one_or_none()
        if model is None:
            if not allows_none:
                return None
            raise ValueError(f"Resource with ID {resource_id} not found")
        resource_schema = self.resource_schema_type.from_model(model=model)
        return resource_schema

    def get_by_ids(self, resource_ids: Iterable[int]) -> List[ResourceSchema]:
        session = sql.session
        query = self.generate_get_query(resource_id=resource_ids, session=session)
        models: List[ModelType] = query.all()
        resource_schemas = [self.resource_schema_type.from_model(model=model) for model in models]
        return resource_schemas

    def list(
            self,
            query_params: ListQuerySchema,
            max_limit: int = 20,
            custom_query: Optional[Query] = None,
            do_not_use_schema: bool = False,
    ) -> PaginateResultSchema[ResourceSchema]:
        """分页查询资源列表"""
        query = custom_query
        if query is None:
            query = self.model_type.query
            if self.is_soft_delete_resource:
                query = query.filter_by(is_deleted=False)
        user_schema_list = query_params.paginate(
            model_class=self.model_type,
            dest_schema_type=None if do_not_use_schema else self.resource_schema_type,
            max_limit=max_limit,
            query=query,
        )
        return user_schema_list

    def update(
            self,
            update_schema: UpdateSchema,
            auto_commit: bool = True,
    ) -> ResourceSchema:
        """
        更新资源
        """
        session = sql.session
        model: ModelType = self.generate_update_query(update_schema=update_schema).one()
        all_fields_dict = update_schema.model_dump()
        for key, value in all_fields_dict.items():
            if value is not None:
                setattr(model, key, value)
        self.on_resource_update_before_commit(model=model, update_schema=update_schema)
        if auto_commit:
            session.commit()
        else:
            session.flush()
        resource_schema = self.resource_schema_type.from_model(model=model)
        self.on_resource_update_after_commit(model=model, resource_schema=resource_schema)
        return resource_schema

    def delete(
            self,
            resource_id: int,
            auto_commit: bool = True,
    ) -> None:
        """
        删除资源
        """
        session = sql.session
        model: ModelType = self.generate_delete_query(session=session, resource_id=resource_id).one()
        if self.is_soft_delete_resource:
            model.is_deleted = True
        else:
            session.delete(model)
        self.on_resource_delete_before_commit(model=model)
        if auto_commit:
            session.commit()
        else:
            session.flush()
        self.on_resource_delete_after_commit(model=model)
