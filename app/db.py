from __future__ import annotations
import psycopg
from psycopg.rows import tuple_row
from .settings import settings

def connect():
    return psycopg.connect(
        host=settings.db_host,
        port=settings.db_port,
        dbname=settings.db_name,
        user=settings.db_user,
        password=settings.db_password,
        row_factory=tuple_row,
    )

def run_sql(sql: str) -> tuple[list[str], list[list], int]:
    import time
    with connect() as conn:
        with conn.cursor() as cur:
            cur.execute(f"SET statement_timeout = {settings.sql_statement_timeout_ms};")
            t0 = time.time()
            cur.execute(sql)
            rows = cur.fetchall()
            ms = int((time.time() - t0) * 1000)
            cols = [d.name for d in cur.description] if cur.description else []
            return cols, rows, ms
