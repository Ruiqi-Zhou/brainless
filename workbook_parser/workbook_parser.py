from collections import OrderedDict
from copy import deepcopy
from typing import List, Tuple, Any, Optional, Dict, Union
from openpyxl import load_workbook
from openpyxl.worksheet.worksheet import Worksheet
from openpyxl.worksheet._read_only import ReadOnlyWorksheet
from .merged_cell_value import MergedCellValue
import inspect

from .workbook_parse_option import DEFAULT_TITLE_ROW, WorkBookParseOption
from .message import Message, MessageLevel
from .workbook_parse_option import WorkSheetParseOption, WorkSheetColumnOption
from .workbook_parse_result import WorkBookParseResult


def column_index_to_alpha(column_index: int) -> str:
    if column_index > 26:
        return f'{column_index_to_alpha((column_index - 1) // 26)}{chr(ord("A") + (column_index - 1) % 26)}'
    return chr(ord('A') + column_index - 1)


def __parse_sheet_rows(
        sheet: Worksheet,
        sheet_option: WorkSheetParseOption,
        column_options: List[WorkSheetColumnOption],
        data_start_row_index: int) -> Tuple[List[Any], List[Message]]:
    results = list()
    msgs = list()
    row_err_msgs = list()
    for enum_index, a_row in enumerate(sheet.rows):
        row_index = enum_index + 1
        if row_index < data_start_row_index:
            continue
        row_is_valid = True
        row_is_empty = True
        row_err_msgs.clear()
        model_dict = {}
        has_merged_cells = sheet_option.has_merged_cells
        merged_cell_coord_map = dict()
        if has_merged_cells:
            for merged_range in sheet.merged_cells.ranges:
                for index_tuple in merged_range.cells:
                    col_alpha = column_index_to_alpha(index_tuple[1])
                    coord = f'{col_alpha}{index_tuple[0]}'
                    merged_cell_coord_map[coord] = merged_range

        for column_option in column_options:
            cell = a_row[column_option.column_index - 1]
            is_merged_cell = False
            is_origin_value = True
            cell_value = cell.value
            if cell_value is None and has_merged_cells:
                # 可能是合并单元格，那么取合并行第一行的数据
                merged_range = merged_cell_coord_map.get(cell.coordinate)
                if merged_range is not None:
                    is_merged_cell = True
                    is_origin_value = cell.coordinate == merged_range.start_cell.coordinate
                    cell_value = merged_range.start_cell.value

            if cell_value is None and not column_option.nullable:
                # 仍然是空则为空
                row_err_msgs.append(Message.error(f'Sheet【{sheet.title}】第{row_index}行第{column_index_to_alpha(column_option.column_index)}列的值为空，不允许为空'))
                row_is_valid = False
                continue

            row_is_empty = False
            try:
                converted_value = column_option.value_converter(cell_value) if cell_value is not None else None
                if column_option.use_merged_value:
                    field_value = MergedCellValue(
                        value=converted_value,
                        is_merged_cell=is_merged_cell,
                        is_origin_value=is_origin_value)
                else:
                    field_value = converted_value
                model_dict[column_option.field_name] = field_value
            except Exception as e:
                row_err_msgs.append(
                    Message.error(f'Sheet【{sheet.title}】第{row_index}行第{column_index_to_alpha(column_option.column_index)}列的值解析失败，原因:{str(e)}'))
                row_is_valid = False
        if row_is_empty:
            continue
        # 数据有效的前提是当前行不是空行
        if row_is_valid:
            data_model_type = sheet_option.data_model_type
            if inspect.isclass(data_model_type):
                model = sheet_option.data_model_type(**model_dict)
            elif inspect.isfunction(data_model_type):
                model = data_model_type(model_dict)
            else:
                raise ValueError('WorkSheetParseOption中的data_model_type只能是类或者函数')
            results.append(model)
        else:
            msgs.extend(row_err_msgs)
    return results, msgs


def __find_title_index(
        sheet: Worksheet,
        title_row_index: int,
        title: Union[str, List[str]],
) -> Optional[int]:
    max_col = sheet.max_column
    for col_index in range(1, max_col + 1):
        cell_title = sheet.cell(row=title_row_index, column=col_index).value
        if isinstance(title, str):
            if cell_title == title:
                return col_index
        elif isinstance(title, List):
            if cell_title in title:
                return col_index
        else:
            raise ValueError('title参数只能是str或者List[str]')
    return None


