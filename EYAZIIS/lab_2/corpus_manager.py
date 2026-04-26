"""Corpus manager — indexes a folder of English sports texts and answers
queries: KWIC, frequency lists, document frequencies, metadata.

Reuses the NLP primitives from Lab 1 (`lab_1/nlp_core.py`) so the lab fully
relies on the previous deliverable.
"""
from __future__ import annotations

import io
import json
import re
import sys
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Iterable

LAB1_PATH = (Path(__file__).parent.parent / "lab_1").resolve()
if str(LAB1_PATH) not in sys.path:
    sys.path.insert(0, str(LAB1_PATH))

import nlp_core  # noqa: E402

CORPUS_DIR = (Path(__file__).parent.parent / "shared" / "corpus_sports").resolve()
META_PATH = Path(__file__).parent / "corpus_metadata.json"


@dataclass
class DocumentEntry:
    doc_id: str
    title: str
    domain: str
    language: str
    path: str
    text: str = ""
    tokens: list[nlp_core.TokenInfo] = field(default_factory=list)
    word_count: int = 0
    sentence_count: int = 0


def _default_meta(filename: str) -> dict:
    title = Path(filename).stem.split("_", 1)[-1].replace("_", " ").title()
    return {
        "title": title,
        "domain": "Sports",
        "language": "English",
        "author": "Public domain summary",
        "added_at": datetime.now().isoformat(timespec="seconds"),
    }


def _load_metadata() -> dict:
    if META_PATH.exists():
        return json.loads(META_PATH.read_text(encoding="utf-8"))
    return {}


def _save_metadata(meta: dict) -> None:
    META_PATH.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")


def _read_text_file(path: Path) -> str:
    name = path.name.lower()
    raw = path.read_bytes()
    if name.endswith(".txt"):
        return raw.decode("utf-8", errors="ignore")
    if name.endswith(".rtf"):
        from striprtf.striprtf import rtf_to_text

        return rtf_to_text(raw.decode("utf-8", errors="ignore"))
    if name.endswith(".pdf"):
        import pdfplumber

        with pdfplumber.open(io.BytesIO(raw)) as pdf:
            return "\n".join(p.extract_text() or "" for p in pdf.pages)
    if name.endswith((".docx",)):
        import docx

        with io.BytesIO(raw) as buf:
            d = docx.Document(buf)
        return "\n".join(p.text for p in d.paragraphs)
    return raw.decode("utf-8", errors="ignore")


