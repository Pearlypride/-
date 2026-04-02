"""Логическая разбивка пунктов норм на чанки для RAG."""

from __future__ import annotations

import hashlib
from collections import defaultdict

from backend.config import CHUNK_OVERLAP, CHUNK_SIZE
from backend.models.schemas import ChunkRecord, ClauseRecord


class NormChunker:
    """Группирует строки по пунктам и ограничивает размер чанка."""

    def __init__(self, target_tokens: int = CHUNK_SIZE, overlap_tokens: int = CHUNK_OVERLAP) -> None:
        self.target_tokens = target_tokens
        self.overlap_tokens = overlap_tokens

    @staticmethod
    def _estimate_tokens(text: str) -> int:
        return max(1, int(len(text.split()) * 1.2))

    def chunk(self, records: list[ClauseRecord]) -> list[ChunkRecord]:
        """Создаёт чанки на основе пунктов/подпунктов документа."""
        grouped: dict[tuple[str, str | None], list[ClauseRecord]] = defaultdict(list)
        for rec in records:
            key = (rec.document_name, rec.clause)
            grouped[key].append(rec)

        chunks: list[ChunkRecord] = []
        for (_, clause), rows in grouped.items():
            rows = sorted(rows, key=lambda r: (r.page or 0, r.text))
            text_block = "\n".join(r.text for r in rows)
            token_count = self._estimate_tokens(text_block)

            if token_count <= self.target_tokens:
                chunks.append(self._make_chunk(rows, text_block, suffix="0"))
                continue

            # Дополнительная сегментация длинных пунктов
            words = text_block.split()
            window = max(50, self.target_tokens)
            overlap = min(self.overlap_tokens, window // 2)
            step = max(1, window - overlap)

            idx = 0
            part = 0
            while idx < len(words):
                sub_text = " ".join(words[idx : idx + window])
                chunks.append(self._make_chunk(rows, sub_text, suffix=str(part)))
                idx += step
                part += 1

        return chunks

    def _make_chunk(self, rows: list[ClauseRecord], text: str, suffix: str) -> ChunkRecord:
        first = rows[0]
        content_hash = hashlib.md5(f"{first.document_name}|{first.clause}|{suffix}".encode(), usedforsecurity=False).hexdigest()
        return ChunkRecord(
            id=content_hash,
            text=text,
            document_name=first.document_name,
            section=first.section,
            clause=first.clause,
            page=first.page,
            source_path=first.source_path,
        )
