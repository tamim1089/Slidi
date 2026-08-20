#!/usr/bin/env python3
"""slidi.blocks: the content objects a slide is assembled from.

Why this is object-oriented rather than a pile of markdown
---------------------------------------------------------
Collisions on a slide happen because content and geometry are decided in
different places. Markdown says *what* is on the slide; CSS decides *where*; and
nothing checks that the what fits the where. So a figure paints over a table and
the source looks perfectly correct.

Here a Block knows how tall it renders at a given width. A Slot knows how much
room it has and which Block types it will take. A Template is a fixed,
non-overlapping partition of the canvas into Slots. Fitting is therefore an
arithmetic check that runs *before* anything is emitted, and overlap is not
prevented by care, it is impossible by construction: two Slots never share a
pixel, and a Block that does not fit its Slot is a build error with a number
attached.

Every height estimate below is calibrated against the rendered deck, not
guessed. The constants live in `Metrics` so a theme change is one edit.
"""
from __future__ import annotations

import math
import re
from abc import ABC, abstractmethod
from dataclasses import dataclass, field, replace
from pathlib import Path


# --------------------------------------------------------------------------- #
#  theme metrics
# --------------------------------------------------------------------------- #

@dataclass(frozen=True)
class Metrics:
    """Everything the fit calculation needs to know about the theme.

    Measured from the rendered deck: set a value here and the estimates for
    every block type follow.
    """
    canvas_w: int = 980
    canvas_h: int = 552
    # Margins are as tight as a projected slide tolerates. Generous margins
    # read as restraint on a page and as emptiness on a screen, because a
    # screen has no edge the eye can rest against: the room simply sees a
    # smaller slide. 36px on a 980px canvas is a shade under 4%.
    pad_x: int = 36
    pad_y_top: int = 20
    pad_y_bottom: int = 30        # reserves the reference strip

    header_px: int = 24
    header_leading: float = 1.20
    title_px: int = 33            # deck title, only on TITLE
    lede_px: int = 20             # the one sentence under a section header
    body_px: int = 17
    body_leading: float = 1.38
    note_px: int = 16
    table_row_px: int = 22
    table_head_px: int = 20
    code_px: float = 13.5
    code_leading: float = 1.42
    eq_display_px: int = 30       # a one-line display equation, incl. margins
    callout_px: int = 19
    refs_px: int = 13
    gap_px: int = 8

    # characters per pixel of width, for the body face at body_px
    body_char_w: float = 0.50
    note_char_w: float = 0.47

    @property
    def content_w(self) -> int:
        return self.canvas_w - 2 * self.pad_x

    @property
    def content_h(self) -> int:
        return self.canvas_h - self.pad_y_top - self.pad_y_bottom


M = Metrics()


def esc(t) -> str:
    """HTML-escape a cell or label.

    Every block renders *inside* a raw <div>, where the markdown renderer does
    not run. That is why nothing here may emit markdown syntax, and why text
    that could contain <, > or & has to be escaped by hand.
    """
    return (str(t).replace("&", "&amp;")
                  .replace("<", "&lt;").replace(">", "&gt;"))


_MATH = re.compile(r"\$([^$]+)\$")
_CODE = re.compile(r"`([^`]+)`")


def tex(t: str) -> str:
    """Turn every $...$ span into a KaTeX component, and leave the rest alone.

    Slidev only runs KaTeX over markdown text nodes, and every block here
    renders inside a raw <div>, so a dollar span written by an author would
    otherwise print its own dollar signs. Routing all text through this means
    an author can write maths anywhere without knowing any of that.

    Backtick spans get the same treatment for the same reason: markdown does
    not run here, so `git switch` would print its own backticks. It becomes a
    real <code> element instead.

    Callers escape first. Angle brackets are the trap: a placeholder written
    naturally as <branch> is read as the start of a tag and takes the whole
    slide component down with it, and the only symptom is one line in a console
    log during export.
    """
    t = _CODE.sub(lambda mo: f"<code>{mo.group(1)}</code>", t)
    return _MATH.sub(lambda mo: f'<Kt f="{mo.group(1).replace(chr(34), chr(39))}"/>',
                     t)


# --------------------------------------------------------------------------- #
#  blocks
# --------------------------------------------------------------------------- #

class Block(ABC):
    """One piece of slide content that knows its own rendered size."""

    #: how much information the block contributes, in arbitrary units, used by
    #: the density rules in `deck.py`
    weight: float = 1.0
    kind: str = "block"

    @abstractmethod
    def height(self, w: int, m: Metrics = M) -> float:
        """Rendered height in px at width `w`."""

    @abstractmethod
    def render(self) -> str:
        """The markdown or HTML this block emits."""

    def min_width(self, m: Metrics = M) -> int:
        """Narrowest width at which the block is still readable."""
        return 160

    def describe(self) -> str:
        return f"{self.kind}"


