#!/usr/bin/env python3
"""Pull every figure out of a source, with its box and its caption.

This stage runs for real today. It opens a pdf with PyMuPDF and lifts three kinds of
figure, keeping the naming already used across the ledger:

    fig-NNN-<caption-slug>.png   a raster picture placed on the page
    vec-pNNN-WxH.png             a cluster of vector drawing, rendered to a bitmap
    tbl-NNN-<slug>.png           a table found on the page, rendered to a bitmap

For each one it records the page, the bounding box in points, the pixel size, and the
caption text found next to it. Then it drops page furniture with plain rules, so a logo,
a header, a rule line, or a page number does not reach the index:

    too small          a side below a floor, or an area below a floor fraction
    a thin strip       an aspect ratio past a ceiling, which catches rules and lines
    repeated           the same box in the same spot on many pages, which is a header,
                       a footer, a watermark, or a logo, not a figure

What still needs a model or a tool: nothing here. The captions come from the pdf text,
the boxes from the layout, the pixels from a render. The description of each figure is a
separate stage, describe.py, which calls the vision model.

Usage:
    python3 extract.py SOURCE.pdf [OUT_DIR]     extract and save pngs, print a summary
    python3 extract.py --dry SOURCE.pdf         list what would be extracted, save nothing
"""
from __future__ import annotations

import hashlib
import math
import os
import re
import sys
from dataclasses import dataclass

from schema import FigureRecord, figure_id, slugify

try:
    import pymupdf  # PyMuPDF 1.24+
except ImportError:  # pragma: no cover - import guard
    import fitz as pymupdf  # older name


@dataclass
class Config:
    """The furniture rules, all in one place so a caller can tune them per corpus."""
    render_zoom: float = 2.0        # render vector and table regions at 2x for crispness
    min_side_pt: float = 24.0       # a figure box shorter than this on a side is dropped
    min_raster_area_frac: float = 0.004   # a raster smaller than this fraction of the page
    min_vector_area_frac: float = 0.02    # a vector cluster smaller than this is likely glyphs
    max_aspect: float = 25.0        # wider or taller than this is a rule or a strip
    repeat_page_frac: float = 0.4   # a box on this fraction of pages is furniture
    repeat_page_floor: int = 3      # and it must recur on at least this many pages
    caption_gap_pt: float = 60.0    # how far below or above to look for a caption
    max_full_page_frac: float = 0.95      # a raster covering nearly the whole page


CAPTION_RX = re.compile(r"^\s*(fig(?:ure)?\.?|table|tbl\.?|scheme|chart)\b", re.IGNORECASE)


def _page_area(page) -> float:
    r = page.rect
    return max(1.0, r.width * r.height)


def _aspect(w: float, h: float) -> float:
    w = max(w, 1e-6)
    h = max(h, 1e-6)
    return max(w / h, h / w)


def _box_signature(rect) -> tuple:
    """A coarse fingerprint of a box position and size, for repeat detection. Rounded to
    10 points so a header that shifts a hair between pages still matches itself."""
    return (round(rect.x0 / 10), round(rect.y0 / 10),
            round(rect.width / 10), round(rect.height / 10))


def _blocks(page) -> list:
    """Text blocks as (x0, y0, x1, y1, text). Used only to find captions."""
    out = []
    for b in page.get_text("blocks"):
        if len(b) >= 5 and isinstance(b[4], str) and b[4].strip():
            out.append((b[0], b[1], b[2], b[3], b[4].strip()))
    return out


def _caption_for(blocks: list, rect) -> str:
    """Find a caption near a figure box. A block just below the box wins, then just above.
    A block that starts with Figure or Table is preferred, so a real caption beats stray
    body text. Returns a single cleaned line, or an empty string."""
    below, above = [], []
    for (x0, y0, x1, y1, text) in blocks:
        overlaps_x = not (x1 < rect.x0 - 5 or x0 > rect.x1 + 5)
        if not overlaps_x:
            continue
        if rect.y1 <= y0 <= rect.y1 + Config.caption_gap_pt:
            below.append((y0, text))
        elif rect.y0 - Config.caption_gap_pt <= y1 <= rect.y0:
            above.append((-y1, text))
    for pool in (below, above):
        pool.sort()
        for _, text in pool:
            if CAPTION_RX.match(text):
                return _clean_caption(text)
    # No labelled caption. Fall back to the nearest block below, if any.
    if below:
        below.sort()
        return _clean_caption(below[0][1])
    return ""


def _clean_caption(text: str) -> str:
    text = re.sub(r"\s+", " ", text).strip()
    return text[:300]


