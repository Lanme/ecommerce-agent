import asyncio

from tools.refund_tool import RefundTool


async def main():

    tool = RefundTool()


    result = await tool.execute(
        order_id="order_001",
        reason="不想要了",
        refund_type="仅退款"
    )


    print(result)



asyncio.run(main())