# ---- prose ---------------------------------------------------------------- #

@dataclass
class Prose(Block):
    paragraphs: list[str]
    size: str = "body"           # title | lede | body | note
    kind: str = "prose"

    def __post_init__(self):
        if isinstance(self.paragraphs, str):
            self.paragraphs = [self.paragraphs]
        self.weight = 0.7 * len(self.paragraphs)

    _SIZES = {"title": "title_px", "lede": "lede_px",
              "body": "body_px", "note": "note_px"}

    def _px(self, m, size=None):
        return getattr(m, self._SIZES.get(size or self.size, "body_px"))

    def _cw(self, m, size=None):
        return m.note_char_w if (size or self.size) == "note" else m.body_char_w

    def height(self, w: int, m: Metrics = M, size: str | None = None) -> float:
        """Height at `size`, which the *slot* decides when it has an opinion.

        A slot that says it holds a deck title measures the prose at title
        size, so the validator and the stylesheet never disagree about how
        tall a line is.
        """
        px, lead = self._px(m, size), m.body_leading
        cpl = max(12, int(w / (px * self._cw(m, size))))
        total = 0.0
        for p in self.paragraphs:
            text = re.sub(r"<[^>]+>", "", p)
            lines = max(1, math.ceil(len(text) / cpl))
            total += lines * px * lead + m.gap_px * 0.75
        return total

    def min_width(self, m: Metrics = M) -> int:
        # below about 34 characters a column reads as a ransom note
        return int(34 * self._px(m) * self._cw(m))

    def render(self) -> str:
        # Single newlines, never a blank line. A blank line inside a raw HTML
        # block closes the block, after which markdown resumes and swallows
        # whatever follows: indented four spaces, the next <p> becomes a code
        # block and prints its own tags on the slide.
        return "\n".join(f"<p>{tex(esc(p))}</p>" for p in self.paragraphs)

    def describe(self) -> str:
        n = sum(len(re.sub(r"<[^>]+>", "", p)) for p in self.paragraphs)
        return f"prose {len(self.paragraphs)}p / {n} chars"


# ---- figure --------------------------------------------------------------- #

@dataclass
class Figure(Block):
    src: str
    native_w: int = 0
    native_h: int = 0
    glyph_px: float = 0.0        # measured lettering height, 0 if none
    alt: str = ""
    loss: float = 0.0            # fraction of the original area a crop gave up
    crop_of: str = ""            # the uncropped source, when this is a crop
    kind: str = "figure"
    weight: float = 2.0

    @classmethod
    def measure(cls, path: str | Path, src: str | None = None) -> "Figure":
        """Build a Figure from a file, measuring its size and lettering."""
        import cv2
        import sys
        sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
        from figure_metrics import glyph_stats

        p = Path(path)
        im = cv2.imread(str(p), cv2.IMREAD_GRAYSCALE)
        if im is None:
            raise FileNotFoundError(p)
        g = glyph_stats(str(p))
        return cls(src=src or f"/figs/{p.name}",
                   native_w=im.shape[1], native_h=im.shape[0],
                   glyph_px=g.median_h if g.confidence >= 0.15 else 0.0)

    def height(self, w: int, m: Metrics = M) -> float:
        if not self.native_w:
            return 200.0
        return w * self.native_h / self.native_w

    def fitted_width(self, slot_w: int, slot_h: int) -> float:
        """Width the figure actually occupies inside a slot.

        The stylesheet uses `object-fit: contain`, so a figure never overflows
        its box: it scales until the *binding* dimension touches. For a portrait
        figure in a wide short slot that is the height, and the effective width
        is smaller than the slot. Legibility must be judged against this, not
        against the slot width, or a tall figure will be waved through and land
        on the slide unreadable.
        """
        if not self.native_w or not self.native_h:
            return float(slot_w)
        return min(float(slot_w), slot_h * self.native_w / self.native_h)

    def crops(self, m: Metrics = M, steps: int = 6) -> list["Figure"]:
        """This figure, and the tighter versions of it a solver may choose.

        A figure is not a fixed measurement. It is a variable whose domain is
        every crop between "as published" and "the part that carries the
        claim", and the solver is allowed to pick one. Cropping height is the
        lever that matters: a figure that fails is almost always height-bound,
        meaning it is not too small but too tall for the width its own
        lettering needs, and removing dead height buys width for free.

        Each candidate carries `loss`, the fraction of the original area given
        up, so the search can prefer the gentlest crop that works instead of
        the tightest one that fits.
        """
        out = [self]
        if not (self.native_w and self.native_h):
            return out
        for i in range(1, steps + 1):
            f = 1.0 - 0.06 * i                  # 94% down to 64% of the height
            h = int(self.native_h * f)
            if h < 80:
                break
            out.append(replace(self, native_h=h, loss=round(1 - f, 3),
                               crop_of=self.src))
        return out

    def min_width(self, m: Metrics = M, ratio: float = 0.5) -> int:
        """Narrowest width at which the lettering clears the legibility floor.

        This is the rule from `slidi_legibility.py` expressed as a constraint
        the layout must satisfy, rather than a report produced afterwards.
        """
        if self.glyph_px <= 0:
            return 120
        need = m.body_px * ratio
        return int(math.ceil(self.native_w * need / self.glyph_px))

    def render(self) -> str:
        return f'<img src="{self.src}" alt="{self.alt}"/>'

    def describe(self) -> str:
        return (f"figure {self.native_w}x{self.native_h} "
                f"glyph {self.glyph_px:.0f}px min_w {self.min_width()}px")


