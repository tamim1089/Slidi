#!/usr/bin/env python3
"""
pdf_figure_extractor.py: extract every figure from born-digital PDFs and build
a searchable HTML gallery. Filenames are the document's own captions.

Deterministic vector geometry. No ML, no CV, no model weights, no GPU, no
network. Parallel across CPU cores.

    python3 pdf_figure_extractor.py book.pdf
    python3 pdf_figure_extractor.py *.pdf -o ./figures --dpi 600
    python3 pdf_figure_extractor.py papers/ --include-tables -j 8

WHY THIS WORKS (and when it does not)
------------------------------------
A LaTeX/Word PDF stores diagrams as explicit drawing commands, not pixels. The
vector layer is therefore ground truth: parsing it beats running a layout model
over a rendered bitmap, and it is orders of magnitude cheaper. Crops are
re-rasterized from that geometry via get_pixmap(clip=...), so scale is exact
rather than an upscaled bitmap.

This will NOT work on scanned PDFs (no vector layer, no text layer). For those
you genuinely need OCR plus a layout model, reach for docling or MinerU.

HOW IT WORKS
------------
1. CALIBRATE. Nothing about the document is hardcoded. In one parallel pass it
   learns, per file:
     - the body text style, as the (font, size) owning the most characters
     - the caption style, as the (font, size) that most often *begins* a block
       matching "Figure 12" / "Fig. 3" / "Table 4" / "Figure A.7"
     - whether captions sit above or below their artwork, by majority vote
     - the column gutter, if the document is consistently two-column
   This is what stops "Figure 3 shows this situation." mid-paragraph from being
   mistaken for a caption: a real caption is a distinct font at a distinct size.

2. CLASSIFY every text block as CAPTION, OBSTACLE (body prose, headings) or
   CONTENT (axis labels, subfigure markers, display math, these belong to the
   figure). Vector paths and raster images are CONTENT too, minus page furniture
   such as full-width rules and hairline separators.

3. OWN. Each CONTENT rect is assigned to exactly one caption, the nearest one
   on the caption side, in the same column. Without this, two figures stacked in
   a margin let the first caption's region grow down and swallow the second.

4. GROW. Seed a region at the caption and absorb owned CONTENT within a gap
   threshold, refusing any union that would swallow a body paragraph or cross
   the column gutter. Growth halts naturally because paragraphs were excluded.

5. GATE. A region is emitted only with real evidence: vector/raster ink, or a
   genuinely non-body-styled text block (a matrix, a grammar listing). Anything
   rejected is recorded in manifest.json with a reason, a miss is auditable,
   never silent.

6. TRIM + RENDER at the requested DPI, in parallel.

Handles: margin/side floats (figures beside text, not between it), multi-part
figures with subcaptions, text-only figures, appendix numbering (Figure A.7),
two-column layouts, and multiple figures per page.

Requires: PyMuPDF.            Optional: Pillow (only for the gallery).
"""

from __future__ import annotations

import argparse
import base64
import html as _html
import io
import json
import multiprocessing as mp
import os
import re
import statistics
import sys
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

try:
    import pymupdf as fitz
except ImportError:  # older releases exposed the same package as `fitz`
    try:
        import fitz
    except ImportError:
        sys.exit("PyMuPDF is required:  pip install pymupdf")


# ---------------------------------------------------------------- tunables --
SEED_GAP = 26.0          # pt, caption -> first piece of artwork
GROW_GAP = 14.0          # pt, artwork -> artwork
OBSTACLE_DEFLATE = 4.0   # pt, tolerate hairline overlap with paragraph boxes
MIN_REGION_AREA = 900.0  # pt^2
FALLBACK_GAP = 40.0      # pt, text-only figure adoption distance
MIN_GUTTER = 14.0        # pt, narrowest believable column gutter
GUTTER_QUORUM = 0.55     # fraction of body pages that must agree on a gutter
CAL_SAMPLE = 160         # pages sampled during calibration

CAPTION_WORDS = r"(?:Figure|Fig\.?|Table|Chart|Plate|Scheme|Listing|Algorithm)"
# Either plain/dotted digits (12, 4.2, 1.10) or an appendix letter head (A.7).
# The letter class is case-locked so re.I does not admit "figure a.1" prose.
CAPTION_NUM = r"(\d+(?:\.\d+)*|(?-i:[A-Z])(?:\.\d+)+)"
CAPTION_RE = re.compile(rf"^\s*{CAPTION_WORDS}\s*\.?\s*{CAPTION_NUM}", re.I)
FIGURE_ONLY_RE = re.compile(r"^\s*(?:Figure|Fig\.?|Chart|Plate|Scheme)\b", re.I)

# The text dict never needs embedded images: get_image_info() reports those far
# more cheaply. Dropping them is ~33% off the dominant phase of the whole run.
try:
    LEAN_TEXT_FLAGS = fitz.TEXTFLAGS_DICT & ~fitz.TEXT_PRESERVE_IMAGES
except AttributeError:  # pragma: no cover - very old PyMuPDF
    LEAN_TEXT_FLAGS = None


# ------------------------------------------------------------------ utils --
_SUBSET_PREFIX = re.compile(r"^[A-Z]{6}\+")


def norm_font(name: str) -> str:
    """Collapse the many spellings of one physical font to a single key.

    A PDF may carry the same face as 'MyriadMM-700-600-' on one page and
    'MyriadMM_700_600_' on the next, each optionally behind a random six-letter
    subset tag. Left un-normalized these split the caption-style vote in half
    and the wrong style can win outright.
    """
    n = _SUBSET_PREFIX.sub("", name or "")
    return n.replace("_", "-").strip("-").lower()


def style_of(span: dict) -> tuple[str, float]:
    return (norm_font(span["font"]), round(span["size"], 1))


def slugify(text: str, maxlen: int = 72) -> str:
    text = re.sub(r"-\s+", "", text)              # rejoin hyphen-wrapped words
    text = re.sub(r"\s+", " ", text).strip()
    text = re.sub(r"[^A-Za-z0-9]+", "-", text.lower()).strip("-")
    return re.sub(r"-{2,}", "-", text)[:maxlen].rstrip("-") or "untitled"


def num_parts(num: str) -> list[tuple[int, int, str]]:
    """Natural sort key for '1.10' vs '1.2' vs 'A.3' (digits before letters)."""
    key: list[tuple[int, int, str]] = []
    for p in re.split(r"[.\-]", num):
        key.append((0, int(p), "") if p.isdigit() else (1, 0, p.upper()))
    return key


def pad_num(num: str) -> str:
    """Zero-pad every numeric component so filenames sort lexicographically.

    Padding only the head (the old behaviour) still sorted fig-1.10 before
    fig-1.2, which is exactly the case the padding existed to prevent.
    """
    return ".".join(f"{int(p):03d}" if p.isdigit() else p.upper()
                    for p in re.split(r"[.\-]", num))


def block_text(block: dict) -> str:
    """Flatten a block, re-joining words the typesetter split across lines."""
    lines = ["".join(s["text"] for s in ln["spans"]) for ln in block["lines"]]
    if not lines:
        return ""
    out = lines[0]
    for nxt in lines[1:]:
        if out.endswith("-") and len(out) > 1 and out[-2].isalpha():
            out = out[:-1] + nxt
        else:
            out += " " + nxt
    return re.sub(r"\s+", " ", out).strip()


def dominant_style(block: dict):
    """(font, rounded size) carrying the most characters in this block."""
    tally: Counter = Counter()
    for ln in block["lines"]:
        for sp in ln["spans"]:
            tally[style_of(sp)] += len(sp["text"])
    return tally.most_common(1)[0][0] if tally else None


def rect_gap(a, b) -> float:
    dx = max(a.x0 - b.x1, b.x0 - a.x1, 0.0)
    dy = max(a.y0 - b.y1, b.y0 - a.y1, 0.0)
    return (dx * dx + dy * dy) ** 0.5


def union(rects):
    return fitz.Rect(min(r.x0 for r in rects), min(r.y0 for r in rects),
                     max(r.x1 for r in rects), max(r.y1 for r in rects))


def text_blocks(page):
    raw = (page.get_text("dict", flags=LEAN_TEXT_FLAGS) if LEAN_TEXT_FLAGS is not None
           else page.get_text("dict"))
    return [b for b in raw["blocks"] if b.get("type") == 0 and b.get("lines")]


def label_signal(block: dict, probe: re.Pattern):
    """Inspect a block's opening label ("Figure 4.2") for two structural tells
    that hold regardless of whether this document gives captions their own
    font (some do not, a caption can be typeset identically to body text).

    color_ok    every span covering the label text shares one color. A body
                sentence like "Figure 2.1 depicts..." produced by \\ref/
                \\autoref under hyperref recolors just the number, breaking
                this, the standard tell of an in-text cross-reference rather
                than a \\caption.
    colon_after a literal ':' immediately follows the label ("Figure 4.2:"),
                the near-universal \\caption{} rendering. A bare in-text
                mention is never followed by a colon.

    Returns None if the block does not open with a caption-shaped label.
    """
    if not block["lines"] or not block["lines"][0]["spans"]:
        return None
    spans = block["lines"][0]["spans"]
    line0 = "".join(s["text"] for s in spans).strip()
    if not probe.match(line0):
        return None
    m = CAPTION_RE.match(line0)          # always measure through the number,
    if not m:                            # even when probe is the word-only test
        return None

    label_len = len(m.group(0))
    consumed, colors = 0, set()
    for sp in spans:
        if consumed >= label_len:
            break
        colors.add(sp["color"])
        consumed += len(sp["text"])
    tail = line0[label_len:label_len + 2].lstrip()

    return {
        "style": style_of(spans[0]),
        "color_ok": len(colors) <= 1,
        "colon_after": tail.startswith(":"),
    }


