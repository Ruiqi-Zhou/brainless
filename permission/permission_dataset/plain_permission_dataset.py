from typing import Callable

PermissionDatasetValidator = Callable[['UserPermissionAssignments'], bool]


class PlainPermissionDataset:
    """
    权限数据集是否可见的判断对象，通过传入的 validator 来判断用户是否有权限访问该数据集
    """
    identifier: str
    validator: PermissionDatasetValidator

    def __init__(self, identifier: str, validator: PermissionDatasetValidator):
        self.identifier = identifier
        self.validator = validator

    def __hash__(self):
        return hash(self.identifier)

    def __eq__(self, other):
        if not isinstance(other, PlainPermissionDataset):
            return False
        return self.identifier == other.identifier
