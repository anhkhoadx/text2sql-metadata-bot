# Text-to-SQL Metadata Bot (Mock + OpenAI)

A **metadata-driven** Text-to-SQL system:
- Generates **semantic context dynamically** from YAML metadata (models/metrics/joins)
- Two modes:
  - `mock` (no API key, deterministic)
  - `openai` (real LLM SQL generation)
- Guardrails: SELECT-only, forbidden keywords, **table allowlist derived from metadata retrieval**
- Execution constraints: statement timeout + default LIMIT
- Result validation + JSONL audit logs

## 1) Start Postgres + seed demo data
```bash
docker compose up -d
docker compose ps
```

If port 5432 is already in use, change `docker-compose.yml` to `5433:5432` and set `DB_PORT=5433` in `.env`.

## 2) Create `.env`
```bash
cp .env.example .env
```

## 3) Install and run CLI
```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .
python -m app.cli "top 5 campaigns by click rate last 30 days" --context
```

## Run the API
```bash
uvicorn app.main:app --reload --port 8000
```

Then:
```bash
curl -X POST http://127.0.0.1:8000/ask \
  -H 'Content-Type: application/json' \
  -d '{"question":"top 5 campaigns by click rate last 30 days"}'
```

## Switch to real OpenAI mode
Edit `.env`:
```env
LLM_PROVIDER=openai
OPENAI_API_KEY=YOUR_KEY
OPENAI_MODEL=gpt-4.1-mini
```

## How semantic context is generated
Pipeline:
1. Extract intent from question (`app/intent.py`)
2. Retrieve semantics from catalog (`app/retrieval.py`)
3. Render semantic context (`app/context.py`)
4. Generate SQL (mock or OpenAI) (`app/llm.py`)
5. Validate SQL + tables (`app/validate.py`)

Catalog files:
- `catalog/models.yml`
- `catalog/metrics.yml`
- `catalog/joins.yml`

## Logs
- `logs/audit.jsonl`

> Note: This repo has top-level `catalog/` and `docker/` folders. Packaging is configured to install only the `app/` package so `pip install -e .` works.

## If you see `relation "dim_campaign" does not exist`
The demo DB creates semantic `dim_*` views. If you started Postgres before updating the init scripts, re-create the container volume:
```bash
docker compose down -v
docker compose up -d
```
