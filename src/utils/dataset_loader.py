"""Safe JSONL benchmark loading and validation."""
from pathlib import Path
from src.utils.schemas import PromptRecord

def load_jsonl(path: Path) -> list[PromptRecord]:
    """Parse a benchmark JSONL file into validated prompt records."""
    records: list[PromptRecord] = []
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        if line.strip():
            try:
                records.append(PromptRecord.model_validate_json(line))
            except Exception as error:
                raise ValueError(f"Invalid JSONL at line {number}: {error}") from error
    if not records:
        raise ValueError("Dataset has no prompt records.")
    return records
