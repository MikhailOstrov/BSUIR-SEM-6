"""Lab 6 — Natural-language dialog system.

Variant 20 — English / Sports.

Run:
    cd EYAZIIS/lab_6
    uvicorn app:app --port 8006 --reload
"""
from __future__ import annotations

import uuid
from pathlib import Path

import uvicorn
from fastapi import Cookie, FastAPI, Form, HTTPException, Request, Response
from fastapi.responses import HTMLResponse, PlainTextResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

import bot

BASE = Path(__file__).parent
app = FastAPI(title="EYAZIIS Lab 6 — Sports NL Bot")
app.mount("/static", StaticFiles(directory=BASE / "static"), name="static")
templates = Jinja2Templates(directory=BASE / "templates")


def _ensure_session(session_id: str | None) -> str:
    return session_id or uuid.uuid4().hex


@app.get("/", response_class=HTMLResponse)
async def index(request: Request, response: Response, session_id: str | None = Cookie(default=None)):
    sid = _ensure_session(session_id)
    sess = bot.get_session(sid)
    rendered = templates.TemplateResponse(
        "index.html",
        {"request": request, "history": [t.to_dict() for t in sess.history]},
    )
    rendered.set_cookie("session_id", sid, httponly=True)
    return rendered


@app.get("/help", response_class=HTMLResponse)
async def help_page(request: Request):
    return templates.TemplateResponse("help.html", {"request": request})


@app.post("/api/message")
async def api_message(message: str = Form(...), session_id: str | None = Cookie(default=None)):
    sid = _ensure_session(session_id)
    if not message.strip():
        raise HTTPException(400, "empty")
    bot_turn = bot.respond(sid, message)
    sess = bot.get_session(sid)
    response = {
        "ok": True,
        "reply": bot_turn.to_dict(),
        "user_turn": sess.history[-2].to_dict() if len(sess.history) >= 2 else None,
    }
    return response


@app.get("/api/history")
async def api_history(session_id: str | None = Cookie(default=None)):
    sid = _ensure_session(session_id)
    sess = bot.get_session(sid)
    return {"history": [t.to_dict() for t in sess.history]}


@app.post("/api/clear")
async def api_clear(session_id: str | None = Cookie(default=None)):
    sid = _ensure_session(session_id)
    sess = bot.get_session(sid)
    sess.history.clear()
    sess.context = bot.DialogContext()
    return {"ok": True}


@app.get("/api/export.txt", response_class=PlainTextResponse)
async def api_export(session_id: str | None = Cookie(default=None)):
    sid = _ensure_session(session_id)
    return PlainTextResponse(bot.history_text(sid), media_type="text/plain")


if __name__ == "__main__":
    uvicorn.run("app:app", host="127.0.0.1", port=8006, reload=False)
