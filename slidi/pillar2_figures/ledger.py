#!/usr/bin/env python3
"""Read and append the download ledger.

The ledger is ledger/downloads.jsonl, one JSON object per line, already holding 236 rows
from earlier harvests. Its shape, read from the file, is:

    url, path, bytes, sha256, content_type, query, via, title,
    figures (list of png filenames), n_figures, pdf_deleted, when

This module reads that file and appends to it. It never rewrites a line, so the record of
what was downloaded and under what license stays intact. A new row must carry the same
keys, plus a `license` field, which older rows lack and ingest now adds.

The append is guarded against duplicates by sha-256, so running ingest twice does not add
the same source twice.
"""
from __future__ import annotations

import datetime as _dt
import json
import os
from typing import Iterator, Optional

HERE = os.path.dirname(os.path.abspath(__file__))
# ledger/downloads.jsonl sits at the repo root, three levels up from this file.
REPO_ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
DEFAULT_LEDGER = os.path.join(REPO_ROOT, "ledger", "downloads.jsonl")

# The keys a row carries. `license` is appended by this pillar and may be absent on the
# older rows, which is why readers default it rather than require it.
ROW_KEYS = (
    "url", "path", "bytes", "sha256", "content_type", "query", "via", "title",
    "figures", "n_figures", "pdf_deleted", "when", "license",
)


def iter_records(ledger_path: str = DEFAULT_LEDGER) -> Iterator[dict]:
    """Yield every row as a dict, skipping blank lines. Missing file yields nothing."""
    if not os.path.exists(ledger_path):
        return
    with open(ledger_path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            yield json.loads(line)


def known_sha256(ledger_path: str = DEFAULT_LEDGER) -> set:
    """Every sha-256 already in the ledger, so ingest can skip a source it has."""
    return {r.get("sha256") for r in iter_records(ledger_path) if r.get("sha256")}


def known_urls(ledger_path: str = DEFAULT_LEDGER) -> set:
    return {r.get("url") for r in iter_records(ledger_path) if r.get("url")}


def find_by_sha256(sha256: str, ledger_path: str = DEFAULT_LEDGER) -> Optional[dict]:
    for r in iter_records(ledger_path):
        if r.get("sha256") == sha256:
            return r
    return None


def now_iso() -> str:
    return _dt.datetime.now(_dt.timezone.utc).isoformat(timespec="seconds")


def make_row(
    url: str,
    path: str,
    sha256: str,
    nbytes: int,
    *,
    content_type: str = "",
    query: str = "",
    via: str = "",
    title: Optional[str] = None,
    figures: Optional[list] = None,
    license: Optional[str] = None,
    pdf_deleted: bool = False,
    when: Optional[str] = None,
) -> dict:
    """Build a row in the ledger's own key order. Kept in one place so ingest and any
    future harvester write the same shape."""
    figures = figures or []
    return {
        "url": url,
        "path": path,
        "bytes": int(nbytes),
        "sha256": sha256,
        "content_type": content_type,
        "query": query,
        "via": via,
        "title": title,
        "figures": figures,
        "n_figures": len(figures),
        "pdf_deleted": pdf_deleted,
        "when": when or now_iso(),
        "license": license,
    }


def append_row(row: dict, ledger_path: str = DEFAULT_LEDGER, *, dedup: bool = True) -> bool:
    """Append one row. With dedup on, a row whose sha-256 is already in the ledger is
    skipped and False is returned. Returns True when the row was written. The write opens
    in append mode and adds one line, so it never touches the rows already there."""
    if dedup and row.get("sha256") and row["sha256"] in known_sha256(ledger_path):
        return False
    os.makedirs(os.path.dirname(ledger_path), exist_ok=True)
    line = json.dumps(row, ensure_ascii=False)
    with open(ledger_path, "a", encoding="utf-8") as f:
        f.write(line + "\n")
    return True


def _selftest() -> int:
    """Round trip a row through a temp ledger and confirm append only behavior."""
    import tempfile

    ok = True
    with tempfile.TemporaryDirectory() as d:
        path = os.path.join(d, "downloads.jsonl")
        r1 = make_row("http://x/a.pdf", "/tmp/a.pdf", "aa" * 32, 100,
                      via="test", license="CC BY 4.0", figures=["fig-001-x.png"])
        r2 = make_row("http://x/b.pdf", "/tmp/b.pdf", "bb" * 32, 200, via="test")
        assert append_row(r1, path) is True
        assert append_row(r2, path) is True
        # A second append of r1 is a duplicate by sha and must be skipped.
        assert append_row(r1, path) is False
        rows = list(iter_records(path))
        if len(rows) != 2:
            ok = False
            print("MISMATCH expected 2 rows, got", len(rows))
        if rows and list(rows[0].keys()) != list(ROW_KEYS):
            ok = False
            print("MISMATCH row key order", list(rows[0].keys()))
        if known_sha256(path) != {"aa" * 32, "bb" * 32}:
            ok = False
            print("MISMATCH sha set")
    print("ledger selftest", "OK" if ok else "BROKEN")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(_selftest())