# ---- table ---------------------------------------------------------------- #

@dataclass
class Table(Block):
    header: list[str]
    rows: list[list[str]]
    kind: str = "table"

    def __post_init__(self):
        self.weight = 0.5 + 0.35 * len(self.rows)

    def height(self, w: int, m: Metrics = M) -> float:
        # a cell that wraps doubles its row; assume the caller kept cells short
        # and charge one row height each, plus the header
        return m.table_head_px + len(self.rows) * m.table_row_px + m.gap_px

    def min_width(self, m: Metrics = M) -> int:
        # every column needs room for its longest cell without wrapping
        widest = [max(len(str(c)) for c in col)
                  for col in zip(self.header, *self.rows)] if self.rows else [10]
        return int(sum(widest) * m.body_px * m.body_char_w * 0.92) + 40

    def wraps_at(self, w: int, m: Metrics = M) -> list[str]:
        """Which columns will wrap at width `w`. Empty list means none."""
        if not self.rows:
            return []
        cols = list(zip(self.header, *self.rows))
        widest = [max(len(str(c)) for c in col) for col in cols]
        total = sum(widest) or 1
        bad = []
        for i, (col, wd) in enumerate(zip(cols, widest)):
            share = w * wd / total
            if wd * m.body_px * m.body_char_w > share:
                bad.append(self.header[i] or f"col{i}")
        return bad

    def render(self) -> str:
        # HTML, never markdown pipes: this lands inside a raw <div>, where the
        # markdown renderer does not run and pipes would print as pipes.
        out = ["<table>", "  <thead><tr>"]
        out += [f"    <th>{esc(h)}</th>" for h in self.header]
        out += ["  </tr></thead>", "  <tbody>"]
        for r in self.rows:
            cells = "".join(f"<td>{tex(esc(c))}</td>" for c in r)
            out.append(f"    <tr>{cells}</tr>")
        out += ["  </tbody>", "</table>"]
        return "\n".join(out)

    def describe(self) -> str:
        return f"table {len(self.rows)}x{len(self.header)}"


# ---- equation ------------------------------------------------------------- #

@dataclass
class Equation(Block):
    latex: str
    display: bool = True
    kind: str = "equation"
    weight: float = 1.2

    def height(self, w: int, m: Metrics = M) -> float:
        # an aligned environment costs one line per row
        rows = self.latex.count(r"\\") + 1
        return rows * m.eq_display_px + m.gap_px

    def min_width(self, m: Metrics = M) -> int:
        return max(220, int(len(self.latex) * 3.2))

    def render(self) -> str:
        esc = self.latex.replace('"', "'")
        return f'<Kt {"block " if self.display else ""}f="{esc}"/>'

    def describe(self) -> str:
        return f"equation {len(self.latex)} chars"


