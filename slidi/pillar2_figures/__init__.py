#!/usr/bin/env python3
"""Pillar 2, the figure pipeline.

The spine of Slidi is that structure makes quality, not the model. Pillar 2 holds to it.
Every figure in a deck is a real figure the system found, extracted, described, indexed,
and ranked. The model's only move is to pick one from a ranked list the system hands it,
and it never sees a figure the licensing gate removed. It cannot invent a figure, cannot
embed a copyrighted one, and cannot decide which figures exist.

The stages, each a real module in this directory:

    ingest.py    read sources.yaml, fetch a source, record url, size, sha-256, license
    extract.py   pull every figure with its box and caption, drop page furniture
    describe.py  describe each figure with the vision model, for the search text
    index.py     a local vector index over the descriptions and metadata
    select.py    rank the figures for a manuscript request, enforce the licensing gate

The support modules:

    schema.py    the records every stage shares, FigureRecord, IndexEntry, Candidate
    policy.py    the licensing gate as code, DECISIONS.md section 4, no model involved
    ledger.py    read and append ledger/downloads.jsonl, append only, never rewrite
    clients.py   the boundary for the network, the models, and the GPU, with stubs

What needs a credential, a model, or a GPU is named at the top of clients.py. Everything
else runs today. Run the demo to watch extract, describe, index, and select work offline:

    python3 -m slidi.pillar2_figures            # or: python3 __init__.py from this dir
"""
from __future__ import annotations

import importlib.util
import os
import sys

# Match the repo convention: the modules import each other by bare name, and the
# orchestrator puts its directory on sys.path the same way. This lets the pillar run both
# as scripts from inside the directory and as an imported package.
_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)


def _load_local(filename: str, register_as: str):
    """Load one of this directory's modules by file path, under a private name. select.py
    shares a name with Python's stdlib `select`, which numpy imports at startup, so a plain
    `import select` never reaches our file. Loading by path sidesteps that and, by using a
    private registration name, never shadows the stdlib module for anything else."""
    if register_as in sys.modules:
        return sys.modules[register_as]
    spec = importlib.util.spec_from_file_location(register_as, os.path.join(_HERE, filename))
    mod = importlib.util.module_from_spec(spec)
    sys.modules[register_as] = mod
    spec.loader.exec_module(mod)
    return mod


import clients          # noqa: E402
import ledger           # noqa: E402
import policy           # noqa: E402
import schema           # noqa: E402
from schema import Candidate, FigureRecord, IndexEntry, figure_id, slugify  # noqa: E402

# The pipeline stages. `select` is loaded by path to avoid the stdlib name clash above.
select = _load_local("select.py", "pillar2_figures_select")

__all__ = [
    "clients", "ledger", "policy", "schema", "select",
    "Candidate", "FigureRecord", "IndexEntry", "figure_id", "slugify",
    "demo",
]


def demo(pdf_path: str | None = None) -> int:
    """Run the deterministic chain offline on one pdf, with the caption stand-in for the
    vision model, and show the licensing gate at work. No network, no GPU."""
    import tempfile

    import extract
    import describe
    import index as index_mod
    select_mod = select   # loaded by path at import time, avoids the stdlib clash

    candidates = [
        pdf_path,
        "/home/hex/Slidi/sources/papers/costello-pairings-for-beginners.pdf",
        "/home/hex/Slidi/sources/consortium_healthcare_zkp_paper (4).pdf",
    ]
    pdf = next((p for p in candidates if p and os.path.exists(p)), None)
    if pdf is None:
        print("demo needs a sample pdf. Pass a path.")
        return 2

    with tempfile.TemporaryDirectory() as d:
        figs = os.path.join(d, "figures")
        idx_dir = os.path.join(d, "index")

        print(f"1. extract  {os.path.basename(pdf)}")
        records = extract.extract_pdf(
            pdf, figs, source_sha256="demo00000000",
            source_url=f"file://{pdf}", source_title=os.path.basename(pdf), save=True)
        print(f"   {len(records)} figures pulled")

        print("2. describe (caption stand-in, not the real VLM)")
        records = describe.describe_records(records, vlm=describe.CaptionFallbackVLM())
        print(f"   {len(records)} kept after the furniture net")

        print("3. index")
        # Two license fates to show the gate: mark this source reusable, then reference only.
        for label, lic in (("reusable CC BY", "CC BY 4.0"), ("reference only", "all rights reserved")):
            entries = index_mod.build_entries(
                records, license_by_sha={"demo00000000": lic})
            index_mod.write_index(entries, idx_dir, upsert=False)
            idx = index_mod.load_index(idx_dir)
            need = "an elliptic curve with point addition"
            embed = select_mod.select(
                select_mod.FigureRequest(need=need, supports_claim=need),
                idx, for_embedding=True, k=3)
            ref = select_mod.select(
                select_mod.FigureRequest(need=need, supports_claim=need),
                idx, for_embedding=False, k=3)
            print(f"   source is {label}: embed mode returns {len(embed)}, "
                  f"reference mode returns {len(ref)}")
            for c in embed[:3]:
                print(f"      embed  {c.score:.3f} {c.kind:<6} {c.caption[:52]}")
    print("\nthe gate: a reference-only source yields zero embed candidates, "
          "so a copyrighted figure is never offered for a published deck.")
    return 0


if __name__ == "__main__":
    raise SystemExit(demo(sys.argv[1] if len(sys.argv) > 1 else None))
