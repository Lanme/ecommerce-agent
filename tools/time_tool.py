from __future__ import annotations

from datetime import datetime

from schemas.tool import ToolResult

from .base import BaseTool


class GetCurrentTimeTool(BaseTool):

    name = "get_current_time"

    description = "获取当前系统时间"

    category = "system"

    parameters = {}

    async def execute(self, **kwargs):
        print("执行时间工具")
        return ToolResult(
            tool_name=self.name,
            success=True,
            data={
                "current_time": datetime.now().strftime(
                    "%Y-%m-%d %H:%M:%S"
                )
            },
        )