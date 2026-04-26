"""Lab 5 — Design of a natural-language interface for the dialog system.

Variant 20 → English / Sports.

This is a *design* deliverable: the application acts as an interactive
specification that bundles the chat UI mockup, the dialog scenario as a
Mermaid flowchart, and the documentation of the data structures and intent
model. There is no NL inference here — that part lives in Lab 6.

Run:
    cd EYAZIIS/lab_5
    uvicorn app:app --port 8005 --reload
"""
from __future__ import annotations

from pathlib import Path

import uvicorn
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from dialog_design import DATA_STRUCTURES, INTENTS, SCENARIO_MERMAID

BASE = Path(__file__).parent

app = FastAPI(title="EYAZIIS Lab 5 — Dialog UI Design")
app.mount("/static", StaticFiles(directory=BASE / "static"), name="static")
templates = Jinja2Templates(directory=BASE / "templates")


@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/mockup", response_class=HTMLResponse)
async def mockup(request: Request):
    return templates.TemplateResponse("mockup.html", {"request": request})


@app.get("/scenario", response_class=HTMLResponse)
async def scenario(request: Request):
    return templates.TemplateResponse(
        "scenario.html",
        {"request": request, "mermaid": SCENARIO_MERMAID},
    )


@app.get("/data", response_class=HTMLResponse)
async def data_structures(request: Request):
    return templates.TemplateResponse(
        "data.html",
        {"request": request, "structures": DATA_STRUCTURES},
    )


@app.get("/intents", response_class=HTMLResponse)
async def intents(request: Request):
    return templates.TemplateResponse(
        "intents.html",
        {"request": request, "intents": INTENTS},
    )


if __name__ == "__main__":
    uvicorn.run("app:app", host="127.0.0.1", port=8005, reload=False)
