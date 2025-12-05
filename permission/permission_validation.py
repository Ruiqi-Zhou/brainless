from abc import ABC, abstractmethod
from typing import List, Union, Self, Tuple

from .permission_schema import PermissionId, PermissionConstraintId, PermissionConstraintOptionId, PermissionAssignmentSchema, PermissionSchema, PermissionConstraintSchema, PermissionConstraintAssignmentSchema, UserPermissionAssignments, PermissionConstraintOptionSchema

# 权限校验表达式


class PermissionValidateExpression(ABC):
    """
    权限校验表达式的基类，定义了权限校验的接口
    """
    @abstractmethod
    def validate(self, **permission_data) -> bool:
        """
        校验当前表达式是否满足给定的权限配置
        :param permission_data: 权限相关的数据，由于不同的校验过程包含不同的入参，因此使用关键字参数传递
        :return: 是否满足当前表达式
        """
        pass

# -------- 通用权限校验表达式，即在任何地方都试用 --------
# # 通用的权限校验表达式，因为要透传数据，因此 validate方法签名为(self, **permission_data) -> bool


class And(PermissionValidateExpression):
    """
    And表达式，表示所有条件都必须满足
    """
    conditions: List[PermissionValidateExpression]

    def __init__(self, *conditions: PermissionValidateExpression):
        """
        初始化And表达式
        :param conditions: 一个或多个权限校验表达式
        """
        self.conditions = conditions

    def validate(self, **permission_data) -> bool:
        return all(condition.validate(**permission_data) for condition in self.conditions)


class Or(PermissionValidateExpression):
    """
    Or表达式，表示至少一个条件满足即可
    :param PermissionValidateExpression:
    """
    conditions: List[PermissionValidateExpression]

    def __init__(self, *conditions: PermissionValidateExpression):
        """
        初始化Or表达式
        :param conditions: 一个或多个权限校验表达式
        """
        self.conditions = conditions

    def validate(self, **permission_data) -> bool:
        return any(condition.validate(**permission_data) for condition in self.conditions)


# -------- 权限约束校验表达式，专门用于权限约束校验 --------
# 权限约束的校验表达式，validate方法签名为(self, permission_assignment: PermissionAssignmentSchema, constraint_assignment: PermissionConstraintAssignmentSchema) -> bool

class PermissionConstraintOptionBasicExpression(PermissionValidateExpression):
    options: List[PermissionConstraintOptionId]
    all_mach: bool  # 是否需要所有选项都匹配，True为需要所有都匹配，False为只需要任意一个匹配即可
    overturn: bool  # 是否需要翻转结果，True为翻转结果，False为不翻转结果

    def __init__(self, options: List[Union[PermissionConstraintOptionId, PermissionConstraintOptionSchema]], all_mach: bool = True, overturn: bool = False):
        """
        初始化权限约束选项校验表达式
        :param options: 权限选项值ID列表
        :param all_mach: 是否需要所有选项都匹配，True为需要所有都匹配，False为只需要任意一个匹配即可
        :param overturn: 是否需要翻转结果，True为翻转结果，False为不翻转结果
        """
        option_id_list = []
        for option in options:
            option_id = option.id if isinstance(option, PermissionConstraintOptionSchema) else option
            option_id_list.append(option_id)
        self.options = option_id_list
        self.all_mach = all_mach
        self.overturn = overturn

    def validate(self, permission_assignment: PermissionAssignmentSchema, constraint_assignment: PermissionConstraintAssignmentSchema) -> bool:
        """
        校验权限约束选项是否满足
        :param permission_assignment: 权限配置项
        :param constraint_assignment: 权限约束配置项
        :return: 是否满足当前表达式
        """
        if self.all_mach:
            # 如果需要所有选项都匹配，则检查是否所有选项都在配置中
            match = all(option in constraint_assignment.options for option in self.options)
        else:
            # 如果只需要任意一个选项匹配，则检查是否至少有一个选项在配置中
            match = any(option in constraint_assignment.options for option in self.options)
        return not match if self.overturn else match  # 如果需要翻转结果，则返回相反的结果


