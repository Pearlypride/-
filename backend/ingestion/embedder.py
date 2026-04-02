"""Векторизация чанков и загрузка в ChromaDB."""

from __future__ import annotations

from collections import Counter

import chromadb
from chromadb.config import Settings
from loguru import logger
from sentence_transformers import SentenceTransformer

from backend.config import CHROMA_COLLECTION, CHROMA_PERSIST_DIR, EMBEDDING_MODEL
from backend.models.schemas import ChunkRecord, DocumentInfo


class EmbeddingIndexer:
    """Инкапсулирует embedding-модель и Chroma-коллекцию."""

    def __init__(self) -> None:
        self.model = SentenceTransformer(EMBEDDING_MODEL)
        self.client = chromadb.PersistentClient(path=CHROMA_PERSIST_DIR, settings=Settings(anonymized_telemetry=False))
        self.collection = self.client.get_or_create_collection(name=CHROMA_COLLECTION, metadata={"hnsw:space": "cosine"})

    def add_chunks(self, chunks: list[ChunkRecord]) -> int:
        """Добавляет чанки в ChromaDB."""
        if not chunks:
            return 0

        texts = [c.text for c in chunks]
        embeddings = self.model.encode(texts, normalize_embeddings=True).tolist()
        ids = [c.id for c in chunks]
        metadatas = [
            {
                "document_name": c.document_name,
                "section": c.section or "",
                "clause": c.clause or "",
                "page": c.page or -1,
                "source_path": c.source_path,
            }
            for c in chunks
        ]
        self.collection.upsert(ids=ids, documents=texts, embeddings=embeddings, metadatas=metadatas)
        logger.info("В ChromaDB добавлено чанков: {}", len(chunks))
        return len(chunks)

    def list_documents(self) -> list[DocumentInfo]:
        """Возвращает список документов и число чанков."""
        payload = self.collection.get(include=["metadatas"])
        names = [m.get("document_name", "unknown") for m in payload.get("metadatas", [])]
        counts = Counter(names)
        return [DocumentInfo(document_name=name, chunks_count=cnt) for name, cnt in sorted(counts.items())]
