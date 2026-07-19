"""Shared, validated benchmark schemas."""
from typing import Any
from pydantic import BaseModel, Field

class PromptRecord(BaseModel):
    id: str
    category: str
    prompt: str
    reference_answer: str
    requirements: dict[str, Any] = Field(default_factory=dict)
