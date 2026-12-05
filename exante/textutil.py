"""Dependency-free text utilities: tokenisation, light stemming, Jaccard, TF-IDF, BM25."""

from __future__ import annotations

import math
import re
from collections import Counter
from collections.abc import Iterable, Sequence

STOPWORDS = frozenset(
    [
        "a",
        "an",
        "and",
        "are",
        "as",
        "at",
        "be",
        "been",
        "but",
        "by",
        "can",
        "for",
        "from",
        "has",
        "have",
        "in",
        "into",
        "is",
        "it",
        "its",
        "of",
        "on",
        "or",
        "our",
        "over",
        "such",
        "than",
        "that",
        "the",
        "their",
        "then",
        "there",
        "these",
        "this",
        "those",
        "to",
        "under",
        "using",
        "via",
        "was",
        "we",
        "were",
        "what",
        "when",
        "where",
        "which",
        "while",
        "with",
        "within",
        "without",
        "not",
        "no",
        "also",
        "more",
        "less",
        "both",
        "each",
        "other",
        "show",
        "shows",
        "shown",
        "find",
        "finds",
        "found",
        "propose",
        "proposed",
        "paper",
        "study",
        "results",
        "result",
        "approach",
        "method",
        "methods",
        "based",
        "new",
        "novel",
    ]
)

_TOKEN = re.compile(r"[a-z0-9]+(?:[@\-][a-z0-9]+)*")


def stem(token: str) -> str:
    for suffix in ("ations", "ation", "ings", "ing", "ies", "ers", "er", "ed", "es", "s"):
        if len(token) > len(suffix) + 3 and token.endswith(suffix):
            if suffix == "ies":
                return token[: -len(suffix)] + "y"
            return token[: -len(suffix)]
    return token


def tokens(text: str, *, keep_stopwords: bool = False) -> list[str]:
    out = []
    for raw in _TOKEN.findall(text.lower()):
        if not keep_stopwords and raw in STOPWORDS:
            continue
        out.append(stem(raw))
    return out


def term_set(text: str) -> frozenset[str]:
    return frozenset(tokens(text))


def jaccard(a: Iterable[str], b: Iterable[str]) -> float:
    sa, sb = set(a), set(b)
    if not sa and not sb:
        return 1.0
    if not sa or not sb:
        return 0.0
    return len(sa & sb) / len(sa | sb)


def normalize_span(text: str) -> str:
    return " ".join(text.lower().split())


class TfidfIndex:
    """Cosine similarity over TF-IDF vectors (bounded in [0, 1])."""

    def __init__(self, docs: Sequence[tuple[str, str]]):
        self.ids = [doc_id for doc_id, _ in docs]
        self.tfs = [Counter(tokens(text)) for _, text in docs]
        n = len(docs)
        df: Counter[str] = Counter()
        for tf in self.tfs:
            df.update(tf.keys())
        self.idf = {term: math.log((1 + n) / (1 + count)) + 1.0 for term, count in df.items()}
        self.vectors = [self._vector(tf) for tf in self.tfs]

    def _vector(self, tf: Counter[str]) -> dict[str, float]:
        vec = {
            t: (1 + math.log(c)) * self.idf.get(t, math.log(1 + len(self.ids)) + 1.0) for t, c in tf.items()
        }
        norm = math.sqrt(sum(v * v for v in vec.values())) or 1.0
        return {t: v / norm for t, v in vec.items()}

    def similarities(self, text: str) -> list[tuple[str, float]]:
        query = self._vector(Counter(tokens(text)))
        scores = []
        for doc_id, vec in zip(self.ids, self.vectors, strict=True):
            score = sum(weight * vec.get(term, 0.0) for term, weight in query.items())
            scores.append((doc_id, round(min(1.0, max(0.0, score)), 6)))
        return sorted(scores, key=lambda item: (-item[1], item[0]))


class BM25Index:
    """Okapi BM25 (k1=1.5, b=0.75) for ranking closest prior work."""

    def __init__(self, docs: Sequence[tuple[str, str]], k1: float = 1.5, b: float = 0.75):
        self.ids = [doc_id for doc_id, _ in docs]
        self.docs = [Counter(tokens(text)) for _, text in docs]
        self.lengths = [sum(d.values()) for d in self.docs]
        self.avgdl = (sum(self.lengths) / len(self.lengths)) if self.lengths else 0.0
        self.k1, self.b = k1, b
        n = len(self.docs)
        df: Counter[str] = Counter()
        for doc in self.docs:
            df.update(doc.keys())
        self.idf = {t: math.log(1 + (n - c + 0.5) / (c + 0.5)) for t, c in df.items()}

    def search(self, text: str, k: int = 5) -> list[tuple[str, float]]:
        query = tokens(text)
        scores = []
        for doc_id, doc, length in zip(self.ids, self.docs, self.lengths, strict=True):
            score = 0.0
            for term in query:
                freq = doc.get(term, 0)
                if not freq:
                    continue
                denom = freq + self.k1 * (1 - self.b + self.b * length / (self.avgdl or 1.0))
                score += self.idf.get(term, 0.0) * freq * (self.k1 + 1) / denom
            scores.append((doc_id, round(score, 6)))
        scores.sort(key=lambda item: (-item[1], item[0]))
        return [item for item in scores[:k] if item[1] > 0]
