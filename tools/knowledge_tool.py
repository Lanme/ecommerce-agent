from typing import Any

from tools.base import BaseTool
from schemas.tool import ToolResult
from rag.qa import get_knowledge_qa


class KnowledgeTool(BaseTool):

    name = "search_knowledge"

    description = """
    检索售后知识库（产品说明书等 PDF）。
    当用户询问产品使用方法、售后政策、说明书相关内容时调用。
    返回基于知识库的回答及引用来源切块。
    """

    parameters = {
        "type": "object",
        "properties": {
            "query": {
                "type": "string",
                "description": "用户的知识库检索问题",
            }
        },
        "required": ["query"],
    }

    async def execute(
        self,
        query: str,
        **kwargs: Any,
    ) -> ToolResult:

        if not query or not str(query).strip():
            return ToolResult(
                success=False,
                tool_name=self.name,
                error="缺少 query",
            )

        try:
            qa = get_knowledge_qa()
            result = await qa.ask(str(query).strip())
        except FileNotFoundError as exc:
            return ToolResult(
                success=False,
                tool_name=self.name,
                error=f"知识库尚未构建，请先运行: python -m rag.ingest ({exc})",
            )
        except Exception as exc:
            return ToolResult(
                success=False,
                tool_name=self.name,
                error=f"知识库检索失败: {exc}",
            )

        return ToolResult(
            success=True,
            tool_name=self.name,
            data=result,
        )
