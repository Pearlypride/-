# archi-norm-ai (backend + frontend prototype)

Локальный RAG-прототип для вопрос-ответ по строительным нормам РК.

## 1) Backend

```bash
pip install -r requirements.txt
python scripts/ingest.py data/raw/<your_normative_doc>.pdf
uvicorn backend.main:app --reload
```

### Backend API

- `POST /api/ingest` — индексировать документ (`{"path": "data/raw/file.pdf"}`)
- `GET /api/documents` — список документов в ChromaDB
- `POST /api/ask` — вопрос к базе (`{"question": "..."}`)
- `GET /api/health` — статус Ollama/Chroma

## 2) Frontend (React + Vite)

```bash
cd frontend
npm install
npm run dev
```

По умолчанию Vite проксирует `/api/*` на `http://localhost:8000`.

## Переменные и настройки

См. `backend/config.py`.