class HasAnyConstraintOption(PermissionConstraintOptionBasicExpression):
    """
    HasAnyConstraintOption表达式，表示需要拥有任意一个特定的权限约束选项
    """
    def __init__(self, *options: Union[PermissionConstraintOptionId, PermissionConstraintOptionSchema]):
        """
        初始化HasAnyConstraintOption表达式
        :param options: 一个或多个权限约束选项值ID
        """
        super().__init__(options=options, all_mach=False, overturn=False)


class HasAllConstraintOptions(PermissionConstraintOptionBasicExpression):
    """
    HasAllConstraintOptions表达式，表示需要拥有所有特定的权限约束选项
    """
    def __init__(self, *options: Union[PermissionConstraintOptionId, PermissionConstraintOptionSchema]):
        """
        初始化HasAllConstraintOptions表达式
        :param options: 一个或多个权限约束选项值ID
        """
        super().__init__(options=options, all_mach=True, overturn=False)


# -------- 权限校验表达式，专门用于权限校验 --------
# 权限维度的校验表达式，validate方法签名为(self, user_permission_assignments: UserPermissionAssignments) -> bool

class HasPermission(PermissionValidateExpression):
    """
    HasPermission表达式，表示需要拥有特定的权限
    """
    permission_id: PermissionId
    constraint_validate_expressions: List[Tuple[PermissionConstraintId, List[PermissionValidateExpression]]]

    def __init__(self, permission: Union[PermissionId, PermissionAssignmentSchema, PermissionSchema]):
        """
        初始化HasPermission表达式
        :param permission: 需要验证的权限ID
        """
        if isinstance(permission, PermissionAssignmentSchema):
            self.permission_id = permission.id
        elif isinstance(permission, PermissionSchema):
            self.permission_id = permission.id
        elif isinstance(permission, PermissionId):
            self.permission_id = permission
        else:
            raise TypeError(f"Invalid permission type: {type(permission)}. Expected PermissionId, PermissionAssignmentSchema, or PermissionSchema.")
        self.constraint_validate_expressions = []

    def with_constraint(
            self,
            constraint: Union[PermissionConstraintId, PermissionConstraintAssignmentSchema, PermissionConstraintSchema],
            *constraint_validate_expressions: PermissionValidateExpression) -> Self:
        """
        设置权限约束校验表达式，如果多次调用，将会将新的表达式与之前的表达式通过And组合起来。
        :param constraint: 权限约束，可以是PermissionConstraintId、PermissionConstraintAssignmentSchema或PermissionConstraintSchema
        :param constraint_validate_expressions: 一个或多个权限约束校验表达式
        :return:
        """
        if isinstance(constraint, PermissionConstraintSchema):
            constraint_id = constraint.id
        elif isinstance(constraint, PermissionConstraintId):
            constraint_id = constraint
        elif isinstance(constraint, PermissionConstraintAssignmentSchema):
            constraint_id = constraint.id
        else:
            raise TypeError(f"Invalid constraint type: {type(constraint)}. Expected PermissionConstraintId, PermissionConstraintAssignmentSchema, or PermissionConstraintSchema.")

        self.constraint_validate_expressions.append((constraint_id, constraint_validate_expressions))
        return self

    def validate(self, user_permission_assignments: UserPermissionAssignments) -> bool:
        permission_assignment = user_permission_assignments.get_assignment(self.permission_id)
        if not permission_assignment:
            return False
        if self.constraint_validate_expressions:
            for (constraint_id, constraint_expressions) in self.constraint_validate_expressions:
                constraint_assignment = permission_assignment.get_constraint_assignment(constraint_id)
                if not constraint_assignment:
                    return False
                for expression in constraint_expressions:
                    if not expression.validate(permission_assignment=permission_assignment, constraint_assignment=constraint_assignment):
                        return False
        return True
