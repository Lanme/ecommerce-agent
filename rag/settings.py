"""RAG configuration and paths."""

from __future__ import annotations

from pathlib import Path

from llm.config import settings


RAG_DIR: Path = Path(__file__).resolve().parent
KNOWLEDGE_DIR: Path = RAG_DIR / "Knowledge"
STORE_DIR: Path = RAG_DIR / "store"
CHROMA_DIR: Path = STORE_DIR / "chroma"
BM25_DOCS_PATH: Path = STORE_DIR / "bm25_docs.json"

# 滑动窗口切块
CHUNK_SIZE: int = 600
CHUNK_OVERLAP: int = 120

# 召回
RETRIEVER_CANDIDATES: int = 10
TOP_K: int = 5
RRF_K: int = 60

# Embedding（复用项目 OpenAI Compatible 配置）
EMBEDDING_MODEL: str = settings.EMBEDDING_MODEL


def openai_base_url() -> str | None:
    """Normalize API base URL from settings."""
    if not settings.BASE_URL:
        return None
    return str(settings.BASE_URL).strip() or None