def _save_pixmap(pix, path: str) -> tuple:
    """Save a pixmap as png, converting away from CMYK or alpha first. Returns w, h."""
    if pix.colorspace and pix.n - pix.alpha >= 4:
        pix = pymupdf.Pixmap(pymupdf.csRGB, pix)
    if pix.alpha:
        pix = pymupdf.Pixmap(pix, 0)  # drop alpha so the png is flat rgb
    pix.save(path)
    return pix.width, pix.height


def _raster_rects(page, xref) -> list:
    try:
        return list(page.get_image_rects(xref, transform=False))
    except TypeError:
        return list(page.get_image_rects(xref))
    except Exception:
        return []


def extract_pdf(
    pdf_path: str,
    out_dir: str,
    *,
    source_sha256: str = "",
    source_url: str = "",
    source_title: str | None = None,
    config: Config | None = None,
    save: bool = True,
) -> list:
    """Extract every figure from one pdf. Returns a list of FigureRecord. With save off,
    the records are built and filtered but no png is written, which is the dry run."""
    cfg = config or Config()
    if not source_sha256:
        source_sha256 = _sha256_file(pdf_path)
    if save:
        os.makedirs(out_dir, exist_ok=True)

    doc = pymupdf.open(pdf_path)
    npages = doc.page_count
    repeat_floor = max(cfg.repeat_page_floor, math.ceil(cfg.repeat_page_frac * npages))

    # First pass over rasters gathers boxes so repeated furniture can be found before any
    # save. Vectors and tables are gathered too, though they repeat less often.
    raw: list = []            # (kind, page_index, rect, xref_or_None, caption)
    sig_pages: dict = {}      # box signature -> set of pages it appears on

    for pno in range(npages):
        page = doc[pno]
        blocks = _blocks(page)

        seen_rects: list = []
        for img in page.get_images(full=True):
            xref = img[0]
            for rect in _raster_rects(page, xref):
                if rect.is_empty or rect.width <= 0 or rect.height <= 0:
                    continue
                # Skip a near-duplicate placement of the same xref on this page.
                if any(_close(rect, r) for r in seen_rects):
                    continue
                seen_rects.append(rect)
                caption = _caption_for(blocks, rect)
                raw.append(("raster", pno, rect, xref, caption))
                sig = _box_signature(rect)
                sig_pages.setdefault(sig, set()).add(pno)

        # Tables first, so a vector cluster that is really a table is dropped, not doubled.
        table_rects = _table_rects(page)
        for rect in table_rects:
            caption = _caption_for(blocks, rect)
            raw.append(("table", pno, rect, None, caption))

        for rect in _cluster_rects(page):
            # A table is drawn with vector strokes, so cluster_drawings finds it too. If a
            # cluster sits on a detected table, keep the table and drop the cluster.
            if any(_overlap_frac(rect, tr) > 0.6 for tr in table_rects):
                continue
            caption = _caption_for(blocks, rect)
            raw.append(("vector", pno, rect, None, caption))
            sig_pages.setdefault(_box_signature(rect), set()).add(pno)

    records: list = []
    counters = {"raster": 0, "vector": 0, "table": 0}
    used_names: set = set()
    for kind, pno, rect, xref, caption in raw:
        page = doc[pno]
        parea = _page_area(page)
        area_frac = (rect.width * rect.height) / parea

        if not _keep(kind, rect, area_frac, sig_pages, repeat_floor, cfg):
            continue

        counters[kind] += 1
        idx = counters[kind]
        if kind == "raster":
            fname = f"fig-{idx:03d}-{slugify(caption) or f'p{pno + 1:03d}'}.png"
        elif kind == "vector":
            w_pt, h_pt = int(rect.width), int(rect.height)
            fname = f"vec-p{pno + 1:03d}-{w_pt}x{h_pt}.png"
        else:
            fname = f"tbl-{idx:03d}-{slugify(caption) or f'p{pno + 1:03d}'}.png"

        fname = _unique(fname, used_names)
        path = os.path.join(out_dir, fname)
        w_px, h_px = int(rect.width), int(rect.height)
        if save:
            try:
                if kind == "raster" and xref is not None:
                    pix = pymupdf.Pixmap(doc, xref)
                    w_px, h_px = _save_pixmap(pix, path)
                else:
                    mat = pymupdf.Matrix(cfg.render_zoom, cfg.render_zoom)
                    pix = page.get_pixmap(matrix=mat, clip=rect)
                    w_px, h_px = _save_pixmap(pix, path)
            except Exception as exc:  # a broken image should not sink the whole source
                sys.stderr.write(f"skip {fname}: {exc}\n")
                counters[kind] -= 1
                continue

        records.append(FigureRecord(
            fig_id=figure_id(source_sha256, fname),
            source_sha256=source_sha256,
            source_url=source_url,
            source_title=source_title,
            figure_file=fname,
            path=path,
            kind=kind,
            page=pno + 1,
            bbox=[round(rect.x0, 1), round(rect.y0, 1), round(rect.x1, 1), round(rect.y1, 1)],
            width=w_px,
            height=h_px,
            caption=caption,
        ))

    doc.close()
    return records


