from functools import wraps
from flask_pydantic import validate
from flask import request
from werkzeug.datastructures import MultiDict


def create_pydantic_validate_processor(*no_use_args, **no_use_kwargs):
    """
    Pydantic参数校验处理器
    :return: 装饰器
    """
    pydantic_validate_decorator = validate()

    def decorator(f):
        pydantic_validate_wrapper = pydantic_validate_decorator(f)

        # noinspection PyPropertyAccess
        @wraps(f)
        def wrapper(*args, **kwargs):
            files = request.files
            if len(files) > 0:
                # Bugfix:如果有文件上传，则将其添加到form中,解决flask-pydantic从form中拿文件的奇怪问题
                combined_form = MultiDict(request.form)
                for file_key, file_value in files.items():
                    combined_form.setlist(key=file_key, new_list=[file_value])
                del request.form  # 删除原有的缓存属性form
                request.form = combined_form
            result = pydantic_validate_wrapper(*args, **kwargs)
            return result
        return wrapper
    return decorator