def looks_like_prose(block: dict) -> bool:
    """Is this block flowing body prose, or figure content that merely uses the
    body font?

    Style cannot answer this: a grammar listing or an algorithm is often set in
    exactly the body face at exactly the body size. Geometry can. A prose
    paragraph is flush-left (one left edge) and fills its measure on every line
    but the last. A listing, a matrix or a text diagram is ragged on both.
    """
    lines = block.get("lines") or []
    if len(lines) < 3:
        return False                      # too little evidence to call it prose
    x0 = [ln["bbox"][0] for ln in lines]
    widths = [ln["bbox"][2] - ln["bbox"][0] for ln in lines]
    if statistics.pstdev(x0) > 2.5:
        return False                      # varied indentation => code/math/listing
    full = max(widths)
    if full <= 0:
        return False
    short = sum(1 for w in widths[:-1] if w < 0.85 * full)   # last line may be short
    return short <= max(1, 0.15 * (len(widths) - 1))


def page_gutter(page_rect, rects) -> float | None:
    """Centre x of the widest empty vertical band in the middle of the page.

    Two-column documents show a stable gutter here; single-column ones do not,
    and the caller only trusts a value that most sampled pages agree on.
    """
    W = page_rect.width
    if W <= 0 or len(rects) < 6:
        return None
    step = 2.0
    ncols = int(W / step) + 1
    cov = bytearray(ncols)
    for r in rects:
        a = max(0, int(r.x0 / step))
        b = min(ncols - 1, int(r.x1 / step))
        for k in range(a, b + 1):
            cov[k] = 1
    lo_b, hi_b = 0.28 * W, 0.72 * W
    best = None
    run = 0
    for k in range(ncols + 1):
        filled = k >= ncols or cov[k]
        if not filled:
            run += 1
            continue
        if run:
            s, e = (k - run) * step, k * step
            if e - s >= MIN_GUTTER and s > lo_b and e < hi_b:
                if best is None or (e - s) > (best[1] - best[0]):
                    best = (s, e)
        run = 0
    if best is None:
        return None
    # a real gutter has substantial text on both sides; a wide margin does not count
    left = sum(1 for r in rects if r.x1 <= best[0] + 2)
    right = sum(1 for r in rects if r.x0 >= best[1] - 2)
    if left < 2 or right < 2:
        return None
    return (best[0] + best[1]) / 2


# -------------------------------------------------------- worker doc cache --
# PyMuPDF Documents are neither picklable nor safe to share across processes, so
# every worker opens its own handle once and keeps it for the life of the pool.
_DOC = None
_DOC_PATH: str | None = None


def _worker_init(path: str) -> None:
    global _DOC, _DOC_PATH
    _DOC = fitz.open(path)
    _DOC_PATH = path


def _doc(path: str):
    if _DOC is None or _DOC_PATH != path:
        _worker_init(path)
    return _DOC


# -------------------------------------------------------------- calibrate --
def _w_calibrate(job):
    """One parallel calibration chunk.

    Returns raw evidence, never decisions: the parent needs every chunk's
    counters before it can pick the caption style, and the caption-side vote
    depends on that choice. Deciding per chunk would let a minority chunk vote
    with the wrong style.
    """
    path, pages, include_tables = job
    doc = _doc(path)
    probe = CAPTION_RE if include_tables else FIGURE_ONLY_RE
    char_weight: Counter = Counter()
    cands: list[tuple] = []
    gutters: list[float] = []
    nchars = nbad = 0

    for pno in pages:
        page = doc[pno]
        blocks = text_blocks(page)
        hits = []
        for b in blocks:
            for ln in b["lines"]:
                for sp in ln["spans"]:
                    char_weight[style_of(sp)] += len(sp["text"])
                    nchars += len(sp["text"])
                    nbad += sum(1 for c in sp["text"]
                                if c != "\t" and (ord(c) < 32 or c == "\ufffd"))
            sig = label_signal(b, probe)
            if sig is None or not sig["color_ok"]:
                continue  # a color break here means an in-text \ref, never a caption
            hits.append((b, sig))

        body_rects = [fitz.Rect(b["bbox"]) for b in blocks
                      if len(block_text(b)) >= 40]
        g = page_gutter(page.rect, body_rects)
        if g is not None:
            gutters.append(g)

        if not hits:
            continue
        draws = [d["rect"] for d in page.get_drawings()]
        for b, sig in hits:
            cy = (b["bbox"][1] + b["bbox"][3]) / 2
            up = sum(1 for r in draws if r.y1 < cy and cy - r.y1 < 260)
            dn = sum(1 for r in draws if r.y0 > cy and r.y0 - cy < 260)
            cands.append((sig["style"], sig["colon_after"], up, dn))

    return {
        "char": dict(char_weight),
        "cands": cands,
        "gutters": gutters,
        "npages": len(pages),
        "nchars": nchars,
        "nbad": nbad,
    }


def merge_calibration(parts: list[dict]) -> dict:
    char_weight: Counter = Counter()
    cands: list[tuple] = []
    gutters: list[float] = []
    npages = nchars = nbad = 0
    for p in parts:
        char_weight.update(p["char"])
        cands.extend(p["cands"])
        gutters.extend(p["gutters"])
        npages += p["npages"]
        nchars += p.get("nchars", 0)
        nbad += p.get("nbad", 0)

    body_style, body_size = None, 10.0
    if char_weight:
        body_style = char_weight.most_common(1)[0][0]
        body_size = body_style[1]

    cap_styles: Counter = Counter()
    colon_cap_styles: Counter = Counter()
    colon_hits = 0
    for style, colon, _up, _dn in cands:
        cap_styles[style] += 1
        if colon:
            colon_hits += 1
            colon_cap_styles[style] += 1

    # Does this document render captions as "Figure N: Title" (colon_style)?
    # If most color-consistent, caption-shaped labels carry a colon, yes, and
    # then the colon itself is the reliable discriminator, so a distinct font
    # is not required (OSTEP types its captions in the body font and weight).
    # If not, fall back to font: prefer a style that is NOT the body style,
    # since a real caption in that convention must be typeset differently
    # from prose for a colon-free scheme to be distinguishable at all.
    colon_style = bool(cands) and colon_hits / len(cands) >= 0.6

    caption_styles: set = set()
    if colon_style:
        ranked = [s for s, _ in colon_cap_styles.most_common()]
        top = colon_cap_styles[ranked[0]] if ranked else 0
        caption_styles = {s for s in ranked if colon_cap_styles[s] >= max(2, top * 0.25)}
    else:
        ranked = [s for s, _ in cap_styles.most_common()]
        distinct = [s for s in ranked if s != body_style]
        if distinct:
            top = cap_styles[distinct[0]]
            caption_styles = {s for s in distinct if cap_styles[s] >= max(2, top * 0.25)}
        elif ranked:
            caption_styles = {ranked[0]}

    below = above = 0
    for style, colon, up, dn in cands:
        is_cap = colon if colon_style else (style in caption_styles)
        if not is_cap:
            continue
        if up > dn:
            below += 1      # artwork above => caption below
        elif dn > up:
            above += 1

    gutter = None
    if npages and len(gutters) >= max(3, GUTTER_QUORUM * npages):
        med = statistics.median(gutters)
        spread = statistics.pstdev(gutters) if len(gutters) > 1 else 0.0
        if spread < 8.0:
            gutter = round(med, 1)

    return {
        "body_style": body_style,
        "body_size": body_size,
        "caption_styles": caption_styles,
        "colon_style": colon_style,
        "caption_side": "below" if below >= above else "above",
        "gutter": gutter,
        "caption_style_hits": dict(cap_styles.most_common(6)),
        "chars_per_page": round(nchars / npages, 1) if npages else 0.0,
        "bad_char_ratio": round(nbad / nchars, 4) if nchars else 0.0,
        "caption_candidates": len(cands),
    }


def diagnose(cal: dict, nfigs: int) -> str | None:
    """Explain an empty or thin result instead of reporting a bare zero.

    Every branch here is a document the vector-geometry approach genuinely
    cannot serve; saying which one saves the user guessing.
    """
    if nfigs:
        return None
    if cal["chars_per_page"] < 25:
        return ("no usable text layer, this looks like a scanned PDF. "
                "Vector geometry cannot help; use OCR + layout (docling, MinerU).")
    if cal["bad_char_ratio"] > 0.05:
        return (f"text layer decodes to control characters "
                f"({cal['bad_char_ratio']:.0%} unmapped), the PDF has no usable "
                "ToUnicode map (old dvips/Type3 output). Captions are not "
                "recoverable, so figures cannot be caption-named.")
    if cal["body_size"] and cal["body_size"] < 2.0:
        return (f"fonts report {cal['body_size']}pt, this PDF scales text through "
                "the text matrix, so font size carries no signal and calibration "
                "cannot separate captions from prose.")
    if not cal["caption_candidates"]:
        return ("no caption-shaped text found. This document may not label figures "
                "as 'Figure N', or may place labels inside the artwork.")
    return ("captions were found but none had artwork beside them; see "
            "manifest.json 'rejected' for the per-caption reason.")


