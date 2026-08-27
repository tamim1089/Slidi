#!/usr/bin/env python3
"""A local vector index over the figure descriptions and their metadata.

The index is the thing select.py queries. It holds one row per figure, and each row
carries enough to rank it, to embed it or not, and to trace it back to its source. It is
stored as plain files in an index directory, so it is easy to read, diff, and rebuild:

    figures.jsonl   one IndexEntry per line, the full schema below
    meta.json       the embedder name, the vector length, the row count, the build time

The row schema, one JSON object per line in figures.jsonl:

    fig_id          stable id, "<source-sha12>:<figure-file>"
    source_sha256   links to the ledger row for the source
    source_url      where the source came from
    source_title    the source title, may be null
    figure_file     the png filename
    path            the png on disk
    kind            raster | vector | table
    page            1-based page in the source
    bbox            [x0, y0, x1, y1] in points
    width, height   pixels of the png
    caption         caption text found next to the figure
    description     the vision model description, the main search signal
    license         the raw license string from the ledger
    license_class   normalized class from policy.classify
    reuse           may this figure be embedded, from policy.may_reuse, never a model
    embedding       the vector, length = meta.dim
    embed_model     which embedder produced the vector
    indexed_at      iso 8601

The embedding comes from clients.embedder. Its default is a deterministic fallback, so the
index builds and queries today. Swap in a learned embedder for quality and rebuild.
"""
from __future__ import annotations

import json
import os
import sys

import numpy as np

import clients
import ledger
import policy
from schema import FigureRecord, IndexEntry

FIGURES_FILE = "figures.jsonl"
META_FILE = "meta.json"


def _license_for(source_sha256: str, license_by_sha: dict | None) -> str | None:
    if license_by_sha and source_sha256 in license_by_sha:
        return license_by_sha[source_sha256]
    row = ledger.find_by_sha256(source_sha256)
    return row.get("license") if row else None


def build_entries(
    records: list,
    *,
    embedder=None,
    license_by_sha: dict | None = None,
    indexed_at: str | None = None,
) -> list:
    """Turn described FigureRecords into IndexEntries. Looks up each source license in the
    ledger, sets reuse by the policy, and embeds the search text. A record with no words at
    all still gets an entry, so its metadata is searchable, it just has a weak vector."""
    embedder = embedder or clients.embedder
    indexed_at = indexed_at or ledger.now_iso()
    entries: list = []
    for rec in records:
        lic = _license_for(rec.source_sha256, license_by_sha)
        entry = IndexEntry(
            fig_id=rec.fig_id,
            source_sha256=rec.source_sha256,
            source_url=rec.source_url,
            source_title=rec.source_title,
            figure_file=rec.figure_file,
            path=rec.path,
            kind=rec.kind,
            page=rec.page,
            bbox=rec.bbox,
            width=rec.width,
            height=rec.height,
            caption=rec.caption,
            description=rec.description,
            license=lic or "",
            license_class=policy.classify(lic),
            reuse=policy.may_reuse(lic),
            embedding=[],
            embed_model=embedder.name,
            indexed_at=indexed_at,
        )
        entry.embedding = embedder.embed(entry.search_text())
        entries.append(entry)
    return entries


def write_index(entries: list, index_dir: str, *, embedder=None, upsert: bool = True) -> None:
    """Write the index files. With upsert on, existing rows with the same fig_id are
    replaced and new ones added, so a rebuild of one source does not wipe the rest."""
    embedder = embedder or clients.embedder
    os.makedirs(index_dir, exist_ok=True)
    path = os.path.join(index_dir, FIGURES_FILE)

    merged: dict = {}
    if upsert and os.path.exists(path):
        for e in _read_entries(path):
            merged[e.fig_id] = e
    for e in entries:
        merged[e.fig_id] = e

    rows = list(merged.values())
    with open(path, "w", encoding="utf-8") as f:
        for e in rows:
            f.write(json.dumps(e.to_dict(), ensure_ascii=False) + "\n")

    meta = {
        "embed_model": embedder.name,
        "dim": embedder.dim,
        "count": len(rows),
        "reusable": sum(1 for e in rows if e.reuse),
        "reference_only": sum(1 for e in rows if not e.reuse),
        "built_at": ledger.now_iso(),
    }
    with open(os.path.join(index_dir, META_FILE), "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2)


def _read_entries(path: str) -> list:
    out: list = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                out.append(IndexEntry.from_dict(json.loads(line)))
    return out


class Index:
    """The loaded index, ready to search. Holds the entries and a matrix of their vectors,
    so a query is one matrix multiply. Cosine similarity, since the vectors are unit norm
    from the embedder, so the dot product is the cosine."""

    def __init__(self, entries: list, dim: int):
        self.entries = entries
        self.dim = dim
        if entries:
            self.matrix = np.array([e.embedding for e in entries], dtype=np.float32)
        else:
            self.matrix = np.zeros((0, dim), dtype=np.float32)

    def __len__(self) -> int:
        return len(self.entries)

    def similarities(self, query_vec: list) -> np.ndarray:
        """Cosine of the query against every row. Empty index gives an empty array."""
        if len(self.entries) == 0:
            return np.zeros((0,), dtype=np.float32)
        q = np.array(query_vec, dtype=np.float32)
        qn = np.linalg.norm(q)
        if qn > 0:
            q = q / qn
        return self.matrix @ q


def load_index(index_dir: str) -> Index:
    path = os.path.join(index_dir, FIGURES_FILE)
    entries = _read_entries(path) if os.path.exists(path) else []
    dim = len(entries[0].embedding) if entries else clients.embedder.dim
    meta_path = os.path.join(index_dir, META_FILE)
    if os.path.exists(meta_path):
        with open(meta_path, encoding="utf-8") as f:
            dim = json.load(f).get("dim", dim)
    return Index(entries, dim)


def main(argv: list) -> int:
    """Report an index directory, or build one from a records jsonl."""
    if len(argv) >= 2 and argv[0] == "--build":
        records_jsonl, index_dir = argv[1], argv[2]
        records = []
        with open(records_jsonl, encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    records.append(FigureRecord.from_dict(json.loads(line)))
        entries = build_entries(records)
        write_index(entries, index_dir)
        print(f"built index of {len(entries)} figures in {index_dir}")
        return 0
    if argv:
        idx = load_index(argv[0])
        reuse = sum(1 for e in idx.entries if e.reuse)
        print(f"index at {argv[0]}: {len(idx)} figures, {reuse} reusable, "
              f"{len(idx) - reuse} reference only, dim {idx.dim}")
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
