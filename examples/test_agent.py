import asyncio

from agent.agent import Agent
from agent.session import ChatSession

from tools.registry import ToolRegistry
from tools.time_tool import GetCurrentTimeTool

from llm.factory import create_llm


async def main():

    registry = ToolRegistry()

    registry.register(
        GetCurrentTimeTool()
    )


    llm = create_llm()


    agent = Agent(
        llm=llm,
        tool_registry=registry,
        system_prompt="你是一个电商客服助手",
    )


    session = ChatSession()


    result = await agent.chat(
        session,
        "现在几点？"
    )


    print(result)



if __name__ == "__main__":
    asyncio.run(main())