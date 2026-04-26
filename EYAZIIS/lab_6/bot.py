"""NL chat bot for Lab 6.

Pipeline (rule-based, fully explainable):
    user message
      -> spaCy lemmatisation
      -> intent detection (keyword + lemma overlap)
      -> slot extraction (sport / player / team / event from KB lookup)
      -> KB query
      -> response template

We deliberately avoid any external service or trained model — everything
runs locally on top of spaCy en_core_web_sm and the JSON knowledge base.
"""
from __future__ import annotations

import json
import re
import sys
from dataclasses import dataclass, field
from datetime import datetime
from functools import lru_cache
from pathlib import Path

import spacy

LAB1 = (Path(__file__).parent.parent / "lab_1").resolve()
if str(LAB1) not in sys.path:
    sys.path.insert(0, str(LAB1))

KB_PATH = Path(__file__).parent / "knowledge_base.json"


@lru_cache(maxsize=1)
def get_nlp() -> spacy.language.Language:
    return spacy.load("en_core_web_sm", disable=["ner"])


@lru_cache(maxsize=1)
def get_kb() -> dict:
    return json.loads(KB_PATH.read_text(encoding="utf-8"))


# Intent definitions: keyword/lemma triggers. Order matters — first hit wins.
INTENT_RULES: list[tuple[str, list[str]]] = [
    ("greet",        ["hi", "hello", "hey", "morning", "evening", "greeting"]),
    ("farewell",     ["bye", "goodbye", "farewell", "see", "later"]),
    ("thanks",       ["thanks", "thank", "appreciate"]),
    ("ask_help",     ["help", "what can you do", "what do you know"]),
    ("ask_rules",    ["rule", "rules", "how play", "how is", "objective"]),
    ("ask_history",  ["history", "invent", "found", "origin", "create", "when"]),
    ("ask_player",   ["who", "player"]),
    ("ask_team",     ["team", "club", "franchise"]),
    ("ask_event",    ["championship", "tournament", "cup", "olympics"]),
    ("ask_overview", ["tell", "about", "what", "describe", "overview"]),
]


@dataclass
class Turn:
    role: str
    text: str
    intent: str | None = None
    slots: dict[str, str] = field(default_factory=dict)
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat(timespec="seconds"))

    def to_dict(self) -> dict:
        return self.__dict__


@dataclass
class DialogContext:
    last_intent: str | None = None
    last_topic: str | None = None
    last_sport: str | None = None
    last_player: str | None = None


@dataclass
class Session:
    history: list[Turn] = field(default_factory=list)
    context: DialogContext = field(default_factory=DialogContext)

    def append(self, turn: Turn) -> None:
        self.history.append(turn)


SESSIONS: dict[str, Session] = {}


def get_session(session_id: str) -> Session:
    s = SESSIONS.get(session_id)
    if s is None:
        s = Session()
        SESSIONS[session_id] = s
    return s


def detect_intent(lemmas: list[str], text_lower: str) -> str:
    for intent, keywords in INTENT_RULES:
        for kw in keywords:
            if " " in kw:
                if kw in text_lower:
                    return intent
            elif kw in lemmas:
                return intent
    return "fallback"


def extract_slots(text_lower: str, lemmas: list[str]) -> dict[str, str]:
    """Look the message up against every entry in the KB."""
    kb = get_kb()
    slots: dict[str, str] = {}

    for sport, info in kb["sports"].items():
        if sport in text_lower or sport in lemmas:
            slots["sport"] = sport
            break
        for alias in info.get("aliases", []):
            if alias in text_lower:
                slots["sport"] = sport
                break
        if "sport" in slots:
            break

    for player in kb["players"].keys():
        if player in text_lower:
            slots["player"] = player
            break

    for team in kb["teams"].keys():
        if team in text_lower:
            slots["team"] = team
            break

    for event in kb["events"].keys():
        if event in text_lower:
            slots["event"] = event
            break

    return slots


