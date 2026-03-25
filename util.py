from typing import Callable

def function_queue(list: list[Callable]):
    for func in list:
        func()