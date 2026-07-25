import uuid
from tools.base import BaseTool
from repositories.refund_repository import RefundRepository
from repositories.service_ticket_repository import ServiceTicketRepository
from .base import BaseTool
from schemas.tool import ToolResult

class RefundTool(BaseTool):

    name = "submit_refund_request"

    description = """
    用户申请退款，如果订单状态为“退款中”，告诉用户需要正在处理，耐心等待。如果是“已完成”，告知用户转接人工。
    收集以下信息，
    refund_type：“仅退款”还是“退货退款”，
    reason：“退款原因”，
    如果没有的话需要询问用户，
    创建退款申请并生成审核工单。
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
    ):



        refund_id = (
            "refund_"
            +
            uuid.uuid4().hex[:8]
        )
        

        # 1. 创建退款申请

        refund_result = self.refund_repository.create_refund(
            refund_id=refund_id,
            order_id=order_id,
            reason=reason,
            refund_type=refund_type,
        )


        # 2. 创建人工审核工单

        ticket_id = (
            "ticket_"
            +
            uuid.uuid4().hex[:8]
        )


        ticket_result = self.ticket_repository.create_ticket(
            ticket_id=ticket_id,
            ticket_type="退款审核",
            related_id=refund_id,
            order_id=order_id,
            description=f"退款审核：{reason}",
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