from brainless.permission.permission_dataset.plain_permission_dataset import PlainPermissionDataset
from brainless.permission.permission_validation import PermissionValidateExpression


class ValidateExpressionPermissionDataset(PlainPermissionDataset):
    """
    使用权限表达式来表示的权限数据集
    """
    def __init__(self, identifier: str, validator: PermissionValidateExpression):
        super().__init__(identifier, lambda user_permissions: validator.validate(user_permission_assignments=user_permissions))
