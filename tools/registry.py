from __future__ import annotations

from typing import Iterable

from .base import BaseTool


class ToolRegistry:
    """
    Tool 注册中心。
    """

    def __init__(self) -> None:
        self._tools: dict[str, BaseTool] = {}

    def register(self, tool: BaseTool) -> None:
        self._tools[tool.name] = tool

    def unregister(self, tool_name: str) -> None:
        self._tools.pop(tool_name, None)

    def get(self, tool_name: str) -> BaseTool:
        return self._tools[tool_name]

    def exists(self, tool_name: str) -> bool:
        return tool_name in self._tools

    def list_tools(self) -> list[BaseTool]:
        return list(self._tools.values())

    def definitions(self):
        """
        返回所有 Tool Definition
        """
        return [
            tool.definition
            for tool in self._tools.values()
            if tool.enabled
        ]