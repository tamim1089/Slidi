#!/usr/bin/env python3
"""slidi_trim.py: crop the dead margin off a figure so its lettering is bigger.

A figure fails the legibility floor when its own text, scaled down to fit the
slot, drops below half the slide's body size. The ratio that decides this is
glyph height over image width, so anything that reduces width without losing
content raises it. Published figures are usually exported with generous white
margins; removing them is free legibility.

This is a crop, not a redraw. Nothing inside the ink bounding box is touched.
"""
from __future__ import annotations

import sys
from pathlib import Path

import cv2
import numpy as np


def ink_box(img: np.ndarray, thresh: int = 245) -> tuple[int, int, int, int]:
    """Bounding box of everything that is not background, in x, y, w, h."""
    grey = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY) if img.ndim == 3 else img
    mask = (grey < thresh).astype(np.uint8)
    if mask.sum() == 0:
        return 0, 0, img.shape[1], img.shape[0]
    ys, xs = np.where(mask)
    return int(xs.min()), int(ys.min()), int(xs.max() - xs.min() + 1), int(ys.max() - ys.min() + 1)


def trim(path: Path, pad: int = 12, out: Path | None = None) -> tuple[int, int, int, int]:
    img = cv2.imread(str(path), cv2.IMREAD_UNCHANGED)
    if img is None:
        raise SystemExit(f"cannot read {path}")
    if img.ndim == 3 and img.shape[2] == 4:            # flatten alpha onto white
        a = img[:, :, 3:4] / 255.0
        img = (img[:, :, :3] * a + 255 * (1 - a)).astype(np.uint8)
    h0, w0 = img.shape[:2]
    x, y, w, h = ink_box(img)
    x0, y0 = max(0, x - pad), max(0, y - pad)
    x1, y1 = min(w0, x + w + pad), min(h0, y + h + pad)
    cv2.imwrite(str(out or path), img[y0:y1, x0:x1])
    return w0, h0, x1 - x0, y1 - y0


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("-")]
    total = 0
    for a in args:
        for p in sorted(Path().glob(a)) or [Path(a)]:
            w0, h0, w1, h1 = trim(p)
            if (w1, h1) != (w0, h0):
                total += 1
                print(f"{p.name:34s} {w0}x{h0} -> {w1}x{h1}"
                      f"  width -{100 * (w0 - w1) / w0:.0f}%")
    print(f"\n{total} figures trimmed")