@dataclass
class Callouts(Block):
    """Term annotations set beside an equation, in place of a paragraph."""
    terms: list[tuple[str, str]]
    kind: str = "callouts"

    def __post_init__(self):
        self.weight = 0.3 * len(self.terms)

    def height(self, w: int, m: Metrics = M) -> float:
        per_row = max(1, w // 260)
        rows = math.ceil(len(self.terms) / per_row)
        return rows * (m.callout_px * 2.1) + m.gap_px

    def render(self) -> str:
        items = "\n".join(f"  <div><b>{tex(esc(k))}</b> {tex(esc(v))}</div>"
                          for k, v in self.terms)
        return f'<div class="ann">\n{items}\n</div>'

    def describe(self) -> str:
        return f"callouts {len(self.terms)}"


# ---- code ----------------------------------------------------------------- #

@dataclass
class Code(Block):
    lines: list[str]
    lang: str = "python"
    kind: str = "code"

    def __post_init__(self):
        if isinstance(self.lines, str):
            self.lines = self.lines.split("\n")
        self.weight = 0.25 * len(self.lines)

    def height(self, w: int, m: Metrics = M) -> float:
        return len(self.lines) * m.code_px * m.code_leading + 2 * m.gap_px

    def min_width(self, m: Metrics = M) -> int:
        longest = max((len(l) for l in self.lines), default = 40)
        return int(longest * m.code_px * 0.6) + 30

    def overflows(self, w: int, m: Metrics = M) -> bool:
        return self.min_width(m) > w

    def render(self) -> str:
        """A <pre>, never a fenced block, and never a blank source line.

        Two separate traps, both of which broke a real deck at export time
        with nothing worse than a console warning.

        A markdown fence inside a raw <div> is not a fence, because markdown
        does not run inside raw HTML; the backticks print as backticks.

        Worse, a blank line anywhere inside a raw HTML block *ends* the block,
        after which markdown resumes on the remaining lines. A code sample with
        an empty line in it therefore tears its own slide in half. So an empty
        line is emitted as a span holding a non-breaking space: the rendered
        line is still empty, but the source line is not.

        Angle brackets are escaped, because an unescaped one in a shell trace
        (`<- like this`) is read as the start of a tag and takes the whole Vue
        component down with it.
        """
        out = []
        for ln in self.lines:
            out.append(f"<span class='cl'>{esc(ln) if ln.strip() else '&nbsp;'}"
                       f"</span>")
        body = "\n".join(out)
        return f'<pre class="slidi-code" data-lang="{self.lang}"><code>{body}</code></pre>'

    def describe(self) -> str:
        return f"code {len(self.lines)} lines"


# ---- accents -------------------------------------------------------------- #

@dataclass
class Stat(Block):
    value: str
    label: str
    kind: str = "stat"
    weight: float = 1.0

    def height(self, w: int, m: Metrics = M) -> float:
        return 46 + 2 * m.body_px * m.body_leading

    def render(self) -> str:
        return (f'<div class="stat"><span class="stat-v">{self.value}</span>'
                f'<span class="stat-l">{self.label}</span></div>')

    def describe(self) -> str:
        return f"stat {self.value}"


@dataclass
class Quote(Block):
    text: str
    name: str = ""
    handle: str = ""
    date: str = ""
    url: str = ""
    kind: str = "quote"
    weight: float = 0.8

    def height(self, w: int, m: Metrics = M) -> float:
        cpl = max(20, int(w / (m.body_px * m.body_char_w)))
        return math.ceil(len(self.text) / cpl) * m.body_px * 1.38 + 46

    def render(self) -> str:
        if not self.url:
            raise ValueError("Quote requires a source url: an unsourced quote "
                             "attributed to a named person is a fabricated record")
        return (f'<Tweet name="{self.name}" handle="{self.handle}" '
                f'date="{self.date}" url="{self.url}">{self.text}</Tweet>')

    def describe(self) -> str:
        return f"quote {self.handle or self.name}"


@dataclass
class Aside(Block):
    """The deliberately light beat. One or two per deck, never more."""
    src: str
    caption: str
    credit: str
    kind: str = "aside"
    weight: float = 0.4

    def height(self, w: int, m: Metrics = M) -> float:
        return min(200, w * 0.72) + 34

    def render(self) -> str:
        if not self.credit:
            raise ValueError("Aside requires a credit line")
        return (f'<Aside src="{self.src}" caption="{self.caption}" '
                f'credit="{self.credit}" :w="{260}"/>')

    def describe(self) -> str:
        return f"aside {Path(self.src).name}"


@dataclass
class Refs(Block):
    """The reference strip. Pinned by the layout, so it costs no flow height,
    but the layout must reserve `pad_y_bottom` for it."""
    entries: list[str]
    kind: str = "refs"
    weight: float = 0.0

    def height(self, w: int, m: Metrics = M) -> float:
        return 0.0

    def render(self) -> str:
        if len(self.entries) == 1:
            body = self.entries[0]
        else:
            body = " &nbsp;·&nbsp; ".join(
                f"<sup>{i}</sup>{e}" for i, e in enumerate(self.entries, 1))
        return f'<div class="refs">{body}</div>'

    def describe(self) -> str:
        return f"refs {len(self.entries)}"


BLOCK_TYPES = {
    "prose": Prose, "figure": Figure, "table": Table, "equation": Equation,
    "callouts": Callouts, "code": Code, "stat": Stat, "quote": Quote,
    "aside": Aside, "refs": Refs,
}
