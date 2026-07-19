import asyncio, csv
from pathlib import Path
from src.generation.model_clients import ModelClient

async def run_batch(records, model_name: str, output: Path, progress=None):
    tasks = [ModelClient.generate_async(item.prompt, model_name) for item in records]
    results = await asyncio.gather(*tasks, return_exceptions=True)
    rows = []
    for index, (item, result) in enumerate(zip(records, results), 1):
        rows.append({"id":item.id,"category":item.category,"model":model_name,"prompt":item.prompt,"reference_answer":item.reference_answer,"response":"" if isinstance(result, Exception) else result,"error":str(result) if isinstance(result, Exception) else "","requirements":str(item.requirements)})
        if progress: progress(index / len(records))
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", newline="", encoding="utf-8") as f: csv.DictWriter(f, fieldnames=rows[0].keys()).writeheader(); csv.DictWriter(f, fieldnames=rows[0].keys()).writerows(rows)
    return rows
