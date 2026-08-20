#!/usr/bin/env python3
"""slidi.solve: choose the layout instead of grading it.

Breaking a stream of content into slides is the problem TeX solved for
paragraphs in 1981, one level up. TeX takes words, legal break points and a
badness function, and finds the globally optimal set of line breaks by dynamic
programming rather than filling each line greedily, because a good break now can
force a terrible one three lines later. Slides behave the same way: a slide that
looks reasonable on its own can leave the next one with a table and nothing to
put beside it.

    TeX                     here
    ---------------------   -----------------------------------------
    stream of words         stream of blocks from the manuscript
    line                    slide
    line width              a template's slot geometry
    badness of a line       fill deviation, legibility shortfall, wrapping
    hyphenation penalty     penalty for breaking where the argument does not
    widow and orphan        opening an idea on its densest slide, dense runs
    optimal line breaks     optimal slide breaks, templates and crops together

The search is joint. Template, which block goes in which slot, and how tightly
each figure is cropped are decided at once, because they trade against each
other: a figure that fails in a wide short box passes in a tall one, or passes
uncropped if the slide carries less prose. Deciding them one at a time is what
made forty of these decisions manual.

    from slidi.solve import Atom, layout
    slides, cost = layout([Atom(prose), Atom(figure), Atom(table)])
"""
from __future__ import annotations

from dataclasses import dataclass, field
from itertools import combinations, permutations

from .blocks import Block, Figure, Metrics, M, Refs
from .cost import Cost, ZERO, slide_cost, penalty
from .templates import TEMPLATES, Template

MAX_BLOCKS_PER_SLIDE = 4      # no template in the set holds more usefully
STRUCTURAL = {"TITLE", "CLOSING"}   # positioned by the deck, never searched
BREAK_BASE = 1.0              # a slide boundary is never free


@dataclass
class Atom:
    """One block in the stream, with what the manuscript said about it."""
    block: Block
    glue: float = 0.0          # extra cost of breaking *before* this atom
    refs: Refs | None = None
    notes: str = ""
    keep_with_previous: bool = False


@dataclass
class Placed:
    template: Template
    blocks: dict[str, Block]
    refs: Refs | None = None
    notes: str = ""
    cost: Cost = field(default_factory=lambda: ZERO)

    @property
    def name(self) -> str:
        return self.template.name


def _assignments(t: Template, kinds: list[str]):
    """Every legal placement of these blocks, with the cost of reordering them.

    Stream order is a preference, not a constraint. A manuscript that lists a
    sentence and then a figure usually means the figure with that sentence as
    its caption, and on FIGURE_FULL the caption slot comes after the figure
    slot. Forbidding the swap rules out the right template.

    So: any injective assignment respecting slot kinds, with half a point per
    inversion against the order the author wrote. Ties break toward the page
    reading the way the manuscript reads.
    """
    slots = list(t.slots)
    k = len(kinds)
    if k > len(slots):
        return
    for combo in combinations(range(len(slots)), k):
        taken = set(combo)
        if any(s.required for i, s in enumerate(slots) if i not in taken):
            continue
        for order in permutations(range(k)):
            chosen = [slots[combo[o]] for o in order]
            if any(kinds[i] not in s.accepts for i, s in enumerate(chosen)):
                continue
            inv = sum(1 for a in range(k) for b_ in range(a + 1, k)
                      if order[a] > order[b_])
            yield [s.name for s in chosen], 0.5 * inv


