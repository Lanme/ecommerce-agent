from typing import Any

from tools.base import BaseTool
from repositories.order_repository import OrderRepository
from schemas.tool import ToolResult


class OrderTool(BaseTool):

    name = "get_order"

    description = """
    查询用户订单信息。
    根据用户ID查询最近一笔订单，
    或根据订单ID查询指定订单。
    """

    parameters = {
        "type": "object",
        "properties": {
            "user_id": {
                "type": "string",
                "description": "用户ID"
            },
            "order_id": {
                "type": "string",
                "description": "订单ID"
            }
        },
        "required": []
    }


    def __init__(self):

        self.repository = OrderRepository()


    async def execute(
        self,
        user_id: str | None = None,
        order_id: str | None = None,
        **kwargs: Any,
    ) -> ToolResult:


        if order_id:

            order = (
                self.repository
                .get_order_by_id(order_id)
            )

        elif user_id:

            order = (
                self.repository
                .get_latest_order_by_user(user_id)
            )

        else:

            return ToolResult(
                success=False,
                tool_name=self.name,
                error="缺少user_id或order_id"
            )


        if order is None:

            return ToolResult(
                success=False,
                tool_name=self.name,
                error="没有找到订单"
            )


        return ToolResult(
            success=True,
            tool_name=self.name,
            data=order
        )