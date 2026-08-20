#!/usr/bin/env python3
"""slidi.templates: 28 fixed layouts, and the guarantee that they cannot collide.

A Template is a partition of the content box into named Slots. The partition is
checked at import time: if any two Slots on a template overlap by so much as a
pixel, importing this module raises. That is the whole collision guarantee, and
it is why a deck built from these layouts cannot put a figure on top of a table
however the content changes.

Choosing a template
-------------------
Pick by *what the evidence is*, never by what looks varied:

  one figure carries the claim            -> FIGURE_FULL, FIGURE_FULL_NOTE
  a figure needs a paragraph beside it    -> FIGURE_LEFT, FIGURE_RIGHT
  two figures compared                    -> FIGURE_PAIR_H, FIGURE_PAIR_V
  a figure and its derived numbers        -> FIGURE_TABLE_UNDER, FIGURE_TABLE_SIDE
  four panels of one idea                 -> FIGURE_QUAD
  the numbers are the whole argument      -> TABLE_FULL, TABLE_LEDE
  one number is the whole argument        -> STAT_HERO
  two positions weighed                   -> COMPARE_TWO
  an equation is the claim                -> EQUATION_HERO, EQUATION_DERIVATION
  an equation needs prose                 -> EQUATION_PROSE
  code and what it produces               -> CODE_TRACE, CODE_FULL
  a real deployment consequence           -> APPLICATION, APPLICATION_FIGURE
  someone else said it, checkably         -> QUOTE_SOURCE
  the room needs a breath                 -> ASIDE_LIGHT
  a new idea begins                       -> SECTION_OPEN, SECTION_OPEN_FIGURE

Header discipline
-----------------
Most templates have no header. A header marks the *start of an idea*, not the
start of a slide, and a deck where every canvas repeats a headline teaches the
audience to stop reading headlines. `has_header=False` templates inherit their
context from the SECTION_OPEN slide that preceded them.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from .blocks import Block, Metrics, M


# --------------------------------------------------------------------------- #

@dataclass(frozen=True)
class Slot:
    """A rectangle of the content box, in fractions of it, plus what it takes."""
    name: str
    x: float
    y: float
    w: float
    h: float
    accepts: tuple[str, ...]
    required: bool = True
    role: str = ""
    size: str = "body"           # title | lede | body | note
    align: str = ""              # start | center | end; blank picks the default

    def alignment(self) -> str:
        """Where the content sits inside its own rectangle.

        Text starts at the top, because when an estimate is a line short the
        clipping should happen at the bottom where a reader expects a cut, not
        symmetrically at both ends. Figures and equations centre, because they
        are objects rather than flows and a short one pinned to the top of a
        generous box is the thing that reads as dead space.
        """
        if self.align:
            return self.align
        # Centre only a slot that holds nothing but an object. A slot that
        # *also* takes prose or a table is a content column, and centring it
        # leaves its first line floating below its own heading while the
        # column beside it starts somewhere else entirely.
        if set(self.accepts) <= {"figure", "equation"}:
            return "center"
        return "start"

    def px(self, m: Metrics = M) -> tuple[int, int, int, int]:
        """Absolute pixels on the canvas, margin included.

        The margin is baked in rather than left to CSS padding because an
        absolutely positioned box resolves left/top against its ancestor's
        *padding* box, so padding on the slide container would be skipped.
        Putting it here also keeps one place where geometry is decided.
        """
        return (m.pad_x + int(self.x * m.content_w),
                m.pad_y_top + int(self.y * m.content_h),
                int(self.w * m.content_w), int(self.h * m.content_h))

    def overlaps(self, other: "Slot") -> bool:
        return not (self.x + self.w <= other.x + 1e-9
                    or other.x + other.w <= self.x + 1e-9
                    or self.y + self.h <= other.y + 1e-9
                    or other.y + other.h <= self.y + 1e-9)


@dataclass(frozen=True)
class Template:
    name: str
    slots: tuple[Slot, ...]
    has_header: bool = False
    density: str = "medium"        # low | medium | high
    note: str = ""
    opens_idea: bool = False
    is_relief: bool = False        # a slide the audience rests on

    def slot(self, name: str) -> Slot | None:
        return next((s for s in self.slots if s.name == name), None)

    def validate_geometry(self) -> None:
        for i, a in enumerate(self.slots):
            if a.x < -1e-9 or a.y < -1e-9 or a.x + a.w > 1 + 1e-9 or a.y + a.h > 1 + 1e-9:
                raise ValueError(f"{self.name}: slot {a.name} leaves the canvas")
            for b in self.slots[i + 1:]:
                if a.overlaps(b):
                    raise ValueError(
                        f"{self.name}: slots {a.name} and {b.name} overlap")

    def fit(self, blocks: dict[str, Block], m: Metrics = M) -> list[str]:
        """Every problem with putting `blocks` in this template. Empty is good."""
        problems: list[str] = []
        for s in self.slots:
            b = blocks.get(s.name)
            if b is None:
                if s.required:
                    problems.append(f"slot '{s.name}' is required and empty")
                continue
            if b.kind not in s.accepts:
                problems.append(
                    f"slot '{s.name}' takes {'/'.join(s.accepts)}, got {b.kind}")
                continue
            _, _, sw, sh = s.px(m)

            if b.kind == "figure":
                # a contained figure never overflows; it scales until the
                # binding dimension touches. Judge legibility against the width
                # it actually occupies, which a short slot reduces.
                eff_w = b.fitted_width(sw, sh)
                min_w = b.min_width(m)
                if min_w > eff_w + 1:
                    limit = "height" if eff_w < sw - 1 else "width"
                    problems.append(
                        f"slot '{s.name}': {b.describe()} renders "
                        f"{eff_w:.0f}px wide (slot {limit}-bound) but needs "
                        f"{min_w}px for its lettering to clear the floor")
                continue

            need_h = (b.height(sw, m, s.size) if b.kind == "prose"
                      else b.height(sw, m))
            if need_h > sh + 1:
                problems.append(
                    f"slot '{s.name}': {b.describe()} needs {need_h:.0f}px "
                    f"of height, slot has {sh}px "
                    f"(cut ~{int((need_h - sh) / (m.body_px * m.body_leading))} lines "
                    f"or choose a taller template)")
            min_w = b.min_width(m)
            if min_w > sw:
                problems.append(
                    f"slot '{s.name}': {b.describe()} needs {min_w}px of width, "
                    f"slot has {sw}px")
            if b.kind == "table":
                wraps = b.wraps_at(sw, m)
                if wraps:
                    problems.append(
                        f"slot '{s.name}': table columns {wraps} will wrap; "
                        f"shorten those cells")
            if b.kind == "code" and b.overflows(sw, m):
                problems.append(f"slot '{s.name}': code line too long for {sw}px")
        for name in blocks:
            if self.slot(name) is None and name != "refs":
                problems.append(f"no slot named '{name}' on {self.name}")
        return problems

    def fill(self, blocks: dict[str, Block], m: Metrics = M) -> float:
        """How much of the slide's boxed area the content actually occupies.

        Slots are fixed rectangles, which is what makes collisions impossible,
        and it is also what lets a slide come out half empty without any single
        box overflowing. This is the number behind the word "dead": below about
        half, the canvas reads as unfinished rather than as restrained.
        """
        used = have = 0.0
        for s in self.slots:
            _, _, sw, sh = s.px(m)
            have += sh
            b = blocks.get(s.name)
            if b is None:
                continue
            if b.kind == "figure":
                used += sh          # a contained figure is as tall as its box
            elif b.kind == "prose":
                used += min(sh, b.height(sw, m, s.size))
            else:
                used += min(sh, b.height(sw, m))
        return used / have if have else 1.0

    def capacity(self, m: Metrics = M) -> float:
        return sum(s.w * s.h for s in self.slots)


# --------------------------------------------------------------------------- #
#  the 28
# --------------------------------------------------------------------------- #

# Vertical bands used repeatedly. HEAD is only present on header templates; on
# the rest the body starts at the top, which is what buys a headerless slide its
# extra 60px of usable height.
HEAD_H = 0.14
BODY_Y = HEAD_H + 0.03

F = ("figure",)
P = ("prose",)
T = ("table",)
E = ("equation",)
C = ("code",)
A = ("callouts",)


TEMPLATES: list[Template] = [

    # ---- 1-4 · openings and closings ------------------------------------- #
    Template("TITLE", (
        Slot("title", 0, 0.20, 1.0, 0.26, ("prose",), role="deck title",
             size="title"),
        Slot("byline", 0, 0.52, 1.0, 0.14, ("prose",), False, "affiliation",
             size="lede"),
    ), density="low", is_relief=True,
        note="White, quiet, no strapline. The thesis is spoken, not printed."),

    Template("SECTION_OPEN", (
        Slot("header", 0, 0.30, 1.0, 0.22, ("prose",), role="the idea, as a claim"),
        Slot("lede", 0, 0.55, 0.78, 0.16, ("prose",), False,
             "one sentence on why this idea now", size="lede"),
    ), has_header=True, density="low", opens_idea=True, is_relief=True,
        note="Opens an idea. Deliberately light: never open a section on the "
             "densest slide in it."),

    Template("SECTION_OPEN_FIGURE", (
        Slot("header", 0, 0, 1.0, HEAD_H, ("prose",), role="the idea"),
        Slot("figure", 0.16, BODY_Y, 0.68, 0.62, F, role="one anchoring image"),
        Slot("lede", 0, 0.88, 1.0, 0.12, ("prose",), False),
    ), has_header=True, density="low", opens_idea=True, is_relief=True,
        note="An idea that has one image worth opening on."),

    Template("CLOSING", (
        Slot("header", 0, 0.22, 1.0, 0.26, ("prose",), role="the result"),
        Slot("body", 0, 0.54, 0.86, 0.24, ("prose", "table"), False),
    ), has_header=True, density="low",
        note="The last canvas is up during questions. It carries the result, "
             "never the word Thanks."),

    # ---- 5-10 · figure dominant ------------------------------------------ #
    Template("FIGURE_FULL", (
        Slot("figure", 0, 0, 1.0, 0.86, F, role="the whole argument"),
        Slot("line", 0, 0.88, 1.0, 0.12, P, False, "one sentence: what to look at"),
    ), density="medium",
        note="Use when the figure IS the claim and prose would only restate it."),

    Template("FIGURE_FULL_NOTE", (
        Slot("figure", 0, 0, 1.0, 0.58, F),
        Slot("note", 0, 0.61, 1.0, 0.39, P),
    ), density="medium",
        note="The default for a wide figure whose lettering needs the full width."),

    Template("FIGURE_LEFT", (
        Slot("figure", 0, 0, 0.56, 0.72, F),
        Slot("note", 0.60, 0, 0.40, 0.72, P),
        Slot("under", 0, 0.76, 1.0, 0.24, ("prose", "table"), False),
    ), density="high",
        note="The workhorse. Asymmetric on purpose: equal halves read as a template."),

    Template("FIGURE_RIGHT", (
        Slot("note", 0, 0, 0.40, 0.72, P),
        Slot("figure", 0.44, 0, 0.56, 0.72, F),
        Slot("under", 0, 0.76, 1.0, 0.24, ("prose", "table"), False),
    ), density="high",
        note="Mirror of FIGURE_LEFT. Alternate them so a run of figure slides "
             "does not become a rhythm the eye stops reading."),

    Template("FIGURE_PAIR_H", (
        Slot("left", 0, 0, 0.48, 0.66, F),
        Slot("right", 0.52, 0, 0.48, 0.66, F),
        Slot("note", 0, 0.70, 1.0, 0.30, P, False),
    ), density="medium",
        note="Two figures compared side by side, same scale, same crop."),

    Template("FIGURE_PAIR_V", (
        Slot("top", 0, 0, 0.62, 0.44, F),
        Slot("top_note", 0.66, 0, 0.34, 0.44, P, False),
        Slot("bottom", 0, 0.50, 0.62, 0.44, F),
        Slot("bottom_note", 0.66, 0.50, 0.34, 0.44, P, False),
    ), density="high",
        note="Before and after, or a construction and its consequence."),

    # ---- 11-14 · figure with data ---------------------------------------- #
    Template("FIGURE_TABLE_UNDER", (
        Slot("figure", 0, 0, 0.54, 0.52, F),
        Slot("note", 0.58, 0, 0.42, 0.52, P, False),
        Slot("table", 0, 0.56, 1.0, 0.44, T),
    ), density="high",
        note="The densest useful shape: the source above, your derivation below."),

    Template("FIGURE_TABLE_SIDE", (
        Slot("figure", 0, 0, 0.46, 0.80, F),
        Slot("table", 0.50, 0, 0.50, 0.56, T),
        Slot("note", 0.50, 0.60, 0.50, 0.20, P, False),
    ), density="high"),

    Template("FIGURE_PROSE_TABLE", (
        Slot("figure", 0, 0, 0.40, 0.50, F),
        Slot("note", 0.44, 0, 0.56, 0.50, P),
        Slot("table", 0, 0.54, 1.0, 0.46, T),
    ), density="high",
        note="Three regions. The most a single canvas should ever carry."),

    Template("FIGURE_QUAD", (
        Slot("a", 0, 0, 0.48, 0.42, F),
        Slot("b", 0.52, 0, 0.48, 0.42, F),
        Slot("c", 0, 0.46, 0.48, 0.42, F),
        Slot("d", 0.52, 0.46, 0.48, 0.42, F),
        Slot("line", 0, 0.90, 1.0, 0.10, P, False),
    ), density="medium",
        note="Four panels of one idea. Small multiples, never four unrelated things."),

    # ---- 15-20 · text and data ------------------------------------------- #
    Template("PROSE_SINGLE", (
        Slot("body", 0, 0.06, 0.86, 0.82, P),
    ), density="medium",
        note="Rare and legitimate: an argument with no visual form. Never use "
             "it because a figure was not found."),

    # PROSE_TWO_COL was cut. Two columns of prose and no evidence is the one
    # shape in this set that cannot carry a technical claim: it is a document
    # page projected, and COMPARE_TWO does the only job it was doing.

    Template("TABLE_FULL", (
        Slot("table", 0, 0, 1.0, 0.84, T),
        Slot("note", 0, 0.87, 1.0, 0.13, P, False),
    ), density="high",
        note="When the numbers are the argument and no figure improves them."),

    Template("TABLE_LEDE", (
        Slot("lede", 0, 0, 1.0, 0.20, P),
        Slot("table", 0, 0.23, 1.0, 0.55, T),
        Slot("note", 0, 0.80, 1.0, 0.20, P, False),
    ), density="high"),

    Template("STAT_HERO", (
        Slot("stat", 0, 0.08, 0.60, 0.34, ("stat",)),
        Slot("note", 0, 0.46, 0.92, 0.30, P),
        Slot("table", 0, 0.78, 1.0, 0.22, T, False),
    ), density="medium",
        note="One number that does not need a chart. Put the caveat in the "
             "table, not in a footnote."),

    Template("COMPARE_TWO", (
        Slot("left_head", 0, 0.06, 0.47, 0.09, P),
        Slot("left", 0, 0.18, 0.47, 0.62, ("prose", "table", "equation", "code")),
        Slot("right_head", 0.53, 0.06, 0.47, 0.09, P),
        Slot("right", 0.53, 0.18, 0.47, 0.62, ("prose", "table", "equation", "code")),
    ), density="high",
        note="Two positions weighed. Give the losing side its strongest form."),

    # ---- 21-25 · mathematics and code ------------------------------------ #
    Template("EQUATION_HERO", (
        Slot("equation", 0, 0.06, 1.0, 0.26, E),
        Slot("callouts", 0, 0.36, 1.0, 0.26, A, False),
        Slot("note", 0, 0.66, 0.92, 0.34, P, False),
    ), density="medium",
        note="Annotate the terms beside the symbols. A paragraph explaining an "
             "equation is a paragraph the eye has to shuttle to."),

    Template("EQUATION_DERIVATION", (
        Slot("equation", 0, 0, 1.0, 0.56, E),
        Slot("note", 0, 0.60, 0.92, 0.40, P, False),
    ), density="medium",
        note="Aligned on the relational operator. Three steps maximum."),

    Template("EQUATION_PROSE", (
        Slot("equation", 0, 0, 0.52, 0.40, E),
        Slot("note", 0.56, 0, 0.44, 0.72, P),
        Slot("callouts", 0, 0.44, 0.52, 0.28, A, False),
        Slot("under", 0, 0.76, 1.0, 0.24, ("prose", "table"), False),
    ), density="high"),

    Template("CODE_TRACE", (
        Slot("code", 0, 0.04, 0.56, 0.62, C),
        Slot("trace", 0.60, 0.04, 0.40, 0.62, ("prose", "table")),
        Slot("note", 0, 0.72, 1.0, 0.24, P, False),
    ), density="high",
        note="Code beside the state it produces. Never code alone."),

    Template("CODE_FULL", (
        Slot("code", 0, 0, 1.0, 0.66, C),
        Slot("note", 0, 0.70, 1.0, 0.30, P),
    ), density="medium"),

    # ---- 26-28 · reality, sourcing, relief -------------------------------- #
    Template("APPLICATION", (
        Slot("scenario", 0, 0, 1.0, 0.26, P, role="the concrete situation"),
        Slot("table", 0, 0.30, 1.0, 0.42, T, False, "what it costs in practice"),
        Slot("consequence", 0, 0.76, 1.0, 0.24, P, role="what follows for a deployer"),
    ), density="high",
        note="The touch of reality. A named situation, real numbers, and what a "
             "deployer does differently on Monday. Place it AFTER the mechanism "
             "is understood, never before, and never at the very end of a section."),

    Template("APPLICATION_FIGURE", (
        Slot("scenario", 0, 0, 1.0, 0.18, P),
        Slot("figure", 0, 0.22, 0.52, 0.56, F),
        Slot("consequence", 0.56, 0.22, 0.44, 0.56, P),
        Slot("note", 0, 0.82, 1.0, 0.18, P, False),
    ), density="high",
        note="Same as APPLICATION where a deployment diagram exists."),

    Template("QUOTE_SOURCE", (
        Slot("quote", 0, 0.08, 0.72, 0.44, ("quote",)),
        Slot("note", 0, 0.56, 0.92, 0.44, P, False, "why it matters here"),
    ), density="low", is_relief=True,
        note="A real, checkable statement by someone else. Requires a URL: an "
             "unsourced quote attributed to a named person is a fabricated record."),

    Template("ASIDE_LIGHT", (
        Slot("aside", 0.02, 0.06, 0.42, 0.70, ("aside",)),
        Slot("note", 0.50, 0.06, 0.50, 0.70, P, False),
        Slot("line", 0, 0.80, 1.0, 0.20, P, False),
    ), density="low", is_relief=True,
        note="One or two per deck. The commentary is the author's own; never a "
             "fabricated quote. Credit is required."),
]

BY_NAME = {t.name: t for t in TEMPLATES}

# the collision guarantee, enforced at import
for _t in TEMPLATES:
    _t.validate_geometry()

assert len(TEMPLATES) == 28, f"expected 28 templates, found {len(TEMPLATES)}"


def pick(evidence: list[str], density: str = "medium",
         needs_header: bool = False) -> list[Template]:
    """Templates that can hold this evidence, best fit first.

    `evidence` is the list of block kinds the slide has to place.
    """
    want = set(evidence)
    out = []
    for t in TEMPLATES:
        if needs_header != t.has_header:
            continue
        can = set()
        for s in t.slots:
            can |= set(s.accepts)
        if not want <= can:
            continue
        required = {s.name for s in t.slots if s.required}
        if len(required) > len(evidence):
            continue
        out.append(t)
    out.sort(key=lambda t: (t.density != density, -t.capacity()))
    return out
