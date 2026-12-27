# EvalX

## EvalX 2.0 foundation

Start the Phase 2 development stack with Docker Desktop and `docker compose up --build`. Open http://localhost:3000 for the overview and http://localhost:8000/docs for the API. The health endpoint is `/api/v1/health`. PostgreSQL data persists in a Docker volume. The database password in Compose is for local development only.

The model registry, authentication and evaluations are not implemented in this foundation. The legacy source and instructions below are retained for migration reference; Streamlit is not part of the Compose runtime.

EvalX is a local, file-backed Streamlit workbench for comparing OpenAI, Claude, and Gemini models on factuality, instruction following, and basic safety signals. It deliberately uses no database, authentication, cloud deployment, or background services.

## Quick start

1. Install Python 3.11+ and run `pip install -r requirements.txt`.
2. Copy `.env.example` to `.env`; add only the provider keys you intend to use.
3. Start it with `streamlit run src/dashboard/app.py`.
4. Open **Dataset**, then **Model Evaluation** and select a provider/model.

Or, from PowerShell, install and launch in one command:

```powershell
.\run_evalx.ps1 -Install
```

## Local data

- `data/curated/`: EvalX JSONL benchmark datasets. Each line has `id`, `category`, `prompt`, `reference_answer`, and optional `requirements`.
- `data/responses/responses.csv`: generated model outputs and failures.
- `data/reports/evaluation.json`: report export written by the dashboard.
- `data/raw/source_benchmarks/`: supplied benchmark archive, retained untouched for curation.
- `configs/models.yaml`: dashboard model choices; update it when adding supported models.

## Features

- One provider-neutral `ModelClient.generate(prompt, model_name)` interface with retry and clear missing-key errors.
- Concurrent batch execution, local CSV persistence, and reproducible report exports.
- Transparent lexical grounding heuristic for hallucination, instruction checks (word limits, keywords, JSON, bullets), and bootstrap confidence intervals. An opt-in Hugging Face Vectara classifier helper is available for local experimentation; it downloads model weights and executes trusted remote model code only when explicitly called.
- Dark Streamlit dashboard with home metrics, datasets, evaluation, scoring, statistics, and exports.

## Notes and future improvements

The built-in hallucination score is a deliberately explainable baseline, not a safety guarantee. For stronger evaluation, curate the supplied HaluEval/TruthfulQA/BBQ data into the unified JSONL schema; add semantic similarity or a validated classifier, per-category rubrics, judge-model calibration, and richer counterfactual bias experiments.

## Screenshots

_Add dashboard screenshots here after running the application._
