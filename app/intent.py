from __future__ import annotations
import re

_METRIC_ALIASES = {
    "click rate": "click_rate",
    "click_rate": "click_rate",
    "open rate": "open_rate",
    "open_rate": "open_rate",
    "clicks": "clicks",
    "sends": "sends",
}

def extract_intent(question: str) -> dict:
    q = question.lower().strip()
    intent: dict = {}

    for k, v in _METRIC_ALIASES.items():
        if k in q:
            intent["metric"] = v
            break

    if "campaign" in q or "campaigns" in q:
        intent["entity"] = "campaign"

    m = re.search(r"\btop\s+(\d+)\b", q)
    if m:
        intent["limit"] = int(m.group(1))

    m = re.search(r"\blast\s+(\d+)\s+days\b", q)
    if m:
        intent["time_window_days"] = int(m.group(1))
    elif "last 30 days" in q:
        intent["time_window_days"] = 30
    elif "last 7 days" in q:
        intent["time_window_days"] = 7
    elif "last 90 days" in q:
        intent["time_window_days"] = 90

    if "by country" in q:
        intent["breakdown"] = "country"
    elif "daily" in q or "trend" in q:
        intent["breakdown"] = "day"

    return intent
