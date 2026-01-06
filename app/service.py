from __future__ import annotations
from .catalog import load_catalog
from .intent import extract_intent
from .retrieval import retrieve_semantics
from .context import render_semantic_context
from .llm import generate_sql
from .validate import validate_sql, validate_tables, ensure_limit, validate_result
from .settings import settings
from .db import run_sql
from .audit import log_event

def ask(question: str) -> dict:
    catalog = load_catalog()
    intent = extract_intent(question)
    bundle = retrieve_semantics(catalog, intent)

    semantic_context = render_semantic_context(bundle)
    llm_res = generate_sql(question, semantic_context)
    raw_sql = llm_res.sql

    validate_sql(raw_sql)

    allowed_tables = {m["name"] for m in bundle["models"]}
    validate_tables(raw_sql, allowed_tables)

    safe_sql, warnings = ensure_limit(raw_sql, settings.sql_default_limit)

    cols, rows, ms = run_sql(safe_sql)
    validate_result(bundle["intent"], cols, rows)

    resp = {
        "question": question,
        "intent": bundle["intent"],
        "provider": llm_res.provider,
        "model": llm_res.model,
        "semantic_context": semantic_context,
        "sql": safe_sql,
        "warnings": warnings,
        "columns": cols,
        "rows": rows,
        "execution_ms": ms,
        "row_count": len(rows),
    }

    log_event({
        "question": question,
        "intent": bundle["intent"],
        "provider": llm_res.provider,
        "model": llm_res.model,
        "sql": safe_sql,
        "warnings": warnings,
        "execution_ms": ms,
        "row_count": len(rows),
    })

    return resp
