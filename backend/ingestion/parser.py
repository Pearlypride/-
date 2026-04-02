"""Парсинг нормативных документов PDF/DOCX."""

from __future__ import annotations

import re
from pathlib import Path

import fitz
from docx import Document
from loguru import logger

from backend.models.schemas import ClauseRecord

CLAUSE_RE = re.compile(r"^(?:п\.?\s*)?(\d+(?:\.\d+){1,5})[\).\s-]+(.+)?")
SECTION_RE = re.compile(r"^(Раздел|Глава|Section)\s+\d+[\.:\s-]*(.*)$", re.IGNORECASE)


class DocumentParser:
    """Парсит файлы нормативов в список структурированных пунктов."""

    def parse(self, path: str | Path) -> list[ClauseRecord]:
        """Распознаёт формат документа и запускает соответствующий парсер."""
        file_path = Path(path)
        suffix = file_path.suffix.lower()

        if suffix == ".pdf":
            return self._parse_pdf(file_path)
        if suffix == ".docx":
            return self._parse_docx(file_path)

        raise ValueError(f"Неподдерживаемый формат файла: {suffix}")

    def _parse_pdf(self, path: Path) -> list[ClauseRecord]:
        """Извлекает строки и таблицы из PDF с привязкой к страницам."""
        rows: list[ClauseRecord] = []
        section: str | None = None
        document_name = path.stem

        with fitz.open(path) as doc:
            for page_number, page in enumerate(doc, start=1):
                lines: list[str] = []
                text = page.get_text("text")
                lines.extend(line.strip() for line in text.splitlines() if line.strip())

                # Простейшая обработка таблиц: собираем текст ячеек в строки
                for table in page.find_tables():
                    extracted = table.extract()
                    for row in extracted:
                        cells = [str(cell).strip() for cell in row if cell]
                        if cells:
                            lines.append(" | ".join(cells))

                for line in lines:
                    section_match = SECTION_RE.match(line)
                    if section_match:
                        tail = section_match.group(2).strip()
                        section = f"{section_match.group(1)} {tail}".strip()

                    clause_match = CLAUSE_RE.match(line)
                    clause = f"п. {clause_match.group(1)}" if clause_match else None
                    rows.append(
                        ClauseRecord(
                            text=line,
                            document_name=document_name,
                            section=section,
                            clause=clause,
                            page=page_number,
                            source_path=str(path),
                        )
                    )

        logger.info("PDF разобран: {} (строк: {})", path.name, len(rows))
        return rows

    def _parse_docx(self, path: Path) -> list[ClauseRecord]:
        """Извлекает текст, заголовки и таблицы из DOCX."""
        rows: list[ClauseRecord] = []
        section: str | None = None
        document = Document(path)
        document_name = path.stem

        for paragraph in document.paragraphs:
            text = paragraph.text.strip()
            if not text:
                continue

            section_match = SECTION_RE.match(text)
            if section_match:
                tail = section_match.group(2).strip()
                section = f"{section_match.group(1)} {tail}".strip()

            clause_match = CLAUSE_RE.match(text)
            clause = f"п. {clause_match.group(1)}" if clause_match else None
            rows.append(
                ClauseRecord(
                    text=text,
                    document_name=document_name,
                    section=section,
                    clause=clause,
                    page=None,
                    source_path=str(path),
                )
            )

        for table in document.tables:
            for row in table.rows:
                cells = [cell.text.strip() for cell in row.cells if cell.text.strip()]
                if not cells:
                    continue
                text = " | ".join(cells)
                rows.append(
                    ClauseRecord(
                        text=text,
                        document_name=document_name,
                        section=section,
                        clause=None,
                        page=None,
                        source_path=str(path),
                    )
                )

        logger.info("DOCX разобран: {} (строк: {})", path.name, len(rows))
        return rows
