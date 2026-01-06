from __future__ import annotations
import json
from pathlib import Path
from datetime import datetime, timezone

def log_event(payload: dict, log_path: str = "logs/audit.jsonl") -> None:
    Path(log_path).parent.mkdir(parents=True, exist_ok=True)
    payload = dict(payload)
    payload.setdefault("ts", datetime.now(timezone.utc).isoformat())
    with open(log_path, "a", encoding="utf-8") as f:
        f.write(json.dumps(payload, ensure_ascii=False) + "\n")
