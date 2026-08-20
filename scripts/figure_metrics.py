#!/usr/bin/env python3
"""figure_metrics.py: classical measurement of what is inside a figure image.

No model and no inference. Everything is arithmetic over pixels: connected
components, morphology and projection profiles. Fast enough for thousands of
extractions in a couple of minutes.

Two jobs.

  1. `glyph_stats` estimates the height of lettering in an image, so a deck can
     refuse a figure whose text would be smaller than the slide's own body type
     once the image is scaled onto the canvas.

  2. `content_score` decides whether a region is a diagram, a plot, a table, a
     framed block of pseudo-code, or a slab of body prose that a caption-anchored
     extractor grabbed by mistake.

Why these features and not others. The first attempt scored straightness of
strokes and periodicity of rows. Both failed: a curve diagram has no straight
strokes at all, and any figure with several labelled rows looks periodic. What
actually separates prose from a diagram is the *distribution of connected
component sizes* and whether ink forms lines that run the full width:

  prose      nearly all ink sits in glyph-sized components, and dilating
             horizontally produces long runs spanning most of the width
  diagram    a large share of ink sits in components far bigger than a glyph
             (curves, boxes, arrows, axes), and few rows span the width
  table      glyph-dominated like prose, but with column gutters and ruled rows
  framed     glyph-dominated with one very large rectangular component around it

Calibrated against a labelled set in `tests/figure_cases.tsv`.
"""
from __future__ import annotations

import json
import sys
from dataclasses import dataclass, asdict

import cv2
import numpy as np


# --------------------------------------------------------------------------- #
#  loading
# --------------------------------------------------------------------------- #

def load_gray(path: str) -> np.ndarray:
    im = cv2.imread(path, cv2.IMREAD_GRAYSCALE)
    if im is None:
        raise FileNotFoundError(path)
    return im


