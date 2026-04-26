"""Lab 3 — Syntactic analysis of English RTF documents.

Variant 20 → 8 (English / RTF). Other formats are also supported for
convenience. The application loads a file, splits it into sentences and
shows per-sentence dependency parses with displaCy SVG visualisation.

Run:
    cd EYAZIIS/lab_3
    uvicorn app:app --port 8003 --reload
"""
from __future__ import annotations

import json
import time
from dataclasses import asdict
from pathlib import Path

import uvicorn
from fastapi import FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

import syntax

BASE = Path(__file__).parent
SAVED_DIR = BASE / "saved_parses"
SAVED_DIR.mkdir(exist_ok=True)

app = FastAPI(title="EYAZIIS Lab 3 — Syntactic Analyzer")
app.mount("/static", StaticFiles(directory=BASE / "static"), name="static")
templates = Jinja2Templates(directory=BASE / "templates")

STATE: dict[str, object] = {
    "parses": [],
    "source": "",
    "summary": {},
}


@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "source": STATE.get("source", ""),
            "parses": STATE.get("parses", []),
            "summary": STATE.get("summary", {}),
            "saved": sorted(p.stem for p in SAVED_DIR.glob("*.json")),
        },
    )


@app.get("/help", response_class=HTMLResponse)
async def help_page(request: Request):
    return templates.TemplateResponse("help.html", {"request": request})


@app.post("/upload")
async def upload(file: UploadFile = File(...)):
    data = await file.read()
    text = syntax.extract_text(file.filename or "", data)
    t0 = time.perf_counter()
    parses = syntax.parse_text(text)
    t1 = time.perf_counter()
    summary = syntax.parse_summary(parses)
    summary["ms_total"] = round((t1 - t0) * 1000, 1)
    STATE["parses"] = parses
    STATE["source"] = file.filename or ""
    STATE["summary"] = summary
    return {"ok": True, "summary": summary}


@app.post("/api/parse_sentence")
async def parse_sentence(text: str = Form(...)):
    parses = syntax.parse_text(text)
    if not parses:
        raise HTTPException(400, "Empty input")
    return parses[0].to_dict()


@app.get("/api/sentence/{index}")
async def get_sentence(index: int):
    parses = STATE.get("parses", [])  # type: ignore[assignment]
    if index < 0 or index >= len(parses):
        raise HTTPException(404, "out of range")
    return parses[index].to_dict()  # type: ignore[union-attr]


@app.get("/api/sentences")
async def list_sentences():
    parses = STATE.get("parses", [])  # type: ignore[assignment]
    return {
        "items": [
            {"index": p.index, "text": p.text, "tokens": len(p.tokens)}
            for p in parses  # type: ignore[union-attr]
        ],
        "summary": STATE.get("summary", {}),
    }


@app.post("/api/save")
async def save_parses(name: str = Form(...)):
    parses = STATE.get("parses", [])  # type: ignore[assignment]
    if not parses:
        raise HTTPException(400, "Nothing to save")
    safe = "".join(c for c in name if c.isalnum() or c in "_-").strip("_-") or "parse"
    path = SAVED_DIR / f"{safe}.json"
    payload = {
        "source": STATE.get("source", ""),
        "summary": STATE.get("summary", {}),
        "parses": [p.to_dict() for p in parses],  # type: ignore[union-attr]
    }
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return {"ok": True, "saved_as": path.name}


@app.post("/api/load")
async def load_parses(name: str = Form(...)):
    path = SAVED_DIR / f"{name}.json"
    if not path.exists():
        raise HTTPException(404, "not found")
    payload = json.loads(path.read_text(encoding="utf-8"))
    parses = []
    for p in payload["parses"]:
        toks = [syntax.SyntaxToken(**t) for t in p["tokens"]]
        parses.append(syntax.SentenceParse(index=p["index"], text=p["text"], tokens=toks, svg=p.get("svg")))
    STATE["parses"] = parses
    STATE["source"] = payload.get("source", "")
    STATE["summary"] = payload.get("summary", {})
    return {"ok": True, "loaded": name, "summary": STATE["summary"]}


if __name__ == "__main__":
    uvicorn.run("app:app", host="127.0.0.1", port=8003, reload=False)
