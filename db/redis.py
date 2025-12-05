from typing import Optional

from flask import Flask, g, current_app
from redis import Redis as Rds, ConnectionPool
from werkzeug.local import LocalProxy

from ..definitions import DefaultConfigName

EXT_NAME = 'redis'


def get_redis() -> Rds:
    """
    获取Redis客户端
    :return: Redis客户端
    """
    if EXT_NAME not in g:
        pool: ConnectionPool = current_app.extensions.get(EXT_NAME)
        if pool is None:
            raise RuntimeError(f'can not get redis connection pool from app.extensions, redis not initialized?')
        g.redis = Rds(connection_pool=pool)
    return g.redis


def init_app(app: Flask) -> ConnectionPool:
    """
    初始化Redis连接池并绑定在对应的App上
    :param app: Flask应用实例
    :return:
    """
    if EXT_NAME in app.extensions:
        raise RuntimeError("RedisPool already initialized")

    host = app.config[DefaultConfigName.REDIS_HOST.name]
    port = app.config[DefaultConfigName.REDIS_PORT.name]
    db = app.config[DefaultConfigName.REDIS_DB.name]
    password = app.config[DefaultConfigName.REDIS_PASSWORD.name]
    pool = ConnectionPool(
        host=host,
        port=port,
        db=db,
        password=password,
        decode_responses=True
    )
    app.extensions[EXT_NAME] = pool

    @app.teardown_appcontext
    def teardown(exception):
        redis_client: Optional[Rds] = g.pop(EXT_NAME, None)
        if redis_client is not None:
            redis_client.close()

    return pool


# 直接获取当前请求的Redis客户端
redis: Rds = LocalProxy(get_redis)
