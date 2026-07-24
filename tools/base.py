from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

from schemas.tool import ToolDefinition, ToolResult


class BaseTool(ABC):
    """
    所有 Tool 的抽象父类。

    Agent 永远不会直接调用 Service，
    只能调用 Tool。

    每个 Tool 应该是：
        - 无状态（Stateless）
        - 可重复调用
        - 单一职责
    """

    name: str = ""
    description: str = ""
    category: str = "general"
    enabled: bool = True

    parameters: dict[str, Any] = {}

    @property
    def definition(self) -> ToolDefinition:
        """
        返回发送给 LLM 的 Tool Definition
        """
        return ToolDefinition(
            name=self.name,
            description=self.description,
            parameters=self.parameters,
        )

    @abstractmethod
    async def execute(
        self,
        **kwargs: Any,
    ) -> ToolResult:
        """
        执行 Tool

        Returns
        -------
        ToolResult
        """
        raise NotImplementedError