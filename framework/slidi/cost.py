#!/usr/bin/env python3
"""slidi.cost: what a layout costs, as a number, plus why.

The framework began as a validator. `Template.fit` computed how far a figure was
from legible, how far a block was from fitting, how empty a slide was, and then
threw every one of those numbers away and returned English sentences. That is
enough to refuse a layout and not enough to find one, which is why choosing
templates, cropping figures and splitting slides stayed manual.

This module keeps the sentences and keeps the numbers. A `Cost` is a total, a
count of hard violations, and the reasons that produced them. Validation is then
`cost(...).hard > 0`, and search is `min(cost(...) for candidates)`: the same
function read in two directions.

Rules are data, not control flow. Adding "no more than a third of the figures
from one source" is adding a row to RULES, not editing three modules. Each rule
declares its scope, its weight, and a check that yields (penalty, reason) pairs.
A weight of HARD marks a violation that no amount of good elsewhere excuses.
"""
from __future__ import annotations

import math
from collections import Counter
from dataclasses import dataclass, field
from typing import Callable, Iterable

from .blocks import Block, Figure, Metrics, M

HARD = 1000.0
IDEAL_FILL = 0.75


@dataclass(frozen=True)
class Cost:
    total: float = 0.0
    hard: int = 0
    reasons: tuple[str, ...] = ()

    def __add__(self, o: "Cost") -> "Cost":
        return Cost(self.total + o.total, self.hard + o.hard,
                    self.reasons + o.reasons)

    def __lt__(self, o: "Cost") -> bool:
        return (self.hard, self.total) < (o.hard, o.total)

    @property
    def ok(self) -> bool:
        return self.hard == 0

    def __str__(self) -> str:
        return f"cost {self.total:.1f} ({self.hard} hard)"


ZERO = Cost()


def penalty(weight: float, amount: float, reason: str) -> Cost:
    """One violation. `amount` is how badly, in the rule's own units."""
    if weight >= HARD:
        return Cost(HARD + amount, 1, (reason,))
    return Cost(weight * amount, 0, (reason,))


# --------------------------------------------------------------------------- #
#  the rules
# --------------------------------------------------------------------------- #

@dataclass(frozen=True)
class Rule:
    name: str
    scope: str                 # slot | slide | idea | deck
    weight: float
    check: Callable
    note: str = ""


def _slot_rules(slot, block, m: Metrics) -> Iterable[Cost]:
    _, _, sw, sh = slot.px(m)

    if block.kind not in slot.accepts:
        yield penalty(HARD, 10, f"slot '{slot.name}' takes "
                                f"{'/'.join(slot.accepts)}, got {block.kind}")
        return

    if block.kind == "figure":
        eff = block.fitted_width(sw, sh)
        need = block.min_width(m)
        if need > eff + 1:
            short = (need - eff) / max(1.0, need)
            bound = "height" if eff < sw - 1 else "width"
            yield penalty(HARD, 100 * short,
                          f"slot '{slot.name}': {block.describe()} renders "
                          f"{eff:.0f}px wide ({bound}-bound), needs {need}px "
                          f"for its lettering to clear the floor")
        return

    need_h = (block.height(sw, m, slot.size) if block.kind == "prose"
              else block.height(sw, m))
    if need_h > sh + 1:
        over = (need_h - sh) / max(1.0, sh)
        lines = int((need_h - sh) / (m.body_px * m.body_leading))
        yield penalty(HARD, 100 * over,
                      f"slot '{slot.name}': {block.describe()} needs "
                      f"{need_h:.0f}px, slot has {sh}px (cut ~{lines} lines)")

    min_w = block.min_width(m)
    if min_w > sw:
        yield penalty(HARD, 100 * (min_w - sw) / sw,
                      f"slot '{slot.name}': {block.describe()} needs {min_w}px "
                      f"of width, slot has {sw}px")

    if block.kind == "table":
        wraps = block.wraps_at(sw, m)
        if wraps:
            yield penalty(4.0, len(wraps),
                          f"slot '{slot.name}': table columns {wraps} will wrap")

    if block.kind == "code" and block.overflows(sw, m):
        yield penalty(HARD, 20,
                      f"slot '{slot.name}': code line too long for {sw}px")