def cal_for_transport(cal: dict) -> dict:
    """caption_styles is a set of tuples; make it list-safe for pickling/JSON."""
    out = dict(cal)
    out["caption_styles"] = [list(s) for s in cal["caption_styles"]]
    out["body_style"] = list(cal["body_style"]) if cal["body_style"] else None
    out["caption_style_hits"] = {f"{f} {s}pt": n
                                 for (f, s), n in cal["caption_style_hits"].items()}
    return out


def cal_from_transport(d: dict) -> dict:
    out = dict(d)
    out["caption_styles"] = {tuple(s) for s in d["caption_styles"]}
    out["body_style"] = tuple(d["body_style"]) if d["body_style"] else None
    return out


# ---------------------------------------------------------------- analyse --
def classify_blocks(page, cal: dict, include_tables: bool):
    """Split a page's text into captions, obstacles (prose) and figure content."""
    probe = CAPTION_RE if include_tables else FIGURE_ONLY_RE
    blocks = sorted(text_blocks(page), key=lambda b: (round(b["bbox"][1], 1), b["bbox"][0]))
    caps, obstacles, content_text = [], [], []
    consumed: set[int] = set()

    for idx, b in enumerate(blocks):
        if idx in consumed:
            continue
        rect = fitz.Rect(b["bbox"])
        txt = block_text(b)
        line0 = "".join(s["text"] for s in b["lines"][0]["spans"]).strip()
        m = CAPTION_RE.match(line0)
        sig = label_signal(b, probe)

        # A color break inside the label ("Figure" one color, "4.2" another)
        # is the hyperref \ref/\autoref tell for an in-text mention, never a
        # \caption, and rules it out regardless of anything else.
        #
        # The two acceptance tests are mutually exclusive, mirroring
        # merge_calibration()'s own branching. When this document types
        # captions in the SAME font as body prose (colon_style), a font-based
        # test cannot discriminate at all, "Figure 2.1 depicts..." matches the
        # "caption style" just as well as the real caption does, since both are
        # body font. Only the colon is reliable there. Style-matching is
        # reserved for documents where captions genuinely use a distinct font.
        if not (sig is not None and sig["color_ok"]):
            is_cap = False
        elif cal["colon_style"]:
            is_cap = bool(sig["colon_after"])
        else:
            is_cap = not cal["caption_styles"] or sig["style"] in cal["caption_styles"]
        is_cap = is_cap and bool(m)
        if is_cap and not include_tables and not FIGURE_ONLY_RE.match(line0):
            is_cap = False

        if is_cap:
            # A long caption often breaks into sibling blocks. Absorb the
            # continuation into the caption TEXT (so the filename and gallery
            # carry the whole sentence) without letting it seed extra growth.
            cap_rect = fitz.Rect(rect)
            full = txt
            cap_style = sig["style"]
            line_h = max(6.0, (rect.y1 - rect.y0) / max(1, len(b["lines"])))
            for j in range(idx + 1, min(idx + 4, len(blocks))):
                nb = blocks[j]
                if j in consumed:
                    continue
                nrect = fitz.Rect(nb["bbox"])
                nline0 = "".join(s["text"] for s in nb["lines"][0]["spans"]).strip()
                if CAPTION_RE.match(nline0):
                    break
                if dominant_style(nb) != cap_style:
                    break
                if nrect.y0 - cap_rect.y1 > line_h * 1.8 or nrect.y0 < cap_rect.y0:
                    break
                if min(nrect.x1, cap_rect.x1) - max(nrect.x0, cap_rect.x0) <= 0:
                    break
                full = (full + " " + block_text(nb)).strip()
                cap_rect |= nrect
                consumed.add(j)
            caps.append({"label": m.group(0).strip().rstrip("."),
                         "num": m.group(1), "rect": cap_rect, "text": full})
            continue

        dom = dominant_style(b)
        looks_body = (dom == cal["body_style"]) or (dom and dom[1] >= cal["body_size"] - 0.6)
        heading = ("bold" in norm_font(b["lines"][0]["spans"][0]["font"])
                   or bool(re.match(r"^\d+(\.\d+)*\s+\S", txt)))
        if looks_body and (len(txt) >= 50 or (heading and len(txt) >= 20)):
            obstacles.append({"rect": rect, "style": dom, "lines": len(b["lines"]),
                              "prose": looks_like_prose(b)})
        else:
            content_text.append(rect)

    return caps, obstacles, content_text


def region_is_figure(ink_members: int, text_members: int, adopted: bool,
                     region, cap_rect) -> tuple[bool, str]:
    """Precision gate: does this region hold artwork, or just prose?

    The old text-only fallback adopted the nearest paragraph unconditionally,
    which is why verbose captions came back as crops of pure body text. A
    region now has to show evidence it contains something drawn or something
    typeset unlike the body.
    """
    if region.get_area() < MIN_REGION_AREA:
        return False, "region below minimum area"
    grown = region.get_area() - cap_rect.get_area()
    if grown < MIN_REGION_AREA * 0.5:
        return False, "region is essentially the caption alone"
    if ink_members:
        return True, ""
    if adopted:
        return True, ""            # adoption already proved a non-body style
    if text_members >= 2:
        return True, ""            # e.g. a matrix or a grammar listing
    return False, "no vector, raster or non-body text content found"


def analyse_page(page, pno: int, cal: dict, include_tables: bool) -> tuple[list[dict], list[dict]]:
    W = page.rect.width
    caps, obstacles, content_text = classify_blocks(page, cal, include_tables)
    if not caps:
        return [], []

    ink: list = []
    for d in page.get_drawings():
        r = d["rect"]
        if r.width >= W * 0.98:                       # full-bleed rule
            continue
        if r.height < 1.2 and r.width > 250:          # long hairline separator
            continue
        if r.width < 1 and r.height < 1:
            continue
        ink.append(r)
    for im in page.get_image_info():
        ink.append(fitz.Rect(im["bbox"]))

    content = list(content_text) + list(ink)
    is_ink = [False] * len(content_text) + [True] * len(ink)

    deflated = [fitz.Rect(o["rect"].x0 + OBSTACLE_DEFLATE, o["rect"].y0 + OBSTACLE_DEFLATE,
                          o["rect"].x1 - OBSTACLE_DEFLATE, o["rect"].y1 - OBSTACLE_DEFLATE)
                for o in obstacles]

    gut = cal.get("gutter")

    def column(r) -> int:
        """1 = left column, 2 = right column, 0 = spans the gutter."""
        if gut is None:
            return 0
        if r.x1 <= gut + 2:
            return 1
        if r.x0 >= gut - 2:
            return 2
        return 0

    cap_cols = [column(c["rect"]) for c in caps]

    # ownership: nearest caption on the caption side, within the same column
    side = cal["caption_side"]
    owner = []
    for item in content:
        icy = (item.y0 + item.y1) / 2
        icol = column(item)
        pool = [k for k, c in enumerate(caps)
                if ((c["rect"].y0 + c["rect"].y1) / 2 >= icy) == (side == "below")
                and (icol == 0 or cap_cols[k] == 0 or cap_cols[k] == icol)]
        if not pool:
            pool = [k for k in range(len(caps))
                    if icol == 0 or cap_cols[k] == 0 or cap_cols[k] == icol]
        if not pool:
            pool = list(range(len(caps)))
        owner.append(min(pool, key=lambda k: rect_gap(item, caps[k]["rect"])))

    specs, rejects = [], []
    for ci, cap in enumerate(caps):
        idxs = [i for i in range(len(content)) if owner[i] == ci]
        mine = [content[i] for i in idxs]
        mine_ink = [is_ink[i] for i in idxs]
        used = [False] * len(mine)
        region = fitz.Rect(cap["rect"])
        ccol = cap_cols[ci]
        n_ink = n_text = 0
        gap, changed = SEED_GAP, True

        while changed:
            changed = False
            for i, item in enumerate(mine):
                if used[i] or rect_gap(region, item) > gap:
                    continue
                cand = union([region, item])
                if any(cand.intersects(o) and (cand & o).get_area() > 0.30 * o.get_area()
                       for o in deflated):
                    continue
                if ccol in (1, 2) and gut is not None:
                    # a single-column figure must not annex the facing column
                    if (ccol == 1 and cand.x1 > gut + MIN_GUTTER) or \
                       (ccol == 2 and cand.x0 < gut - MIN_GUTTER):
                        continue
                region, changed, used[i] = cand, True, True
                if mine_ink[i]:
                    n_ink += 1
                else:
                    n_text += 1
            gap = GROW_GAP

        # Text-only figure (a matrix, a grammar listing): adopt the nearest
        # block on the artwork side, but only one typeset unlike body prose.
        # Adopting a body-styled paragraph is how prose ends up cropped as art.
        adopted = False
        if n_ink + n_text == 0:
            if side == "below":
                near = [o for o in obstacles if o["rect"].y1 <= cap["rect"].y0 + 2]
                pick = max(near, key=lambda o: o["rect"].y1) if near else None
                ok = pick is not None and cap["rect"].y0 - pick["rect"].y1 <= FALLBACK_GAP
            else:
                near = [o for o in obstacles if o["rect"].y0 >= cap["rect"].y1 - 2]
                pick = min(near, key=lambda o: o["rect"].y0) if near else None
                ok = pick is not None and pick["rect"].y0 - cap["rect"].y1 <= FALLBACK_GAP
            # Adopt only what does not read as flowing prose. Requiring a
            # distinct style instead would drop every listing typeset in the
            # body face; adopting unconditionally is what cropped paragraphs.
            if ok and not pick["prose"]:
                region = union([region, pick["rect"]])
                adopted, n_text = True, 1

        good, why = region_is_figure(n_ink, n_text, adopted, region, cap["rect"])
        if not good:
            rejects.append({"label": cap["label"], "page": pno, "reason": why})
            continue

        pad = max(3.0, min(region.width, region.height) * 0.012)
        final = fitz.Rect(region.x0 - pad, region.y0 - pad,
                          region.x1 + pad, region.y1 + pad) & page.rect

        for o in deflated:                            # pull edges off paragraphs
            if not final.intersects(o):
                continue
            inter = final & o
            if inter.get_area() <= 0.06 * o.get_area():
                continue
            if inter.height < inter.width:
                if o.y1 <= region.y0 + 1:
                    final.y0 = max(final.y0, o.y1 + 1)
                elif o.y0 >= region.y1 - 1:
                    final.y1 = min(final.y1, o.y0 - 1)
            else:
                if o.x1 <= region.x0 + 1:
                    final.x0 = max(final.x0, o.x1 + 1)
                elif o.x0 >= region.x1 - 1:
                    final.x1 = min(final.x1, o.x0 - 1)

        if final.width < 12 or final.height < 12:
            rejects.append({"label": cap["label"], "page": pno,
                            "reason": "crop collapsed after paragraph trim"})
            continue

        specs.append({
            "label": cap["label"], "number": cap["num"], "page": pno,
            "caption": cap["text"],
            "kind": "tbl" if re.match(r"^\s*Table", cap["label"], re.I) else "fig",
            "rect": [round(v, 2) for v in (final.x0, final.y0, final.x1, final.y1)],
            "parts": n_ink + n_text, "ink": n_ink, "text_parts": n_text,
        })

    return specs, rejects