def respond(session_id: str, message: str) -> Turn:
    sess = get_session(session_id)
    user_turn = Turn(role="user", text=message)

    nlp = get_nlp()
    doc = nlp(message)
    lemmas = [t.lemma_.lower() for t in doc if t.is_alpha]
    text_lower = message.lower()

    intent = detect_intent(lemmas, text_lower)
    slots = extract_slots(text_lower, lemmas)
    user_turn.intent = intent
    user_turn.slots = slots
    sess.append(user_turn)

    reply_text = _generate_reply(intent, slots, sess)
    bot_turn = Turn(role="system", text=reply_text, intent=intent, slots=slots)
    sess.append(bot_turn)

    sess.context.last_intent = intent
    if "sport" in slots:
        sess.context.last_sport = slots["sport"]
    if "player" in slots:
        sess.context.last_player = slots["player"]

    return bot_turn


def _generate_reply(intent: str, slots: dict, sess: Session) -> str:
    kb = get_kb()
    ctx = sess.context

    if intent == "greet":
        return ("Hi! I am the Sports Assistant. I can tell you about football, "
                "basketball, tennis, hockey, the Olympics, swimming and "
                "volleyball, plus famous athletes and teams. What would you like to know?")
    if intent == "farewell":
        return "Goodbye! Have a great day."
    if intent == "thanks":
        return "You're welcome!"
    if intent == "ask_help":
        return ("I know about seven sports (football, basketball, tennis, hockey, "
                "Olympics, swimming, volleyball). Ask me about overviews, rules, "
                "history, players, teams or events.")

    # Slots from the current message take priority. If they're absent we fall
    # back to the dialog context (so follow-ups like "what about its rules"
    # still resolve to the previously discussed sport).
    sport_now = slots.get("sport")
    player_now = slots.get("player")
    team = slots.get("team")
    event = slots.get("event")
    sport = sport_now or ctx.last_sport
    player = player_now or ctx.last_player

    # When the user mentions a team/player/event explicitly, that should win
    # over the sport carried over from context.
    if team or event or player_now:
        sport = sport_now

    if intent == "ask_player":
        if player:
            return kb["players"][player]["fact"]
        return "Which player do you mean? I know about Messi, Ronaldo, Jordan, LeBron, Federer, Nadal, Gretzky and others."
    if intent == "ask_team":
        if team:
            return kb["teams"][team]["fact"]
        return "Which team do you mean? Try Real Madrid, FC Barcelona, Manchester United, the Lakers or the Bulls."
    if intent == "ask_event":
        if event:
            return kb["events"][event]
        if sport:
            evs = kb["sports"][sport].get("events", [])
            if evs:
                return f"Major events in {sport}: " + ", ".join(evs) + "."
        return "Which event are you asking about? I know about the World Cup, the Olympics, Wimbledon and the Stanley Cup."
    if intent == "ask_rules":
        if sport:
            return kb["sports"][sport]["rules"]
        return "Rules of which sport? I can tell you about football, basketball, tennis, hockey, swimming and volleyball."
    if intent == "ask_history":
        if sport:
            return kb["sports"][sport]["history"]
        if player:
            return kb["players"][player]["fact"]
        return "History of which sport or athlete? Please be more specific."
    if intent == "ask_overview":
        if sport:
            return kb["sports"][sport]["overview"]
        if player:
            return kb["players"][player]["fact"]
        if team:
            return kb["teams"][team]["fact"]
        return ("I'd love to help. Please mention a specific sport, player or team — "
                "for example 'Tell me about basketball' or 'Who is Lionel Messi?'.")

    # fallback
    if sport:
        return kb["sports"][sport]["overview"]
    if player:
        return kb["players"][player]["fact"]
    return ("Sorry, I didn't catch that. I am the Sports Assistant — try asking, "
            "for instance, 'What are the rules of basketball?' or 'Who is Messi?'.")


def history_text(session_id: str) -> str:
    sess = get_session(session_id)
    lines = []
    for t in sess.history:
        prefix = "You" if t.role == "user" else "Bot"
        lines.append(f"[{t.timestamp}] {prefix}: {t.text}")
    return "\n".join(lines)
