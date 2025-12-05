from datetime import datetime, timedelta
from typing import Union, Tuple
import pytz


def localize_naive_datetime(naive_dt: datetime, tz: Union[pytz.timezone, str]) -> datetime:
    """
    将naive datetime本地化为指定时区的时间。naive datetime是指不带时区信息的datetime对象，这个datetime虽然有时间，但是不知道是什么含义的时间，需要加上时区让这个时间变得有意义
    :param naive_dt: 要本地化的时间，目前dt需要是naive datetime，不带时区的aware datetime会报错
    :param tz: 目标时区
    :return: 本地化后的时间
    """
    if naive_dt.tzinfo is not None:
        raise ValueError("dt must be a naive datetime without timezone info")
    final_tz = pytz.timezone(tz) if isinstance(tz, str) else tz
    return final_tz.localize(naive_dt)


def convert_to_timezone(aware_dt: datetime, tz: Union[pytz.timezone, str]) -> datetime:
    """
    标准化时区
    :param aware_dt: 要转换的时间，目前dt需要是aware datetime，不带时区的naive datetime会报错
    :param tz: 目标时区
    :return: 转换后的时间
    """
    if aware_dt.tzinfo is None:
        raise ValueError("dt must be an aware datetime with timezone info")
    final_tz = pytz.timezone(tz) if isinstance(tz, str) else tz
    return final_tz.normalize(aware_dt.astimezone(final_tz))


def get_range_in_a_day_of_datetime(aware_dt: datetime, tz: Union[pytz.timezone, str], keep_result_local: bool = False) -> Tuple[datetime, datetime]:
    """
    返回给定dt在对应时区所属当日的最小和最大dt，即[T+0 00:00:00, T+1 00:00:00)，注意返回的时间最小时间是包含的，最大时间是不包含的
    :param aware_dt: 要获取的参考时间，目前dt需要是aware datetime，不带时区的naive datetime会报错
    :param tz: 时区信息
    :param keep_result_local: 是否保持返回的时间为目标时区的时间，默认False表示返回UTC时间
    :return: [T+0 00:00:00, T+1 00:00:00)，注意返回的时间最小时间是包含的，最大时间是不包含的
    """
    if aware_dt.tzinfo is None:
        raise ValueError("dt must be an aware datetime with timezone info")
    final_tz = pytz.timezone(tz) if isinstance(tz, str) else tz
    local_time = convert_to_timezone(aware_dt=aware_dt, tz=final_tz)
    # 构造目标时区中该日期的最小时间（00:00:00）
    local_start = final_tz.localize(datetime.combine(local_time.date(), datetime.min.time()))
    # 构造目标时区中该日期的最大时间（23:59:59.999）
    local_end = final_tz.localize(datetime.combine(local_time.date() + timedelta(days=1), datetime.min.time()))
    # 转换回UTC时间如果需要的话
    result_start = local_start if keep_result_local else local_start.astimezone(pytz.UTC)
    result_end = local_end if keep_result_local else local_end.astimezone(pytz.UTC)
    return result_start, result_end
