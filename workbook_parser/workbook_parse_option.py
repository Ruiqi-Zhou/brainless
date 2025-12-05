from typing import Optional, Callable, Any, Type, List, Union, Dict
from typing_extensions import TypeAlias


ValueConverter: TypeAlias = Callable[[Any], Any]
DEFAULT_TITLE_ROW = 1  # 默认标题所在行


class WorkSheetColumnOption:
    """
    校验Sheet页的每个列的校验配置
    """
    column_index: Optional[int]  # 列索引。如果此属性存在，则取值将通过索引取，`title`的标题将只用于校验。如果不存在，则通过标题由系统确定索引。
    title: Optional[Union[str, List[str]]]  # 标题配置项，如果不为空，将搜索和校验标题，如果为空，则不校验标题。如果column_index为空，则通过标题搜索索引
    field_name: Optional[str]  # 数据模型中的字段名，当需要强制指定字段名时使用

    exclude: bool  # 是否排除此列，如果为True，则不解析此列
    use_merged_value: bool  # 当前列是否要使用MergedCellValue解析，如果为True，则解析出来的数据将会是MergedCellValue类型。默认为False

    nullable: bool  # 数据是否允许为空，默认为否
    value_converter: ValueConverter  #

    def __init__(self,
                 value_converter: Optional[ValueConverter] = None,
                 field_name: str = None,
                 nullable: bool = False,
                 title: Optional[Union[str, List[str]]] = None,
                 column_index: Optional[int] = None,
                 exclude: bool = False,
                 use_merged_value: bool = False):
        self.column_index = column_index
        self.title = title
        self.nullable = nullable
        self.value_converter = value_converter
        self.field_name = field_name
        self.exclude = exclude
        self.use_merged_value = use_merged_value


class WorkSheetParseOption:
    """
    校验Sheet页的配置
    """
    sheet_name: Optional[str]  # 当前Sheet页的名称，如果为None，表示校验当前默认的Sheet页，一般仅用于只有一个sheet页的情况
    has_merged_cells: bool  # 是否有合并单元格，如果没有合并单元格，解析速度会快很多
    title_row_index: Optional[int]  # 标题行所在的行数, 默认为第一行
    data_start_row_index: Optional[int]  # 数据开始行数，如果不指定，默认为标题行的下一行
    data_model_type: Union[Type, Callable[[Dict[str, Any]], Any]]  # 数据模型类型，将会实例化此类
    column_options: List[WorkSheetColumnOption]  # 重写列，这里的列将会覆盖数据模型中的列
    allow_not_exist: bool  # 是否允许不存在此sheet，如果允许，将返回空数组结果

    def __init__(self,
                 data_model_type: Union[Type, Callable[[Dict[str, Any]], Any]],
                 sheet_name: Optional[str] = None,
                 column_options: List[WorkSheetColumnOption] = None,
                 has_merged_cells: bool = False,
                 title_row_index: Optional[int] = None,
                 data_start_row_index: Optional[int] = None,
                 allow_not_exist: bool = False):
        self.sheet_name = sheet_name
        self.data_model_type = data_model_type
        self.title_row_index = title_row_index
        self.data_start_row_index = data_start_row_index
        self.has_merged_cells = has_merged_cells
        self.column_options = column_options
        self.allow_not_exist = allow_not_exist


class WorkBookParseOption:
    """
    数据簿的数据收集配置
    """
    sheet_options: List[WorkSheetParseOption]  # 校验每个Sheet页的配置

    def __init__(self, sheet_options: List[WorkSheetParseOption]):
        self.sheet_options = sheet_options