def slide_cost(template, blocks: dict[str, Block], m: Metrics = M) -> Cost:
    """Everything wrong with putting `blocks` in `template`, priced."""
    c = ZERO
    for s in template.slots:
        b = blocks.get(s.name)
        if b is None:
            if s.required:
                c += penalty(HARD, 10, f"slot '{s.name}' is required and empty")
            continue
        for p in _slot_rules(s, b, m):
            c += p

    for name in blocks:
        if template.slot(name) is None and name != "refs":
            c += penalty(HARD, 10, f"no slot named '{name}' on {template.name}")

    # Relief slides are allowed to be quiet, not empty. Exempting them
    # outright gave the solver a template with no downside and it filled a
    # whole idea with section openers.
    floor = 0.34 if template.is_relief else 0.58
    fill = template.fill(blocks, m)
    if True:
        if fill < floor:
            c += penalty(HARD, 100 * (floor - fill),
                         f"too much empty space: content fills {fill:.0%} of "
                         f"the boxed area, and a working slide is around three "
                         f"quarters")
        elif not template.is_relief:
            # a soft bowl around the ideal: slightly under is worse than
            # slightly over, because over is dense and under is unfinished
            d = IDEAL_FILL - fill
            w = 14.0 if d > 0 else 6.0
            c += Cost(w * d * d, 0, ())
    return c


# --------------------------------------------------------------------------- #
#  sequence rules, priced the same way
# --------------------------------------------------------------------------- #

DENSITY = {"low": 0, "medium": 1, "high": 2}


def idea_cost(slides: list, opener=None, title: str = "", m: Metrics = M) -> Cost:
    c, n = ZERO, len(slides)
    if opener is None:
        c += penalty(HARD, 5, f"idea '{title}': no header slide opens it")
    elif not opener.template.opens_idea:
        c += penalty(HARD, 5, f"idea '{title}': opens with "
                              f"{opener.template.name}, not an opener")
    if n < 3:
        c += penalty(6.0, 3 - n, f"idea '{title}': {n} slides is a point, not "
                                 f"an idea; fold it into a neighbour")
    if n > 15:
        c += penalty(6.0, n - 15, f"idea '{title}': {n} slides; the header is "
                                  f"forgotten, split it")
    if not slides:
        return c

    ranks = [DENSITY[s.template.density] for s in slides]
    med = sorted(ranks)[len(ranks) // 2]
    if ranks[0] == 2:
        c += penalty(5.0, 1, f"idea '{title}': opens on a high-density slide "
                             f"({slides[0].template.name}); land first")
    elif ranks[0] > med:
        c += penalty(2.5, 1, f"idea '{title}': the first slide is denser than "
                             f"the idea's median")

    apps = [i for i, s in enumerate(slides)
            if s.template.name.startswith("APPLICATION")]
    if n >= 5 and not apps:
        c += penalty(7.0, 1, f"idea '{title}': {n} slides and no APPLICATION; "
                             f"it owes the room one concrete consequence")
    elif apps:
        pos = apps[0] / max(1, n - 1)
        if pos < 0.55:
            c += penalty(4.0, 0.55 - pos,
                         f"idea '{title}': the APPLICATION lands at {pos:.0%}, "
                         f"before the mechanism is understood")
        elif pos > 0.90:
            c += penalty(4.0, pos - 0.90,
                         f"idea '{title}': the APPLICATION lands at {pos:.0%}, "
                         f"which reads as an afterthought")

    for i in range(n - 1):
        if slides[i].template.is_relief and slides[i + 1].template.is_relief:
            c += penalty(3.0, 1, f"idea '{title}': two relief slides in a row "
                                 f"at {i + 1}")
    for i, s in enumerate(slides):
        if s.template.has_header:
            c += penalty(5.0, 1, f"idea '{title}' slide {i + 1}: "
                                 f"{s.template.name} carries a header inside "
                                 f"an idea; only the opener does")
    return c


def deck_cost(slides: list, m: Metrics = M) -> Cost:
    """Rules that only exist across the whole deck."""
    c = ZERO

    gap = 0
    for i, s in enumerate(slides, 1):
        gap = 0 if s.template.is_relief else gap + 1
        if gap == 8:
            c += penalty(3.0, 1, f"slide {i}: eight consecutive dense slides")
            gap = 0

    run, prev = 1, None
    for i, s in enumerate(slides, 1):
        if s.template.name == prev:
            run += 1
            if run == 4:
                c += penalty(2.0, 1, f"slide {i}: {prev} four times in a row")
        else:
            run, prev = 1, s.template.name

    asides = sum(1 for s in slides if s.template.name == "ASIDE_LIGHT")
    if asides > 2:
        c += penalty(3.0, asides - 2, f"{asides} ASIDE_LIGHT slides")

    # no more than about a third of the figures from any one work
    works = Counter()
    for s in slides:
        if not s.refs:
            continue
        for line in s.refs.lines:
            works[line.split(",")[0].strip().lower()] += 1
    total = sum(works.values())
    if total >= 9:
        top, k = works.most_common(1)[0]
        share = k / total
        if share > 0.34:
            c += penalty(6.0, 100 * (share - 0.34),
                         f"{share:.0%} of the citations are to '{top}': a deck "
                         f"sourced from one work is that work with new "
                         f"headlines on it")
    return c
