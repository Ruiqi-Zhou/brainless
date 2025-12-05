from typing import Callable, ParamSpec, TypeVar

P = ParamSpec('P')  # 参数规范
R = TypeVar('R')    # 返回值类型

ProcessorDecoratorType = Callable[[Callable[[P], R]], Callable[P, R]]  # 定义处理器类型，返回值为None的函数
ProcessorGeneratorType = Callable[..., ProcessorDecoratorType]  # 定义处理器生成器类型，接受任意参数并返回处理器类型
