from functools import wraps
from ...db import sql


def create_sql_db_processor(*no_use_options, **no_use_kwargs):
    """
    与上面的对应
    """
    def sql_db_decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            try:
                wrapped_result = f(*args, **kwargs)
                sql.session.commit()
                return wrapped_result
            except Exception as e:
                sql.session.rollback()
                raise e
        return wrapper
    return sql_db_decorator
