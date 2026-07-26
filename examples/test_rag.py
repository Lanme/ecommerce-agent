"""RAG demo: ingest (optional) -> ask -> print answer and sources."""

from __future__ import annotations

import argparse
import asyncio
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from loguru import logger

from rag.ingest import ingest
from rag.qa import KnowledgeQA
from rag.settings import BM25_DOCS_PATH, CHROMA_DIR


def _print_result(result: dict) -> None:
    print("\n===== 回答 =====")
    print(result.get("answer") or "")

    sources = result.get("sources") or []
    print("\n===== 来源切块 (Top5) =====")
    if not sources:
        print("无来源")
        return

    for item in sources:
        print("-" * 60)
        print(
            f"#{item['rank']} | 文件={item.get('source')} | "
            f"页码={item.get('page')} | chunk_id={item.get('chunk_id')} | "
            f"rrf={item.get('rrf_score')}"
        )
        print(item.get("content") or "")


async def _async_main(question: str, rebuild: bool) -> None:
    if rebuild or (not CHROMA_DIR.exists()) or (not BM25_DOCS_PATH.exists()):
        logger.info("Building knowledge index...")
        stats = ingest()
        logger.info("Index built: {}", stats)

    qa = KnowledgeQA()
    result = await qa.ask(question)
    _print_result(result)


def main() -> None:
    parser = argparse.ArgumentParser(description="售后知识库 RAG 演示")
    parser.add_argument(
        "question",
        nargs="?",
        default="耳机怎么充电？",
        help="要提问的问题",
    )
    parser.add_argument(
        "--rebuild",
        action="store_true",
        help="强制重新切块并构建向量库/BM25语料",
    )
    args = parser.parse_args()
    asyncio.run(_async_main(args.question, args.rebuild))


if __name__ == "__main__":
    main()
