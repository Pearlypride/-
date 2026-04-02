"""Клиент для локальной модели Ollama."""

from __future__ import annotations

import httpx
from loguru import logger

from backend.config import OLLAMA_BASE_URL, OLLAMA_MODEL
from backend.generation.prompt import SYSTEM_PROMPT


class OllamaClient:
    """Асинхронный клиент для генерации ответов через Ollama."""

    def __init__(self, base_url: str = OLLAMA_BASE_URL, model: str = OLLAMA_MODEL) -> None:
        self.base_url = base_url.rstrip("/")
        self.model = model

    async def generate(self, user_prompt: str) -> str:
        """Возвращает ответ модели на основе системного и пользовательского промта."""
        payload = {
            "model": self.model,
            "prompt": f"{SYSTEM_PROMPT}\n\n{user_prompt}",
            "stream": False,
        }
        async with httpx.AsyncClient(timeout=120.0) as client:
            response = await client.post(f"{self.base_url}/api/generate", json=payload)
            response.raise_for_status()
            data = response.json()
        answer = data.get("response", "").strip()
        logger.info("Ответ Ollama получен ({} символов)", len(answer))
        return answer

    async def health(self) -> bool:
        """Проверяет доступность сервиса Ollama."""
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                res = await client.get(f"{self.base_url}/api/tags")
                res.raise_for_status()
            return True
        except Exception as exc:  # noqa: BLE001
            logger.warning("Ollama недоступен: {}", exc)
            return False
