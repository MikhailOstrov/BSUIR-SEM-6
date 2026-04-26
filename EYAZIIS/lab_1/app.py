"""Lab 1 — Lexical analysis of English PDFs with collocation extraction.

Variant 20 (English / PDF / Task 3): build an alphabetised lexicon. Every
lexeme has its surface forms, frequency, POS and a list of collocations the
word participates in. Collocations are mined from the same source text via
NLTK's bigram/trigram association measures.

Run:
    cd EYAZIIS/lab_1
    uvicorn app:app --port 8001 --reload
"""
from __future__ import annotations

import io
import time
from pathlib import Path

import pdfplumber
import uvicorn
from fastapi import FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import HTMLResponse, JSONResponse, PlainTextResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

import nlp_core
import storage
from nlp_core import LexemeRecord

BASE = Path(__file__).parent
app = FastAPI(title="EYAZIIS Lab 1 — Lexical Analyzer")
app.mount("/static", StaticFiles(directory=BASE / "static"), name="static")
templates = Jinja2Templates(directory=BASE / "templates")

STATE: dict[str, object] = {
    "lexicon": {},  # type: ignore[dict-item]
    "source_name": "",
    "stats": {},
}


def _extract_pdf_text(data: bytes) -> str:
    parts: list[str] = []
    with pdfplumber.open(io.BytesIO(data)) as pdf:
        for page in pdf.pages:
            parts.append(page.extract_text() or "")
    return "\n".join(parts)


def _extract_text(filename: str, data: bytes) -> str:
    name = filename.lower()
    if name.endswith(".pdf"):
        return _extract_pdf_text(data)
    if name.endswith(".txt"):
        return data.decode("utf-8", errors="ignore")
    if name.endswith(".rtf"):
        from striprtf.striprtf import rtf_to_text

        return rtf_to_text(data.decode("utf-8", errors="ignore"))
    if name.endswith((".docx",)):
        import docx

        with io.BytesIO(data) as buf:
            d = docx.Document(buf)
        return "\n".join(p.text for p in d.paragraphs)
    raise HTTPException(status_code=400, detail=f"Unsupported file format: {filename}")


def _build_lexicon_from_text(text: str) -> tuple[dict[str, LexemeRecord], dict]:
    t0 = time.perf_counter()
    tokens = nlp_core.analyze_text(text)
    t1 = time.perf_counter()
    lex = nlp_core.build_lexicon(tokens)
    t2 = time.perf_counter()
    cols = nlp_core.extract_collocations(tokens)
    nlp_core.assign_collocations(lex, cols)
    t3 = time.perf_counter()
    stats = {
        "char_count": len(text),
        "token_count": len(tokens),
        "lexeme_count": len(lex),
        "collocation_count": len(cols),
        "ms_tokenize": round((t1 - t0) * 1000, 1),
        "ms_lexicon": round((t2 - t1) * 1000, 1),
        "ms_collocations": round((t3 - t2) * 1000, 1),
        "ms_total": round((t3 - t0) * 1000, 1),
    }
    return lex, stats


@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "saved": storage.list_saved(),
            "source": STATE.get("source_name", ""),
            "stats": STATE.get("stats", {}),
            "lexicon": STATE.get("lexicon", {}),
        },
    )


@app.post("/upload")
async def upload(file: UploadFile = File(...)):
    data = await file.read()
    text = _extract_text(file.filename or "", data)
    lex, stats = _build_lexicon_from_text(text)
    STATE["lexicon"] = lex
    STATE["source_name"] = file.filename or ""
    STATE["stats"] = stats
    return JSONResponse({"ok": True, "stats": stats, "size": len(lex)})


@app.get("/api/lexicon")
async def get_lexicon(
    q: str = "",
    pos: str = "",
    min_freq: int = 1,
    has_collocations: bool = False,
):
    lex: dict[str, LexemeRecord] = STATE.get("lexicon", {})  # type: ignore[assignment]
    out = []
    needle = q.lower().strip()
    for r in lex.values():
        if needle and needle not in r.lemma:
            continue
        if pos and r.pos != pos:
            continue
        if r.frequency < min_freq:
            continue
        if has_collocations and not r.collocations:
            continue
        out.append(r.to_dict())
    return {"items": out, "total": len(out)}


@app.get("/api/pos_list")
async def pos_list():
    lex: dict[str, LexemeRecord] = STATE.get("lexicon", {})  # type: ignore[assignment]
    return {"pos": sorted({r.pos for r in lex.values()})}


@app.post("/api/entry")
async def update_entry(
    lemma: str = Form(...),
    pos: str = Form(""),
    collocations: str = Form(""),
):
    lex: dict[str, LexemeRecord] = STATE.get("lexicon", {})  # type: ignore[assignment]
    r = lex.get(lemma)
    if r is None:
        r = LexemeRecord(lemma=lemma, pos=pos or "X", frequency=0)
        lex[lemma] = r
    if pos:
        r.pos = pos
    if collocations.strip():
        new_list = [c.strip() for c in collocations.split(";") if c.strip()]
        r.collocations = new_list
    STATE["lexicon"] = dict(sorted(lex.items()))
    return {"ok": True, "entry": r.to_dict()}


@app.delete("/api/entry/{lemma}")
async def delete_entry(lemma: str):
    lex: dict[str, LexemeRecord] = STATE.get("lexicon", {})  # type: ignore[assignment]
    if lemma in lex:
        del lex[lemma]
    return {"ok": True}


@app.post("/api/save")
async def save(name: str = Form(...)):
    lex: dict[str, LexemeRecord] = STATE.get("lexicon", {})  # type: ignore[assignment]
    if not lex:
        raise HTTPException(400, "Lexicon is empty")
    path = storage.save_json(lex, name)
    return {"ok": True, "path": str(path), "saved": storage.list_saved()}


@app.post("/api/load")
async def load(name: str = Form(...)):
    lex = storage.load_json(name)
    STATE["lexicon"] = lex
    STATE["source_name"] = f"(loaded) {name}"
    STATE["stats"] = {"lexeme_count": len(lex)}
    return {"ok": True, "size": len(lex)}


@app.get("/api/export.csv", response_class=PlainTextResponse)
async def export_csv():
    lex: dict[str, LexemeRecord] = STATE.get("lexicon", {})  # type: ignore[assignment]
    return PlainTextResponse(storage.to_csv(lex), media_type="text/csv")


@app.get("/help", response_class=HTMLResponse)
async def help_page(request: Request):
    return templates.TemplateResponse("help.html", {"request": request})


if __name__ == "__main__":
    uvicorn.run("app:app", host="127.0.0.1", port=8001, reload=False)
