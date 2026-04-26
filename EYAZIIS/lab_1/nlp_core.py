"""NLP primitives shared by Lab 1 (and reused by Lab 2).

The lab variant is *English / PDF / Task 3* — the deliverable is a dictionary
of lexemes alphabetically sorted, where every lexeme carries a list of
collocations. Collocations are extracted from the source text automatically
using bigram/trigram association measures from NLTK.
"""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
from functools import lru_cache
from typing import Iterable

import nltk
import spacy
from nltk.collocations import BigramCollocationFinder, TrigramCollocationFinder
from nltk.metrics import BigramAssocMeasures, TrigramAssocMeasures

EN_STOPWORDS = set(nltk.corpus.stopwords.words("english"))


@lru_cache(maxsize=1)
def get_spacy() -> spacy.language.Language:
    return spacy.load("en_core_web_sm", disable=["ner"])


@dataclass
class TokenInfo:
    text: str
    lemma: str
    pos: str
    is_alpha: bool

    @property
    def keep(self) -> bool:
        return self.is_alpha and self.lemma.lower() not in EN_STOPWORDS


@dataclass
class LexemeRecord:
    lemma: str
    pos: str
    frequency: int
    forms: dict[str, int] = field(default_factory=dict)
    collocations: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "lemma": self.lemma,
            "pos": self.pos,
            "frequency": self.frequency,
            "forms": self.forms,
            "collocations": self.collocations,
        }


def analyze_text(raw: str) -> list[TokenInfo]:
    """Run spaCy over the input and return a flat list of TokenInfo."""
    nlp = get_spacy()
    doc = nlp(raw)
    return [
        TokenInfo(
            text=tok.text,
            lemma=tok.lemma_.lower(),
            pos=tok.pos_,
            is_alpha=tok.is_alpha,
        )
        for tok in doc
    ]


def build_lexicon(tokens: Iterable[TokenInfo]) -> dict[str, LexemeRecord]:
    """Aggregate tokens into a lemma->LexemeRecord dict.
    Different surface forms are kept under .forms.
    """
    lex: dict[str, LexemeRecord] = {}
    for t in tokens:
        if not t.keep:
            continue
        rec = lex.get(t.lemma)
        if rec is None:
            rec = LexemeRecord(lemma=t.lemma, pos=t.pos, frequency=0)
            lex[t.lemma] = rec
        rec.frequency += 1
        rec.forms[t.text.lower()] = rec.forms.get(t.text.lower(), 0) + 1
        if rec.pos != t.pos and rec.frequency == 1:
            rec.pos = t.pos
    return dict(sorted(lex.items()))


def extract_collocations(
    tokens: list[TokenInfo],
    *,
    min_freq: int = 2,
    top_bigrams: int = 80,
    top_trigrams: int = 40,
) -> list[str]:
    """Return a list of high-quality bigrams/trigrams as 'word1 word2[ word3]'.
    Uses the lemma stream filtered to alphabetic non-stopword tokens.
    """
    lemmas = [t.lemma for t in tokens if t.keep]
    if len(lemmas) < 5:
        return []

    big = BigramCollocationFinder.from_words(lemmas)
    big.apply_freq_filter(min_freq)
    bigrams = big.nbest(BigramAssocMeasures.likelihood_ratio, top_bigrams)

    tri = TrigramCollocationFinder.from_words(lemmas)
    tri.apply_freq_filter(min_freq)
    trigrams = tri.nbest(TrigramAssocMeasures.likelihood_ratio, top_trigrams)

    out = [" ".join(b) for b in bigrams] + [" ".join(t) for t in trigrams]
    return out


def assign_collocations(
    lex: dict[str, LexemeRecord],
    collocations: list[str],
) -> None:
    """For every lemma, attach the collocations it participates in."""
    for phrase in collocations:
        for word in phrase.split():
            rec = lex.get(word)
            if rec is not None and phrase not in rec.collocations:
                rec.collocations.append(phrase)
