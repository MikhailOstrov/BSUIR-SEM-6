"""Lab 4 — Semantic-syntactic analysis of English RTF documents.

Variant 20 → 8 (English / RTF).

Run:
    cd EYAZIIS/lab_4
    uvicorn app:app --port 8004 --reload
"""
from __future__ import annotations

import json
import time
from pathlib import Path

import uvicorn
from fastapi import FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

import semantic

BASE = Path(__file__).parent
SAVED_DIR = BASE / "saved_analyses"
SAVED_DIR.mkdir(exist_ok=True)

app = FastAPI(title="EYAZIIS Lab 4 — Semantic Analyzer")
app.mount("/static", StaticFiles(directory=BASE / "static"), name="static")
templates = Jinja2Templates(directory=BASE / "templates")

STATE: dict[str, object] = {"analyses": [], "source": "", "summary": {}}


@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "source": STATE.get("source", ""),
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
    text = semantic.extract_text(file.filename or "", data)
    t0 = time.perf_counter()
    analyses = semantic.analyse_text(text)
    t1 = time.perf_counter()
    summary = semantic.summary(analyses)
    summary["ms_total"] = round((t1 - t0) * 1000, 1)
    STATE["analyses"] = analyses
    STATE["source"] = file.filename or ""
    STATE["summary"] = summary
    return {"ok": True, "summary": summary}


@app.post("/api/analyse_sentence")
async def analyse_sentence(text: str = Form(...)):
    analyses = semantic.analyse_text(text)
    if not analyses:
        raise HTTPException(400, "Empty input")
    return analyses[0].to_dict()


@app.get("/api/sentences")
async def list_sentences():
    analyses = STATE.get("analyses", [])  # type: ignore[assignment]
    return {
        "items": [
            {
                "index": a.index,  # type: ignore[union-attr]
                "text": a.text,  # type: ignore[union-attr]
                "entities": len(a.entities),  # type: ignore[union-attr]
                "roles": len(a.roles),  # type: ignore[union-attr]
            }
            for a in analyses  # type: ignore[union-attr]
        ],
        "summary": STATE.get("summary", {}),
    }


@app.get("/api/sentence/{index}")
async def get_sentence(index: int):
    analyses = STATE.get("analyses", [])  # type: ignore[assignment]
    if index < 0 or index >= len(analyses):
        raise HTTPException(404, "out of range")
    return analyses[index].to_dict()  # type: ignore[union-attr]


@app.post("/api/save")
async def save(name: str = Form(...)):
    analyses = STATE.get("analyses", [])  # type: ignore[assignment]
    if not analyses:
        raise HTTPException(400, "Nothing to save")
    safe = "".join(c for c in name if c.isalnum() or c in "_-").strip("_-") or "analysis"
    path = SAVED_DIR / f"{safe}.json"
    payload = {
        "source": STATE.get("source", ""),
        "summary": STATE.get("summary", {}),
        "analyses": [a.to_dict() for a in analyses],  # type: ignore[union-attr]
    }
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return {"ok": True, "saved_as": path.name}


if __name__ == "__main__":
    uvicorn.run("app:app", host="127.0.0.1", port=8004, reload=False)
