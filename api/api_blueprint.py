import inspect
import re
from argparse import ArgumentParser
from typing import List, Callable, Dict
from http import HTTPStatus
from flask import current_app
from flask_openapi3 import APIBlueprint
from typing import Any, get_type_hints

from .processors import ProcessorGeneratorType, create_pydantic_validate_processor
from .processors import create_json_api_processor, create_jwt_validate_processor


def get_operation_id_for_path(*, bp_name: str = "", name: str = "", path: str = "", method: str = "") -> str:
    return re.sub(r"\W", "_", bp_name + path) + "_" + method.lower()


class ApiBluePrint(APIBlueprint):

    processors_generators: List[ProcessorGeneratorType] = [
        create_json_api_processor,
        create_jwt_validate_processor,
        create_pydantic_validate_processor,
    ]  # 默认的处理器列表，用于处理请求和响应

    _extra_args: Dict[str, Any] = {}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.operation_id_callback = get_operation_id_for_path

    @classmethod
    def setup_processor_generators(cls, new_generators: List[ProcessorGeneratorType]):
        """
        将处理器添加到处理器列表中
        :param new_generators: 处理器函数创建器数组，越后面的越靠里执行
        """
        cls.processors_generators = new_generators

    @classmethod
    def add_extra_arguments(cls, key: str, value: Any):
        """
        添加额外的参数，这些参数会传递给处理器生成器
        :param key: 参数名
        :param value: 参数值
        """
        cls._extra_args[key] = value

    @classmethod
    def __enhance_api(
            cls,
            origin_method,
            rule,
            debug_only: bool = False,
            **options):
        def decorator(f):
            # 补充默认的响应体
            raw_func = inspect.unwrap(f)  # 获取原始函数，可能是被装饰器包装过的
            return_type = get_type_hints(raw_func).get('return', Any)
            if return_type is not Any:
                options.setdefault('responses', {})[HTTPStatus.OK] = return_type  # 和前端约定，前端拿到统一包装结构后自行拆包拿到data，文档里直接使用data
            options.update(cls._extra_args)
            # 如果需要认证，则添加认证信息
            wrapped_f = f
            for processor_generator in cls.processors_generators:
                processor = processor_generator(**options)
                if processor is not None:
                    wrapped_f = processor(wrapped_f)

            if not debug_only or current_app.debug:  # 如果是debug模式或者不需要debug_only，则注册路由
                origin_method_options = {
                    k: v for k, v in options.items()
                    if k in {'rule', 'tags', 'summary', 'description', 'external_docs', 'operation_id', 'responses', 'deprecated', 'security', 'servers', 'openapi_extensions', 'doc_ui', 'methods', 'endpoint', 'view_func', 'provide_automatic_options', 'string', 'defaults', 'subdomain', 'build_only', 'strict_slashes', 'merge_slashes', 'redirect_to', 'alias', 'host', 'websocket'}  # 指定允许的参数
                }  # 过滤options，只保留需要的参数
                wrapped_f = origin_method(rule, **origin_method_options)(wrapped_f)  # 注册路由
            return wrapped_f
        return decorator

    def route(self, rule, **options):
        origin_method = super().route
        return self.__enhance_api(origin_method=origin_method, rule=rule, **options)

    def get(self, rule, **options):
        origin_method = super().get
        return self.__enhance_api(origin_method=origin_method, rule=rule, **options)

    def post(self, rule: object, **options: object) -> Callable[..., Any]:
        origin_method = super().post
        return self.__enhance_api(origin_method=origin_method, rule=rule, **options)

    def put(self, rule, **options):
        origin_method = super().put
        return self.__enhance_api(origin_method=origin_method, rule=rule, **options)

    def delete(self, rule, **options):
        origin_method = super().delete
        return self.__enhance_api(origin_method=origin_method, rule=rule, **options)
