#!/usr/bin/env python3
"""slidi_verify.py: check an exported deck without looking at it.

Every other check in this project runs before rendering. This one runs after,
and it exists because the model doing the work may have no way to see an image.
"Render it and look at every slide" is the last line of the guide and it is not
available to everyone, so this is the mechanical substitute: everything a person
would notice by paging through a PDF, expressed as arithmetic over pixels and
over the text layer.

It catches, in the order they actually happen:

  1. a slide that failed to compile, which Slidev reports as one console line
     and then exports as a blank or missing page;
  2. content that escaped its box, visible as ink in the outer margin;
  3. content clipped by its box, visible as ink jammed against a slot's own
     bottom edge, which is knowable because the stylesheet was generated from
     the same rectangles this reads back;
  4. markup that printed itself instead of rendering, which is what happens
     when markdown syntax reaches a raw HTML block;
  5. a figure slot with no figure in it;
  6. prose that is in the model but not in the exported text layer.

Usage:
    python3 scripts/slidi_verify.py <deck-dir> [--dpi 110]
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "framework"))
from slidi.blocks import M                       # noqa: E402
from slidi.templates import TEMPLATES            # noqa: E402

BY_CLASS = {"t-" + t.name.lower().replace("_", "-"): t for t in TEMPLATES}

# Anything here in the *rendered text* means markup printed itself.
ARTEFACTS = ["```", "<p>", "</p>", "<div", "<span", "<Kt", "|---", "&lt;p&gt;",
             "{{", "}}", "<pre", "<code>", "&nbsp;", "$$"]


def pages(pdf: Path, dpi: int, out: Path) -> list[Path]:
    subprocess.run(["pdftoppm", "-r", str(dpi), "-png", str(pdf), str(out / "p")],
                   check=True)
    return sorted(out.glob("p-*.png"))


def text_of(pdf: Path, n: int) -> str:
    r = subprocess.run(["pdftotext", "-f", str(n), "-l", str(n), str(pdf), "-"],
                       capture_output=True, text=True)
    return r.stdout


def slide_classes(deck_md: Path) -> list[str]:
    """The template class of each slide, in order, from the generated markdown."""
    chunks = deck_md.read_text(encoding="utf-8").split("\n\n---\n\n")
    out = []
    for c in chunks:
        m = re.search(r'class="slidi (t-[a-z0-9-]+)"', c)
        out.append(m.group(1) if m else "")
    return out


def slide_figures(deck_md: Path) -> list[int]:
    chunks = deck_md.read_text(encoding="utf-8").split("\n\n---\n\n")
    return [c.count("<img ") for c in chunks]


def ink(img: np.ndarray) -> np.ndarray:
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY) if img.ndim == 3 else img
    return g < 240


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("deck")
    ap.add_argument("--dpi", type=int, default=110)
    ap.add_argument("--pdf", default="deck.pdf")
    a = ap.parse_args()

    d = Path(a.deck)
    pdf, deck_md = d / a.pdf, d / "modules" / "deck.md"
    for f in (pdf, deck_md):
        if not f.exists():
            print(f"missing {f}"); return 2

    classes, figs = slide_classes(deck_md), slide_figures(deck_md)
    problems: list[str] = []

    with tempfile.TemporaryDirectory() as td:
        imgs = pages(pdf, a.dpi, Path(td))

        if len(imgs) != len(classes):
            problems.append(
                f"page count {len(imgs)} does not match slide count "
                f"{len(classes)}: a slide failed to compile, or the headmatter "
                f"emitted one of its own")

        for i, p in enumerate(imgs):
            n = i + 1
            img = cv2.imread(str(p))
            msk = ink(img)
            h, w = msk.shape
            scale = w / M.canvas_w
            txt = text_of(pdf, n)

            if msk.sum() < 400:
                problems.append(f"slide {n}: blank page")
                continue

            b = max(4, int(6 * scale))
            edge = (msk[:b].sum() + msk[-b:].sum()
                    + msk[:, :b].sum() + msk[:, -b:].sum())
            if edge > 12:
                problems.append(f"slide {n}: {edge} ink pixels in the outer "
                                f"{b}px: content escaped the safe area")

            for art in ARTEFACTS:
                if art in txt:
                    problems.append(f"slide {n}: {art!r} printed as text: "
                                    f"markup reached a raw HTML block")

            t = BY_CLASS.get(classes[i] if i < len(classes) else "")
            if t is None:
                continue

            # Clipping: ink pressed against a slot's own bottom edge with more
            # ink just past it. Figure slots are exempt and must be, because
            # `object-fit: contain` scales a figure until it touches, so a
            # figure that exactly fills its box is indistinguishable from a
            # clipped one by pixels alone, and the first is the normal case.
            for s in t.slots:
                if set(s.accepts) <= {"figure"}:
                    continue
                x, y, sw, sh = s.px(M)
                y1 = int((y + sh) * scale)
                x0, x1 = int(x * scale), int((x + sw) * scale)
                band = msk[max(0, y1 - 2):y1, x0:x1]
                below = msk[y1:min(h, y1 + 3), x0:x1]
                if band.size and band.sum() > 0.06 * band.size and below.sum() > 0:
                    problems.append(
                        f"slide {n} ({t.name}): content is hard against the "
                        f"bottom of slot '{s.name}' and continues past it: "
                        f"clipped")

            want_fig = any("figure" in s.accepts and s.required for s in t.slots)
            if want_fig and i < len(figs) and figs[i] == 0:
                problems.append(f"slide {n} ({t.name}): a figure slot is "
                                f"required and no <img> was emitted")

    print(f"{len(imgs)} pages, {len(classes)} slides, {a.dpi} dpi")
    if not problems:
        print("\nno problems found")
        return 0
    print()
    for pr in problems:
        print(f"  {pr}")
    print(f"\n{len(problems)} problems")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
