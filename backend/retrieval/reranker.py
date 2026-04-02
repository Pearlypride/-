"""Опциональный reranker (заглушка)."""

from __future__ import annotations

from backend.models.schemas import Citation


class SimpleReranker:
    """Простейший reranker: оставляет исходный порядок."""

    def rerank(self, question: str, citations: list[Citation]) -> list[Citation]:
        """Возвращает список без изменений."""
        return citations