def _keep(kind, rect, area_frac, sig_pages, repeat_floor, cfg: Config) -> bool:
    """The furniture gate. True keeps the figure, False drops it."""
    if rect.width < cfg.min_side_pt or rect.height < cfg.min_side_pt:
        return False
    if _aspect(rect.width, rect.height) > cfg.max_aspect:
        return False
    if kind == "raster":
        if area_frac < cfg.min_raster_area_frac:
            return False
        if area_frac > cfg.max_full_page_frac:
            # A near full page raster is a scan or a background, keep only if it stands
            # alone rather than repeating as a watermark.
            if len(sig_pages.get(_box_signature(rect), set())) >= repeat_floor:
                return False
    if kind == "vector" and area_frac < cfg.min_vector_area_frac:
        return False
    # Repeated in the same spot on many pages is furniture, whatever the kind.
    if len(sig_pages.get(_box_signature(rect), set())) >= repeat_floor:
        return False
    return True


def _cluster_rects(page) -> list:
    """Vector drawing grouped into regions. cluster_drawings groups nearby paths, so a
    diagram made of many strokes comes back as one box, not a hundred."""
    try:
        clusters = page.cluster_drawings()
    except Exception:
        return []
    out = []
    for c in clusters:
        rect = c if hasattr(c, "width") else pymupdf.Rect(c)
        if rect.width > 0 and rect.height > 0:
            out.append(rect)
    return out


def _table_rects(page) -> list:
    """Tables the layout finder detects, as boxes."""
    try:
        finder = page.find_tables()
    except Exception:
        return []
    out = []
    for t in getattr(finder, "tables", []):
        try:
            rect = pymupdf.Rect(t.bbox)
        except Exception:
            continue
        if rect.width > 0 and rect.height > 0:
            out.append(rect)
    return out


def _close(a, b, tol: float = 3.0) -> bool:
    return (abs(a.x0 - b.x0) < tol and abs(a.y0 - b.y0) < tol
            and abs(a.x1 - b.x1) < tol and abs(a.y1 - b.y1) < tol)


def _overlap_frac(a, b) -> float:
    """Fraction of the smaller box that the two boxes share. High when one sits on the
    other, so a vector cluster lying on a table scores near one."""
    ix0, iy0 = max(a.x0, b.x0), max(a.y0, b.y0)
    ix1, iy1 = min(a.x1, b.x1), min(a.y1, b.y1)
    iw, ih = max(0.0, ix1 - ix0), max(0.0, iy1 - iy0)
    inter = iw * ih
    if inter <= 0:
        return 0.0
    smaller = min(a.width * a.height, b.width * b.height)
    return inter / max(smaller, 1e-6)


def _unique(name: str, used: set) -> str:
    """Keep every figure filename distinct within one source. Two vector clusters on the
    same page can share a page number and a size, which would collide, so a suffix is added
    to the later one. The fig_id is built from this name, so uniqueness here keeps the index
    from collapsing two real figures into one."""
    if name not in used:
        used.add(name)
        return name
    stem, ext = os.path.splitext(name)
    n = 2
    while f"{stem}-{n}{ext}" in used:
        n += 1
    out = f"{stem}-{n}{ext}"
    used.add(out)
    return out


def _sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _summary(records: list) -> str:
    by_kind: dict = {}
    for r in records:
        by_kind[r.kind] = by_kind.get(r.kind, 0) + 1
    return ", ".join(f"{v} {k}" for k, v in sorted(by_kind.items())) or "nothing"


def main(argv: list) -> int:
    dry = False
    if argv and argv[0] == "--dry":
        dry = True
        argv = argv[1:]
    if not argv:
        print(__doc__)
        return 2
    pdf_path = argv[0]
    out_dir = argv[1] if len(argv) > 1 else os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "work", "figures",
        slugify(os.path.basename(pdf_path)) or "source")
    records = extract_pdf(pdf_path, out_dir, source_url=f"file://{os.path.abspath(pdf_path)}",
                          source_title=os.path.basename(pdf_path), save=not dry)
    print(f"{'would extract' if dry else 'extracted'} {len(records)} figures "
          f"({_summary(records)}) from {os.path.basename(pdf_path)}")
    if not dry:
        print(f"saved to {out_dir}")
    for r in records[:12]:
        cap = (r.caption[:60] + "...") if len(r.caption) > 60 else r.caption
        print(f"  p{r.page:>3} {r.kind:<6} {r.width}x{r.height:<5} {r.figure_file}")
        if cap:
            print(f"          caption: {cap}")
    if len(records) > 12:
        print(f"  ... and {len(records) - 12} more")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
