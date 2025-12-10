from typing import Dict, Callable

_tool_registry: Dict[str, Callable] = {}

def tool(name: str = None):
    def decorator(func):
        tool_name = name or func.__name__
        _tool_registry[tool_name] = func
        return func
    return decorator

def get_registry() -> Dict[str, Callable]:
    return _tool_registry

def register_tool(name: str, func: Callable):
    _tool_registry[name] = func
