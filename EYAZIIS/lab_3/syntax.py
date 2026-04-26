"""Syntactic analysis core for Lab 3.

Provides:
- text extraction from TXT / RTF / PDF / DOCX / HTML
- sentence splitting via spaCy
- per-sentence dependency parse (token list + JSON tree)
- displaCy SVG/HTML rendering
"""
from __future__ import annotations

import io
import sys
from dataclasses import asdict, dataclass, field
from functools import lru_cache
from pathlib import Path

# Reuse Lab 1 spaCy loader for consistency.
LAB1 = (Path(__file__).parent.parent / "lab_1").resolve()
if str(LAB1) not in sys.path:
    sys.path.insert(0, str(LAB1))

import spacy
from spacy import displacy

import nlp_core  # noqa: E402  (Lab 1 module)


@lru_cache(maxsize=1)
def get_nlp() -> spacy.language.Language:
    # Re-enable the parser and tagger; disable NER (Lab 4 uses it instead).
    return spacy.load("en_core_web_sm", disable=["ner"])


@dataclass
class SyntaxToken:
    idx: int
    text: str
    lemma: str
    pos: str
    tag: str
    dep: str
    head_idx: int
    head_text: str
    children: list[int] = field(default_factory=list)


@dataclass
class SentenceParse:
    index: int
    text: str
    tokens: list[SyntaxToken]
    svg: str | None = None

    def to_dict(self) -> dict:
        return {
            "index": self.index,
            "text": self.text,
            "tokens": [asdict(t) for t in self.tokens],
            "svg": self.svg,
        }


def extract_text(filename: str, data: bytes) -> str:
    """Best-effort extraction for the formats listed in the lab guidelines."""
    name = filename.lower()
    if name.endswith(".txt"):
        return data.decode("utf-8", errors="ignore")
    if name.endswith(".rtf"):
        from striprtf.striprtf import rtf_to_text

        return rtf_to_text(data.decode("utf-8", errors="ignore"))
    if name.endswith(".pdf"):
        import pdfplumber

        with pdfplumber.open(io.BytesIO(data)) as pdf:
            return "\n".join(p.extract_text() or "" for p in pdf.pages)
    if name.endswith(".docx"):
        import docx

        with io.BytesIO(data) as buf:
            d = docx.Document(buf)
        return "\n".join(p.text for p in d.paragraphs)
    if name.endswith((".html", ".htm")):
        from bs4 import BeautifulSoup

        soup = BeautifulSoup(data.decode("utf-8", errors="ignore"), "html.parser")
        return soup.get_text("\n")
    raise ValueError(f"Unsupported file format: {filename}")


def parse_text(text: str, *, render_svg: bool = True) -> list[SentenceParse]:
    nlp = get_nlp()
    doc = nlp(text)
    out: list[SentenceParse] = []
    for sent_idx, sent in enumerate(doc.sents):
        tokens: list[SyntaxToken] = []
        first_idx = sent[0].i
        for tok in sent:
            tokens.append(
                SyntaxToken(
                    idx=tok.i - first_idx,
                    text=tok.text,
                    lemma=tok.lemma_,
                    pos=tok.pos_,
                    tag=tok.tag_,
                    dep=tok.dep_,
                    head_idx=tok.head.i - first_idx,
                    head_text=tok.head.text,
                    children=[c.i - first_idx for c in tok.children],
                )
            )
        svg = None
        if render_svg:
            try:
                svg = displacy.render(
                    sent.as_doc(),
                    style="dep",
                    jupyter=False,
                    options={"compact": True, "distance": 100},
                )
            except Exception:
                svg = None
        out.append(SentenceParse(index=sent_idx, text=sent.text.strip(), tokens=tokens, svg=svg))
    return out


def parse_summary(parses: list[SentenceParse]) -> dict:
    return {
        "sentence_count": len(parses),
        "token_count": sum(len(p.tokens) for p in parses),
        "avg_sentence_length": (
            round(sum(len(p.tokens) for p in parses) / max(1, len(parses)), 2)
        ),
    }