def _w_analyse(job):
    path, lo, hi, cal_t, include_tables = job
    doc = _doc(path)
    cal = cal_from_transport(cal_t)
    specs, rejects = [], []
    for i in range(lo, hi):
        try:
            s, r = analyse_page(doc[i], i + 1, cal, include_tables)
            specs.extend(s)
            rejects.extend(r)
        except Exception as exc:                       # never let one page kill a book
            rejects.append({"label": "-", "page": i + 1,
                            "reason": f"{type(exc).__name__}: {exc}"})
    return specs, rejects


# ----------------------------------------------------------------- render --
def _w_render(job):
    path, items, dpi, outdir = job
    doc = _doc(path)
    out = []
    for idx, pno, rect, fname in items:
        try:
            pix = doc[pno - 1].get_pixmap(dpi=dpi, clip=fitz.Rect(*rect))
            pix.save(str(Path(outdir) / fname))
            out.append((idx, pix.width, pix.height, None))
        except Exception as exc:
            out.append((idx, 0, 0, f"{type(exc).__name__}: {exc}"))
    return out


# ------------------------------------------------------------------ thumb --
def _w_thumb(job):
    idx, path, width, quality = job
    try:
        from PIL import Image
    except ImportError:
        return idx, None, 0, 0
    try:
        im = Image.open(path)
        im.load()
        if im.mode not in ("RGB", "L"):
            im = im.convert("RGB")
        w, h = im.size
        if w > width:
            im = im.resize((width, max(1, round(h * width / w))), Image.LANCZOS)
        buf = io.BytesIO()
        im.save(buf, "WEBP", quality=quality, method=4)
        return idx, base64.b64encode(buf.getvalue()).decode(), im.width, im.height
    except Exception:
        return idx, None, 0, 0


# ------------------------------------------------------------------- pool --
def default_jobs() -> int:
    try:
        return max(1, len(os.sched_getaffinity(0)))
    except AttributeError:
        return max(1, os.cpu_count() or 1)


class Pool:
    """Process pool bound to one PDF, or a transparent serial fallback at -j 1."""

    def __init__(self, jobs: int, path: str):
        self.jobs = max(1, jobs)
        self.path = path
        self.ex = None
        if self.jobs > 1:
            methods = mp.get_all_start_methods()
            ctx = mp.get_context("fork" if "fork" in methods else "spawn")
            self.ex = ProcessPoolExecutor(max_workers=self.jobs, mp_context=ctx,
                                          initializer=_worker_init, initargs=(path,))

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        if self.ex is not None:
            self.ex.shutdown(wait=True)
        return False

    def run(self, fn, items, label: str = "", quiet: bool = True):
        n = len(items)
        results: list = [None] * n
        if n == 0:
            return results
        if self.ex is None:
            _doc(self.path)
            for i, it in enumerate(items):
                results[i] = fn(it)
                _tick(label, i + 1, n, quiet)
        else:
            futs = {self.ex.submit(fn, it): i for i, it in enumerate(items)}
            for done, f in enumerate(as_completed(futs), 1):
                results[futs[f]] = f.result()
                _tick(label, done, n, quiet)
        _tick_end(label, quiet)
        return results


def _tick(label: str, done: int, total: int, quiet: bool) -> None:
    if quiet or not label or not sys.stderr.isatty():
        return
    bar = int(24 * done / total)
    sys.stderr.write(f"\r  {label:<10} [{'#' * bar}{'.' * (24 - bar)}] {done}/{total}")
    sys.stderr.flush()


def _tick_end(label: str, quiet: bool) -> None:
    if not quiet and label and sys.stderr.isatty():
        sys.stderr.write("\r" + " " * 60 + "\r")
        sys.stderr.flush()


