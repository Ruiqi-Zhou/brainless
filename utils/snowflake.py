from flask import Flask, current_app
from werkzeug.local import LocalProxy

from ..components import Snowflake
from ..definitions import DefaultConfigName

EPOCH = 1713110400  # 元年时间戳(秒）
EXT_NAME = 'snowflake'


class SnowflakeFactory:
    data_center_id: int
    worker_id: int

    def __init__(self, data_center_id: int, worker_id: int):
        self.data_center_id = data_center_id
        assert self.data_center_id is not None
        self.worker_id = worker_id
        assert self.worker_id is not None

    def create_millisecond_timestamp_id_generator(self) -> Snowflake:
        """
        创建毫秒级雪花算法ID生成器
        :return: 雪花算法ID生成器
        """
        return Snowflake.common_config_snowflake_id_generator(
            data_center_id=self.data_center_id,
            worker_id=self.worker_id,
            epoch=EPOCH * 1000,
            timestamp_type=Snowflake.TimestampType.MILLISECOND
        )

    def create_second_timestamp_id_generator(self) -> Snowflake:
        """
        创建秒级雪花算法ID生成器
        :return: 雪花算法ID生成器
        """
        return Snowflake.common_config_snowflake_id_generator(
            data_center_id=self.data_center_id,
            worker_id=self.worker_id,
            epoch=EPOCH,
            timestamp_type=Snowflake.TimestampType.SECOND
        )


def init_app(app: Flask):
    if EXT_NAME in app.extensions:
        raise RuntimeError(f"Extension '{EXT_NAME}' already initialized.")
    data_center_id = app.config.get(DefaultConfigName.DATACENTER_ID.name)
    worker_id = app.config.get(DefaultConfigName.WORKER_ID.name)
    snowflake_factory = SnowflakeFactory(data_center_id=data_center_id, worker_id=worker_id)
    app.extensions[EXT_NAME] = snowflake_factory


def get_snowflake_factory() -> SnowflakeFactory:
    """
    获取雪花算法工厂
    :return: 雪花算法工厂
    """
    return current_app.extensions[EXT_NAME]


# 直接使用这个函数获取当前应用的雪花算法工厂
snowflake_factory: SnowflakeFactory = LocalProxy(get_snowflake_factory)
