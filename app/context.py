from __future__ import annotations

def render_semantic_context(bundle: dict) -> str:
    intent = bundle["intent"]
    metric = bundle["metric"]
    models = bundle["models"]
    joins = bundle["joins"]

    lines: list[str] = []
    lines.append("AVAILABLE MODELS (use only these):")
    for m in models:
        cols = _suggest_columns(m["name"])
        grain = ", ".join(m.get("grain", []))
        lines.append(f"- {m['name']}{cols} | grain: {grain} | pii: {m.get('pii', False)}")

    lines.append("\nMETRIC DEFINITIONS:")
    lines.append(f"- {metric['name']} = {metric['definition']} (source: {metric['source_model']})")

    lines.append("\nALLOWED JOINS:")
    if joins:
        for j in joins:
            on_key = _join_key(j)
            lines.append(
                f"- {j['left']} {j['type'].upper()} JOIN {j['right']} "
                f"ON {j['left']}.{on_key} = {j['right']}.{on_key}"
            )
    else:
        lines.append("- (no joins provided)")

    lines.append("\nCONSTRAINTS:")
    tw = intent.get("time_window_days")
    if tw:
        lines.append(f"- time window: last {tw} days (use CURRENT_DATE for day-based tables)")
    lim = intent.get("limit")
    if lim:
        lines.append(f"- limit: {lim}")

    lines.append("\nGOVERNANCE:")
    lines.append("- Do NOT select user email or any PII.")
    lines.append("- Prefer aggregated fact tables over raw events when available.")
    return "\n".join(lines)

def _join_key(j: dict) -> str:
    # PyYAML (YAML 1.1) can parse unquoted 'on' as boolean True.
    return j.get("on") or j.get(True) or j.get("join_key") or "id"

def _suggest_columns(model_name: str) -> str:
    if model_name == "fct_campaign_daily":
        return "(campaign_id, day, sends, opens, clicks)"
    if model_name == "dim_campaign":
        return "(campaign_id, name)"
    if model_name == "dim_user":
        return "(user_id, email, country)"
    return "()"
