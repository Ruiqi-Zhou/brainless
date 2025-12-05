from typing import TypeVar, Generic

T = TypeVar('T')


class MergedCellValue(Generic[T]):
    _is_merged_cell: bool  # 当前的数据是否是从合并单元格中解析出来的
    _is_origin_value: bool  # 表示此数据是否是原始数据，原始数据是指合并单元格的第一个单元格的数据，其他的单元格的数据都是非原始数据
    _value: T  # 此数据的值

    def __init__(self, value: T, is_merged_cell: bool, is_origin_value: bool):
        self._value = value
        self._is_merged_cell = is_merged_cell
        self._is_origin_value = is_origin_value

    def __repr__(self):
        return f'{self._value}(merged={self._is_merged_cell}, origin={self._is_origin_value})'

    @property
    def value(self) -> T:
        return self._value

    @property
    def is_merged_cell(self) -> bool:
        return self._is_merged_cell

    @property
    def is_origin_value(self) -> bool:
        return self._is_origin_value
