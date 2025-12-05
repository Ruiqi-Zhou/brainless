import dataclasses
from typing import Any, TypeVar, Generic, Optional, Callable


ConfigValueType = TypeVar('ConfigValueType', bound=Any)


@dataclasses.dataclass
class ConfigName(Generic[ConfigValueType]):
    name: str
    default_value: Optional[ConfigValueType] = None
    value_converter: Optional[Callable[[Any], ConfigValueType]] = None

    def __str__(self):
        return self.name


class DefaultConfigName:
    """
    框架内置的配置名称
    """
    JWT_EXPIRES_DELTA = ConfigName('JWT_EXPIRES_DELTA')  # JWT过期时间
    DATACENTER_ID = ConfigName('DATACENTER_ID')  # 数据中心ID
    WORKER_ID = ConfigName('WORKER_ID')  # 工作节点ID
    AUTH_REQUIRE_DEFAULT = ConfigName('AUTH_REQUIRE_DEFAULT')  # 蓝图是否需要默认鉴权

    # redis配置
    ENABLE_REDIS = ConfigName('ENABLE_REDIS')  # 是否启用Redis，如果业务不需要redis可以不启用
    REDIS_HOST = ConfigName('REDIS_HOST')  # Redis主机地址
    REDIS_PORT = ConfigName('REDIS_PORT')  # Redis端口
    REDIS_DB = ConfigName('REDIS_DB')  # Redis数据库索引
    REDIS_PASSWORD = ConfigName('REDIS_PASSWORD')  # Redis密码

    # 日志配置
    ENABLE_ACCESS_LOG = ConfigName('ENABLE_ACCESS_LOG')  # 是否启用访问日志
    LOG_LEVEL = ConfigName('LOG_LEVEL')  # 日志级别
    LOG_TO_FILE = ConfigName('LOG_TO_FILE')  # 是否将日志输出到文件，如果是，则配置对应的文件名
    LOG_TO_CONSOLE = ConfigName('LOG_TO_CONSOLE', default_value=False, value_converter=bool)  # 是否将日志输出到控制台，非0非空则输出到控制台
    LOG_TO_SLS = ConfigName(name='LOG_TO_SLS', default_value=False, value_converter=bool)  # 是否将日志输出到阿里云SLS，非0非空则输出到阿里云SLS

    # 阿里云配置
    ALIYUN_ACCESS_KEY_ID = ConfigName(name='ALIYUN_ACCESS_KEY_ID')  # 阿里云Access Key ID
    ALIYUN_ACCESS_KEY_SECRET = ConfigName(name='ALIYUN_ACCESS_KEY_SECRET')  # 阿里云Access Key Secret
    ALIYUN_SLS_ENDPOINT = ConfigName(name='ALIYUN_SLS_ENDPOINT')  # 阿里云SLS的Endpoint
    ALIYUN_SLS_PROJECT = ConfigName(name='ALIYUN_SLS_PROJECT')  # 阿里云SLS项目名称
    ALIYUN_SLS_LOG_STORE = ConfigName(name='ALIYUN_SLS_LOG_STORE')  # 阿里云SLS日志存储名称

