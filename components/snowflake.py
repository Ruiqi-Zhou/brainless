# Twitter's Snowflake algorithm implementation which is used to generate distributed IDs.
# https://github.com/twitter-archive/snowflake/blob/snowflake-2010/src/main/scala/com/twitter/service/snowflake/IdWorker.scala

import time
from typing import Callable, Optional
from enum import Enum


class InvalidSystemClock(Exception):
    """
    时钟回拨异常
    """
    def __init__(self, msg: str):
        super().__init__(msg)


class Snowflake:
    """
    雪花算法生成ID.
    为了兼容前端JS数字的表示范围，只能取值到53bit.
    排序方式：|datacenter_id|worker_id|timestamp|sequence|
    """
    class TimestampType(Enum):
        MILLISECOND = (41, lambda epoch: int(time.time() * 1000) - epoch)  # 毫秒级时间戳
        SECOND = (30, lambda epoch: int(time.time()) - epoch)  # 秒级时间戳

        def __init__(self, timestamp_bits: int, timestamp_func: Callable[[int], int]):
            self.timestamp_bits = timestamp_bits
            self.timestamp_func = timestamp_func

    MAX_BITS = 53  # 最大位数

    datacenter_id: int  # 数据中心ID
    worker_id: int  # 工作节点ID
    epoch: int  # 元年时间戳
    timestamp_func: Callable[[int], int]  # 时间戳生成函数
    sequence: int  # 序列号
    last_timestamp: int  # 上次计算的时间戳

    timestamp_shift: int  # 时间戳左移位数
    worker_id_shift: int  # 工作节点ID左移位数
    datacenter_id_shift: int  # 数据中心ID左移位数

    sequence_mask: int # 序列号掩码

    def __init__(self, timestamp_type: TimestampType,
                 datacenter_bits: int, worker_bits: int, sequence_bits: int,
                 epoch: int, datacenter_id: int, worker_id: int, sequence: int = 0):
        # sanity check
        max_bits = self.MAX_BITS - timestamp_type.timestamp_bits
        if datacenter_bits + worker_bits + sequence_bits > max_bits:
            raise ValueError(f'datacenter_bits + worker_bits + sequence_bits must less than {max_bits}')
        self.timestamp_func = timestamp_type.timestamp_func
        self.timestamp_shift = sequence_bits

        max_worker_id = -1 ^ (-1 << worker_bits)
        if worker_id > max_worker_id or worker_id < 0:
            raise ValueError('worker_id:%d exceed max value:%d' % (worker_id, max_worker_id))
        self.worker_id = worker_id
        self.worker_id_shift = self.timestamp_shift + timestamp_type.timestamp_bits

        max_datacenter_id = -1 ^ (-1 << datacenter_bits)
        if datacenter_id > max_datacenter_id or datacenter_id < 0:
            raise ValueError('datacenter_id:%d exceed max value:%d' % (datacenter_id, max_datacenter_id))
        self.datacenter_id = datacenter_id
        self.datacenter_id_shift = self.worker_id_shift + worker_bits

        self.epoch = epoch
        self.sequence = sequence
        self.last_timestamp = -1  # 上次计算的时间戳
        self.sequence_mask = -1 ^ (-1 << sequence_bits)

    def get_id(self):
        """
        获取新ID
        :return:
        """
        timestamp = self.timestamp_func(self.epoch)

        # 时钟回拨
        if timestamp < self.last_timestamp:
            raise InvalidSystemClock('clock is moving backwards. Rejecting requests until {}'.format(self.last_timestamp))

        if timestamp == self.last_timestamp:
            self.sequence = (self.sequence + 1) & self.sequence_mask
            if self.sequence == 0:
                timestamp = self._til_next_millis(self.last_timestamp)
        else:
            self.sequence = 0

        self.last_timestamp = timestamp

        new_id = (self.datacenter_id << self.datacenter_id_shift) | (self.worker_id << self.worker_id_shift) | (timestamp << self.timestamp_shift) | self.sequence
        return new_id

    def _til_next_millis(self, last_timestamp):
        """
        等到下一毫秒
        """
        epoch = self.epoch
        timestamp = self.timestamp_func(epoch)
        while timestamp <= last_timestamp:
            timestamp = self.timestamp_func(epoch)
        return timestamp

    @classmethod
    def common_config_snowflake_id_generator(cls,
                                             timestamp_type: 'Snowflake.TimestampType',
                                             epoch: int,
                                             data_center_id: Optional[int] = None,
                                             worker_id: Optional[int] = None):
        """
        通用配置的雪花算法ID生成器，数据中心占2位(0~3), 节点ID占3位(0~7), 序列号占7位(0~127)
        :param timestamp_type: 时间戳类型
        :param epoch: 元年时间戳
        :param data_center_id: 数据中心ID
        :param worker_id: 工作节点ID
        :return:
        """
        DATACENTER_ID_BITS = 2
        WORKER_ID_BITS = 3
        SEQUENCE_BITS = 7
        return cls(
            timestamp_type=timestamp_type,
            datacenter_bits=DATACENTER_ID_BITS,
            worker_bits=WORKER_ID_BITS,
            sequence_bits=SEQUENCE_BITS,
            epoch=epoch,
            datacenter_id=data_center_id,
            worker_id=worker_id,
        )
