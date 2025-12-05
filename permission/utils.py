from typing import Union, Optional, List

from .permission_schema import PermissionId, PermissionConstraintId, PermissionConstraintOptionId, PermissionSchema, \
    PermissionConstraintSchema, PermissionAssignmentSchema, PermissionConstraintAssignmentSchema, \
    UserPermissionAssignments
from ..schemas import BaseSchema


def get_user_permission_options(
        current_user_permission: UserPermissionAssignments,
        permission: Union[PermissionId, PermissionSchema, PermissionAssignmentSchema],
        constraint: Union[PermissionConstraintId, PermissionConstraintSchema, PermissionConstraintAssignmentSchema]
) -> Optional[List[PermissionConstraintOptionId]]:
    """
    便捷方法，获取用户权限中某个权限约束的选项列表
    :param current_user_permission: 当前用户的权限配置项
    :param permission: 权限ID、权限Schema或权限分配Schema
    :param constraint: 权限约束ID、权限约束Schema或权限约束分配Schema
    :return: 该权限约束的选项列表，如果没有则返回None，如果有但是选项为空则返回空数组
    """
    permission_assignment = current_user_permission.get_assignment(permission=permission)
    if not permission_assignment:
        return None
    permission_constraint_assignment = permission_assignment.get_constraint_assignment(constraint=constraint)
    if not permission_constraint_assignment:
        return None
    return permission_constraint_assignment.options


def apply_permission_dataset_to_schema(user_permissions: UserPermissionAssignments, schema: BaseSchema):
    dataset_map = schema.__permission_datasets__
    all_fields = schema.__all_fields__
    keep_fields = set(schema.__plain_fields__)
    for permission_dataset, field_set in dataset_map.items():
        reserve = permission_dataset.validator(user_permissions)
        if reserve:
            keep_fields.update(field_set)
    # 保留的优先级大于删除的，所以如果一个字段既在保留列表又在删除列表，则最终会被保留
    for field in all_fields:
        if field not in keep_fields:
            setattr(schema, field, None)
        value = getattr(schema, field)
        if isinstance(value, BaseSchema):
            apply_permission_dataset_to_schema(user_permissions, value)
        elif isinstance(value, list):
            for item in value:
                if isinstance(item, BaseSchema):
                    apply_permission_dataset_to_schema(user_permissions, item)

