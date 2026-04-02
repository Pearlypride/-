"""Семантический поиск по нормативной базе."""

from __future__ import annotations

from loguru import logger

from backend.config import TOP_K
from backend.ingestion.embedder import EmbeddingIndexer
from backend.models.schemas import Citation


class VectorSearcher:
    """Поиск релевантных чанков в ChromaDB."""

    def __init__(self, indexer: EmbeddingIndexer) -> None:
        self.indexer = indexer

    def search(self, question: str, top_k: int | None = None) -> list[Citation]:
        """Возвращает top-k релевантных фрагментов как цитаты."""
        k = top_k or TOP_K
        query_embedding = self.indexer.model.encode([question], normalize_embeddings=True).tolist()[0]
        result = self.indexer.collection.query(query_embeddings=[query_embedding], n_results=k)

        docs = result.get("documents", [[]])[0]
        metas = result.get("metadatas", [[]])[0]

        citations = [
            Citation(
                document_name=meta.get("document_name", "Неизвестный документ"),
                clause=meta.get("clause") or None,
                section=meta.get("section") or None,
                page=meta.get("page") if meta.get("page", -1) != -1 else None,
                text=doc,
            )
            for doc, meta in zip(docs, metas, strict=False)
        ]
        logger.info("Поиск завершён. Найдено: {}", len(citations))
        return citations
