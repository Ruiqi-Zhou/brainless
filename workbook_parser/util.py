from typing import Dict, Any, Type

from sqlalchemy.orm import class_mapper


def create_sql_model(model_type: Type):
    """工具方法，用于根据字典创建SQLAlchemy模型实例"""
    def do_create_sql_model(workbook_row_dict: Dict[str, Any]):
        model_mapper = class_mapper(model_type)
        allow_keys = model_mapper.attrs.keys()
        model = model_type(**{
            k: v for k, v in workbook_row_dict.items() if k in allow_keys
        })
        return model
    return do_create_sql_model


