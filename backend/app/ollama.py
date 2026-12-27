"""Ollama client for an administrator-configured endpoint."""

import time
from urllib.parse import urlsplit

import httpx


class OllamaClient:
    def __init__(self, base_url: str, timeout: float = 60):
        parts = urlsplit(base_url)
        if parts.scheme not in {"http", "https"} or not parts.hostname or parts.username or parts.password or parts.query or parts.fragment:
            raise ValueError("Invalid Ollama endpoint")
        if timeout <= 0:
            raise ValueError("Timeout must be positive")
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    async def discover(self) -> list[str]:
        async with httpx.AsyncClient(timeout=self.timeout, follow_redirects=False, trust_env=False) as client:
            response = await client.get(f"{self.base_url}/api/tags")
            response.raise_for_status()
            return [model["name"] for model in response.json()["models"]]

    async def generate(self, model: str, prompt: str) -> dict:
        if not model.strip() or not prompt.strip():
            raise ValueError("Model and prompt are required")
        started = time.monotonic()
        async with httpx.AsyncClient(timeout=self.timeout, follow_redirects=False, trust_env=False) as client:
            response = await client.post(f"{self.base_url}/api/generate", json={"model": model, "prompt": prompt, "stream": False})
            response.raise_for_status()
            result = response.json()
        return {"model": model, "response": result["response"], "latency_seconds": time.monotonic() - started, "input_tokens": result.get("prompt_eval_count"), "output_tokens": result.get("eval_count"), "raw": result}
