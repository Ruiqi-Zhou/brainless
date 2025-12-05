from flask import current_app
from flask_openapi3 import OpenAPI, Info

from .definitions import DefaultConfigName
from .utils.snowflake import SnowflakeFactory


class Brainless(OpenAPI):
    """
    无脑，就是无脑用就行了
    """
    snowflake_factory: SnowflakeFactory  # 雪花算法工厂

    def __init__(
            self,
            app_name: str,
            app_version: str,
            mini_mode: bool,
            config_env_var: str = 'SERVER_CONFIG'
    ):
        """
        初始化Flask应用
        :param app_name: 应用名称
        :param app_version: 应用版本
        :param config_env_var: 配置文件环境变量名称
        :return: Flask应用实例, 数据库实例
        """
        info = Info(title=app_name, version=app_version)
        jwt = {
            "type": "http",
            "scheme": "bearer",
            "bearerFormat": "JWT"
        }
        security_schemes = {"jwt": jwt}
        super().__init__(app_name, info=info, security_schemes=security_schemes)

        with self.app_context():
            self.config.from_envvar(config_env_var)  # 从环境变量ERP_CFG指定的配置文件读取配置项，如果没有将会报错
            if mini_mode:
                Brainless.setup_mini_mode(app=self)

            # 配置日志
            from .logging.logger import init_app as logger_init_app
            logger_init_app(app=self)

            # 配置Redis连接池，如果业务都没用上redis就可以不用
            enable_redis = self.config.get(DefaultConfigName.ENABLE_REDIS.name, False)
            if enable_redis:
                from .db.redis import init_app as redis_init_app
                redis_init_app(app=self)

            # 配置数据库
            from .db.sql import sql, migrate
            self.config['SQLALCHEMY_ENGINE_OPTIONS'] = {
                'connect_args': {
                    "init_command": "SET time_zone='+00:00'"
                }
            }  # 设置数据库为UTC时间
            sql.init_app(app=self)
            migrate.init_app(app=self)

            # 配置JWT认证
            from .authorization.authorization import jwt
            jwt.init_app(app=self)

            # 配置雪花算法
            from .utils.snowflake import init_app as snowflake_init_app
            snowflake_init_app(app=self)

            # 配置CORS
            from flask_cors import CORS
            CORS(app=self, supports_credentials=True)

    @staticmethod
    def get_app() -> 'Brainless':
        """
        获取当前的App实例，一般用flask的current_app就可以了，如果后面出现不在相应的context的情况再拓展这个函数即可
        :return: 当前的App实例
        """
        return current_app

    @staticmethod
    def setup_mini_mode(app: 'Brainless'):
        """
        设置最小模式，最小模式仅用于数据迁移、初始化等场景使用
        :param app: Brainless应用实例
        """
        app.config[DefaultConfigName.LOG_TO_SLS.name] = None
        # 关闭所有非必要的功能
        app.config[DefaultConfigName.LOG_TO_FILE.name] = None
