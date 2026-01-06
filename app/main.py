from __future__ import annotations
from fastapi import FastAPI
from pydantic import BaseModel
from .service import ask

app = FastAPI(title="Text-to-SQL Metadata Bot", version="0.1.0")

class AskRequest(BaseModel):
    question: str
    include_context: bool = False

@app.post("/ask")
def ask_api(req: AskRequest):
    res = ask(req.question)
    if not req.include_context:
        res.pop("semantic_context", None)
    return res

@app.get("/healthz")
def healthz():
    return {"ok": True}
