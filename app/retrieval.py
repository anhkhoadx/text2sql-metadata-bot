from __future__ import annotations
from .catalog import Catalog

def find_metric(catalog: Catalog, name: str) -> dict:
    for m in catalog.metrics:
        if m["name"] == name:
            return m
    raise ValueError(f"Unknown metric: {name}")

def find_model(catalog: Catalog, name: str) -> dict:
    for m in catalog.models:
        if m["name"] == name:
            return m
    raise ValueError(f"Unknown model: {name}")

def find_joins_for_source(catalog: Catalog, source_model: str) -> list[dict]:
    return [j for j in catalog.joins if j["left"] == source_model]

def retrieve_semantics(catalog: Catalog, intent: dict) -> dict:
    if "metric" not in intent:
        intent = {**intent, "metric": "clicks"}

    metric = find_metric(catalog, intent["metric"])
    fact_name = metric["source_model"]
    fact_model = find_model(catalog, fact_name)
    joins = find_joins_for_source(catalog, fact_name)

    models = [fact_model]
    if intent.get("entity") == "campaign":
        try:
            models.append(find_model(catalog, "dim_campaign"))
        except Exception:
            pass

    return {
        "intent": intent,
        "metric": metric,
        "fact_model": fact_model,
        "models": models,
        "joins": joins,
    }
