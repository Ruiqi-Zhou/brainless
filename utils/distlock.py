from typing import Optional

from redis.exceptions import LockError
from redis.lock import Lock
from ..db import redis
from ..logging import logger


class DistributedLock:
    """
    分布式锁接口，封装分布式锁的具体实现。
    目前锁使用redis且可能出现超时后被释放的问题，但是不太想改目前
    """
    _lock: Lock

    def __init__(self, lock: Lock):
        self._lock = lock

    def __enter__(self):
        return self.acquire()

    def __exit__(self, exc_type, exc_val, exc_tb):
        try:
            self.release()
        except LockError:
            # 释放锁失败，可能是因为锁已经被释放。目前仅打印日志就够了
            logger.error('release lock failed, maybe already released')
        return exc_val is None

    def acquire(self) -> bool:
        """
        尝试获取锁。如果获取成功，返回True，否则返回False。
        :return: 是否获取锁成功
        """
        try:
            return self._lock.acquire()
        except Exception as e:
            logger.error(f'acquire lock failed: {e}')
            return False

    def release(self) -> None:
        """
        释放锁，如果锁已经被释放，则抛出异常或什么都不出现，这取决于一开始的入参:raise_on_release_error
        """
        return self._lock.release()


def distributed_lock(
        name: str,
        expire_timeout: Optional[float] = None,
        wait_timeout: Optional[float] = None,
        try_interval: float = 0.1,
        raise_on_release_error: bool = False,
) -> DistributedLock:
    lock = redis.lock(
        name=name,
        timeout=expire_timeout,
        sleep=try_interval,
        blocking_timeout=wait_timeout,
        blocking=True,
        raise_on_release_error=raise_on_release_error)
    return DistributedLock(lock=lock)
