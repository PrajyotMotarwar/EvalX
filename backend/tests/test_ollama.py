import asyncio
from unittest.mock import patch

import httpx
import pytest

from app.ollama import OllamaClient


def test_generate_uses_requested_model_and_reports_actual_usage():
    def handler(request):
        assert b'"model":"local-model"' in request.content
        return httpx.Response(200, json={"response": "answer", "eval_count": 3})

    real_client = httpx.AsyncClient
    with patch("app.ollama.httpx.AsyncClient", side_effect=lambda **kwargs: real_client(transport=httpx.MockTransport(handler), **kwargs)):
        result = asyncio.run(OllamaClient("http://localhost:11434").generate("local-model", "question"))
    assert result["model"] == "local-model"
    assert result["input_tokens"] is None
    assert result["output_tokens"] == 3


def test_invalid_endpoint_and_empty_model_are_rejected():
    with pytest.raises(ValueError):
        OllamaClient("http://user:password@localhost")
    with pytest.raises(ValueError):
        asyncio.run(OllamaClient("http://localhost:11434").generate("", "question"))
