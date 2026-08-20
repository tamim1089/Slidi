#!/usr/bin/env python3
"""slidi_legibility.py: refuse figures whose lettering is smaller than the slide's.

The rule
--------
Text inside a figure must render at least `--ratio` (default 0.5) of the slide's
largest *body* font, measured after the figure has been scaled onto the canvas.
The title is excluded: it is always the largest thing on a slide and including
it would make the rule trivially strict.

Why it matters
--------------
An extraction is typically 1000-2000 px wide and its lettering is 15-25 px in
that raster. On a slide the image is drawn at perhaps 480 px, so the lettering
lands at 6-9 px, which nobody past the second row can read. Nothing in a build
pipeline notices, because the image is present and the layout is valid.

How the numbers are obtained
----------------------------
  slide body size   parsed from the stylesheet, plus any inline font-size on
                    the slide, with h1/title rules discarded
  display width     the effective CSS width of the image on that slide, taken
                    from the figure's max-width rule and the layout column
  figure lettering  measured from the pixels by figure_metrics.glyph_stats

Output names, for each failure, the smallest width at which that figure clears
the floor, so the fix is mechanical: widen it to at least that, or crop it.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from figure_metrics import glyph_stats, load_gray  # noqa: E402


# --------------------------------------------------------------------------- #
#  stylesheet
# --------------------------------------------------------------------------- #

TITLE_SELECTORS = ("h1", "h2", "title", ".title-slide")


def css_font_sizes(css: str) -> dict[str, float]:
    """Map selector -> font-size in px, discarding title rules.

    Deliberately simple: this reads a hand-written deck stylesheet, not
    arbitrary CSS, and a full parser would add a dependency for no gain.
    """
    sizes: dict[str, float] = {}
    for m in re.finditer(r"([^{}]+)\{([^{}]*)\}", css):
        sel, body = m.group(1).strip(), m.group(2)
        fs = re.search(r"font-size:\s*([0-9.]+)px", body)
        if not fs:
            continue
        if any(t in sel for t in TITLE_SELECTORS):
            continue
        sizes[sel] = float(fs.group(1))
    return sizes


def body_floor(css: str, default: float = 17.0) -> float:
    """The largest non-title font the deck sets. That is what a figure competes
    against, because it is the biggest thing the audience reads as text."""
    sizes = css_font_sizes(css)
    # ignore anything tiny: captions and reference strips are not the yardstick
    real = [v for v in sizes.values() if v >= 12.0]
    return max(real) if real else default


def figure_widths(css: str, canvas_w: float, pad: float) -> dict[str, float]:
    """Effective display width in px for each figure class."""
    content = canvas_w - 2 * pad
    out = {"default": content * 0.58}
    for sel, frac in (("fig-row figure", None), (".wide figure", 0.66),
                      (".half figure", 0.50)):
        m = re.search(re.escape(sel) + r"[^{}]*\{[^{}]*max-width:\s*([0-9.]+)%",
                      css)
        if m:
            out[sel] = content * float(m.group(1)) / 100.0
        elif frac:
            out[sel] = content * frac
    m = re.search(r"\.fig-full img[^{}]*\{[^{}]*max-width:\s*([0-9.]+)%", css)
    out["fig-full"] = content * (float(m.group(1)) / 100.0 if m else 0.94)
    return out


# --------------------------------------------------------------------------- #
#  deck
# --------------------------------------------------------------------------- #

def slides_of(text: str) -> list[str]:
    lines = text.split("\n")
    fenced, incode = set(), False
    for i, l in enumerate(lines):
        if l.startswith("```"):
            incode = not incode
        if incode:
            fenced.add(i)
    seps = [i for i, l in enumerate(lines) if l.strip() == "---" and i not in fenced]
    fm = set()
    for a, b in zip(seps, seps[1:]):
        inner = [l for l in lines[a + 1:b] if l.strip()]
        if inner and all(re.match(r"^[\w-]+\s*:", l) or l.startswith(" ")
                         for l in inner):
            fm.add(a)
            fm.add(b)
    cuts = [i for i in seps if i not in fm]
    chunks, prev = [], 0
    for c in cuts:
        chunks.append("\n".join(lines[prev:c]))
        prev = c + 1
    chunks.append("\n".join(lines[prev:]))
    return [c for c in chunks if c.strip()]


def slide_body_px(slide: str, deck_floor: float) -> float:
    """Largest body font on this slide: the deck floor, raised by any inline
    font-size the slide sets outside its heading."""
    inline = [float(x) for x in re.findall(r"font-size:\s*([0-9.]+)px", slide)]
    body = [v for v in inline if 12.0 <= v <= 40.0]
    return max([deck_floor] + body)


def audit(deck_dir: Path, canvas_w: float, pad: float, ratio: float) -> dict:
    css_paths = list((deck_dir / "styles").glob("*.css"))
    css = "\n".join(p.read_text(encoding="utf-8") for p in css_paths)
    floor = body_floor(css)
    widths = figure_widths(css, canvas_w, pad)
    pubdir = deck_dir / "public"

    results, n_img = [], 0
    for md in sorted((deck_dir / "modules").glob("*.md")):
        for idx, slide in enumerate(slides_of(md.read_text(encoding="utf-8")), 1):
            body = slide_body_px(slide, floor)
            need = body * ratio
            for m in re.finditer(r'<img[^>]*src="([^"]+)"', slide):
                src = m.group(1)
                path = pubdir / src.lstrip("/")
                if not path.exists():
                    results.append({"slide": f"{md.name}#{idx}", "src": src,
                                    "status": "missing"})
                    continue
                n_img += 1
                if "fig-full" in slide:
                    w = widths["fig-full"]
                elif ".wide" in slide or "wide " in slide:
                    w = widths.get(".wide figure", widths["default"])
                else:
                    w = widths.get("fig-row figure", widths["default"])

                g = glyph_stats(str(path))
                native = load_gray(str(path)).shape[1]
                eff = g.median_h * (w / native) if native else 0.0
                ok = (g.confidence < 0.15) or (eff >= need)
                results.append({
                    "slide": f"{md.name}#{idx}", "src": src,
                    "status": "pass" if ok else "FAIL",
                    "slide_body_px": round(body, 1),
                    "required_px": round(need, 2),
                    "effective_px": round(eff, 2),
                    "native_glyph_px": g.median_h,
                    "confidence": g.confidence,
                    "display_w_px": round(w, 1),
                    "min_width_for_pass": (round(native * need / g.median_h, 1)
                                           if g.median_h > 0 else None),
                })

    fails = [r for r in results if r["status"] == "FAIL"]
    return {"deck_body_px": floor, "ratio": ratio, "images": n_img,
            "failures": len(fails), "results": results}


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("deck", help="the Slidev project directory")
    ap.add_argument("--canvas-width", type=float, default=980.0)
    ap.add_argument("--padding", type=float, default=42.0)
    ap.add_argument("--ratio", type=float, default=0.5)
    ap.add_argument("--json", default=None)
    ap.add_argument("-v", "--verbose", action="store_true")
    a = ap.parse_args()

    rep = audit(Path(a.deck), a.canvas_width, a.padding, a.ratio)
    print(f"deck body font: {rep['deck_body_px']}px   "
          f"floor at ratio {a.ratio}: {rep['deck_body_px']*a.ratio:.1f}px")
    print(f"images checked: {rep['images']}   failures: {rep['failures']}\n")

    for r in rep["results"]:
        if r["status"] == "pass" and not a.verbose:
            continue
        if r["status"] == "missing":
            print(f"  MISSING  {r['slide']:26} {r['src']}")
            continue
        tag = "FAIL" if r["status"] == "FAIL" else "ok  "
        print(f"  {tag}  {r['slide']:26} {Path(r['src']).name[:34]:34} "
              f"{r['effective_px']:5.1f}px vs {r['required_px']:5.1f}px needed"
              + (f"   -> needs width >= {r['min_width_for_pass']}px"
                 if r["status"] == "FAIL" and r["min_width_for_pass"] else ""))

    if a.json:
        Path(a.json).write_text(json.dumps(rep, indent=2))
        print(f"\nreport -> {a.json}")
    return 1 if rep["failures"] else 0


if __name__ == "__main__":
    sys.exit(main())
