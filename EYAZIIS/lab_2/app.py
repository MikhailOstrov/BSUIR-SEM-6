"""Lab 2 — Corpus manager for English sports texts.

Variant 20 (English / Sports). Uses the Lab 1 NLP core for tokenisation and
lemmatisation. Provides KWIC concordance, frequency lists, document
metadata management and add/delete operations.

Run:
    cd EYAZIIS/lab_2
    uvicorn app:app --port 8002 --reload
"""
from __future__ import annotations

from pathlib import Path

import uvicorn
from fastapi import FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from corpus_manager import Corpus

BASE = Path(__file__).parent
app = FastAPI(title="EYAZIIS Lab 2 — Sports Corpus Manager")
app.mount("/static", StaticFiles(directory=BASE / "static"), name="static")
templates = Jinja2Templates(directory=BASE / "templates")

CORPUS = Corpus()


@app.on_event("startup")
async def _startup() -> None:
    CORPUS.rebuild()


@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse(
        "index.html",
        {"request": request, "summary": CORPUS.summary()},
    )


@app.get("/help", response_class=HTMLResponse)
async def help_page(request: Request):
    return templates.TemplateResponse("help.html", {"request": request})


@app.get("/api/summary")
async def api_summary():
    return CORPUS.summary()


@app.post("/api/rebuild")
async def api_rebuild():
    return CORPUS.rebuild()


@app.get("/api/kwic")
async def api_kwic(q: str, doc_id: str | None = None, window: int = 6):
    if not q:
        raise HTTPException(400, "empty query")
    return {"items": CORPUS.kwic(q, window=window, doc_id=doc_id), "query": q}


@app.get("/api/lexeme")
async def api_lexeme(q: str):
    if not q:
        raise HTTPException(400, "empty query")
    return CORPUS.lexeme_info(q)


@app.get("/api/frequency")
async def api_frequency(doc_id: str | None = None, top: int = 50, pos: str | None = None):
    return {"items": CORPUS.frequency_list(doc_id=doc_id, top=top, pos=pos)}


@app.get("/api/document/{doc_id}")
async def api_document(doc_id: str):
    text = CORPUS.document_text(doc_id)
    if text is None:
        raise HTTPException(404, "doc not found")
    d = CORPUS.documents[doc_id]
    return {
        "doc_id": doc_id,
        "title": d.title,
        "text": text,
        "word_count": d.word_count,
        "sentence_count": d.sentence_count,
        "meta": CORPUS.meta.get(doc_id, {}),
    }


@app.post("/api/document")
async def api_upload(file: UploadFile = File(...)):
    data = await file.read()
    if not file.filename:
        raise HTTPException(400, "no filename")
    name = CORPUS.add_uploaded(file.filename, data)
    return {"ok": True, "doc_id": name, "summary": CORPUS.summary()}


@app.delete("/api/document/{doc_id}")
async def api_delete(doc_id: str):
    ok = CORPUS.delete(doc_id)
    if not ok:
        raise HTTPException(404, "doc not found")
    return {"ok": True, "summary": CORPUS.summary()}


@app.post("/api/document/{doc_id}/meta")
async def api_meta(
    doc_id: str,
    title: str = Form(""),
    domain: str = Form(""),
    language: str = Form(""),
    author: str = Form(""),
):
    m = CORPUS.update_metadata(
        doc_id, title=title, domain=domain, language=language, author=author
    )
    if m is None:
        raise HTTPException(404, "doc not found")
    return {"ok": True, "meta": m}


if __name__ == "__main__":
    uvicorn.run("app:app", host="127.0.0.1", port=8002, reload=False)
