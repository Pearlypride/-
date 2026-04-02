"""FastAPI-приложение для RAG по строительным нормам."""

from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, HTTPException
from loguru import logger

from backend.generation.llm import OllamaClient
from backend.generation.prompt import build_context_block, build_user_prompt
from backend.ingestion.chunker import NormChunker
from backend.ingestion.embedder import EmbeddingIndexer
from backend.ingestion.parser import DocumentParser
from backend.models.schemas import AskRequest, AskResponse, HealthResponse, IngestRequest, IngestResponse
from backend.retrieval.reranker import SimpleReranker
from backend.retrieval.search import VectorSearcher

app = FastAPI(title="Archi Norm AI", version="0.1.0")

parser = DocumentParser()
chunker = NormChunker()
indexer = EmbeddingIndexer()
searcher = VectorSearcher(indexer=indexer)
reranker = SimpleReranker()
ollama = OllamaClient()


@app.get("/api/health", response_model=HealthResponse)
async def health() -> HealthResponse:
    """Проверка статуса инфраструктурных сервисов."""
    ollama_ok = await ollama.health()
    try:
        indexer.collection.count()
        chroma_ok = True
    except Exception as exc:  # noqa: BLE001
        chroma_ok = False
        logger.warning("Chroma недоступна: {}", exc)

    status = "ok" if ollama_ok and chroma_ok else "degraded"
    return HealthResponse(status=status, ollama_ok=ollama_ok, chroma_ok=chroma_ok)


@app.post("/api/ingest", response_model=IngestResponse)
async def ingest(payload: IngestRequest) -> IngestResponse:
    """Индексирует документ из локального пути."""
    path = Path(payload.path)
    if not path.exists():
        raise HTTPException(status_code=404, detail="Файл не найден")

    records = parser.parse(path)
    chunks = chunker.chunk(records)
    count = indexer.add_chunks(chunks)
    return IngestResponse(document_name=path.stem, chunks_added=count)


@app.get("/api/documents")
async def documents() -> list[dict[str, int | str]]:
    """Возвращает список загруженных документов."""
    docs = indexer.list_documents()
    return [d.model_dump() for d in docs]


@app.post("/api/ask", response_model=AskResponse)
async def ask(payload: AskRequest) -> AskResponse:
    """Основной RAG-эндпоинт: вопрос -> поиск -> генерация ответа."""
    citations = searcher.search(payload.question, payload.top_k)
    citations = reranker.rerank(payload.question, citations)

    if not citations:
        return AskResponse(answer="В предоставленных документах информация не найдена", citations=[])

    context = build_context_block([c.model_dump() for c in citations])
    user_prompt = build_user_prompt(context=context, question=payload.question)
    answer = await ollama.generate(user_prompt)

    if not answer:
        answer = "В предоставленных документах информация не найдена"

    return AskResponse(answer=answer, citations=citations)
