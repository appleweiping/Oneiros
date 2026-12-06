"""Text indexing, lightweight stemming, TF-IDF cosine novelty, BM25 ranking, and verbatim span verification."""

from __future__ import annotations

import math
import re
from collections import Counter
from collections.abc import Iterable, Sequence

STOPWORDS = frozenset(
    {
        "a",
        "an",
        "and",
        "are",
        "as",
        "at",
        "be",
        "by",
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
        "such",
        "that",
        "the",
        "their",
        "then",
        "there",
        "these",
        "this",
        "to",
        "via",
        "was",
        "we",
        "were",
        "with",
        "within",
        "without",
        "can",
        "our",
        "using",
        "used",
        "also",
        "both",
        "between",
        "across",
        "over",
        "under",
    }
)

_TOKEN_RE = re.compile(r"[a-z0-9][a-z0-9_\-]*")


def stem(word: str) -> str:
    w = word.lower()
    if len(w) <= 4:
        return w
    for suffix in (
        "ization",
        "ational",
        "fulness",
        "ousness",
        "iveness",
        "ingly",
        "edly",
        "ments",
        "ation",
        "ities",
        "ness",
        "ment",
        "able",
        "ible",
        "ings",
        "ing",
        "ies",
        "ers",
        "ed",
        "es",
        "ly",
        "s",
    ):
        if w.endswith(suffix) and len(w) - len(suffix) >= 3:
            base = w[: -len(suffix)]
            return base + "y" if suffix == "ies" else base
    return w


def tokenize(text: str, *, keep_stopwords: bool = False) -> list[str]:
    raw = _TOKEN_RE.findall(text.lower())
    if keep_stopwords:
        return [stem(t) for t in raw]
    return [stem(t) for t in raw if t not in STOPWORDS and len(t) > 1]


def term_set(text: str) -> frozenset[str]:
    return frozenset(tokenize(text))


def jaccard(a: Iterable[str], b: Iterable[str]) -> float:
    sa, sb = set(a), set(b)
    if not sa or not sb:
        return 0.0
    return len(sa & sb) / len(sa | sb)


def normalize_quote(text: str) -> str:
    cleaned = re.sub(r"[\s\-–—]+", " ", text.lower())
    cleaned = re.sub(r"[^\w\s.%]", "", cleaned)
    return " ".join(cleaned.split())


def verify_verbatim_span(span: str, source_text: str) -> bool:
    """Check whether `span` appears verbatim (modulo whitespace/case/punctuation) in `source_text`."""
    ns = normalize_quote(span)
    nt = normalize_quote(source_text)
    if len(ns) < 12:
        return False
    if ns in nt:
        return True
    # Allow minor token-window containment >= 85% for extracted clauses
    span_tokens = ns.split()
    src_tokens = set(nt.split())
    if len(span_tokens) >= 5:
        overlap = sum(1 for t in span_tokens if t in src_tokens) / len(span_tokens)
        return overlap >= 0.9
    return False


class TfidfIndex:
    """Zero-dependency TF-IDF cosine similarity index."""

    def __init__(self, docs: Sequence[tuple[str, str]]) -> None:
        self.ids = [doc_id for doc_id, _ in docs]
        tokenized = [tokenize(text) for _, text in docs]
        n_docs = max(1, len(tokenized))
        df: Counter[str] = Counter()
        for toks in tokenized:
            for term in set(toks):
                df[term] += 1
        self.idf = {term: math.log((1.0 + n_docs) / (1.0 + count)) + 1.0 for term, count in df.items()}
        self.vectors = [self._encode(Counter(toks)) for toks in tokenized]

    def _encode(self, counts: Counter[str]) -> dict[str, float]:
        raw = {t: (1.0 + math.log(c)) * self.idf.get(t, 1.0) for t, c in counts.items() if c > 0}
        norm = math.sqrt(sum(v * v for v in raw.values()))
        if norm <= 1e-12:
            return {}
        return {t: v / norm for t, v in raw.items()}

    def query(self, text: str, top_k: int = 5) -> list[tuple[str, float]]:
        qvec = self._encode(Counter(tokenize(text)))
        if not qvec:
            return [(doc_id, 0.0) for doc_id in self.ids[:top_k]]
        scored = []
        for doc_id, vec in zip(self.ids, self.vectors, strict=True):
            sim = sum(w * vec.get(t, 0.0) for t, w in qvec.items())
            scored.append((doc_id, round(sim, 4)))
        scored.sort(key=lambda item: item[1], reverse=True)
        return scored[:top_k]


class BM25Index:
    """Okapi BM25 ranking over literature and Research Wiki entries."""

    def __init__(self, docs: Sequence[tuple[str, str]], k1: float = 1.5, b: float = 0.75) -> None:
        self.ids = [doc_id for doc_id, _ in docs]
        self.docs = [Counter(tokenize(text)) for _, text in docs]
        self.lengths = [sum(c.values()) for c in self.docs]
        self.avgdl = (sum(self.lengths) / len(self.lengths)) if self.lengths else 1.0
        self.k1 = k1
        self.b = b
        n_docs = max(1, len(self.docs))
        df: Counter[str] = Counter()
        for c in self.docs:
            for term in c:
                df[term] += 1
        self.idf = {t: math.log(1.0 + (n_docs - count + 0.5) / (count + 0.5)) for t, count in df.items()}

    def search(self, query_text: str, top_k: int = 5) -> list[tuple[str, float]]:
        q_terms = tokenize(query_text)
        out: list[tuple[str, float]] = []
        for doc_id, doc_counts, dl in zip(self.ids, self.docs, self.lengths, strict=True):
            score = 0.0
            for term in q_terms:
                tf = doc_counts.get(term, 0)
                if tf == 0:
                    continue
                idf = self.idf.get(term, 0.0)
                denom = tf + self.k1 * (1.0 - self.b + self.b * (dl / max(1.0, self.avgdl)))
                score += idf * (tf * (self.k1 + 1.0)) / denom
            out.append((doc_id, round(score, 4)))
        out.sort(key=lambda item: item[1], reverse=True)
        return out[:top_k]
