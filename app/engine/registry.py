from typing import Any, Callable, Dict

ToolFunc = Callable[[Dict[str, Any], Dict[str, Any]], Any]


class ToolRegistry:
    """Simple registry of tool functions.

    Tools must have signature:
        def tool(state: dict, config: dict) -> Optional[dict]

    They may optionally return a dict with keys:
        - "state": partial or full state update
        - "next_node": override for next node
    """

    def __init__(self) -> None:
        self._tools: Dict[str, ToolFunc] = {}

    def register(self, name: str, func: ToolFunc) -> None:
        self._tools[name] = func

    def get(self, name: str) -> ToolFunc:
        if name not in self._tools:
            raise KeyError(f"Tool '{name}' not found")
        return self._tools[name]

    def list_tools(self) -> Dict[str, ToolFunc]:
        return dict(self._tools)


tool_registry = ToolRegistry()


def register_tool(name: str):
    """Decorator to register a tool."""

    def decorator(func: ToolFunc) -> ToolFunc:
        tool_registry.register(name, func)
        return func

    return decorator
