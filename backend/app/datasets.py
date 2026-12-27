"""Validation for user-provided reference-answer datasets."""

import csv
import io
import json

from pydantic import BaseModel, ConfigDict, Field, ValidationError

MAX_DATASET_BYTES = 5 * 1024 * 1024
MAX_DATASET_ROWS = 10000


class DatasetSample(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    id: str = Field(min_length=1, max_length=200)
    prompt: str = Field(min_length=1, max_length=20000)
    reference_answer: str = Field(min_length=1, max_length=20000)
    category: str = Field(default="custom", min_length=1, max_length=200)


def parse_dataset(content: bytes, format: str) -> list[DatasetSample]:
    if len(content) > MAX_DATASET_BYTES:
        raise ValueError("Dataset exceeds the size limit")
    try:
        text = content.decode("utf-8-sig")
    except UnicodeDecodeError as error:
        raise ValueError("Dataset must be UTF-8") from error
    if format == "jsonl":
        def records():
            for line in text.splitlines():
                if line.strip():
                    yield json.loads(line)
    elif format == "csv":
        def records():
            reader = csv.DictReader(io.StringIO(text, newline=""))
            if not reader.fieldnames or len(reader.fieldnames) != len(set(reader.fieldnames)):
                raise ValueError("CSV headers must be present and unique")
            yield from reader
    else:
        raise ValueError("Supported formats are csv and jsonl")
    samples = []
    seen = set()
    try:
        for record in records():
            if len(samples) >= MAX_DATASET_ROWS:
                raise ValueError("Dataset exceeds the row limit")
            sample = DatasetSample.model_validate(record)
            if sample.id in seen:
                raise ValueError("Dataset sample IDs must be unique")
            seen.add(sample.id)
            samples.append(sample)
    except (json.JSONDecodeError, ValidationError, csv.Error) as error:
        raise ValueError("Dataset contains an invalid sample") from error
    if not samples:
        raise ValueError("Dataset must contain at least one sample")
    return samples
