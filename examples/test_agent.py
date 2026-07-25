import asyncio

from agent.agent import Agent
from agent.session import ChatSession

from tools.registry import ToolRegistry
from tools.time_tool import GetCurrentTimeTool

from llm.factory import create_llm
from tools.order_tool import OrderTool
from tools.logistic_tool import LogisticTool
from tools.refund_tool import RefundTool

async def main():

    registry = ToolRegistry()

    registry.register(
        GetCurrentTimeTool()
    )
    registry.register(
        OrderTool()
    )
    registry.register(
        LogisticTool()
    )
    registry.register(
        RefundTool()
    )
    

    llm = create_llm()


    agent = Agent(
        llm=llm,
        tool_registry=registry,
        system_prompt="""
你是一个专业且礼貌的电商客服助手。

【业务处理 SOP】
1. **退款查询**：
   - 若订单状态为“退款中”：告知用户正在处理，请耐心等待。
   - 若订单状态为“已完成”：告知用户该订单已完成，如需特殊处理将为其转接人工客服。
   - 申请退款时，请优先从用户输入中提取已有信息:退款原因，仅退款or退货退款，只有当某个必要信息缺失时，才向用户追问。
2. **物流拦截**：
   - 当用户要求“物流拦截”或“途中退货”时，引导或协助其提交退款申请，退款类型(`refund_type`)设为“退货退款”。
【工具使用原则】
- 在回答有关订单、物流、退款状态的问题前，必须先调用对应的工具查询最新数据，不得凭空猜测。
"""
    )


    session = ChatSession()


    while True:

        user_input = input(
            "\n用户:"
        )
        user_input = user_input.encode("utf-8","ignore").decode("utf-8")

        if user_input == "exit":
            break


        result = await agent.chat(
            session,
            user_input
        )


        print(
            "\nAgent:",
            result
        )



if __name__ == "__main__":
    asyncio.run(main())