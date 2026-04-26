"""Persistence helpers for the lexicon dictionary."""
from __future__ import annotations

import csv
import io
import json
from datetime import datetime
from pathlib import Path

from nlp_core import LexemeRecord

DICT_DIR = Path(__file__).parent / "dictionaries"
DICT_DIR.mkdir(exist_ok=True)


def serialize(lex: dict[str, LexemeRecord]) -> dict:
    return {
        "created_at": datetime.now().isoformat(timespec="seconds"),
        "size": len(lex),
        "entries": [r.to_dict() for r in lex.values()],
    }


def save_json(lex: dict[str, LexemeRecord], name: str) -> Path:
    safe = "".join(c for c in name if c.isalnum() or c in ("_", "-")).strip("_-") or "dictionary"
    path = DICT_DIR / f"{safe}.json"
    path.write_text(json.dumps(serialize(lex), ensure_ascii=False, indent=2), encoding="utf-8")
    return path


def list_saved() -> list[str]:
    return sorted(p.stem for p in DICT_DIR.glob("*.json"))


def load_json(name: str) -> dict[str, LexemeRecord]:
    path = DICT_DIR / f"{name}.json"
    payload = json.loads(path.read_text(encoding="utf-8"))
    out: dict[str, LexemeRecord] = {}
    for e in payload["entries"]:
        out[e["lemma"]] = LexemeRecord(
            lemma=e["lemma"],
            pos=e["pos"],
            frequency=e["frequency"],
            forms=e.get("forms", {}),
            collocations=e.get("collocations", []),
        )
    return out


def to_csv(lex: dict[str, LexemeRecord]) -> str:
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["lemma", "pos", "frequency", "forms", "collocations"])
    for r in lex.values():
        writer.writerow(
            [
                r.lemma,
                r.pos,
                r.frequency,
                "|".join(f"{k}({v})" for k, v in r.forms.items()),
                " | ".join(r.collocations),
            ]
        )
    return buf.getvalue()
