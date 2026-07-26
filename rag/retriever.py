"""Hybrid retrieval: BM25 + vector similarity with Reciprocal Rank Fusion."""

from __future__ import annotations

from collections import defaultdict
from typing import Any

import jieba
from langchain_community.retrievers import BM25Retriever
from langchain_core.documents import Document
from loguru import logger

from rag.ingest import load_bm25_corpus, load_vectorstore
from rag.settings import RETRIEVER_CANDIDATES, RRF_K, TOP_K


def _chinese_preprocess(text: str) -> list[str]:
    """Tokenize Chinese text for BM25."""
    return [token.strip() for token in jieba.lcut_for_search(text) if token.strip()]


def _doc_key(doc: Document) -> str:
    """Stable identity for RRF across retrievers."""
    source = str(doc.metadata.get("source", ""))
    page = str(doc.metadata.get("page", ""))
    chunk_id = str(doc.metadata.get("chunk_id", ""))
    return f"{source}::{page}::{chunk_id}::{hash(doc.page_content)}"


def reciprocal_rank_fusion(
    ranked_lists: list[list[Document]],
    *,
    rrf_k: int = RRF_K,
    top_n: int = TOP_K,
) -> list[Document]:
    """Merge multiple ranked lists with Reciprocal Rank Fusion."""
    scores: dict[str, float] = defaultdict(float)
    doc_map: dict[str, Document] = {}

    for ranked in ranked_lists:
        for rank, doc in enumerate(ranked):
            key = _doc_key(doc)
            scores[key] += 1.0 / (rrf_k + rank + 1)
            doc_map[key] = doc

    ordered = sorted(scores.items(), key=lambda item: item[1], reverse=True)
    fused: list[Document] = []
    for key, score in ordered[:top_n]:
        doc = doc_map[key]
        metadata = dict(doc.metadata)
        metadata["rrf_score"] = score
        fused.append(
            Document(page_content=doc.page_content, metadata=metadata)
        )
    return fused


class HybridRetriever:
    """BM25 + dense vector retriever fused by RRF."""

    def __init__(self) -> None:
        self._documents = load_bm25_corpus()
        self._vectorstore = load_vectorstore()

        self._bm25 = BM25Retriever.from_documents(
            self._documents,
            preprocess_func=_chinese_preprocess,
        )
        self._bm25.k = RETRIEVER_CANDIDATES

        self._vector_retriever = self._vectorstore.as_retriever(
            search_kwargs={"k": RETRIEVER_CANDIDATES}
        )
        logger.info(
            "HybridRetriever ready: {} chunks, candidates={}, top_k={}",
            len(self._documents),
            RETRIEVER_CANDIDATES,
            TOP_K,
        )

    def retrieve(
        self,
        query: str,
        *,
        top_k: int = TOP_K,
    ) -> list[Document]:
        """Retrieve top_k chunks via BM25 + vector + RRF."""
        bm25_docs = self._bm25.invoke(query)
        vector_docs = self._vector_retriever.invoke(query)
        fused = reciprocal_rank_fusion(
            [bm25_docs, vector_docs],
            top_n=top_k,
        )
        logger.debug(
            "Retrieve query={!r}: bm25={}, vector={}, fused={}",
            query,
            len(bm25_docs),
            len(vector_docs),
            len(fused),
        )
        return fused


def documents_to_sources(documents: list[Document]) -> list[dict[str, Any]]:
    """Convert retrieved documents into serializable source payloads."""
    sources: list[dict[str, Any]] = []
    for index, doc in enumerate(documents, start=1):
        page = doc.metadata.get("page")
        # PyPDFLoader page is 0-based
        page_display = (
            int(page) + 1
            if page is not None and str(page).isdigit()
            else page
        )
        sources.append(
            {
                "rank": index,
                "source": doc.metadata.get("source"),
                "page": page_display,
                "chunk_id": doc.metadata.get("chunk_id"),
                "rrf_score": doc.metadata.get("rrf_score"),
                "content": doc.page_content,
            }
        )
    return sources
