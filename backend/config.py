"""Конфигурация приложения archi-norm-ai."""

from pathlib import Path

OLLAMA_MODEL = "qwen2.5:7b"
OLLAMA_BASE_URL = "http://localhost:11434"
EMBEDDING_MODEL = "intfloat/multilingual-e5-large"
CHROMA_PERSIST_DIR = "./data/chroma_db"
CHROMA_COLLECTION = "normative_chunks"
TOP_K = 5
CHUNK_SIZE = 500
CHUNK_OVERLAP = 50
RAW_DATA_DIR = Path("./data/raw")
PROCESSED_DATA_DIR = Path("./data/processed")
