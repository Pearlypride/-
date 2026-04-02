"""CLI-скрипт индексации нормативных документов в ChromaDB."""

from __future__ import annotations

import argparse
from pathlib import Path

from loguru import logger

from backend.ingestion.chunker import NormChunker
from backend.ingestion.embedder import EmbeddingIndexer
from backend.ingestion.parser import DocumentParser


def run(path: Path) -> None:
    """Запускает полный ingestion pipeline для одного файла."""
    parser = DocumentParser()
    chunker = NormChunker()
    indexer = EmbeddingIndexer()

    records = parser.parse(path)
    chunks = chunker.chunk(records)
    added = indexer.add_chunks(chunks)
    logger.info("Индексация завершена: {} -> {} чанков", path.name, added)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description="Индексация PDF/DOCX нормативов")
    cli.add_argument("path", type=Path, help="Путь к PDF/DOCX")
    args = cli.parse_args()
    run(args.path)