def best_slide(atoms: list[Atom], m: Metrics = M, templates=None,
               opener: bool = False) -> tuple[Cost, Placed | None]:
    """The cheapest way to put exactly these blocks on one slide.

    `opener` decides whether the templates that begin an idea are in scope.
    They must not be otherwise: an opener carries a header, and a header on
    every slide teaches the room to stop reading headers.
    """
    if templates is None:
        # TITLE and CLOSING are placed by the deck at fixed positions, not
        # chosen for a run of content. Leaving them in the pool let the solver
        # reach for a low-density layout whenever a slide was thin, which is
        # the emptiness rule being dodged rather than met.
        templates = [t for t in TEMPLATES
                     if t.opens_idea == opener and t.name not in STRUCTURAL]
    blocks = [a.block for a in atoms]
    kinds = [b.kind for b in blocks]
    best_c, best_p = Cost(1e9, 99, ()), None

    for t in templates:
        for names, order_penalty in _assignments(t, kinds):
            base = dict(zip(names, blocks))
            c = slide_cost(t, base, m) + Cost(order_penalty, 0, ())

            # If it already works, do not go looking for a crop. Only when a
            # figure is short of the legibility floor is it worth spending the
            # search, and then the gentlest crop that clears it wins.
            # Only when a figure is short of the legibility floor is a crop
            # worth the search, and then the *gentlest* crop that clears it
            # wins. Taking the cheapest overall would keep cropping, because a
            # smaller figure raises the fill fraction of everything beside it.
            if not c.ok:
                for i, b in enumerate(blocks):
                    if not isinstance(b, Figure):
                        continue
                    for cand in b.crops(m)[1:]:
                        trial = dict(base)
                        trial[names[i]] = cand
                        tc = slide_cost(t, trial, m) + Cost(6.0 * cand.loss, 0, ())
                        if tc.ok:
                            c, base = tc, trial
                            break
                        if tc < c:
                            c, base = tc, trial
                    if c.ok:
                        break

            if c < best_c:
                refs = next((a.refs for a in atoms if a.refs), None)
                notes = " ".join(a.notes for a in atoms if a.notes).strip()
                best_c, best_p = c, Placed(t, base, refs, notes, c)
    return best_c, best_p


def layout(atoms: list[Atom], m: Metrics = M,
           max_per_slide: int = MAX_BLOCKS_PER_SLIDE
           ) -> tuple[list[Placed], Cost]:
    """The globally cheapest set of slide breaks over this stream.

    Dynamic programming, not a greedy pass. best[j] is the cost of laying out
    the first j atoms optimally; each candidate extends some earlier optimum by
    one slide. The result is the arrangement with the lowest total cost, which
    is not in general the one you get by filling each slide as full as it will
    go.
    """
    n = len(atoms)
    best: list[Cost] = [Cost(1e9, 99, ())] * (n + 1)
    back: list[tuple[int, Placed] | None] = [None] * (n + 1)
    best[0] = ZERO

    for j in range(1, n + 1):
        for i in range(max(0, j - max_per_slide), j):
            if best[i].total >= 1e9:
                continue
            if i > 0 and atoms[i].keep_with_previous:
                continue                       # illegal break point
            c, placed = best_slide(atoms[i:j], m, opener=(i == 0 and j == 1))
            if placed is None:
                continue
            brk = Cost(BREAK_BASE + (atoms[i].glue if i > 0 else 0.0), 0, ())
            tot = best[i] + c + brk
            if tot < best[j]:
                best[j], back[j] = tot, (i, placed)

    if back[n] is None:
        return [], Cost(1e9, 99, ("no legal layout for this stream",))

    out, j = [], n
    while j > 0:
        i, placed = back[j]
        out.append(placed)
        j = i
    out.reverse()
    return out, best[n]


def explain(atoms: list[Atom], m: Metrics = M) -> str:
    """What the solver decided, and what it cost."""
    slides, total = layout(atoms, m)
    if not slides:
        return "no legal layout for this stream"
    lines = [f"{len(atoms)} blocks -> {len(slides)} slides, {total}", ""]
    for i, s in enumerate(slides, 1):
        fill = s.template.fill(s.blocks, m)
        bits = ", ".join(f"{k}={v.kind}" for k, v in s.blocks.items())
        lines.append(f"  {i:2d}. {s.name:22s} fill {fill:3.0%}  {bits}")
        for b in s.blocks.values():
            if isinstance(b, Figure) and b.loss:
                lines.append(f"      cropped {b.loss:.0%} off the height of "
                             f"{b.crop_of or b.src}")
        for r in s.cost.reasons:
            lines.append(f"      ! {r}")
    return "\n".join(lines)