class Corpus:
    """Reusable in-memory corpus index."""

    def __init__(self) -> None:
        self.documents: dict[str, DocumentEntry] = {}
        self.meta = _load_metadata()
        self.built_at: str | None = None

    # ---------- building ----------

    def rebuild(self) -> dict:
        CORPUS_DIR.mkdir(parents=True, exist_ok=True)
        self.documents.clear()
        files = sorted(p for p in CORPUS_DIR.iterdir() if p.is_file())
        for path in files:
            self._index_file(path)
        self.built_at = datetime.now().isoformat(timespec="seconds")
        return self.summary()

    def _index_file(self, path: Path) -> None:
        text = _read_text_file(path)
        if not text.strip():
            return
        tokens = nlp_core.analyze_text(text)
        sentences = max(1, sum(1 for t in tokens if t.text in ".!?"))
        meta = self.meta.get(path.name) or _default_meta(path.name)
        self.meta[path.name] = meta
        self.documents[path.name] = DocumentEntry(
            doc_id=path.name,
            title=meta["title"],
            domain=meta["domain"],
            language=meta["language"],
            path=str(path),
            text=text,
            tokens=tokens,
            word_count=sum(1 for t in tokens if t.is_alpha),
            sentence_count=sentences,
        )
        _save_metadata(self.meta)

    def add_uploaded(self, filename: str, data: bytes) -> str:
        target = CORPUS_DIR / filename
        target.write_bytes(data)
        self._index_file(target)
        return filename

    def delete(self, doc_id: str) -> bool:
        doc = self.documents.pop(doc_id, None)
        if doc is None:
            return False
        try:
            Path(doc.path).unlink()
        except FileNotFoundError:
            pass
        self.meta.pop(doc_id, None)
        _save_metadata(self.meta)
        return True

    def update_metadata(self, doc_id: str, **fields) -> dict | None:
        if doc_id not in self.documents:
            return None
        m = self.meta.get(doc_id, _default_meta(doc_id))
        for k, v in fields.items():
            if v is not None and v != "":
                m[k] = v
        self.meta[doc_id] = m
        _save_metadata(self.meta)
        d = self.documents[doc_id]
        d.title = m["title"]
        d.domain = m["domain"]
        d.language = m["language"]
        return m

    # ---------- queries ----------

    def summary(self) -> dict:
        return {
            "doc_count": len(self.documents),
            "total_words": sum(d.word_count for d in self.documents.values()),
            "total_sentences": sum(d.sentence_count for d in self.documents.values()),
            "built_at": self.built_at,
            "documents": [
                {
                    "doc_id": d.doc_id,
                    "title": d.title,
                    "domain": d.domain,
                    "language": d.language,
                    "word_count": d.word_count,
                    "sentence_count": d.sentence_count,
                    "meta": self.meta.get(d.doc_id, {}),
                }
                for d in self.documents.values()
            ],
        }

    def frequency_list(
        self,
        doc_id: str | None = None,
        top: int = 50,
        pos: str | None = None,
    ) -> list[dict]:
        records: dict[str, dict] = {}
        for d in self.documents.values():
            if doc_id and d.doc_id != doc_id:
                continue
            for tok in d.tokens:
                if not tok.keep:
                    continue
                if pos and tok.pos != pos:
                    continue
                rec = records.setdefault(
                    tok.lemma, {"lemma": tok.lemma, "pos": tok.pos, "freq": 0}
                )
                rec["freq"] += 1
        out = sorted(records.values(), key=lambda r: r["freq"], reverse=True)
        return out[:top]

    def kwic(
        self,
        query: str,
        window: int = 6,
        doc_id: str | None = None,
    ) -> list[dict]:
        """Concordance: returns left/match/right snippets across documents."""
        needle = query.lower().strip()
        if not needle:
            return []
        nlp = nlp_core.get_spacy()
        target_lemma = nlp(needle)[0].lemma_.lower()
        out: list[dict] = []
        for d in self.documents.values():
            if doc_id and d.doc_id != doc_id:
                continue
            words = [t for t in d.tokens if t.is_alpha or t.text in ".,!?:;"]
            for idx, tok in enumerate(words):
                if tok.lemma == target_lemma or tok.text.lower() == needle:
                    left = " ".join(t.text for t in words[max(0, idx - window) : idx])
                    right = " ".join(t.text for t in words[idx + 1 : idx + 1 + window])
                    out.append(
                        {
                            "doc": d.doc_id,
                            "title": d.title,
                            "left": left,
                            "match": tok.text,
                            "right": right,
                            "lemma": tok.lemma,
                            "pos": tok.pos,
                        }
                    )
        return out

    def lexeme_info(self, query: str) -> dict:
        """Aggregate info about a lemma across the corpus."""
        nlp = nlp_core.get_spacy()
        target = nlp(query.strip())[0]
        target_lemma = target.lemma_.lower()
        forms: dict[str, int] = {}
        per_doc: dict[str, int] = {}
        pos_set: set[str] = set()
        total = 0
        for d in self.documents.values():
            for tok in d.tokens:
                if tok.lemma == target_lemma:
                    forms[tok.text.lower()] = forms.get(tok.text.lower(), 0) + 1
                    per_doc[d.doc_id] = per_doc.get(d.doc_id, 0) + 1
                    pos_set.add(tok.pos)
                    total += 1
        return {
            "query": query,
            "lemma": target_lemma,
            "pos": sorted(pos_set),
            "total_freq": total,
            "doc_freq": len(per_doc),
            "forms": forms,
            "per_document": per_doc,
        }

    def document_text(self, doc_id: str) -> str | None:
        d = self.documents.get(doc_id)
        return d.text if d else None