def __determine_cols(
        sheet: Worksheet,
        sheet_option: WorkSheetParseOption,
        title_row_index: int) -> Tuple[List[WorkSheetColumnOption], List[Message]]:
    """
    合并列配置项，确定列的搜索索引并校验标题
    """
    err_msgs = []

    # Step 1 合并列配置项
    field_name_2_column_option: Dict[str, WorkSheetColumnOption] = dict()
    attrs = vars(sheet_option.data_model_type).items()
    for attr_name, column_option in attrs:
        if attr_name.startswith('__'):
            continue  # 一般都是些内置的，忽略掉
        if not isinstance(column_option, WorkSheetColumnOption):
            continue  # 不是列解析项，忽略掉
        column_option_cp = deepcopy(column_option)
        if column_option_cp.exclude:
            continue  # 排除的字段，忽略掉
        if attr_name in field_name_2_column_option:
            err_msgs.append(Message(
                message=f'数据模型中存在重复的字段名【{attr_name}】，请检查是否定义了多个相同的字段名',
                level=MessageLevel.ERROR))
            continue
        field_name_2_column_option[attr_name] = column_option_cp
        column_option_cp.field_name = attr_name

    if sheet_option.column_options is not None:
        for index, col_option in enumerate(sheet_option.column_options):
            field_name = col_option.field_name
            if field_name is None:
                err_msgs.append(Message(
                    message=f'Sheet【{sheet.title}】解析参数存在错误，SheetOption中的列解析项的field_name不可为空, 解析项索引:{index}',
                    level=MessageLevel.ERROR))
                continue
            if col_option.exclude:
                field_name_2_column_option.pop(field_name, None)
            else:
                field_name_2_column_option[field_name] = deepcopy(col_option)

    # Step2 确定列的搜索索引并校验标题
    column_options: List[WorkSheetColumnOption] = list()
    for field_name, col_option in field_name_2_column_option.items():
        col_title = col_option.title
        col_index = col_option.column_index
        if col_index is None:
            if col_title is None:
                err_msgs.append(Message(
                    message=f'Sheet【{sheet.title}】解析参数存在错误，SheetOption中的列解析项的title和column_index不能都为空, field_name:{field_name}',
                    level=MessageLevel.ERROR))
                continue
            col_index = __find_title_index(sheet=sheet, title_row_index=title_row_index, title=col_title)
            if col_index is None:
                err_msgs.append(Message(message=f'Sheet【{sheet.title}】找不到标题为【{col_title}】的标题行，解析出错',
                                        level=MessageLevel.ERROR))
                continue
            col_option.column_index = col_index
        column_options.append(col_option)

        if col_title is not None:
            cell_title = sheet.cell(row=title_row_index, column=col_index).value
            if (isinstance(col_title, str) and cell_title != col_title) or (isinstance(col_title, List) and cell_title not in col_title):
                err_msgs.append(Message(
                    message=f'Sheet【{sheet.title}】标题行({title_row_index})第【{column_index_to_alpha(col_index)}】列的标题不符合预期，预期值为:{col_title}, 实际值为:{cell_title}',
                    level=MessageLevel.ERROR))

    column_options.sort(key=lambda x: x.column_index)
    return column_options, err_msgs


def __parse_sheet_data(
        sheet: Worksheet,
        sheet_option: WorkSheetParseOption) -> Tuple[Optional[List[Any]], List[Message]]:
    if isinstance(sheet, ReadOnlyWorksheet):
        # 这里有问题，先不用了
        readonly_sheet: ReadOnlyWorksheet = sheet
        readonly_sheet.calculate_dimension(force=True)
    else:
        sheet.calculate_dimension()

    title_row_index = sheet_option.title_row_index if sheet_option.title_row_index is not None else DEFAULT_TITLE_ROW
    data_start_row_index = sheet_option.data_start_row_index if sheet_option.data_start_row_index is not None else title_row_index + 1

    column_options, determine_cols_err_msgs = __determine_cols(
        sheet=sheet,
        sheet_option=sheet_option,
        title_row_index=title_row_index)
    if len(determine_cols_err_msgs) > 0:
        return None, determine_cols_err_msgs

    data_list, data_parse_err_msgs = __parse_sheet_rows(
        sheet=sheet,
        sheet_option=sheet_option,
        column_options=column_options,
        data_start_row_index=data_start_row_index)
    return data_list, data_parse_err_msgs


def parse_workbook(filename: str, parse_option: WorkBookParseOption, readonly: bool = True, data_only: bool = True) -> WorkBookParseResult:
    workbook = load_workbook(filename=filename, read_only=readonly, data_only=data_only, keep_vba=False, keep_links=False)
    sheet_results = OrderedDict()
    sub_err_msgs = list()
    parse_option_cp = deepcopy(parse_option)  # 做一个拷贝
    for sheet_option in parse_option_cp.sheet_options:
        sheet_name = sheet_option.sheet_name
        if sheet_name is None:
            sheet = workbook.active
        elif sheet_name not in workbook.sheetnames:
            if sheet_option.allow_not_exist:
                # 如果允许不存在，则填上空数组
                sheet_results[sheet_name] = []
            else:
                sub_err_msgs.append(Message(message=f'Sheet【{sheet_name}】不存在，文件可能不完整', level=MessageLevel.ERROR))
            continue
        else:
            sheet = workbook[sheet_name]
        sheet_name = sheet.title
        sheet_data_list, sheet_err_msgs = __parse_sheet_data(sheet=sheet, sheet_option=sheet_option)
        sheet_results[sheet_name] = sheet_data_list
        if sheet_err_msgs is not None and len(sheet_err_msgs) > 0:
            sub_err_msgs.extend(sheet_err_msgs)
    err_msgs = []
    if len(sub_err_msgs) > 0:
        err_msgs = [
            Message(message=f'文件【{filename}】解析时反馈以下信息:', level=MessageLevel.TIP, sub_messages=sub_err_msgs)
        ]
    return WorkBookParseResult(
        file=filename,
        data=sheet_results,
        error_messages=err_msgs
    )
