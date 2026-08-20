#!/usr/bin/env python3
"""slidi.deck: ideas, their arc, and the rules that keep a deck readable.

A deck is not a list of slides. It is a list of *ideas*, each of which takes
between three and fifteen slides, and each of which opens with a header slide
and then runs headerless. The rules below are the ones a slide-by-slide author
cannot see, because they are properties of the sequence rather than of any
canvas.

The five sequence rules
-----------------------
1. **A header marks an idea, not a slide.** One SECTION_OPEN per idea. Every
   other slide in the idea inherits its context. A deck that repeats a headline
   on every canvas teaches the audience to stop reading headlines.

2. **An idea runs 3 to 15 slides.** Fewer than three and it was not an idea, it
   was a point that belonged inside the previous one. More than fifteen and the
   audience has lost the header, so it is two ideas.

3. **Never open an idea on its densest slide.** The first slide after a header
   is a landing, not a wall. `density` must be low or medium, and it must be
   no denser than the idea's median.

4. **Every idea longer than five slides earns a reality slide.** An APPLICATION
   placed between 55% and 85% of the way through: after the mechanism is
   understood, before the idea closes. At the start it means nothing; at the very
   end it reads as an afterthought.

5. **Relief is spaced, not clustered.** A low-density slide at least every
   seven, and never two in a row, because two consecutive light slides read as
   the talk losing its thread.

Everything here reports rather than rewrites. The author decides; the framework
refuses to let a violation ship silently.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from .blocks import Block, Metrics, M, Refs
from .templates import Template, BY_NAME


DENSITY_RANK = {"low": 0, "medium": 1, "high": 2}

# A problem containing one of these reads as advice rather than a defect: the
# slide will render, it just will not read well. Everything else is an error,
# because everything else means the browser paints something the model did not
# predict.
WARN_MARKERS = ("presenter note", "dead space")
# note: "too much empty space" is deliberately absent, so it lands as an error


@dataclass
class Slide:
    template: Template
    blocks: dict[str, Block]
    refs: Refs | None = None
    notes: str = ""
    tag: str = ""            # optional short continuation label

    @property
    def density(self) -> str:
        return self.template.density

    @property
    def weight(self) -> float:
        return sum(b.weight for b in self.blocks.values())

    def problems(self, m: Metrics = M) -> list[str]:
        out = list(self.template.fit(self.blocks, m))
        # Emptiness is a defect, not a preference. Below 58% the canvas reads
        # as unfinished from the back of a room, and the fix is never to leave
        # it: say more, or move to a template whose boxes are smaller. This is
        # an error rather than advice because it is the single most common
        # complaint about a generated deck and warnings get accepted in bulk.
        fill = self.template.fill(self.blocks, m)
        if not self.template.is_relief:
            if fill < 0.58:
                out.append(
                    f"too much empty space: content fills {fill:.0%} of the "
                    f"boxed area, and a working slide is around three quarters. "
                    f"Say more, or move to a template whose boxes are smaller")
            elif fill < 0.70:
                out.append(
                    f"dead space: content fills {fill:.0%} of the boxed area. "
                    f"Aim for three quarters")
        if self.template.name == "ASIDE_LIGHT" and not self.notes:
            out.append("an aside with no spoken note is decoration")
        if not self.notes:
            out.append("no presenter note: the elaboration has nowhere to live")
        return out


@dataclass
class Idea:
    """One idea, opened by a header and carried by the slides after it."""
    title: str
    lede: str = ""
    slides: list[Slide] = field(default_factory=list)
    opener: Slide | None = None

    def all_slides(self) -> list[Slide]:
        return ([self.opener] if self.opener else []) + self.slides

    def problems(self) -> list[str]:
        out: list[str] = []
        n = len(self.slides)

        if self.opener is None:
            out.append(f"idea '{self.title}': no header slide opens it")
        elif not self.opener.template.opens_idea:
            out.append(f"idea '{self.title}': opens with "
                       f"{self.opener.template.name}, which is not an opener")

        if n < 3:
            out.append(f"idea '{self.title}': {n} slides. Under three is a point, "
                       f"not an idea; fold it into its neighbour")
        if n > 15:
            out.append(f"idea '{self.title}': {n} slides. Over fifteen and the "
                       f"header is forgotten; split it in two")

        if self.slides:
            ranks = [DENSITY_RANK[s.density] for s in self.slides]
            first = ranks[0]
            median = sorted(ranks)[len(ranks) // 2]
            if first == 2:
                out.append(f"idea '{self.title}': opens on a high-density slide "
                           f"({self.slides[0].template.name}). Land first, "
                           f"then build")
            elif first > median:
                out.append(f"idea '{self.title}': the first slide is denser than "
                           f"the idea's median. Move a lighter slide first")

            has_app = any(s.template.name.startswith("APPLICATION")
                          for s in self.slides)
            if n >= 5 and not has_app:
                out.append(f"idea '{self.title}': {n} slides and no APPLICATION. "
                           f"An idea this long owes the room one concrete "
                           f"consequence")
            elif has_app:
                pos = next(i for i, s in enumerate(self.slides)
                           if s.template.name.startswith("APPLICATION")) / max(1, n - 1)
                if pos < 0.5:
                    out.append(f"idea '{self.title}': the APPLICATION lands at "
                               f"{pos:.0%}. Before the mechanism is understood it "
                               f"means nothing; place it past 55%")
                elif pos > 0.9:
                    out.append(f"idea '{self.title}': the APPLICATION lands at "
                               f"{pos:.0%}, which reads as an afterthought")

            for i in range(len(self.slides) - 1):
                if (self.slides[i].template.is_relief
                        and self.slides[i + 1].template.is_relief):
                    out.append(f"idea '{self.title}': two relief slides in a row "
                               f"at {i+1}. The thread goes slack")

            for i, s in enumerate(self.slides):
                if s.template.has_header:
                    out.append(f"idea '{self.title}' slide {i+1}: "
                               f"{s.template.name} carries a header inside an "
                               f"idea. Only the opener does")
        return out


@dataclass
class Deck:
    title: str
    byline: str = ""
    ideas: list[Idea] = field(default_factory=list)
    title_slide: Slide | None = None
    closing: Slide | None = None

    def slides(self) -> list[Slide]:
        out = [self.title_slide] if self.title_slide else []
        for i in self.ideas:
            out += i.all_slides()
        if self.closing:
            out.append(self.closing)
        return [s for s in out if s]

    def validate(self, m: Metrics = M) -> dict:
        errors, warnings = [], []

        for idea in self.ideas:
            warnings += idea.problems()

        slides = self.slides()
        for i, s in enumerate(slides, 1):
            for p in s.problems(m):
                # a geometry or fit failure is an error; the rest is advice
                bucket = warnings if any(k in p for k in WARN_MARKERS) else errors
                bucket.append(
                    f"slide {i} ({s.template.name}): {p}")

        # relief spacing across the whole deck
        gap = 0
        for i, s in enumerate(slides, 1):
            gap = 0 if s.template.is_relief else gap + 1
            if gap == 8:
                warnings.append(f"slide {i}: eight consecutive dense slides. "
                                f"The room needs somewhere to rest")
                gap = 0

        # template variety: the same layout four times running is a rhythm the
        # eye stops reading
        run, prev = 1, None
        for i, s in enumerate(slides, 1):
            if s.template.name == prev:
                run += 1
                if run == 4:
                    warnings.append(f"slide {i}: {prev} four times in a row. "
                                    f"Alternate FIGURE_LEFT and FIGURE_RIGHT, or "
                                    f"vary the evidence")
            else:
                run, prev = 1, s.template.name

        asides = sum(1 for s in slides if s.template.name == "ASIDE_LIGHT")
        if asides > 2:
            warnings.append(f"{asides} ASIDE_LIGHT slides. One or two is a "
                            f"human touch; more is a different talk")

        return {"errors": errors, "warnings": warnings,
                "slides": len(slides), "ideas": len(self.ideas),
                "ok": not errors}

    def report(self, m: Metrics = M) -> str:
        v = self.validate(m)
        lines = [f"{v['slides']} slides across {v['ideas']} ideas",
                 f"errors {len(v['errors'])}   warnings {len(v['warnings'])}", ""]
        for e in v["errors"]:
            lines.append(f"  ERROR  {e}")
        for w in v["warnings"]:
            lines.append(f"  warn   {w}")
        return "\n".join(lines)
