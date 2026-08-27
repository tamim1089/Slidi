#!/usr/bin/env python3
"""Describe every extracted figure with the vision model.

The index searches over words, so each figure needs words that say what it shows. The
vision model reads the image and writes a short plain description with the fixed prompt in
clients.py. A constant prompt keeps the style constant, which keeps the descriptions
comparable, which is what the search leans on.

The real model is Qwen2.5-VL-32B on a GPU, behind clients.VLMClient. It is a stub until a
GPU is attached, so this stage raises there unless a cache already holds the answer. Two
things make that workable:

    a cache      keyed by fig_id, so a described figure is never sent to the model twice
    a fallback   CaptionFallbackVLM, a demo stand-in that returns the pdf caption, so the
                 index and the ranking can be run and shown offline. It is not the real
                 description and it is labeled as a stand-in wherever it appears.

A figure the model calls page furniture comes back as the sentinel NOT A FIGURE. Those are
dropped before the index, a second net under the extractor's furniture rules.
"""
from __future__ import annotations

import json
import os
import sys

import clients
from schema import FigureRecord

NOT_A_FIGURE = "NOT A FIGURE"


def is_not_a_figure(description: str) -> bool:
    return description.strip().upper().startswith(NOT_A_FIGURE)


class CaptionFallbackVLM:
    """A demo stand-in for the real vision model. It returns the pdf caption as the
    description, or an empty answer when there is no caption. Use it to run the pipeline
    offline. Do not mistake its output for a real figure description."""

    name = "caption-fallback-demo"

    def describe(self, image_path: str, caption: str = "") -> str:
        caption = (caption or "").strip()
        if not caption:
            return ""  # no words to stand in, index will still hold the metadata
        return caption


def _load_cache(cache_path: str) -> dict:
    cache: dict = {}
    if cache_path and os.path.exists(cache_path):
        with open(cache_path, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line:
                    row = json.loads(line)
                    cache[row["fig_id"]] = row["description"]
    return cache


def _append_cache(cache_path: str, fig_id: str, description: str) -> None:
    if not cache_path:
        return
    os.makedirs(os.path.dirname(cache_path), exist_ok=True)
    with open(cache_path, "a", encoding="utf-8") as f:
        f.write(json.dumps({"fig_id": fig_id, "description": description}, ensure_ascii=False) + "\n")


def describe_records(
    records: list,
    *,
    vlm=None,
    cache_path: str | None = None,
    drop_furniture: bool = True,
) -> list:
    """Fill `description` on each record. A cached description is reused. A record the model
    calls furniture is dropped when drop_furniture is on. Returns the kept records."""
    vlm = vlm or clients.vlm
    cache = _load_cache(cache_path) if cache_path else {}
    kept: list = []
    for rec in records:
        if rec.fig_id in cache:
            desc = cache[rec.fig_id]
        else:
            desc = vlm.describe(rec.path, rec.caption)
            _append_cache(cache_path, rec.fig_id, desc)
        if drop_furniture and is_not_a_figure(desc):
            continue
        rec.description = "" if is_not_a_figure(desc) else desc
        kept.append(rec)
    return kept


def main(argv: list) -> int:
    """Describe the figures in one directory of records json, for a quick manual run. The
    input is a jsonl of FigureRecord dicts, as index.py and the demo produce."""
    if not argv:
        print(__doc__)
        return 2
    records_jsonl = argv[0]
    records = []
    with open(records_jsonl, encoding="utf-8") as f:
        for line in f:
            if line.strip():
                records.append(FigureRecord.from_dict(json.loads(line)))
    print(f"describing {len(records)} figures with the caption fallback stand-in\n")
    out = describe_records(records, vlm=CaptionFallbackVLM())
    for r in out[:10]:
        print(f"  {r.figure_file}\n    -> {r.description[:100]}")
    print(f"\n{len(out)} kept. Attach a real VLMClient for real descriptions.", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
