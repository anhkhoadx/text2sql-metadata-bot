from __future__ import annotations
import typer
from rich import print
from rich.table import Table
from .service import ask

app = typer.Typer(add_completion=False, help="Ask analytics questions and get SQL + results (mock or OpenAI).")

@app.command()
def main(
    question: str = typer.Argument(..., help="Natural language question"),
    show_sql: bool = typer.Option(True, "--show-sql/--no-show-sql", help="Print SQL"),
    show_context: bool = typer.Option(False, "--context", help="Print generated semantic context"),
):
    res = ask(question)

    print(f"[bold]Provider:[/bold] {res.get('provider')}  [bold]Model:[/bold] {res.get('model')}")
    print(f"[bold]Intent:[/bold] {res.get('intent')}")

    if show_context:
        print("\n[bold]Semantic context (generated):[/bold]")
        print(res.get("semantic_context",""))

    if show_sql:
        print("\n[bold]SQL:[/bold]")
        print(res.get("sql",""))

    cols = res.get("columns", [])
    rows = res.get("rows", [])

    table = Table(title=f"Rows: {len(rows)} | Exec: {res.get('execution_ms')} ms")
    for c in cols:
        table.add_column(str(c))
    for r in rows[:50]:
        table.add_row(*[str(x) for x in r])
    print("\n", table)

if __name__ == "__main__":
    app()
