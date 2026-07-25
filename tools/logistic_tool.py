from typing import Any

from tools.base import BaseTool
from repositories.logistic_repository import LogisticRepository
from schemas.tool import ToolResult


class LogisticTool(BaseTool):

    name = "get_logistic"

    description = """
    查询用户物流信息。
    根据用户ID查询最近一笔订单的物流，
    或根据订单ID查询指定订单物流，
    或根据快递单号查询物流。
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
            },
            "tracking_number": {
                "type": "string",
                "description": "快递单号"
            }
        },
        "required": []
    }


    def __init__(self):

        self.repository = LogisticRepository()


    async def execute(
        self,
        user_id: str | None = None,
        order_id: str | None = None,
        tracking_number: str | None = None,
        **kwargs: Any,
    ) -> ToolResult:


        if order_id:

            logistic = (
                self.repository
                .get_logistic_by_order_id(order_id)
            )

        elif tracking_number:

            logistic = (
                self.repository
                .get_logistic_by_tracking_number(
                    tracking_number
                )
            )

        elif user_id:

            logistic = (
                self.repository
                .get_latest_logistic_by_user(user_id)
            )

        else:

            return ToolResult(
                success=False,
                tool_name=self.name,
                error="缺少 user_id、order_id 或 tracking_number"
            )


        if logistic is None:

            return ToolResult(
                success=False,
                tool_name=self.name,
                error="没有找到物流信息"
            )


        return ToolResult(
            success=True,
            tool_name=self.name,
            data=logistic
        )
