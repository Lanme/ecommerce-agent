import uuid
from .base import BaseTool
from repositories.refund_repository import RefundRepository
from repositories.service_ticket_repository import ServiceTicketRepository
from schemas.tool import ToolResult
from typing import Optional

class RefundTool(BaseTool):

    name = "submit_refund_request"

    description = """
    创建或更新退款申请并生成审核工单。如果该订单已存在退款申请，会自动更新退款类型与原因。
    """

    category = "refund"

    parameters = {
        "type": "object",
        "properties": {
            "order_id": {
                "type": "string",
                "description": "订单编号"
            },
            "reason": {
                "type": "string",
                "description": "退款原因"
            },
            "refund_type": {
                "type": "string",
                "enum": ["仅退款", "退货退款"],
                "description": "退款类型"
            }
        },
        "required": [
            "order_id",
            "reason",
            "refund_type"
        ]
    }

    def __init__(self):
        self.refund_repository = RefundRepository()
        self.ticket_repository = ServiceTicketRepository()

    async def execute(
        self,
        order_id: str,
        reason: str,
        refund_type: str,
    ) -> ToolResult:

        # --------------------------------------------------------
        # 1. 幂等/防重检查：先查询该订单是否已经有退款记录
        # --------------------------------------------------------
        existing_refund = self.refund_repository.find_by_order_id(order_id)

        if existing_refund:
            refund_id = existing_refund["refund_id"]
            # 获取对应的关联工单（如果查不到则兜底为 None，确保不会抛出 KeyError）
            ticket_info = self.ticket_repository.get_ticket_by_related_id(refund_id)

            # 情况 A：退款类型与原因完全一致，属于重复提交
            if existing_refund.get("refund_type") == refund_type:
                return ToolResult(
                    tool_name=self.name,
                    success=True,
                    data={
                        "refund": existing_refund,
                        "ticket": ticket_info,  # 💡 保证包含 ticket 键
                        "message": f"订单 {order_id} 已提交过【{refund_type}】申请，请勿重复提交。"
                    }
                )

            # 情况 B：用户修改了退款类型或原因，更新现有的退款记录
            updated_refund = self.refund_repository.update_refund(
                refund_id=refund_id,
                reason=reason,
                refund_type=refund_type
            )

            # 同时更新对应工单的描述
            # (如果需要也可以在这里更新 service_tickets 表)
            
            return ToolResult(
                tool_name=self.name,
                success=True,
                data={
                    "refund": updated_refund,
                    "ticket": ticket_info,  # 💡 保证包含 ticket 键
                    "message": f"订单 {order_id} 的退款申请已更新为【{refund_type}】并重新提交审核。"
                }
            )

        # --------------------------------------------------------
        # 💡 正常创建逻辑（首次提交退款）
        # --------------------------------------------------------
        refund_id = "refund_" + uuid.uuid4().hex[:8]

        # 1. 创建退款申请
        refund_result = self.refund_repository.create_refund(
            refund_id=refund_id,
            order_id=order_id,
            reason=reason,
            refund_type=refund_type,
        )

        # 2. 创建人工审核工单
        ticket_id = "ticket_" + uuid.uuid4().hex[:8]
        ticket_result = self.ticket_repository.create_ticket(
            ticket_id=ticket_id,
            ticket_type="退款审核",
            related_id=refund_id,
            order_id=order_id,
        )

        return ToolResult(
            tool_name=self.name,
            success=True,
            data={
                "refund": refund_result,
                "ticket": ticket_result,
                "message": "退款申请已提交人工审核"
            }
        )