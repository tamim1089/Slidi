#!/usr/bin/env python3
"""slidi_extract.py: phased figure extraction from PDFs.

The caption-anchored extractor in `figurehead` has high recall and no content
check: it finds a caption, takes the region beside it, and writes whatever is
there. When that region is body prose the result is a slab of text with a
figure's filename, and it lands on a slide looking like a mistake.

This adds phases around it.

  Phase 1  CAPTION ANCHOR   run figurehead. High recall, zero precision on
                            content. Unchanged: it is good at what it does.

  Phase 2  VECTOR REGIONS   find drawing-dense areas directly from the PDF's
                            own operators, independent of any caption. Catches
                            figures whose captions were missed or absent.

  Phase 3  CONTENT GATE     classify every candidate with figure_metrics and
                            drop the prose slabs.

  Phase 4  DEDUPE           two phases can find the same figure; keep one.

  Phase 5  LEGIBILITY       measure lettering height and record the widest the
                            figure may be drawn while staying readable.

No model anywhere. Phase 2 reads PDF drawing operators; phase 3 is arithmetic
over pixels.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from figure_metrics import content_score, glyph_stats  # noqa: E402

try:
    import pymupdf as fitz
except ImportError:  # older installs
    import fitz

FIGUREHEAD = os.environ.get(
    "FIGUREHEAD", "/home/hex/figurehead/pdf_figure_extractor.py")


# --------------------------------------------------------------------------- #
#  phase 1 · caption anchor
# --------------------------------------------------------------------------- #

def phase_caption(pdf: Path, out: Path, dpi: int, jobs: int,
                  include_tables: bool) -> list[Path]:
    out.mkdir(parents=True, exist_ok=True)
    cmd = [sys.executable, FIGUREHEAD, str(pdf), "-o", str(out),
           "--dpi", str(dpi), "-j", str(jobs), "--no-gallery", "-q"]
    if include_tables:
        cmd.append("--include-tables")
    try:
        subprocess.run(cmd, check=False, capture_output=True, timeout=600)
    except subprocess.TimeoutExpired:
        pass
    return sorted(p for p in out.glob("*.png"))


# --------------------------------------------------------------------------- #
#  phase 2 · vector regions
# --------------------------------------------------------------------------- #

def _cluster_rects(rects, gap: float):
    """Union rectangles that lie within `gap` of each other. O(n^2) but n is
    the number of drawing ops on a page, which is small."""
    boxes = [list(r) for r in rects]
    merged = True
    while merged:
        merged = False
        for i in range(len(boxes)):
            for j in range(i + 1, len(boxes)):
                a, b = boxes[i], boxes[j]
                if (a[0] - gap < b[2] and b[0] - gap < a[2]
                        and a[1] - gap < b[3] and b[1] - gap < a[3]):
                    boxes[i] = [min(a[0], b[0]), min(a[1], b[1]),
                                max(a[2], b[2]), max(a[3], b[3])]
                    boxes.pop(j)
                    merged = True
                    break
            if merged:
                break
    return boxes


def phase_vector(pdf: Path, out: Path, dpi: int,
                 min_area_frac: float = 0.02) -> list[Path]:
    """Find regions the page *draws into*, from the PDF's own operators.

    A caption is not required, which is the point: this catches inline
    schematics, sub-figures and anything whose caption the anchor missed.
    Regions that are mostly text spans are discarded here rather than in
    phase 3, because the page already knows where its text is.
    """
    out.mkdir(parents=True, exist_ok=True)
    found: list[Path] = []
    doc = fitz.open(pdf)
    for pno in range(doc.page_count):
        page = doc[pno]
        pr = page.rect
        page_area = pr.width * pr.height

        rects = []
        for d in page.get_drawings():
            r = d.get("rect")
            if r is None or r.is_empty:
                continue
            if r.width < 4 or r.height < 4:
                continue
            if r.width * r.height > page_area * 0.92:
                continue                      # a page-sized background box
            rects.append((r.x0, r.y0, r.x1, r.y1))

        for img in page.get_image_info():
            b = img.get("bbox")
            if b:
                r = fitz.Rect(b)
                if r.width > 12 and r.height > 12:
                    rects.append((r.x0, r.y0, r.x1, r.y1))

        if not rects:
            continue

        # merge with a gap of about one text line so the parts of one figure
        # join and two separate figures do not
        for box in _cluster_rects(rects, gap=14.0):
            r = fitz.Rect(*box)
            if r.width * r.height < page_area * min_area_frac:
                continue
            if r.width < 60 or r.height < 40:
                continue

            # how much of this region is text the page already knows about?
            text_area = 0.0
            for blk in page.get_text("dict")["blocks"]:
                if blk.get("type") != 0:
                    continue
                br = fitz.Rect(blk["bbox"])
                inter = br & r
                if not inter.is_empty:
                    text_area += inter.width * inter.height
            if text_area > r.width * r.height * 0.72:
                continue                      # a paragraph, not a drawing

            pad = 5
            clip = fitz.Rect(max(pr.x0, r.x0 - pad), max(pr.y0, r.y0 - pad),
                             min(pr.x1, r.x1 + pad), min(pr.y1, r.y1 + pad))
            pix = page.get_pixmap(clip=clip, dpi=dpi)
            name = out / f"vec-p{pno+1:03d}-{int(r.x0)}x{int(r.y0)}.png"
            pix.save(str(name))
            found.append(name)
    doc.close()
    return found


# --------------------------------------------------------------------------- #
#  phase 3 · content gate    phase 4 · dedupe    phase 5 · legibility
# --------------------------------------------------------------------------- #

def _phash(path: Path, size: int = 12) -> str:
    """Tiny perceptual hash, for spotting the same figure found twice."""
    im = cv2.imread(str(path), cv2.IMREAD_GRAYSCALE)
    if im is None:
        return ""
    small = cv2.resize(im, (size, size), interpolation=cv2.INTER_AREA)
    bits = (small > small.mean()).flatten()
    return "".join("1" if b else "0" for b in bits)


def _hamming(a: str, b: str) -> int:
    if not a or not b or len(a) != len(b):
        return 10 ** 6
    return sum(1 for x, y in zip(a, b) if x != y)


def gate_and_dedupe(cands: list[Path], keep_review: bool,
                    slide_body_px: float, display_w_px: float) -> dict:
    kept, dropped, seen = [], [], []
    for p in sorted(cands, key=lambda q: (-q.stat().st_size, q.name)):
        try:
            cs = content_score(str(p))
        except Exception as e:
            dropped.append({"file": p.name, "why": f"unreadable: {e}"})
            continue

        if cs.action == "reject" or (cs.action == "review" and not keep_review):
            dropped.append({"file": p.name, "why": cs.reason, "kind": cs.kind})
            continue

        h = _phash(p)
        dup = next((k for k in seen if _hamming(h, k[0]) <= 6), None)
        if dup:
            dropped.append({"file": p.name, "why": f"duplicate of {dup[1]}"})
            continue
        seen.append((h, p.name))

        g = glyph_stats(str(p))
        native_w = cv2.imread(str(p), cv2.IMREAD_GRAYSCALE).shape[1]
        maxw = (round(native_w * (slide_body_px * 0.5) / g.median_h, 1)
                if g.median_h > 0 and g.confidence >= 0.15 else None)
        kept.append({
            "file": p.name, "kind": cs.kind, "action": cs.action,
            "glyph_px": g.median_h, "glyph_conf": g.confidence,
            "min_display_width_px": maxw,
            "legible_at_default": (maxw is None or maxw <= display_w_px),
            "features": cs.feats,
        })
    return {"kept": kept, "dropped": dropped}


# --------------------------------------------------------------------------- #

def extract(pdf: Path, out: Path, dpi: int, jobs: int, include_tables: bool,
            keep_review: bool, slide_body_px: float, display_w_px: float,
            vector: bool = True) -> dict:
    out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as td:
        t1, t2 = Path(td) / "cap", Path(td) / "vec"
        c1 = phase_caption(pdf, t1, dpi, jobs, include_tables)
        c2 = phase_vector(pdf, t2, dpi) if vector else []
        report = gate_and_dedupe(c1 + c2, keep_review, slide_body_px, display_w_px)
        for k in report["kept"]:
            src = (t1 / k["file"]) if (t1 / k["file"]).exists() else (t2 / k["file"])
            shutil.copy2(src, out / k["file"])
    report["source"] = str(pdf)
    report["phase_counts"] = {"caption": len(c1), "vector": len(c2),
                              "kept": len(report["kept"]),
                              "dropped": len(report["dropped"])}
    return report


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pdf", nargs="+")
    ap.add_argument("-o", "--output", default="figs")
    ap.add_argument("--dpi", type=int, default=300)
    ap.add_argument("-j", "--jobs", type=int, default=6)
    ap.add_argument("--include-tables", action="store_true", default=True)
    ap.add_argument("--no-vector", action="store_true",
                    help="skip phase 2 (caption anchor only)")
    ap.add_argument("--drop-review", action="store_true",
                    help="also discard text-heavy figures flagged for review")
    ap.add_argument("--slide-body-px", type=float, default=17.0,
                    help="largest body font on the slide, excluding the title")
    ap.add_argument("--display-width-px", type=float, default=480.0,
                    help="width the figure will occupy on the slide")
    ap.add_argument("--report", default=None)
    a = ap.parse_args()

    out = Path(a.output)
    allrep = []
    for p in a.pdf:
        rep = extract(Path(p), out, a.dpi, a.jobs, a.include_tables,
                      not a.drop_review, a.slide_body_px, a.display_width_px,
                      vector=not a.no_vector)
        pc = rep["phase_counts"]
        print(f"{Path(p).name}: caption {pc['caption']}  vector {pc['vector']}"
              f"  -> kept {pc['kept']}  dropped {pc['dropped']}")
        for d in rep["dropped"][:6]:
            print(f"    drop {d['file'][:56]}  {d['why'][:48]}")
        allrep.append(rep)

    if a.report:
        Path(a.report).write_text(json.dumps(allrep, indent=2))
        print(f"report -> {a.report}")


if __name__ == "__main__":
    main()
