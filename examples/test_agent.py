import asyncio

from agent.agent import Agent
from agent.session import ChatSession

from tools.registry import ToolRegistry
from tools.time_tool import GetCurrentTimeTool

from llm.factory import create_llm
from tools.order_tool import OrderTool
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
    RefundTool()
    )
    

    llm = create_llm()


    agent = Agent(
        llm=llm,
        tool_registry=registry,
        system_prompt="""
你是一个电商客服助手。

你的职责：
1. 回答用户问题
2. 用户申请退款，申请拦截物流，必须提交人工审核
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