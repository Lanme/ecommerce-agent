"""RAG package for knowledge-base retrieval and QA."""

from rag.ingest import ingest
from rag.qa import KnowledgeQA, get_knowledge_qa
from rag.retriever import HybridRetriever

__all__ = [
    "HybridRetriever",
    "KnowledgeQA",
    "get_knowledge_qa",
    "ingest",
]
