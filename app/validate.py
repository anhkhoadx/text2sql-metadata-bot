from __future__ import annotations
import re
import sqlparse

FORBIDDEN = {
    "insert","update","delete","drop","alter","truncate","create","grant","revoke","copy","vacuum","analyze"
}

class SQLGuardError(ValueError):
    pass

def validate_sql(sql: str) -> None:
    s = (sql or "").strip()
    if not s:
        raise SQLGuardError("Empty SQL output.")

    low = s.lower()

    if ";" in low:
        raise SQLGuardError("Semicolons are not allowed (possible multi-statement).")

    parsed = sqlparse.parse(s)
    if len(parsed) != 1:
        raise SQLGuardError("Multiple statements are not allowed.")

    first = parsed[0].token_first(skip_cm=True)
    if not first or first.value.lower() not in ("select","with"):
        raise SQLGuardError("Only SELECT/WITH queries are allowed.")

    for kw in FORBIDDEN:
        if re.search(rf"\b{re.escape(kw)}\b", low):
            raise SQLGuardError(f"Forbidden keyword detected: {kw}")

def extract_tables(sql: str) -> set[str]:
    low = sql.lower()
    matches = re.findall(r"\bfrom\s+([a-zA-Z_][\w]*)|\bjoin\s+([a-zA-Z_][\w]*)", low)
    out = set()
    for a, b in matches:
        t = a or b
        if t:
            out.add(t)
    return out

def validate_tables(sql: str, allowed_tables: set[str]) -> None:
    used = extract_tables(sql)
    allowed = {t.lower() for t in allowed_tables}
    disallowed = used - allowed
    if disallowed:
        raise SQLGuardError(f"Disallowed tables used: {sorted(disallowed)}")

def ensure_limit(sql: str, default_limit: int) -> tuple[str, list[str]]:
    low = sql.lower()
    if re.search(r"\blimit\b", low):
        return sql, []
    return sql.rstrip() + f"\nLIMIT {default_limit}", [f"Added LIMIT {default_limit}"]

def validate_result(intent: dict, columns: list[str], rows: list[list]) -> None:
    q_limit = intent.get("limit")
    if q_limit is not None and len(rows) > q_limit:
        raise ValueError(f"Expected at most {q_limit} rows, got {len(rows)}")

    colset = {c.lower() for c in columns}
    for rate_col in ("click_rate","open_rate"):
        if rate_col in colset:
            idx = [c.lower() for c in columns].index(rate_col)
            for r in rows:
                v = r[idx]
                if v is None:
                    continue
                if isinstance(v, (int, float)) and (v < 0 or v > 1.5):
                    raise ValueError(f"{rate_col} out of expected range: {v}")
