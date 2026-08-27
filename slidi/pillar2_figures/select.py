#!/usr/bin/env python3
"""Rank the figures for one manuscript request, and enforce the licensing gate.

Pillar 1 writes a figure request on an idea: what is needed, what claim it supports, and a
hint at which source it should come from. This stage turns that request into a ranked list
of real figures from the index. The model then picks one from the list. It never designs a
figure and it never sees a figure the gate removed, so the model surface stays a pick.

    request                          index                      ranked candidates
    {need, supports_claim,   ->  the local vector index  ->  [Candidate, Candidate, ...]
     source_hint}                 select ranks and gates      the model picks one

The licensing gate is the load-bearing rule here. When the figure will be embedded in a
published deck, select removes every reference-only figure before ranking, so a figure that
may not be reused is never offered for embedding. It is still available in reference mode,
where the system reads it and draws its own figure instead. This is DECISIONS.md section 4,
enforced in code, checked by an assertion that no embed result is ever reference only.

Ranking blends four plain signals, all deterministic:

    semantic    cosine of the request against the figure description, from the embedder
    lexical     word overlap of the request with the caption, description, and title
    source      a bonus when the figure comes from the source the manuscript pointed to
    kind        a small nudge toward the kind of figure the need describes
"""
from __future__ import annotations

import json
import os
import re
import sys
from dataclasses import dataclass

import clients
from index import Index, load_index
from schema import Candidate

_TOKEN = re.compile(r"[a-z0-9]+")
_STOP = frozenset(
    "a an and are as at be by for from in into is it its of on or over the their then to "
    "with without that this these those which what when where how show shows showing over "
    "diagram figure picture image plot chart".split()
)


@dataclass
class FigureRequest:
    """A request lifted from a manuscript idea's `figure` block."""
    need: str
    supports_claim: str
    source_hint: str = ""

    @classmethod
    def from_manuscript(cls, figure: dict) -> "FigureRequest":
        return cls(
            need=figure.get("need", ""),
            supports_claim=figure.get("supports_claim", ""),
            source_hint=figure.get("source_hint", "") or "",
        )

    def query_text(self) -> str:
        return f"{self.need} {self.supports_claim}".strip()


def _content_tokens(text: str) -> set:
    return {t for t in _TOKEN.findall((text or "").lower()) if t not in _STOP and len(t) > 2}


def _lexical_overlap(query_tokens: set, entry) -> float:
    """Jaccard-like overlap of the request words with the figure text. Rewards a figure
    whose caption or description names the same things the request names."""
    hay = _content_tokens(f"{entry.caption} {entry.description} {entry.source_title or ''}")
    if not query_tokens or not hay:
        return 0.0
    shared = query_tokens & hay
    return len(shared) / len(query_tokens)


def _kind_bonus(need: str, kind: str) -> float:
    need = need.lower()
    wants_table = any(w in need for w in ("table", "comparison", "parameters", "results"))
    wants_plot = any(w in need for w in ("plot", "graph", "curve", "axis", "versus", "vs "))
    if wants_table and kind == "table":
        return 0.06
    if wants_plot and kind in ("vector", "raster"):
        return 0.04
    if not wants_table and kind == "table":
        return -0.04   # a diagram was asked for, a table is a weak answer
    return 0.0


def select(
    request: FigureRequest,
    index: Index,
    *,
    embedder=None,
    for_embedding: bool = True,
    source_sha_by_hint: dict | None = None,
    k: int = 8,
) -> list:
    """Rank figures for the request and return the top k candidates.

    for_embedding=True is the strict mode. Reference-only figures are removed before
    ranking, so the returned list is safe to embed. for_embedding=False returns everything
    for internal reference, each candidate carrying whether it may be embedded.
    """
    embedder = embedder or clients.embedder
    query_text = request.query_text()
    query_vec = embedder.embed(query_text)
    query_tokens = _content_tokens(query_text)

    # The licensing gate. In embed mode, drop reference-only figures up front.
    pool = [e for e in index.entries if (e.reuse or not for_embedding)]
    if not pool:
        return []

    sub = Index(pool, index.dim)
    sims = sub.similarities(query_vec)

    hint_sha = ""
    if request.source_hint and source_sha_by_hint:
        hint_sha = source_sha_by_hint.get(request.source_hint, "")

    scored: list = []
    for i, entry in enumerate(pool):
        semantic = float(sims[i])
        lexical = _lexical_overlap(query_tokens, entry)
        source_bonus = 0.1 if (hint_sha and entry.source_sha256 == hint_sha) else 0.0
        kind_bonus = _kind_bonus(request.need, entry.kind)
        score = 0.55 * semantic + 0.35 * lexical + source_bonus + kind_bonus

        why = []
        if semantic > 0:
            why.append(f"desc match {semantic:.2f}")
        if lexical > 0:
            why.append(f"word overlap {lexical:.2f}")
        if source_bonus:
            why.append("from the cited source")
        if kind_bonus > 0:
            why.append(f"{entry.kind} suits the need")
        why.append(f"license {entry.license_class}")

        scored.append((score, entry, why))

    scored.sort(key=lambda t: t[0], reverse=True)

    candidates: list = []
    for score, entry, why in scored[:k]:
        candidates.append(Candidate(
            fig_id=entry.fig_id,
            path=entry.path,
            score=round(score, 4),
            kind=entry.kind,
            caption=entry.caption,
            description=entry.description,
            license=entry.license,
            reuse=entry.reuse,
            may_embed=entry.reuse,   # embedding needs reuse in either mode
            source_title=entry.source_title,
            source_url=entry.source_url,
            why=why,
        ))

    # The invariant. An embed result must never contain a reference-only figure.
    if for_embedding:
        assert all(c.reuse for c in candidates), "licensing gate leaked a reference-only figure"
    return candidates


def select_from_dir(figure: dict, index_dir: str, **kw) -> list:
    """Convenience: load an index directory and rank one manuscript figure block."""
    idx = load_index(index_dir)
    return select(FigureRequest.from_manuscript(figure), idx, **kw)


def main(argv: list) -> int:
    """Rank against a built index. Usage: select.py INDEX_DIR "need words" [--reference]."""
    if len(argv) < 2:
        print(__doc__)
        return 2
    index_dir, need = argv[0], argv[1]
    for_embedding = "--reference" not in argv[2:]
    req = FigureRequest(need=need, supports_claim=need)
    idx = load_index(index_dir)
    out = select(req, idx, for_embedding=for_embedding, k=6)
    mode = "embed (reuse-only)" if for_embedding else "reference (all)"
    print(f"request: {need!r}  mode: {mode}  pool: {len(idx)} figures\n")
    for rank, c in enumerate(out, 1):
        embed = "EMBED-OK" if c.reuse else "reference-only"
        short = c.fig_id.split(":", 1)[-1]
        print(f"{rank}. {c.score:.3f}  {embed:<14} {c.kind:<6} {short}")
        if c.caption:
            print(f"     {c.caption[:80]}")
        print(f"     why: {', '.join(c.why)}")
    if not out:
        print("no candidates. An empty embed result means nothing reusable matched.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
