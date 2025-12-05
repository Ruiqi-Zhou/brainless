from collections.abc import Callable
from typing import Optional, List, Dict, Union
from pydantic import Field

from brainless.definitions import DefaultBizCode
from brainless.schemas import BaseSchema
from brainless.error import BizError

PermissionId = str
PermissionConstraintId = str
PermissionConstraintOptionId = str


def basic_combine_assignments(
        constraint: 'PermissionConstraintSchema',
        constraint_assignment_1: 'PermissionConstraintAssignmentSchema',
        constraint_assignment_2: 'PermissionConstraintAssignmentSchema',
) -> None:
    """
    基础的合并函数，将第二个权限约束配置合并进第一个权限约束配置
    """
    assert constraint_assignment_1.id == constraint.id
    assert constraint_assignment_2.id == constraint.id
    assert len(constraint_assignment_1.options) > 0
    assert len(constraint_assignment_2.options) > 0

    if not constraint.is_multiple:
        # 单选的话，选值大的那个，默认是索引大的那个
        constraint_1_option = constraint_assignment_1.options[0]
        constraint_2_option = constraint_assignment_2.options[0]
        constraint_1_option_index = next((index for index, option in enumerate(constraint.options) if option.id == constraint_1_option), -1)
        constraint_2_option_index = next((index for index, option in enumerate(constraint.options) if option.id == constraint_2_option), -1)
        if constraint_2_option_index <= constraint_1_option_index:
            return
        constraint_assignment_1.options = [constraint_2_option]
    else:
        # 多选的话就是将两个约束配置的选项合并
        all_options = constraint_assignment_1.options + constraint_assignment_2.options
        constraint_assignment_1.options = list(set(all_options))


def basic_validate_option(
        constraint: 'PermissionConstraintSchema',
        options: list[PermissionConstraintOptionId],
        min_options: int = 0,
) -> List[PermissionConstraintOptionId]:
    """
    最基础的参数校验过程，返回通过校验的选项列表
    校验内容：
    将权限去重，避免恶意构造的内容；
    对权限进行数量校验，如果选项少于约束的最小选项数量或者选项大于最大选项数则不合法，最大选项单选为1，多选为所有选项的数量
    对每个选项进行校验，确保每个选项都是约束的选项之一，如果有不合法的选项则不合法。
    """
    option_set = set(options)  # 过滤去重后的合法选项
    valid_option_ids = set([an_option.id for an_option in constraint.options])
    for option in options:
        if option not in valid_option_ids:
            continue
        option_set.add(option)
    option_list = list(option_set)
    if len(option_list) < min_options:
        raise BizError(code=DefaultBizCode.PERMISSION_CONSTRAINT_OPTIONS_INVALID)
    return option_list


class PermissionConstraintOptionSchema(BaseSchema):
    """
    【权限约束选项值】数据模型，每一个实例都是具体参数中的一个特定选项值
    """
    id: PermissionConstraintOptionId  # 权限选项值ID


class PermissionConstraintSchema(BaseSchema):
    """
    【权限约束】数据模型，每一个实例代表一个权限约束，包含多个可能的选项值
    """
    id: PermissionConstraintId  # 权限选项ID
    options: List[PermissionConstraintOptionSchema]  # 权限选项值
    is_multiple: bool = False  # 是否为多选权限选项
    default_options: List[PermissionConstraintOptionSchema]  # 默认选项值列表，一定要有

    # 分配校验函数，当接收到客户端权限更新时，对于当前约束的分配值将会交到此函数做校验，返回通过校验的选项，如果有问题需要抛出异常
    validate_options: Callable[['PermissionConstraintSchema', List[PermissionConstraintOptionId]], List[PermissionConstraintOptionId]] = Field(exclude=True, default=basic_validate_option)
    # 合并函数，将第二个权限约束配置合并进第一个权限约束配置
    combine_assignments: Callable[['PermissionConstraintSchema', 'PermissionConstraintAssignmentSchema', 'PermissionConstraintAssignmentSchema'], None] = Field(exclude=True, default=basic_combine_assignments)


class PermissionSchema(BaseSchema):
    """
    【权限】，表示一个权限节点及其可能的选项和子节点。注意在实际场景中，我们将权限分成了3层，这里仅做通用设计。
    """
    id: PermissionId  # 权限节点ID，所有权限节点的唯一标识，权限没有名字，因为名字是前端才需要的，前端根据ID推算出名字
    constraints: Optional[List[PermissionConstraintSchema]] = None  # 权限选项列表
    children: Optional[List['PermissionSchema']] = None  # 子权限节点列表


class PermissionConstraintAssignmentSchema(BaseSchema):
    """
    【权限约束配置项】，表示角色对某个具体权限的某个具体约束的配置
    """
    id: PermissionConstraintId  # 权限选项ID
    options: List[PermissionConstraintOptionId]  # 权限选项值ID列表，如果是单选，则只包含一个值


class PermissionAssignmentSchema(BaseSchema):
    """
    【权限配置项】，表示角色在某个权限节点下的具体权限配置
    """
    id: PermissionId  # 对应的权限项ID
    constraints: Optional[List[PermissionConstraintAssignmentSchema]] = None  # 权限约束配置列表

    def get_constraint_assignment(self, constraint: Union[PermissionConstraintId, PermissionConstraintSchema, PermissionConstraintAssignmentSchema]) -> Optional[PermissionConstraintAssignmentSchema]:
        """
        获取指定权限约束配置项
        :param constraint: 权限约束ID
        :return: 权限约束配置项，如果不存在则返回None
        """
        if not self.constraints:
            return None
        constraint_assignment_id = constraint.id if isinstance(constraint, (PermissionConstraintSchema, PermissionConstraintAssignmentSchema)) else constraint
        for constraint in self.constraints:
            if constraint.id == constraint_assignment_id:
                return constraint
        return None


class UserPermissionAssignments:
    """
    【用户权限配置项】，表示用户的所有权限配置项
    """
    _assignments_map: Dict[PermissionId, PermissionAssignmentSchema]

    def __init__(self, assignments: Union[List[PermissionAssignmentSchema], Dict[PermissionId, PermissionAssignmentSchema]]):
        if isinstance(assignments, dict):
            self._assignments_map = assignments
        else:
            assignments_map = {}
            for assignment in assignments:
                if assignment.id in assignments_map:
                    raise RuntimeError(f"Duplicate permission assignment found for ID: {assignment.id}")
                assignments_map[assignment.id] = assignment
            self._assignments_map = assignments_map

    @property
    def permission_assignments(self) -> Dict[PermissionId, PermissionAssignmentSchema]:
        """
        获取用户的权限配置项
        :return: 用户的权限配置项字典，键为权限ID，值为权限配置项
        """
        return self._assignments_map

    def get_assignment(self, permission: Union[PermissionId, PermissionSchema, PermissionAssignmentSchema]) -> Optional[PermissionAssignmentSchema]:
        """
        获取指定权限配置项
        :param permission: 权限ID
        :return: 权限配置项，如果不存在则返回None
        """
        permission_id = permission.id if isinstance(permission, (PermissionSchema, PermissionAssignmentSchema)) else permission
        return self._assignments_map.get(permission_id, None)