def chunk_ranges(lo: int, hi: int, jobs: int, per_worker: int = 4):
    n = hi - lo
    if n <= 0:
        return []
    size = max(4, -(-n // max(1, jobs * per_worker)))
    return [(i, min(i + size, hi)) for i in range(lo, hi, size)]


def split(items, jobs: int, per_worker: int = 3):
    if not items:
        return []
    size = max(1, -(-len(items) // max(1, jobs * per_worker)))
    return [items[i:i + size] for i in range(0, len(items), size)]


# ---------------------------------------------------------------- extract --
def extract_pdf(pdf: Path, outdir: Path, args) -> dict:
    t0 = time.perf_counter()
    doc = fitz.open(pdf)
    if doc.needs_pass:
        doc.close()
        raise ValueError("PDF is password-protected; decrypt it first "
                         "(e.g. qpdf --decrypt in.pdf out.pdf)")
    if doc.is_encrypted:
        # opened but still restricted: some producers set owner passwords that
        # PyMuPDF clears on open, so only fail when pages are truly unreachable
        try:
            _ = doc[0].get_text("text")
        except Exception:
            doc.close()
            raise ValueError("PDF is encrypted and its pages cannot be read")
    npages = len(doc)
    doc.close()                  # workers open their own handles; keep none here

    lo, hi = (args.pages or (1, npages))
    lo, hi = max(1, lo), min(npages, hi)
    path = str(pdf)

    with Pool(args.jobs, path) as pool:
        # -- calibrate ---------------------------------------------------
        span = list(range(lo - 1, hi))
        sample = span if len(span) <= CAL_SAMPLE else [
            span[round(i * (len(span) - 1) / (CAL_SAMPLE - 1))] for i in range(CAL_SAMPLE)
        ]
        cal_jobs = [(path, list(c), args.include_tables)
                    for c in split(sample, pool.jobs, per_worker=2)]
        cal = merge_calibration(pool.run(_w_calibrate, cal_jobs, "calibrate", args.quiet))
        t_cal = time.perf_counter() - t0

        if not args.quiet:
            cs = ", ".join(f"{f} {s}pt" for f, s in sorted(cal["caption_styles"])) or "none"
            bf, bs = cal["body_style"] or ("?", 0)
            col = f" | gutter={cal['gutter']}" if cal["gutter"] else ""
            print(f"  calibrated: body={bf} {bs}pt | caption={cs} | "
                  f"side={cal['caption_side']}{col}")

        # -- analyse -----------------------------------------------------
        t1 = time.perf_counter()
        cal_t = cal_for_transport(cal)
        jobs = [(path, a, b, cal_t, args.include_tables)
                for a, b in chunk_ranges(lo - 1, hi, pool.jobs)]
        specs, rejects = [], []
        for s, r in pool.run(_w_analyse, jobs, "analyse", args.quiet):
            specs.extend(s)
            rejects.extend(r)
        t_analyse = time.perf_counter() - t1

        # -- name (serial and deterministic) -----------------------------
        specs.sort(key=lambda s: (s["kind"] != "fig", num_parts(s["number"]), s["page"]))
        deduped, seen_box, seen_stem = [], set(), {}
        for s in specs:
            box = (s["page"], tuple(round(v) for v in s["rect"]))
            if box in seen_box:
                rejects.append({"label": s["label"], "page": s["page"],
                                "reason": "duplicate crop of an earlier figure"})
                continue
            seen_box.add(box)
            desc = CAPTION_RE.sub("", s["caption"], count=1).lstrip(" .:--")
            stem = f"{s['kind']}-{pad_num(s['number'])}-{slugify(desc)}"
            # Books that restart numbering each chapter collide constantly; the
            # page number disambiguates far more usefully than a bare counter.
            if stem in seen_stem:
                stem = f"{stem}-p{s['page']}"
            seen_stem[stem] = seen_stem.get(stem, 0) + 1
            if seen_stem[stem] > 1:
                stem = f"{stem}-{seen_stem[stem]}"
            s["file"] = f"{stem}.png"
            s["desc"] = desc
            deduped.append(s)
        specs = deduped

        # -- render ------------------------------------------------------
        t2 = time.perf_counter()
        items = [(i, s["page"], s["rect"], s["file"]) for i, s in enumerate(specs)]
        rjobs = [(path, part, args.dpi, str(outdir))
                 for part in split(items, pool.jobs)]
        for part in pool.run(_w_render, rjobs, "render", args.quiet):
            for idx, w, h, err in part:
                specs[idx]["px"] = [w, h]
                if err:
                    specs[idx]["error"] = err
        failed = [s for s in specs if s.get("error")]
        for s in failed:
            rejects.append({"label": s["label"], "page": s["page"],
                            "reason": f"render failed: {s['error']}"})
        specs = [s for s in specs if not s.get("error")]
        for s in specs:
            s["dpi"] = args.dpi
        t_render = time.perf_counter() - t2

        # -- gallery -----------------------------------------------------
        t3 = time.perf_counter()
        gallery = None
        if not args.no_gallery and specs:
            gallery = build_gallery(specs, outdir, pdf.stem, pool, args, rejects)
        t_gallery = time.perf_counter() - t3

    return {
        "figures": specs,
        "rejected": rejects,
        "diagnosis": diagnose(cal, len(specs)),
        "calibration": cal_for_transport(cal),
        "gallery": str(gallery) if gallery else None,
        "timing": {"calibrate": round(t_cal, 2), "analyse": round(t_analyse, 2),
                   "render": round(t_render, 2), "gallery": round(t_gallery, 2),
                   "total": round(time.perf_counter() - t0, 2)},
        "pages": npages,
    }


# ----------------------------------------------------------------- gallery --
GALLERY_CSS = """
:root{
  --bg:#F6F7F9; --panel:#FFFFFF; --edge:#DFE3EA; --edge-hi:#C3CAD6;
  --text:#151922; --muted:#5A6474; --faint:#8A93A3;
  --accent:#B4761B; --accent-ink:#FFFFFF; --plate:#FFFFFF; --shadow:0 1px 2px rgba(16,20,28,.06),0 4px 12px rgba(16,20,28,.05);
  --sans:system-ui,-apple-system,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;
  --mono:ui-monospace,"SF Mono","Cascadia Code",Menlo,Consolas,monospace;
  --card-min:320px; --plate-h:210px; --radius:12px;
}
@media (prefers-color-scheme:dark){:root:not([data-theme=light]){
  --bg:#111318; --panel:#181B22; --edge:#262B35; --edge-hi:#39404E;
  --text:#E8EBF1; --muted:#98A1B2; --faint:#6C7688;
  --accent:#E8B23C; --accent-ink:#1B1608; --plate:#FFFFFF;
  --shadow:0 1px 2px rgba(0,0,0,.4),0 6px 18px rgba(0,0,0,.3);
}}
:root[data-theme=dark]{
  --bg:#111318; --panel:#181B22; --edge:#262B35; --edge-hi:#39404E;
  --text:#E8EBF1; --muted:#98A1B2; --faint:#6C7688;
  --accent:#E8B23C; --accent-ink:#1B1608; --plate:#FFFFFF;
  --shadow:0 1px 2px rgba(0,0,0,.4),0 6px 18px rgba(0,0,0,.3);
}
*{box-sizing:border-box;margin:0;padding:0}
html{scroll-behavior:smooth}
@media (prefers-reduced-motion:reduce){html{scroll-behavior:auto}*{transition:none!important;animation:none!important}}
body{background:var(--bg);color:var(--text);font-family:var(--sans);
  -webkit-font-smoothing:antialiased;padding-bottom:64px}

/* ---- header ---- */
header{position:sticky;top:0;z-index:30;background:color-mix(in srgb,var(--bg) 95%,transparent);
  backdrop-filter:blur(12px);border-bottom:1px solid var(--edge)}
.hwrap{max-width:1800px;margin:0 auto;padding:18px 28px 14px}
.titlerow{display:flex;align-items:baseline;gap:12px;flex-wrap:wrap}
h1{font-size:19px;font-weight:650;letter-spacing:-.01em;line-height:1.25}
.plates{color:var(--accent);font-variant-numeric:tabular-nums;font-weight:650}
.sub{color:var(--faint);font-size:12.5px;margin-top:3px}
.tools{display:flex;gap:10px;margin-top:13px;flex-wrap:wrap;align-items:center}
.field{position:relative;flex:1 1 260px;max-width:420px}
.field svg{position:absolute;left:11px;top:50%;transform:translateY(-50%);
  width:15px;height:15px;fill:none;stroke:var(--faint);stroke-width:2}
#q{width:100%;background:var(--panel);border:1px solid var(--edge);color:var(--text);
  border-radius:9px;padding:9px 30px 9px 33px;font:inherit;font-size:14px}
#q::placeholder{color:var(--faint)}
#q:focus-visible{outline:2px solid var(--accent);outline-offset:1px;border-color:transparent}
#qclear{position:absolute;right:6px;top:50%;transform:translateY(-50%);border:0;background:none;
  color:var(--faint);cursor:pointer;font-size:16px;line-height:1;padding:4px 6px;border-radius:6px;display:none}
#qclear:hover{color:var(--text)}
.field.has #qclear{display:block}
.seg{display:flex;border:1px solid var(--edge);border-radius:9px;overflow:hidden;background:var(--panel)}
.seg button{background:none;color:var(--muted);border:0;padding:9px 13px;font:inherit;font-size:13px;
  cursor:pointer;border-right:1px solid var(--edge);white-space:nowrap}
.seg button:last-child{border-right:0}
.seg button:hover{color:var(--text)}
.seg button[aria-pressed=true]{background:var(--accent);color:var(--accent-ink);font-weight:600}
.seg button:focus-visible{outline:2px solid var(--accent);outline-offset:-2px}
select{background:var(--panel);border:1px solid var(--edge);color:var(--text);border-radius:9px;
  padding:9px 10px;font:inherit;font-size:13px;cursor:pointer}
select:focus-visible{outline:2px solid var(--accent);outline-offset:1px}
.spacer{flex:1}
#count{color:var(--faint);font-size:12.5px;font-variant-numeric:tabular-nums;white-space:nowrap}
.ghost{background:var(--panel);border:1px solid var(--edge);color:var(--muted);border-radius:9px;
  padding:9px 12px;font:inherit;font-size:13px;cursor:pointer}
.ghost:hover{color:var(--text);border-color:var(--edge-hi)}
.ghost:focus-visible{outline:2px solid var(--accent);outline-offset:1px}

/* ---- skipped panel ---- */
#skip{display:none;max-width:1800px;margin:0 auto;padding:0 28px}
#skip.on{display:block}
.skipbox{background:var(--panel);border:1px solid var(--edge);border-radius:var(--radius);
  padding:14px 16px;margin-top:16px;font-size:13px;color:var(--muted);max-height:280px;overflow:auto}
.skipbox h2{font-size:13px;color:var(--text);margin-bottom:8px;font-weight:600}
.skipbox table{width:100%;border-collapse:collapse}
.skipbox td{padding:3px 10px 3px 0;vertical-align:top;border-bottom:1px solid var(--edge)}
.skipbox td:first-child{font-family:var(--mono);font-size:12px;color:var(--accent);white-space:nowrap}
.skipbox td:nth-child(2){font-family:var(--mono);font-size:12px;color:var(--faint);white-space:nowrap}

/* ---- grid ---- */
main{max-width:1800px;margin:0 auto;padding:20px 28px;display:grid;gap:18px;
  grid-template-columns:repeat(auto-fill,minmax(var(--card-min),1fr));align-items:start}
.card{background:var(--panel);border:1px solid var(--edge);border-radius:var(--radius);
  overflow:hidden;display:flex;flex-direction:column;cursor:pointer;
  transition:border-color .15s,box-shadow .15s,transform .15s;
  content-visibility:auto;contain-intrinsic-size:auto 340px}
.card:hover{border-color:var(--edge-hi);box-shadow:var(--shadow);transform:translateY(-1px)}
.card:focus-visible{outline:2px solid var(--accent);outline-offset:2px;border-color:transparent}
.plate{background:var(--plate);height:var(--plate-h);display:grid;place-items:center;
  padding:10px;border-bottom:1px solid var(--edge);position:relative;overflow:hidden}
.plate img{max-width:100%;max-height:100%;object-fit:contain;display:block;
  opacity:0;transition:opacity .18s}
.plate img.in{opacity:1}
.ph{position:absolute;inset:0;background:
  linear-gradient(100deg,transparent 20%,rgba(128,128,128,.10) 50%,transparent 80%);
  background-size:200% 100%;animation:sh 1.1s linear infinite}
@keyframes sh{to{background-position:-200% 0}}
figcaption{padding:11px 13px 13px;display:flex;flex-direction:column;gap:5px;min-width:0}
.metarow{display:flex;align-items:baseline;gap:8px;justify-content:space-between}
.num{font-family:var(--mono);font-size:11.5px;letter-spacing:.09em;color:var(--accent);
  font-weight:600;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.pg{font-family:var(--mono);font-size:10.5px;color:var(--faint);white-space:nowrap}
.cap{font-size:13px;line-height:1.45;color:var(--muted);overflow:hidden;
  display:-webkit-box;-webkit-box-orient:vertical;-webkit-line-clamp:3}
.card.open .cap{-webkit-line-clamp:unset}
.cap mark{background:color-mix(in srgb,var(--accent) 35%,transparent);color:var(--text);
  border-radius:3px;padding:0 1px}
.more{align-self:flex-start;background:none;border:0;color:var(--faint);font:inherit;
  font-size:11.5px;cursor:pointer;padding:1px 0;text-decoration:underline;text-underline-offset:2px}
.more:hover{color:var(--accent)}
#empty{display:none;padding:80px 28px;text-align:center;color:var(--faint)}
#empty.on{display:block}
#empty b{color:var(--text);display:block;font-size:16px;margin-bottom:6px;font-weight:600}

/* ---- lightbox ---- */
#lb{position:fixed;inset:0;background:rgba(10,12,16,.95);display:none;z-index:60;
  grid-template-rows:1fr auto}
#lb.on{display:grid}
#stage{position:relative;overflow:hidden;display:grid;place-items:center;touch-action:none}
#stage img{max-width:94vw;max-height:78vh;background:#fff;border-radius:8px;
  transform-origin:0 0;user-select:none;-webkit-user-drag:none}
#stage.zoom{cursor:grab}#stage.zoom.drag{cursor:grabbing}
#stage.zoom img{max-width:none;max-height:none;border-radius:0}
.nav{position:absolute;top:50%;transform:translateY(-50%);background:rgba(24,27,34,.86);
  color:#E8EBF1;border:1px solid rgba(255,255,255,.14);width:42px;height:60px;border-radius:10px;
  cursor:pointer;font-size:22px;line-height:1;display:grid;place-items:center}
.nav:hover{background:rgba(40,45,56,.95)}
.nav:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
#prev{left:18px}#next{right:18px}
#lbbar{background:rgba(17,19,24,.97);border-top:1px solid rgba(255,255,255,.09);
  padding:12px 20px;display:flex;gap:16px;align-items:flex-start;color:#98A1B2;font-size:13px}
#lbbar .who{font-family:var(--mono);color:var(--accent);font-size:12px;white-space:nowrap;font-weight:600}
#lbcap{flex:1;line-height:1.5;max-height:5.2em;overflow:auto;color:#C6CDD9}
#lbmeta{font-family:var(--mono);font-size:11.5px;color:#6C7688;white-space:nowrap}
#lbclose{position:absolute;top:16px;right:18px;background:rgba(24,27,34,.86);color:#E8EBF1;
  border:1px solid rgba(255,255,255,.14);width:36px;height:36px;border-radius:9px;cursor:pointer;font-size:18px}
.lbtools{display:flex;gap:8px;align-items:center}
.lbtools button{background:rgba(255,255,255,.06);color:#C6CDD9;border:1px solid rgba(255,255,255,.12);
  border-radius:7px;padding:6px 9px;font:inherit;font-size:12px;cursor:pointer}
.lbtools button:hover{background:rgba(255,255,255,.12);color:#fff}

kbd{font-family:var(--mono);font-size:11px;background:var(--panel);border:1px solid var(--edge);
  border-bottom-width:2px;border-radius:5px;padding:1px 5px;color:var(--muted)}
.hint{max-width:1800px;margin:0 auto;padding:4px 28px 0;color:var(--faint);font-size:12px}

@media(max-width:720px){
  .hwrap{padding:14px 16px 12px}main{padding:14px 16px;gap:14px;--card-min:100%}
  .hint{display:none}#prev{left:6px}#next{right:6px}
}
"""


GALLERY_JS = """
const D = JSON.parse(document.getElementById('data').textContent);
const grid = document.getElementById('grid'), q = document.getElementById('q'),
      count = document.getElementById('count'), empty = document.getElementById('empty'),
      lb = document.getElementById('lb'), stage = document.getElementById('stage'),
      lbimg = document.getElementById('lbimg'), lbcap = document.getElementById('lbcap'),
      lbwho = document.getElementById('lbwho'), lbmeta = document.getElementById('lbmeta'),
      chapSel = document.getElementById('chap'), sortSel = document.getElementById('sort');

const store = {
  get(k)   { try { return localStorage.getItem(k); } catch { return null; } },
  set(k,v) { try { localStorage.setItem(k, v); } catch {} },
  del(k)   { try { localStorage.removeItem(k); } catch {} },
};
const esc = s => s.replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const thumbURL = r => 'data:image/webp;base64,' + r.t;

/* ---------- state ---------- */
let view = [];           // indices of D currently shown, in display order
let kind = 'all', chap = 'all', sortBy = 'number', term = '';
let cur = -1;            // lightbox position within `view`

/* ---------- build cards once, reuse forever ---------- */
const nodes = D.map((r, i) => {
  const el = document.createElement('figure');
  el.className = 'card';
  el.tabIndex = 0;
  el.dataset.i = i;
  el.setAttribute('role', 'button');
  el.setAttribute('aria-label', r.n + '. ' + r.c.slice(0, 120));
  el.innerHTML =
    '<div class="plate"><div class="ph"></div><img loading="lazy" decoding="async" alt="' +
      esc(r.n) + '"></div>' +
    '<figcaption><div class="metarow"><span class="num">' + esc(r.n.toUpperCase()) +
      '</span><span class="pg">p' + r.p + ' · ' + r.w + '×' + r.h + '</span></div>' +
    '<p class="cap"></p></figcaption>';
  return el;
});

/* Hydrate thumbnails only as cards approach the viewport. The base64 payloads
   live in one JSON blob the parser skips, so nothing is decoded until needed -
   this is what keeps a self-contained multi-MB page fast to first paint. */
const io = new IntersectionObserver((entries) => {
  for (const e of entries) {
    if (!e.isIntersecting) continue;
    const el = e.target, img = el.querySelector('img');
    if (!img.dataset.done) {
      img.dataset.done = '1';
      img.src = thumbURL(D[el.dataset.i]);
      img.onload = () => { img.classList.add('in'); const p = el.querySelector('.ph'); if (p) p.remove(); };
    }
    /* Only offer "more" where the caption is genuinely clipped, measurable
       just once, here, now that the card has been laid out. */
    const cap = el.querySelector('.cap');
    if (!el.dataset.measured) {
      el.dataset.measured = '1';
      if (cap.scrollHeight > cap.clientHeight + 2) {
        const b = document.createElement('button');
        b.className = 'more'; b.type = 'button'; b.textContent = 'more';
        b.setAttribute('aria-expanded', 'false');
        cap.after(b);
      }
    }
    io.unobserve(el);
  }
}, { rootMargin: '700px 0px' });

/* ---------- filtering / sorting ---------- */
function matches(r) {
  if (kind !== 'all' && r.k !== kind) return false;
  if (chap !== 'all' && r.ch !== chap) return false;
  if (!term) return true;
  return (r.n + ' ' + r.c).toLowerCase().includes(term);
}
const cmp = {
  number: (a, b) => D[a].o - D[b].o,
  page:   (a, b) => D[a].p - D[b].p || D[a].o - D[b].o,
  size:   (a, b) => (D[b].w * D[b].h) - (D[a].w * D[a].h),
};

function highlight(el, text) {
  const cap = el.querySelector('.cap');
  if (!term) { cap.textContent = text; return; }
  const t = text.toLowerCase(); let out = '', at = 0, k;
  while ((k = t.indexOf(term, at)) !== -1) {
    out += esc(text.slice(at, k)) + '<mark>' + esc(text.slice(k, k + term.length)) + '</mark>';
    at = k + term.length;
  }
  cap.innerHTML = out + esc(text.slice(at));
}

function render() {
  view = D.map((_, i) => i).filter(i => matches(D[i])).sort(cmp[sortBy]);
  const frag = document.createDocumentFragment();
  for (const i of view) {
    const el = nodes[i];
    highlight(el, D[i].c || D[i].f);
    frag.appendChild(el);
    io.observe(el);
  }
  grid.replaceChildren(frag);
  count.textContent = view.length === D.length ? '' : view.length + ' of ' + D.length;
  empty.classList.toggle('on', view.length === 0);
}

/* ---------- toolbar wiring ---------- */
let timer;
q.addEventListener('input', () => {
  q.parentElement.classList.toggle('has', q.value.length > 0);
  clearTimeout(timer);
  timer = setTimeout(() => { term = q.value.toLowerCase().trim(); render(); }, 110);
});
document.getElementById('qclear').onclick = () => {
  q.value = ''; term = ''; q.parentElement.classList.remove('has'); render(); q.focus();
};
function segment(id, set) {
  const box = document.getElementById(id);
  if (!box) return;          // control is only emitted when it has something to filter
  box.addEventListener('click', e => {
    const b = e.target.closest('button'); if (!b) return;
    [...box.children].forEach(c => c.setAttribute('aria-pressed', String(c === b)));
    set(b.dataset.v); render();
  });
}
segment('kindseg', v => kind = v);
segment('densseg', v => {
  const s = { s: ['250px', '170px'], m: ['320px', '210px'], l: ['470px', '330px'] }[v];
  document.documentElement.style.setProperty('--card-min', s[0]);
  document.documentElement.style.setProperty('--plate-h', s[1]);
  store.set('fh-density', v);
});
chapSel.onchange = () => { chap = chapSel.value; render(); };
sortSel.onchange = () => { sortBy = sortSel.value; render(); };
document.getElementById('skipbtn')?.addEventListener('click', () =>
  document.getElementById('skip').classList.toggle('on'));

/* theme */
const themeBtn = document.getElementById('theme');
function setTheme(t) {
  if (t) { document.documentElement.dataset.theme = t; store.set('fh-theme', t); }
  else { delete document.documentElement.dataset.theme; store.del('fh-theme'); }
  themeBtn.textContent = t === 'dark' ? 'Dark' : t === 'light' ? 'Light' : 'Auto';
}
themeBtn.onclick = () => {
  const now = store.get('fh-theme');
  setTheme(now === 'dark' ? 'light' : now === 'light' ? null : 'dark');
};
setTheme(store.get('fh-theme'));
const dens = store.get('fh-density');
if (dens) document.querySelector('#densseg button[data-v="' + dens + '"]')?.click();

/* ---------- lightbox ---------- */
let zoom = 1, panX = 0, panY = 0, natural = null;

function applyTransform() {
  lbimg.style.transform = zoom === 1 ? '' : `translate(${panX}px,${panY}px) scale(${zoom})`;
  stage.classList.toggle('zoom', zoom !== 1);
}
function open(pos) {
  if (pos < 0 || pos >= view.length) return;
  cur = pos;
  const r = D[view[cur]];
  zoom = 1; panX = panY = 0; applyTransform();
  /* Prefer the full-resolution PNG sitting beside this file; fall back to the
     embedded thumbnail so the page still works if it is moved on its own. */
  lbimg.onerror = () => { lbimg.onerror = null; lbimg.src = thumbURL(r); };
  lbimg.src = r.f;
  lbimg.alt = r.n;
  lbwho.textContent = r.n.toUpperCase();
  lbcap.textContent = r.c || r.f;
  lbmeta.textContent = 'p' + r.p + ' · ' + r.w + '×' + r.h + ' · ' + (cur + 1) + '/' + view.length;
  lb.classList.add('on');
  document.body.style.overflow = 'hidden';
  history.replaceState(null, '', '#' + encodeURIComponent(r.n));
}
function close() {
  lb.classList.remove('on');
  document.body.style.overflow = '';
  history.replaceState(null, '', location.pathname);
  if (cur >= 0) nodes[view[cur]]?.focus({ preventScroll: false });
}
function step(d) { open((cur + d + view.length) % view.length); }

grid.addEventListener('click', e => {
  const more = e.target.closest('.more');
  if (more) {
    e.stopPropagation();
    const card = more.closest('.card'), open = card.classList.toggle('open');
    more.textContent = open ? 'less' : 'more';
    more.setAttribute('aria-expanded', String(open));
    return;
  }
  const c = e.target.closest('.card'); if (!c) return;
  open(view.indexOf(+c.dataset.i));
});
grid.addEventListener('keydown', e => {
  const c = e.target.closest('.card'); if (!c) return;
  if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); open(view.indexOf(+c.dataset.i)); }
  else if (e.key === 'ArrowRight') { e.preventDefault(); c.nextElementSibling?.focus(); }
  else if (e.key === 'ArrowLeft') { e.preventDefault(); c.previousElementSibling?.focus(); }
});
document.getElementById('prev').onclick = e => { e.stopPropagation(); step(-1); };
document.getElementById('next').onclick = e => { e.stopPropagation(); step(1); };
document.getElementById('lbclose').onclick = close;
document.getElementById('zin').onclick = () => { zoom = Math.min(8, zoom * 1.5); applyTransform(); };
document.getElementById('zout').onclick = () => { zoom = Math.max(1, zoom / 1.5); if (zoom === 1) panX = panY = 0; applyTransform(); };
document.getElementById('zfit').onclick = () => { zoom = 1; panX = panY = 0; applyTransform(); };
document.getElementById('copy').onclick = async () => {
  const b = document.getElementById('copy');
  try { await navigator.clipboard.writeText(D[view[cur]].f); b.textContent = 'Copied'; }
  catch { b.textContent = 'Blocked'; }
  setTimeout(() => b.textContent = 'Copy filename', 1200);
};

stage.addEventListener('wheel', e => {
  if (!lb.classList.contains('on')) return;
  e.preventDefault();
  const before = zoom;
  zoom = Math.max(1, Math.min(8, zoom * (e.deltaY < 0 ? 1.18 : 1 / 1.18)));
  if (zoom === 1) { panX = panY = 0; }
  else {
    const rect = lbimg.getBoundingClientRect();
    const ox = e.clientX - rect.left, oy = e.clientY - rect.top;
    panX -= ox * (zoom / before - 1); panY -= oy * (zoom / before - 1);
  }
  applyTransform();
}, { passive: false });

let dragging = false, sx = 0, sy = 0;
stage.addEventListener('pointerdown', e => {
  if (zoom === 1) return;
  dragging = true; sx = e.clientX - panX; sy = e.clientY - panY;
  stage.classList.add('drag'); stage.setPointerCapture(e.pointerId);
});
stage.addEventListener('pointermove', e => {
  if (!dragging) return;
  panX = e.clientX - sx; panY = e.clientY - sy; applyTransform();
});
stage.addEventListener('pointerup', e => {
  dragging = false; stage.classList.remove('drag');
  try { stage.releasePointerCapture(e.pointerId); } catch {}
});
stage.addEventListener('click', e => { if (e.target === stage) close(); });

addEventListener('keydown', e => {
  if (lb.classList.contains('on')) {
    if (e.key === 'Escape') close();
    else if (e.key === 'ArrowRight' || e.key === 'j') step(1);
    else if (e.key === 'ArrowLeft' || e.key === 'k') step(-1);
    else if (e.key === '+' || e.key === '=') { zoom = Math.min(8, zoom * 1.5); applyTransform(); }
    else if (e.key === '-') { zoom = Math.max(1, zoom / 1.5); if (zoom === 1) panX = panY = 0; applyTransform(); }
    else if (e.key === '0') { zoom = 1; panX = panY = 0; applyTransform(); }
    return;
  }
  if (e.key === '/' && document.activeElement !== q) { e.preventDefault(); q.focus(); q.select(); }
  else if (e.key === 'Escape' && document.activeElement === q) { q.blur(); }
});

render();
/* deep link: #Figure%201.5 opens that plate on load */
try {
  if (location.hash) {
    const want = decodeURIComponent(location.hash.slice(1));
    const at = view.findIndex(i => D[i].n === want);
    if (at !== -1) open(at);
  }
} catch {}
"""


def build_gallery(records: list[dict], outdir: Path, title: str, pool: "Pool",
                  args, rejects: list[dict] | None = None) -> Path | None:
    try:
        import PIL  # noqa: F401
    except ImportError:
        if not args.quiet:
            print("  (gallery skipped, pip install pillow)")
        return None

    jobs = [(i, str(outdir / r["file"]), args.thumb_width, args.thumb_quality)
            for i, r in enumerate(records)]
    thumbs: dict[int, str] = {}
    for idx, b64, _tw, _th in pool.run(_w_thumb, jobs, "thumbs", args.quiet):
        if b64:
            thumbs[idx] = b64

    data = []
    for i, r in enumerate(records):
        if i not in thumbs:
            continue
        head = re.split(r"[.\-]", r["number"])[0]
        data.append({
            "n": r["label"], "c": r.get("desc") or r["caption"], "f": r["file"],
            "p": r["page"], "w": r["px"][0], "h": r["px"][1], "k": r["kind"],
            "ch": head, "o": i, "t": thumbs[i],
        })
    if not data:
        return None

    chapters = sorted({d["ch"] for d in data},
                      key=lambda c: (1, c) if not c.isdigit() else (0, int(c)))
    chap_opts = "".join(f'<option value="{_html.escape(c)}">'
                        f'{"Appendix " + c if not c.isdigit() else "Chapter " + c}</option>'
                        for c in chapters)
    kinds = {d["k"] for d in data}
    kind_seg = ('<div class="seg" id="kindseg" role="group" aria-label="Kind">'
                '<button data-v="all" aria-pressed="true">All</button>'
                '<button data-v="fig" aria-pressed="false">Figures</button>'
                '<button data-v="tbl" aria-pressed="false">Tables</button></div>'
                ) if len(kinds) > 1 else ""

    rejects = rejects or []
    skip_btn = (f'<button class="ghost" id="skipbtn" aria-expanded="false">'
                f'{len(rejects)} skipped</button>') if rejects else ""
    skip_rows = "".join(
        f"<tr><td>{_html.escape(str(r['label']))}</td><td>p{r['page']}</td>"
        f"<td>{_html.escape(r['reason'])}</td></tr>" for r in rejects[:400])
    skip_panel = (f'<div id="skip"><div class="skipbox"><h2>Skipped detections '
                  f'({len(rejects)})</h2><table>{skip_rows}</table></div></div>'
                  ) if rejects else ""

    payload = json.dumps(data, separators=(",", ":"), ensure_ascii=False)
    payload = payload.replace("</", "<\\/")   # cannot terminate the script early

    doc = (
        '<meta charset="utf-8">\n'
        f"<title>{_html.escape(title)}</title>\n"
        '<meta name="viewport" content="width=device-width,initial-scale=1">\n'
        '<meta name="color-scheme" content="light dark">\n'
        '<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns=%27http://www.w3.org/2000/svg%27 viewBox=%270 0 16 16%27%3E%3Crect width=%2716%27 height=%2716%27 rx=%273%27 fill=%27%23E8B23C%27/%3E%3Crect x=%273%27 y=%274%27 width=%2710%27 height=%277%27 fill=%27%23151922%27/%3E%3C/svg%3E">\n'
        f"<style>{GALLERY_CSS}</style>\n"
        '<header><div class="hwrap">'
        f'<div class="titlerow"><h1>{_html.escape(title)}</h1>'
        f'<span class="plates">{len(data)} plates</span></div>'
        '<div class="sub">Extracted by deterministic vector geometry · '
        'filenames are the captions from the document</div>'
        '<div class="tools">'
        '<div class="field"><svg viewBox="0 0 24 24"><circle cx="11" cy="11" r="7"/>'
        '<path d="M20 20l-4-4"/></svg>'
        '<input id="q" type="search" placeholder="Search captions..." autocomplete="off" '
        'aria-label="Search captions"><button id="qclear" aria-label="Clear search">×</button></div>'
        f"{kind_seg}"
        f'<select id="chap" aria-label="Chapter"><option value="all">All chapters</option>{chap_opts}</select>'
        '<select id="sort" aria-label="Sort order"><option value="number">By number</option>'
        '<option value="page">By page</option><option value="size">By size</option></select>'
        '<div class="seg" id="densseg" role="group" aria-label="Density">'
        '<button data-v="s" aria-pressed="false">S</button>'
        '<button data-v="m" aria-pressed="true">M</button>'
        '<button data-v="l" aria-pressed="false">L</button></div>'
        '<span class="spacer"></span>'
        f"{skip_btn}"
        '<button class="ghost" id="theme" aria-label="Toggle colour theme">Auto</button>'
        '<span id="count"></span>'
        '</div></div></header>\n'
        f"{skip_panel}"
        '<p class="hint"><kbd>/</kbd> search · <kbd>←</kbd><kbd>→</kbd> browse · '
        '<kbd>+</kbd><kbd>−</kbd> zoom · <kbd>Esc</kbd> close</p>\n'
        '<main id="grid"></main>\n'
        '<div id="empty"><b>Nothing matches that search.</b>Try a different word, '
        'or clear the filters.</div>\n'
        '<div id="lb" role="dialog" aria-modal="true" aria-label="Figure viewer">'
        '<div id="stage"><img id="lbimg" alt="">'
        '<button class="nav" id="prev" aria-label="Previous figure">‹</button>'
        '<button class="nav" id="next" aria-label="Next figure">›</button>'
        '<button id="lbclose" aria-label="Close viewer">×</button></div>'
        '<div id="lbbar"><span class="who" id="lbwho"></span>'
        '<p id="lbcap"></p><div class="lbtools">'
        '<button id="zout" aria-label="Zoom out">−</button>'
        '<button id="zfit">Fit</button>'
        '<button id="zin" aria-label="Zoom in">+</button>'
        '<button id="copy">Copy filename</button></div>'
        '<span id="lbmeta"></span></div></div>\n'
        '<noscript><p class="hint">This gallery needs JavaScript to decode its '
        'embedded thumbnails. The full-resolution PNGs sit next to this file.</p></noscript>\n'
        f'<script type="application/json" id="data">{payload}</script>\n'
        f"<script>{GALLERY_JS}</script>"
    )

    out = outdir / "gallery.html"
    out.write_text(doc, encoding="utf-8")
    return out


# -------------------------------------------------------------------- cli --
def collect_pdfs(inputs) -> list[Path]:
    found = []
    for raw in inputs:
        p = Path(raw).expanduser()
        if p.is_dir():
            found += sorted(p.glob("*.pdf"))
        elif p.exists():
            found.append(p)
        else:
            found += sorted(Path().glob(raw))
    return [p for p in found if p.suffix.lower() == ".pdf"]


def main() -> int:
    ap = argparse.ArgumentParser(
        description="Extract figures from born-digital PDFs; filenames are the captions.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="examples:\n"
               "  %(prog)s book.pdf\n"
               "  %(prog)s *.pdf -o figures --dpi 600\n"
               "  %(prog)s papers/ --include-tables\n"
               "  %(prog)s book.pdf --pages 10 60 --no-gallery -j 4\n")
    ap.add_argument("pdfs", nargs="+", metavar="PDF", help="PDF files, globs, or a directory")
    ap.add_argument("-o", "--output", default=None, metavar="DIR",
                    help="output dir (default: <pdfname>-figures next to the PDF)")
    ap.add_argument("--dpi", type=int, default=400, help="render DPI (default 400)")
    ap.add_argument("-j", "--jobs", type=int, default=default_jobs(),
                    help=f"worker processes (default {default_jobs()}; 1 = serial)")
    ap.add_argument("--include-tables", action="store_true",
                    help="also extract Table/Listing/Algorithm captions")
    ap.add_argument("--pages", nargs=2, type=int, metavar=("FIRST", "LAST"),
                    help="1-based inclusive page range")
    ap.add_argument("--no-gallery", action="store_true", help="skip gallery.html")
    ap.add_argument("--thumb-width", type=int, default=500, help="gallery thumb width (default 500)")
    ap.add_argument("--thumb-quality", type=int, default=72, help="gallery WebP quality (default 72)")
    ap.add_argument("-q", "--quiet", action="store_true")
    args = ap.parse_args()

    pdfs = collect_pdfs(args.pdfs)
    if not pdfs:
        print("no PDFs matched", file=sys.stderr)
        return 1

    grand = grand_skip = 0
    wall = time.perf_counter()
    for pdf in pdfs:
        outdir = Path(args.output).expanduser() if args.output \
            else pdf.parent / f"{pdf.stem}-figures"
        outdir.mkdir(parents=True, exist_ok=True)
        if not args.quiet:
            print(f"\n{pdf.name}")

        try:
            res = extract_pdf(pdf, outdir, args)
        except Exception as exc:
            print(f"  !! {type(exc).__name__}: {exc}", file=sys.stderr)
            continue
        recs = res["figures"]

        (outdir / "manifest.json").write_text(json.dumps({
            "pdf": str(pdf), "pages": res["pages"], "dpi": args.dpi,
            "calibration": res["calibration"], "timing": res["timing"],
            "diagnosis": res["diagnosis"],
            "figures": recs, "rejected": res["rejected"],
        }, indent=2), encoding="utf-8")

        if res["diagnosis"]:
            print(f"  note: {res['diagnosis']}", file=sys.stderr)

        if not args.quiet:
            for r in recs:
                print(f"    {r['label']:<12} p{r['page']:<4} "
                      f"{r['px'][0]:>5}x{r['px'][1]:<5} {r['file']}")
            t = res["timing"]
            print(f"  {len(recs)} figures, {len(res['rejected'])} skipped -> {outdir}")
            print(f"  {t['total']}s  (calibrate {t['calibrate']} · analyse {t['analyse']} · "
                  f"render {t['render']} · gallery {t['gallery']}) on {args.jobs} workers")
            if res["gallery"]:
                print(f"  gallery -> {res['gallery']}")

        grand += len(recs)
        grand_skip += len(res["rejected"])

    if not args.quiet and len(pdfs) > 1:
        print(f"\ntotal: {grand} figures ({grand_skip} skipped) from {len(pdfs)} PDFs "
              f"in {time.perf_counter() - wall:.1f}s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
