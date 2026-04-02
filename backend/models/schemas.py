"""Pydantic-схемы API и доменные модели."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class ClauseRecord(BaseModel):
    """Извлечённый пункт нормативного документа."""

    text: str
    document_name: str
    section: str | None = None
    clause: str | None = None
    page: int | None = None
    source_path: str


class ChunkRecord(BaseModel):
    """Чанк для индексации в векторной базе."""

    id: str
    text: str
    document_name: str
    section: str | None = None
    clause: str | None = None
    page: int | None = None
    source_path: str


class AskRequest(BaseModel):
    """Запрос архитектора к ассистенту."""

    question: str = Field(min_length=3)
    top_k: int | None = Field(default=None, ge=1, le=20)


class Citation(BaseModel):
    """Ссылка на норму в ответе."""

    document_name: str
    clause: str | None = None
    section: str | None = None
    page: int | None = None
    text: str


class AskResponse(BaseModel):
    """Ответ ассистента."""

    answer: str
    citations: list[Citation]


class IngestRequest(BaseModel):
    """Запрос на индексацию документа из файловой системы."""

    path: str


class IngestResponse(BaseModel):
    """Результат индексации."""

    document_name: str
    chunks_added: int


class DocumentInfo(BaseModel):
    """Информация о загруженном документе."""

    document_name: str
    chunks_count: int


class HealthResponse(BaseModel):
    """Статус зависимостей API."""

    status: str
    ollama_ok: bool
    chroma_ok: bool
    details: dict[str, Any] = Field(default_factory=dict)
