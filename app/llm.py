from __future__ import annotations
from dataclasses import dataclass
from .settings import settings

SYSTEM_PROMPT = """You are a senior data analyst.
Return exactly ONE Postgres SELECT query and nothing else.

Rules:
- Output SQL only. No markdown. No explanation.
- No semicolons. No multiple statements.
- Use ONLY the provided models and joins from the semantic context.
- Do NOT access PII (no selecting user email).
- Always include a LIMIT unless the semantic context already specifies one.
"""

@dataclass
class LLMResult:
    sql: str
    provider: str
    model: str | None = None

def build_messages(question: str, semantic_context: str) -> list[dict]:
    return [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "system", "content": semantic_context},
        {"role": "user", "content": question},
    ]

def generate_sql(question: str, semantic_context: str) -> LLMResult:
    provider = settings.llm_provider.lower().strip()
    if provider == "mock":
        return _mock_generate(question)
    if provider == "openai":
        return _openai_generate(question, semantic_context)
    raise ValueError(f"Unknown LLM_PROVIDER: {settings.llm_provider}")

def _mock_generate(question: str) -> LLMResult:
    q = question.lower()
    # deterministic templates (safe, consistent)
    if "click rate" in q or "click_rate" in q:
        sql = """SELECT
  c.name AS campaign_name,
  (SUM(f.clicks)::float / NULLIF(SUM(f.sends), 0)) AS click_rate
FROM fct_campaign_daily f
LEFT JOIN dim_campaign c ON c.campaign_id = f.campaign_id
WHERE f.day >= CURRENT_DATE - INTERVAL '30 days'
GROUP BY 1
HAVING SUM(f.sends) > 0
ORDER BY click_rate DESC
LIMIT 5"""
    elif "open rate" in q or "open_rate" in q:
        sql = """SELECT
  c.name AS campaign_name,
  (SUM(f.opens)::float / NULLIF(SUM(f.sends), 0)) AS open_rate
FROM fct_campaign_daily f
LEFT JOIN dim_campaign c ON c.campaign_id = f.campaign_id
WHERE f.day >= CURRENT_DATE - INTERVAL '30 days'
GROUP BY 1
HAVING SUM(f.sends) > 0
ORDER BY open_rate DESC
LIMIT 5"""
    elif "daily" in q or "trend" in q:
        sql = """SELECT
  f.day,
  SUM(f.clicks) AS clicks
FROM fct_campaign_daily f
WHERE f.day >= CURRENT_DATE - INTERVAL '30 days'
GROUP BY 1
ORDER BY 1
LIMIT 2000"""
    else:
        sql = """SELECT
  c.name AS campaign_name,
  SUM(f.clicks) AS clicks
FROM fct_campaign_daily f
LEFT JOIN dim_campaign c ON c.campaign_id = f.campaign_id
WHERE f.day >= CURRENT_DATE - INTERVAL '30 days'
GROUP BY 1
ORDER BY clicks DESC
LIMIT 10"""
    return LLMResult(sql=sql.strip(), provider="mock")

def _openai_generate(question: str, semantic_context: str) -> LLMResult:
    from openai import OpenAI

    if not settings.openai_api_key:
        raise ValueError("OPENAI_API_KEY is missing. Set it or switch LLM_PROVIDER=mock.")

    client = OpenAI(api_key=settings.openai_api_key)
    messages = build_messages(question, semantic_context)
    resp = client.chat.completions.create(
        model=settings.openai_model,
        messages=messages,
        temperature=0,
    )
    sql = (resp.choices[0].message.content or "").strip()
    return LLMResult(sql=sql, provider="openai", model=settings.openai_model)
