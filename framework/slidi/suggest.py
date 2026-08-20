#!/usr/bin/env python3
"""slidi.suggest: given the content, which of the 28 templates should hold it.

Choosing a layout first and then pouring content into it is the wrong order,
and it is the order every slide tool encourages. It produces slides that are
half empty or that overflow, because the layout was picked before anyone knew
how much there was to say.

This module inverts that. Hand it the blocks; it tries every template, places
the blocks into slots that accept their kind, and reports which templates hold
them without a problem, ranked by how well filled the result is. The author
then copies the mapping it prints.

    blocks = [Prose([...]), Table([...], [...]), Prose([...])]
    for r in suggest(blocks)[:3]:
        print(r["template"], r["fill"], r["assign"])

An empty result is information, not a failure: it means the content does not
fit any layout in the system, so the content has to be split across slides.
That is the message the framework exists to deliver early.
"""
from __future__ import annotations

from itertools import permutations

from .blocks import Block, Metrics, M
from .templates import TEMPLATES, Template


IDEAL_FILL = 0.72     # measured: below ~0.5 reads empty, above ~0.85 reads cramped


def _place(t: Template, blocks: list[Block], m: Metrics) -> dict | None:
    """Assign blocks to slots, or None if no assignment works.

    Tries permutations of the blocks against the slots in order, which is cheap
    because no template has many slots and no slide should have many blocks. A
    slot only takes a block whose kind it accepts, and every required slot must
    end up filled.
    """
    slots = list(t.slots)
    if len(blocks) > len(slots):
        return None
    n_req = sum(1 for s in slots if s.required)
    if len(blocks) < n_req:
        return None

    best = None
    for order in permutations(range(len(blocks))):
        assign: dict[str, Block] = {}
        bi = 0
        for s in slots:
            if bi >= len(order):
                break
            b = blocks[order[bi]]
            if b.kind in s.accepts:
                assign[s.name] = b
                bi += 1
        if bi != len(blocks):
            continue
        if any(s.required and s.name not in assign for s in slots):
            continue
        problems = t.fit(assign, m)
        fill = t.fill(assign, m)
        cand = {"template": t.name, "assign": assign, "fill": fill,
                "problems": problems}
        if best is None or _rank(cand) < _rank(best):
            best = cand
    return best


def _rank(c: dict) -> tuple:
    # a template that fits beats one that does not, then closest to ideal fill
    return (len(c["problems"]), abs(c["fill"] - IDEAL_FILL))


def suggest(blocks: list[Block], m: Metrics = M,
            allow_problems: bool = False) -> list[dict]:
    """Every template that can hold `blocks`, best first."""
    out = []
    for t in TEMPLATES:
        r = _place(t, blocks, m)
        if r is None:
            continue
        if r["problems"] and not allow_problems:
            continue
        out.append(r)
    out.sort(key=_rank)
    return out


def explain(blocks: list[Block], m: Metrics = M, top: int = 5) -> str:
    """A printable answer to 'what should this slide be'."""
    kinds = ", ".join(b.describe() for b in blocks)
    lines = [f"content: {kinds}", ""]
    ok = suggest(blocks, m)
    if ok:
        lines.append(f"{len(ok)} templates hold this. Best first:")
        for r in ok[:top]:
            slots = ", ".join(f"{k}={v.kind}" for k, v in r["assign"].items())
            lines.append(f"  {r['template']:22s} fill {r['fill']:.0%}   {slots}")
        return "\n".join(lines)

    lines.append("no template holds this content as it stands.")
    near = suggest(blocks, m, allow_problems=True)[:top]
    if not near:
        lines.append("  Nothing even accepts this combination of block kinds. "
                     "This is two slides, not one.")
        return "\n".join(lines)
    lines.append("  The closest, and what stops each:")
    for r in near:
        lines.append(f"  {r['template']:22s} fill {r['fill']:.0%}")
        for p in r["problems"][:2]:
            lines.append(f"      {p}")
    return "\n".join(lines)