def binarize(gray: np.ndarray) -> np.ndarray:
    """Ink 255, paper 0. Otsu on a light blur.

    Adaptive thresholding is tempting and wrong: it invents ink inside large
    flat regions, which destroys every ink-ratio metric below.
    """
    blur = cv2.GaussianBlur(gray, (3, 3), 0)
    _, th = cv2.threshold(blur, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
    return th


def trim(bw: np.ndarray, pad: int = 2) -> np.ndarray:
    ys, xs = np.where(bw > 0)
    if len(ys) == 0:
        return bw
    return bw[max(0, ys.min() - pad):ys.max() + pad + 1,
              max(0, xs.min() - pad):xs.max() + pad + 1]


# --------------------------------------------------------------------------- #
#  glyph height
# --------------------------------------------------------------------------- #

@dataclass
class GlyphStats:
    median_h: float
    p10_h: float
    p90_h: float
    n_glyphs: int
    confidence: float

    def as_dict(self):
        return asdict(self)


def _components(bw: np.ndarray):
    n, _, st, _ = cv2.connectedComponentsWithStats(bw, connectivity=8)
    out = []
    for i in range(1, n):
        x, y, w, h, a = st[i]
        if h < 3 or w < 2:
            continue
        out.append((x, y, w, h, a))
    return out


def glyph_stats(path: str) -> GlyphStats:
    """Glyph height from the small end of the component-height distribution.

    Taking a plain median fails on diagrams, where a handful of enormous shapes
    drag it upward. The lower 85th percentile isolates the lettering.

    Measured at both polarities. A diagram that sets its labels in white on a
    coloured box gives up almost nothing to a single-polarity binarisation: the
    light lettering becomes background and only the stray dark marks survive, so
    the estimate collapses and a perfectly readable figure is reported as
    illegible. Pro Git's file-lifecycle diagram measured 11px that way and 40px
    the right way. Whichever polarity yields the taller, better-supported glyph
    is the lettering.
    """
    a = _glyph_one(binarize(load_gray(path)))
    b = _glyph_one(binarize(255 - load_gray(path)))
    if b.n_glyphs >= 8 and b.median_h > a.median_h:
        return b
    return a


def _glyph_one(bwin) -> GlyphStats:
    bw = trim(bwin)
    comps = _components(bw)
    if len(comps) < 8:
        return GlyphStats(0.0, 0.0, 0.0, len(comps), 0.0)

    H, W = bw.shape
    hs = np.array([c[3] for c in comps
                   if c[3] <= H * 0.25 and c[2] <= W * 0.25], dtype=float)
    if hs.size < 8:
        return GlyphStats(0.0, 0.0, 0.0, int(hs.size), 0.0)

    small = hs[hs <= np.percentile(hs, 85)]
    if small.size < 5:
        small = hs
    med = float(np.median(small))

    # tight cluster + plenty of members == confidently lettering
    spread = float(np.std(small)) / max(1.0, med)
    conf = min(1.0, small.size / 60.0) * max(0.0, min(1.0, 1.6 - spread))

    return GlyphStats(round(med, 2),
                      round(float(np.percentile(small, 10)), 2),
                      round(float(np.percentile(small, 90)), 2),
                      int(small.size), round(float(conf), 3))


# --------------------------------------------------------------------------- #
#  content features
# --------------------------------------------------------------------------- #

@dataclass
class Features:
    glyph_ink: float      # share of ink in glyph-sized components
    big_ink: float        # share of ink in components far larger than a glyph
    wide_rows: float      # share of rows whose ink spans >55% of the width
    gutters: int          # vertical whitespace channels
    ink: float            # ink / area
    n_comp: int
    med_glyph: float
    frame: bool           # a single component enclosing most of the image

    def as_dict(self):
        return asdict(self)


def features(path: str) -> Features | None:
    bw = trim(binarize(load_gray(path)))
    if bw.size == 0:
        return None
    H, W = bw.shape
    total = float((bw > 0).sum())
    if total == 0:
        return None

    comps = _components(bw)
    if not comps:
        return None

    hs = np.array([c[3] for c in comps], dtype=float)
    small = hs[hs <= np.percentile(hs, 85)] if hs.size > 5 else hs
    med = max(3.0, float(np.median(small)))

    glyph_ink = sum(a for _, _, w, h, a in comps if h <= med * 1.9 and w <= med * 14)
    big_ink = sum(a for _, _, w, h, a in comps if h > med * 3 or w > med * 20)

    # a component covering most of the canvas is a frame or border
    frame = any(w > W * 0.85 and h > H * 0.7 for _, _, w, h, _ in comps)

    # dilate horizontally by roughly one glyph width: prose merges into full
    # width lines, a diagram does not
    k = np.ones((1, max(3, int(med * 1.2))), np.uint8)
    merged = cv2.dilate((bw > 0).astype(np.uint8), k)
    wide_rows = float((merged.sum(axis=1) / float(W) > 0.55).sum()) / max(1, H)

    # vertical gutters. A table's columns are separated by channels that are
    # near-empty relative to the *occupied* columns, not to the mean over the
    # whole width, which a wide right margin drags down.
    col = (bw > 0).sum(axis=0)
    occupied = col[col > 0]
    thr = max(1.0, (np.median(occupied) if occupied.size else 1.0) * 0.06)
    minw = max(6, W // 60)
    gut, run = 0, 0
    for e in (col < thr):
        run = run + 1 if e else 0
        if run == minw:
            gut += 1
    return Features(round(glyph_ink / total, 3), round(big_ink / total, 3),
                    round(wide_rows, 3), gut, round(total / (H * W), 4),
                    len(comps), round(med, 1), frame)


# --------------------------------------------------------------------------- #
#  classification
# --------------------------------------------------------------------------- #

@dataclass
class ContentScore:
    kind: str        # figure | framed | prose | sparse
    action: str      # accept | review | reject
    reason: str
    feats: dict

    def as_dict(self):
        d = asdict(self)
        return d


# thresholds calibrated on tests/figure_cases.tsv; every one is a measured
# separation between labelled classes, not a guess
T_PROSE_WIDE = 0.30      # rows spanning the width
T_PROSE_GLYPH = 0.85     # ink almost entirely in lettering
T_PROSE_INK = 0.11       # prose is ink-dense
T_BIG_DIAGRAM = 0.18     # ink in large shapes says diagram
T_SPARSE_INK = 0.008


def content_score(path: str) -> ContentScore:
    f = features(path)
    if f is None:
        return ContentScore("sparse", "reject", "no ink", {})

    d = f.as_dict()

    if f.ink < T_SPARSE_INK and f.n_comp < 15:
        return ContentScore("sparse", "reject", "almost no content", d)

    # A slab of body prose: lettering only, lines running the full width, dense.
    # This is the failure the caption anchor produces and the one that matters.
    if (f.wide_rows >= T_PROSE_WIDE and f.glyph_ink >= T_PROSE_GLYPH
            and f.ink >= T_PROSE_INK and not f.frame):
        return ContentScore("prose", "reject",
                            "body text grabbed by a caption anchor", d)

    # Framed pseudo-code or a security game: glyph-dominated inside one big box.
    if f.frame and f.glyph_ink >= 0.55 and f.wide_rows < T_PROSE_WIDE:
        return ContentScore("framed", "review",
                            "framed text block: usually pseudo-code or a game", d)

    # Everything that is not prose, not sparse and not a framed text block is a
    # figure worth keeping. An earlier version split this into table and diagram
    # and measured 14/20 against 19/20 on the accept/review/reject decision the
    # pipeline actually consumes. The split was discarded rather than tuned,
    # because both branches ended in `accept` and the label bought nothing.
    if f.big_ink >= T_BIG_DIAGRAM or f.gutters >= 2:
        return ContentScore("figure", "accept",
                            "drawn strokes or tabular structure present", d)

    # Glyph-dominated but not full-width and not dense: a labelled schematic or
    # a protocol box. Keep it, flag it for a human glance.
    if f.wide_rows >= 0.18:
        return ContentScore("framed", "review",
                            "text-heavy figure: check it reads at slide size", d)

    return ContentScore("figure", "accept", "sparse ink, few wide rows", d)


# --------------------------------------------------------------------------- #
#  the slide-relative legibility rule
# --------------------------------------------------------------------------- #

def legibility(path: str, display_w_px: float, slide_body_px: float,
               ratio: float = 0.5) -> dict:
    """Figure lettering must not fall below `ratio` of the slide's largest body
    font, measured *after* the image is scaled onto the canvas.

    `slide_body_px` excludes the title, which is always larger and would make
    the rule trivially strict.
    """
    g = glyph_stats(path)
    native_w = load_gray(path).shape[1]
    scale = display_w_px / float(native_w)
    eff = g.median_h * scale
    need = slide_body_px * ratio

    if g.confidence < 0.15:
        return {"file": path, "pass": True, "reason": "no lettering detected",
                "effective_px": round(eff, 2), "required_px": round(need, 2),
                "native_glyph_px": g.median_h, "confidence": g.confidence,
                "min_width_for_pass": None}

    return {
        "file": path,
        "pass": bool(eff >= need),
        "reason": ("legible" if eff >= need else
                   f"lettering renders at {eff:.1f}px, below the {need:.1f}px floor"),
        "effective_px": round(eff, 2),
        "required_px": round(need, 2),
        "native_glyph_px": g.median_h,
        "confidence": g.confidence,
        # draw the figure at least this wide and the lettering clears the floor
        "min_width_for_pass": round(native_w * need / g.median_h, 1) if g.median_h else None,
    }


# --------------------------------------------------------------------------- #

def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    for p in argv[1:]:
        c = content_score(p)
        print(json.dumps({"file": p, "kind": c.kind, "action": c.action,
                          "reason": c.reason, "features": c.feats}))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
