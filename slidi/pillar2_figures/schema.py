#!/usr/bin/env python3
"""The shapes every figure module agrees on.

One place defines the records that flow through the pipeline, so ingest, extract,
describe, index, and select never disagree about a field name. These are plain
dataclasses with a `to_dict` and a `from_dict`, because the index is stored as JSONL
and the ledger is JSONL, and a dataclass keeps the reader honest about what a row holds.

The pipeline stages and the record each one produces:

    ingest   ->  a ledger row (url, path, bytes, sha256, license, ...)   see ledger.py
    extract  ->  FigureRecord, one per figure pulled from a source
    describe ->  the same FigureRecord with `description` filled by the VLM
    index    ->  IndexEntry, a FigureRecord plus an embedding and a reuse flag
    select   ->  Candidate, one ranked option handed to the model to pick
"""
from __future__ import annotations

import re
from dataclasses import asdict, dataclass, field
from typing import Optional


# The three kinds of figure the extractor emits, keyed by filename prefix so the kind
# survives even when only the filename is known. `fig` is a raster picture lifted whole,
# `vec` is a cluster of vector drawing rendered to a bitmap, `tbl` is a detected table.
KIND_BY_PREFIX = {"fig": "raster", "vec": "vector", "tbl": "table"}


def slugify(text: str, limit: int = 72) -> str:
    """A short lowercase filename fragment from a caption. Matches the names already in
    the ledger, so a figure extracted twice keeps one stable name."""
    text = (text or "").lower()
    text = re.sub(r"[^a-z0-9]+", "-", text)
    text = text.strip("-")
    return text[:limit].strip("-")


@dataclass
class FigureRecord:
    """One figure pulled from one source. Extract fills everything but `description`,
    describe fills `description`. `bbox` is in PDF points, origin top left."""
    fig_id: str                    # stable id: f"{source_sha256[:12]}:{figure_file}"
    source_sha256: str             # links back to the ledger row for the source
    source_url: str
    source_title: Optional[str]
    figure_file: str               # e.g. fig-003-a-commit-graph.png
    path: str                      # where the extracted png sits on disk
    kind: str                      # raster | vector | table
    page: int                      # 1-based page number in the source
    bbox: list                     # [x0, y0, x1, y1] in points
    width: int                     # pixels of the saved png
    height: int
    caption: str = ""              # nearby caption text, empty if none found
    description: str = ""          # filled by the VLM in describe.py
    ocr_terms: list = field(default_factory=list)

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, d: dict) -> "FigureRecord":
        known = {k: d.get(k) for k in cls.__dataclass_fields__}
        return cls(**known)


@dataclass
class IndexEntry:
    """A figure ready to search. It carries the figure record fields plus the license,
    the deterministic reuse decision, and the embedding vector. `reuse` is set by the
    policy in policy.py, never by a model, so the licensing gate cannot be argued with."""
    fig_id: str
    source_sha256: str
    source_url: str
    source_title: Optional[str]
    figure_file: str
    path: str
    kind: str
    page: int
    bbox: list
    width: int
    height: int
    caption: str
    description: str
    license: str                   # the raw license string from the ledger
    license_class: str             # normalized class, see policy.classify
    reuse: bool                    # may this figure be embedded in a published deck
    embedding: list                # the vector the index searches over
    embed_model: str               # which embedder produced it
    indexed_at: str                # iso 8601

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, d: dict) -> "IndexEntry":
        known = {k: d.get(k) for k in cls.__dataclass_fields__}
        return cls(**known)

    def search_text(self) -> str:
        """The text the embedder turns into the stored vector. Description first, because
        it is the richest signal, then the caption, then the source title."""
        parts = [self.description, self.caption, self.source_title or ""]
        return " ".join(p for p in parts if p).strip()


@dataclass
class Candidate:
    """One ranked option select hands back for the model to pick. It says why it ranked
    where it did, and whether the licensing gate allows embedding it. A model reads this
    list and answers with one choice. It never sees the figures the gate removed."""
    fig_id: str
    path: str
    score: float
    kind: str
    caption: str
    description: str
    license: str
    reuse: bool                    # may be embedded, straight from the policy
    may_embed: bool                # the same in the current select mode, kept explicit
    source_title: Optional[str]
    source_url: str
    why: list                      # short reasons, for the log and the picker

    def to_dict(self) -> dict:
        return asdict(self)


def figure_id(source_sha256: str, figure_file: str) -> str:
    """The one place the id is formed, so ingest, extract, and index all agree."""
    return f"{source_sha256[:12]}:{figure_file}"
