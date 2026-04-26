"""Semantic-syntactic analysis core for Lab 4.

For every sentence we build:
- a dependency parse with NER (spaCy with default pipeline)
- a list of named entities
- WordNet synsets / glosses / hypernyms / hyponyms for content words
- a simplified semantic-role view (SRL-lite) extracted from the dep tree:
  subject / verb / object / modifiers, plus prepositional objects.

This deliberately stays explainable and rule-based — the lab does not
require a fully trained SRL model.
"""
from __future__ import annotations

import io
import sys
from dataclasses import asdict, dataclass, field
from functools import lru_cache
from pathlib import Path

LAB1 = (Path(__file__).parent.parent / "lab_1").resolve()
if str(LAB1) not in sys.path:
    sys.path.insert(0, str(LAB1))

import spacy
from nltk.corpus import wordnet as wn
from spacy import displacy

POS_TO_WN = {
    "NOUN": wn.NOUN,
    "PROPN": wn.NOUN,
    "VERB": wn.VERB,
    "ADJ": wn.ADJ,
    "ADV": wn.ADV,
}


@lru_cache(maxsize=1)
def get_nlp() -> spacy.language.Language:
    # Full pipeline including NER for Lab 4.
    return spacy.load("en_core_web_sm")


def extract_text(filename: str, data: bytes) -> str:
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


@dataclass
class WordSense:
    name: str
    pos: str
    definition: str
    examples: list[str]
    hypernyms: list[str]
    hyponyms: list[str]


@dataclass
class Entity:
    text: str
    label: str
    start: int
    end: int


@dataclass
class Role:
    role: str
    text: str
    head: str
    dep: str


@dataclass
class SentenceAnalysis:
    index: int
    text: str
    entities: list[Entity]
    senses: dict[str, list[WordSense]]
    roles: list[Role]
    svg: str | None = None

    def to_dict(self) -> dict:
        return {
            "index": self.index,
            "text": self.text,
            "entities": [asdict(e) for e in self.entities],
            "senses": {
                k: [asdict(s) for s in v] for k, v in self.senses.items()
            },
            "roles": [asdict(r) for r in self.roles],
            "svg": self.svg,
        }


def lookup_synsets(lemma: str, pos: str, max_senses: int = 3) -> list[WordSense]:
    wn_pos = POS_TO_WN.get(pos)
    if wn_pos is None:
        return []
    out: list[WordSense] = []
    for syn in wn.synsets(lemma, pos=wn_pos)[:max_senses]:
        out.append(
            WordSense(
                name=syn.name(),
                pos=syn.pos(),
                definition=syn.definition(),
                examples=list(syn.examples())[:2],
                hypernyms=[h.name() for h in syn.hypernyms()[:3]],
                hyponyms=[h.name() for h in syn.hyponyms()[:3]],
            )
        )
    return out


def extract_roles(sent) -> list[Role]:
    """Walk the dep tree and pull out subject/predicate/object/modifier triples.
    Verbs anchor each frame; for every verb we look at its direct dependents.
    """
    roles: list[Role] = []
    for tok in sent:
        if tok.pos_ != "VERB":
            continue
        verb = tok.text
        for child in tok.children:
            label = None
            if child.dep_ in ("nsubj", "nsubjpass"):
                label = "Agent (subject)"
            elif child.dep_ in ("dobj", "obj"):
                label = "Patient (direct object)"
            elif child.dep_ == "iobj":
                label = "Recipient (indirect object)"
            elif child.dep_ == "attr":
                label = "Attribute"
            elif child.dep_ in ("advmod", "npadvmod"):
                label = "Manner / Adverbial"
            elif child.dep_ in ("prep", "agent"):
                pobj = " ".join(c.text for c in child.subtree)
                roles.append(Role(role=f"PP ({child.text})", text=pobj, head=verb, dep=child.dep_))
                continue
            elif child.dep_ in ("amod",):
                label = "Modifier"
            if label:
                phrase = " ".join(c.text for c in child.subtree)
                roles.append(Role(role=label, text=phrase, head=verb, dep=child.dep_))
    return roles


def analyse_text(text: str, *, render_svg: bool = True) -> list[SentenceAnalysis]:
    nlp = get_nlp()
    doc = nlp(text)
    out: list[SentenceAnalysis] = []
    for idx, sent in enumerate(doc.sents):
        ents = [Entity(text=e.text, label=e.label_, start=e.start_char - sent.start_char,
                       end=e.end_char - sent.start_char)
                for e in sent.ents]
        senses: dict[str, list[WordSense]] = {}
        for tok in sent:
            if tok.pos_ in POS_TO_WN and tok.is_alpha and not tok.is_stop:
                key = f"{tok.lemma_.lower()} ({tok.pos_})"
                if key in senses:
                    continue
                ws = lookup_synsets(tok.lemma_.lower(), tok.pos_)
                if ws:
                    senses[key] = ws
        roles = extract_roles(sent)
        svg = None
        if render_svg:
            try:
                svg = displacy.render(sent.as_doc(), style="dep",
                                      jupyter=False,
                                      options={"compact": True, "distance": 100})
            except Exception:
                svg = None
        out.append(
            SentenceAnalysis(
                index=idx,
                text=sent.text.strip(),
                entities=ents,
                senses=senses,
                roles=roles,
                svg=svg,
            )
        )
    return out


def summary(analyses: list[SentenceAnalysis]) -> dict:
    return {
        "sentence_count": len(analyses),
        "entity_count": sum(len(a.entities) for a in analyses),
        "role_count": sum(len(a.roles) for a in analyses),
        "sense_lemmas": sum(len(a.senses) for a in analyses),
    }
