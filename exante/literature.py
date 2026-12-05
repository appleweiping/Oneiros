"""Literature retrieval from OpenAlex, arXiv and Semantic Scholar (all usable without keys)."""

from __future__ import annotations

import asyncio
import re
import xml.etree.ElementTree as ET
from collections.abc import Sequence
from typing import Protocol

import httpx

from .core.models import Paper
from .core.redact import safe_error

OPENALEX = "https://api.openalex.org/works"
ARXIV = "https://export.arxiv.org/api/query"
S2 = "https://api.semanticscholar.org/graph/v1/paper/search"
_ATOM = "{http://www.w3.org/2005/Atom}"


class LiteratureSource(Protocol):
    async def search_many(self, queries: Sequence[str], limit: int) -> tuple[list[Paper], list[str]]:
        """Return (papers, warnings)."""


def _norm_title(title: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", title.lower()).strip()


def dedupe(papers: Sequence[Paper]) -> list[Paper]:
    seen: dict[str, Paper] = {}
    for paper in papers:
        key = _norm_title(paper.title)
        if not key:
            continue
        current = seen.get(key)
        if current is None or (len(paper.abstract) > len(current.abstract)):
            seen[key] = paper
    return list(seen.values())


def openalex_abstract(inverted: dict | None) -> str:
    if not inverted:
        return ""
    positions: list[tuple[int, str]] = []
    for word, idxs in inverted.items():
        for idx in idxs:
            positions.append((int(idx), word))
    return " ".join(word for _, word in sorted(positions))


class WebLiterature:
    """Queries all three providers concurrently; a failing provider becomes a warning."""

    def __init__(self, *, mailto: str = "", s2_key: str = "", timeout: float = 30.0):
        self.mailto = mailto
        self.s2_key = s2_key
        self.timeout = timeout

    async def _openalex(self, client: httpx.AsyncClient, query: str, limit: int) -> list[Paper]:
        params = {"search": query, "per-page": str(min(limit, 50))}
        if self.mailto:
            params["mailto"] = self.mailto
        resp = await client.get(OPENALEX, params=params)
        resp.raise_for_status()
        papers = []
        for work in resp.json().get("results", []):
            wid = str(work.get("id", "")).rsplit("/", 1)[-1]
            if not wid:
                continue
            papers.append(
                Paper(
                    id=f"openalex:{wid}",
                    title=work.get("display_name") or work.get("title") or "",
                    abstract=openalex_abstract(work.get("abstract_inverted_index")),
                    year=int(work.get("publication_year") or 0),
                    venue=((work.get("primary_location") or {}).get("source") or {}).get("display_name", "")
                    or "",
                    url=work.get("doi") or work.get("id") or "",
                    source="openalex",
                )
            )
        return papers

    async def _arxiv(self, client: httpx.AsyncClient, query: str, limit: int) -> list[Paper]:
        params = {"search_query": f"all:{query}", "start": "0", "max_results": str(min(limit, 50))}
        resp = await client.get(ARXIV, params=params)
        resp.raise_for_status()
        root = ET.fromstring(resp.text)
        papers = []
        for entry in root.findall(f"{_ATOM}entry"):
            raw_id = (entry.findtext(f"{_ATOM}id") or "").rsplit("/abs/", 1)[-1]
            if not raw_id:
                continue
            published = entry.findtext(f"{_ATOM}published") or ""
            papers.append(
                Paper(
                    id=f"arxiv:{raw_id}",
                    title=" ".join((entry.findtext(f"{_ATOM}title") or "").split()),
                    abstract=" ".join((entry.findtext(f"{_ATOM}summary") or "").split()),
                    year=int(published[:4]) if published[:4].isdigit() else 0,
                    venue="arXiv",
                    url=f"https://arxiv.org/abs/{raw_id}",
                    source="arxiv",
                )
            )
        return papers

    async def _s2(self, client: httpx.AsyncClient, query: str, limit: int) -> list[Paper]:
        headers = {"x-api-key": self.s2_key} if self.s2_key else {}
        params = {"query": query, "limit": str(min(limit, 50)), "fields": "title,abstract,year,venue,url"}
        resp = await client.get(S2, params=params, headers=headers)
        resp.raise_for_status()
        return [
            Paper(
                id=f"s2:{item['paperId']}",
                title=item.get("title") or "",
                abstract=item.get("abstract") or "",
                year=int(item.get("year") or 0),
                venue=item.get("venue") or "",
                url=item.get("url") or "",
                source="semantic_scholar",
            )
            for item in resp.json().get("data", [])
            if item.get("paperId")
        ]

    async def search_many(self, queries: Sequence[str], limit: int) -> tuple[list[Paper], list[str]]:
        warnings: list[str] = []
        jobs = []
        names = []
        async with httpx.AsyncClient(timeout=self.timeout, follow_redirects=True) as client:
            for query in queries:
                for name, fn in (("openalex", self._openalex), ("arxiv", self._arxiv), ("s2", self._s2)):
                    jobs.append(fn(client, query, limit))
                    names.append(f"{name}:{query}")
            results = await asyncio.gather(*jobs, return_exceptions=True)
        papers: list[Paper] = []
        for name, result in zip(names, results, strict=True):
            if isinstance(result, BaseException):
                warnings.append(f"{name} failed: {safe_error(result, 200)}")
            else:
                papers.extend(result)
        return dedupe([p for p in papers if p.abstract]), warnings


class StaticLiterature:
    """Fixed corpus (offline demo / tests / user-supplied corpus.json)."""

    def __init__(self, papers: Sequence[Paper]):
        self.papers = list(papers)

    async def search_many(self, queries: Sequence[str], limit: int) -> tuple[list[Paper], list[str]]:
        return list(self.papers), []
