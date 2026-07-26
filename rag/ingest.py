"""Build knowledge index: PDF load -> sliding-window chunk -> vector store + BM25 corpus."""

from __future__ import annotations

import json
import shutil
from pathlib import Path
from typing import Any

from langchain_chroma import Chroma
from langchain_community.document_loaders import PyPDFLoader
from langchain_core.documents import Document
from langchain_openai import OpenAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from loguru import logger

from llm.config import settings
from rag.settings import (
    BM25_DOCS_PATH,
    CHROMA_DIR,
    CHUNK_OVERLAP,
    CHUNK_SIZE,
    EMBEDDING_MODEL,
    KNOWLEDGE_DIR,
    STORE_DIR,
    openai_base_url,
)


def build_embeddings() -> OpenAIEmbeddings:
    """Create OpenAI-compatible embedding client."""
    return OpenAIEmbeddings(
        model=EMBEDDING_MODEL,
        api_key=settings.API_KEY,
        base_url=openai_base_url(),
    )


def load_pdf_documents(knowledge_dir: Path = KNOWLEDGE_DIR) -> list[Document]:
    """Load all PDF files under the knowledge directory."""
    if not knowledge_dir.exists():
        raise FileNotFoundError(f"Knowledge directory not found: {knowledge_dir}")

    pdf_files = sorted(knowledge_dir.glob("*.pdf"))
    if not pdf_files:
        raise FileNotFoundError(f"No PDF files found in: {knowledge_dir}")

    documents: list[Document] = []
    for pdf_path in pdf_files:
        logger.info("Loading PDF: {}", pdf_path.name)
        loader = PyPDFLoader(str(pdf_path))
        pages = loader.load()
        for page in pages:
            page.metadata["source"] = pdf_path.name
            page.metadata["file_path"] = str(pdf_path)
        documents.extend(pages)

    logger.info("Loaded {} PDF pages from {} files", len(documents), len(pdf_files))
    return documents


def split_documents(documents: list[Document]) -> list[Document]:
    """Split documents with a sliding window of size 600."""
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        separators=["\n\n", "\n", "。", "！", "？", "；", " ", ""],
    )
    chunks = splitter.split_documents(documents)
    for index, chunk in enumerate(chunks):
        chunk.metadata["chunk_id"] = index
    logger.info(
        "Split into {} chunks (size={}, overlap={})",
        len(chunks),
        CHUNK_SIZE,
        CHUNK_OVERLAP,
    )
    return chunks


def _serialize_documents(documents: list[Document]) -> list[dict[str, Any]]:
    return [
        {
            "page_content": doc.page_content,
            "metadata": dict(doc.metadata),
        }
        for doc in documents
    ]


def _deserialize_documents(payload: list[dict[str, Any]]) -> list[Document]:
    return [
        Document(
            page_content=item["page_content"],
            metadata=item.get("metadata") or {},
        )
        for item in payload
    ]


def save_bm25_corpus(documents: list[Document], path: Path = BM25_DOCS_PATH) -> None:
    """Persist chunk corpus used by BM25 retriever."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(_serialize_documents(documents), ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def load_bm25_corpus(path: Path = BM25_DOCS_PATH) -> list[Document]:
    """Load BM25 corpus from disk."""
    if not path.exists():
        raise FileNotFoundError(
            f"BM25 corpus not found: {path}. Run rag.ingest first."
        )
    payload = json.loads(path.read_text(encoding="utf-8"))
    return _deserialize_documents(payload)


def build_vectorstore(
    documents: list[Document],
    persist_directory: Path = CHROMA_DIR,
) -> Chroma:
    """Create and persist Chroma vector store from chunks."""
    if persist_directory.exists():
        shutil.rmtree(persist_directory)
    persist_directory.mkdir(parents=True, exist_ok=True)

    embeddings = build_embeddings()
    vectorstore = Chroma.from_documents(
        documents=documents,
        embedding=embeddings,
        persist_directory=str(persist_directory),
        collection_name="ecommerce_knowledge",
    )
    logger.info("Vector store persisted at {}", persist_directory)
    return vectorstore


def load_vectorstore(persist_directory: Path = CHROMA_DIR) -> Chroma:
    """Load an existing Chroma vector store."""
    if not persist_directory.exists():
        raise FileNotFoundError(
            f"Vector store not found: {persist_directory}. Run rag.ingest first."
        )
    embeddings = build_embeddings()
    return Chroma(
        embedding_function=embeddings,
        persist_directory=str(persist_directory),
        collection_name="ecommerce_knowledge",
    )


def ingest(knowledge_dir: Path = KNOWLEDGE_DIR) -> dict[str, int]:
    """Run full indexing pipeline and return basic stats."""
    STORE_DIR.mkdir(parents=True, exist_ok=True)
    pages = load_pdf_documents(knowledge_dir)
    chunks = split_documents(pages)
    build_vectorstore(chunks)
    save_bm25_corpus(chunks)
    return {
        "pages": len(pages),
        "chunks": len(chunks),
    }


if __name__ == "__main__":
    stats = ingest()
    logger.info("Ingest done: {}", stats)
