"""RAG QA: retrieve top chunks, ask LLM, return answer with sources."""

from __future__ import annotations

from typing import Any

from langchain_core.documents import Document
from loguru import logger

from llm.factory import create_llm
from rag.retriever import HybridRetriever, documents_to_sources
from rag.settings import TOP_K
from schemas.message import Message, Role


SYSTEM_PROMPT = """你是电商售后知识库助手。
请严格依据给定的参考资料回答用户问题。
如果资料不足以回答，请明确说明“根据现有知识库无法确定”，不要编造。
回答时使用简洁中文。"""


def _format_context(documents: list[Document]) -> str:
    blocks: list[str] = []
    for index, doc in enumerate(documents, start=1):
        source = doc.metadata.get("source", "unknown")
        page = doc.metadata.get("page")
        page_display = (
            int(page) + 1
            if page is not None and str(page).isdigit()
            else page
        )
        blocks.append(
            f"[资料{index}] 来源={source} 页码={page_display}\n{doc.page_content}"
        )
    return "\n\n".join(blocks)


class KnowledgeQA:
    """End-to-end RAG question answering."""

    def __init__(self) -> None:
        self._retriever = HybridRetriever()
        self._llm = create_llm()

    async def ask(
        self,
        question: str,
        *,
        top_k: int = TOP_K,
    ) -> dict[str, Any]:
        """Retrieve evidence and generate an answer with source chunks."""
        documents = self._retriever.retrieve(question, top_k=top_k)
        sources = documents_to_sources(documents)

        if not documents:
            return {
                "answer": "知识库中未检索到相关内容。",
                "sources": [],
            }

        context = _format_context(documents)
        user_prompt = (
            f"用户问题：{question}\n\n"
            f"参考资料：\n{context}\n\n"
            "请基于以上资料作答，并在回答末尾用简短列表注明引用了哪些资料编号。"
        )

        response = await self._llm.chat(
            [
                Message(role=Role.SYSTEM, content=SYSTEM_PROMPT),
                Message(role=Role.USER, content=user_prompt),
            ]
        )

        answer = response.content or ""
        logger.info("RAG answered question={!r} with {} sources", question, len(sources))
        return {
            "answer": answer,
            "sources": sources,
        }


_qa_singleton: KnowledgeQA | None = None


def get_knowledge_qa() -> KnowledgeQA:
    """Lazy singleton for tool / demo reuse."""
    global _qa_singleton
    if _qa_singleton is None:
        _qa_singleton = KnowledgeQA()
    return _qa_singleton
