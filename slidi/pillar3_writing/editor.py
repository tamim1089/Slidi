#!/usr/bin/env python3
"""The editor pass.

Pillar 3 sits on top of the deterministic prose gate at slidi/gate/prose_checker.py.
The gate says what is wrong. The editor loops: it finds the offending sentences, hands
each one plus the exact rules it broke to the model, takes the rewrite back, and runs the
gate again. It stops when the gate is clean or a small attempt count runs out.

The point is the same point as the whole project. The gate decides, not the model. The
model never judges whether a rewrite is good enough and never chooses what to fix. It is
handed one sentence and a short list of broken rules, and it returns one sentence. The
deterministic re-check owns the verdict, so a weak model cannot talk its way past a fail.
It either produces text the rules accept or the render stays blocked.

What the model touches here is tiny. One verb, rewrite, over one sentence at a time,
guided by the principle ids the gate already found. Everything around it is plain code:
splitting sentences, mapping a hit to the sentence that holds it, splicing the rewrite
back without disturbing a single clean sentence, counting attempts, calling the gate.

Status today: the loop runs for real against any Rewriter. With no model attached the
NotConfigured stub raises the moment a rewrite is needed, so clean text passes through
untouched and dirty text reports what a model would be asked to fix. Attach a Claude
Sonnet client that implements rewrite (see slidi/DECISIONS.md) and the loop closes.

Usage:
    python3 editor.py FILE          report the offending sentences and the fix guidance
    python3 editor.py --selftest    exercise the deterministic loop with fake rewriters
"""
from __future__ import annotations

import os
import re
import sys
from dataclasses import dataclass, field
from typing import Callable, Iterable, Protocol

HERE = os.path.dirname(os.path.abspath(__file__))
GATE = os.path.normpath(os.path.join(HERE, "..", "gate"))
if GATE not in sys.path:
    sys.path.insert(0, GATE)
import prose_checker  # noqa: E402  the deterministic gate this pass rides on

Hit = prose_checker.Hit

DEFAULT_MAX_ATTEMPTS = 4


# --- The authoritative voice. ---
# The deck's voice is the human writing skill the user placed in this directory. It is the
# system prompt for any real rewrite client, set once, so every rewrite is held to the whole
# author model rather than a phrase list. GUIDANCE below is the immediate per-fault fix the
# gate found; this skill is the deeper standard the rewrite is judged against; VOICE.md
# distills both for a human. The deterministic prose gate stays the hard floor either way.
VOICE_AUTHORITY = os.path.join(HERE, "HUMAN-WRITING-SKILL.md")


def voice_authority() -> str:
    """The human writing skill text. A real rewrite client sets this as its system prompt."""
    with open(VOICE_AUTHORITY, encoding="utf-8") as f:
        return f.read()


def build_rewrite_system_prompt() -> str:
    """What a real rewrite client sets as its system prompt, once. The skill is the voice the
    rewrite is held to; build_rewrite_prompt carries the one sentence and its faults."""
    return (
        "You rewrite one sentence at a time for a slide deck, holding to the writing skill "
        "below. Preserve the meaning and the facts. Return only the rewritten sentence.\n\n"
        + voice_authority()
    )


# --- The fix guidance the system hands the model, per principle the gate can flag. ---
# name and a positive instruction for every principle prose_checker.check_text can emit.
# The instruction is the whole design input for a rewrite: the system already found the
# fault, so the model is told what to make true, not asked what is wrong. These stay in
# step with pillar3_writing/VOICE.md, the fuller catalogue for a human.
GUIDANCE: dict[int, tuple[str, str]] = {
    8: ("derivations-complete",
        "Show the step instead of skipping it. Replace the hand-wave with the actual "
        "line of work that reaches the result."),
    13: ("ban-hollow-devices",
         "Delete the device or filler. Split one clause into two plain sentences. "
         "No em dash, no semicolon, no stock phrase standing in for a thought."),
    14: ("never-announce-explanation",
         "Cut the announcement and state the thing itself. Drop the framing clause and "
         "keep only what it was about to introduce."),
    16: ("short-plain-words",
         "Swap the long word for the short one that means the same, unless the long word "
         "is the real name of the thing."),
    21: ("never-oversell",
         "Drop the hype word. State the claim at the strength the evidence supports and "
         "no higher."),
    41: ("vary-sentence-length",
         "Break one long sentence into a short one. Let the hardest point land in the "
         "fewest words."),
    48: ("active-and-direct",
         "Name who does the action. Turn a passive construction into a direct one where "
         "the doer comes first."),
    49: ("no-vague-quantifiers",
         "Give the real amount. Replace the vague quantifier with the number you mean."),
    50: ("transitions-carry-logic",
         "Replace the empty connector with the reason the next idea follows. Say why, "
         "not merely that something changed."),
    68: ("no-rhetorical-filler-questions",
         "Turn the question into the statement it implies, unless its answer is the very "
         "next sentence."),
}


@dataclass
class Violation:
    """One broken rule, tied to the sentence that broke it. This is the model's whole
    brief for a rewrite: the id, the plain name, what to make true, and the exact text
    the gate matched so the model can see the fault it is fixing."""
    principle: int
    name: str
    severity: str
    match: str
    note: str
    guidance: str

    def brief(self) -> str:
        return f"p{self.principle} {self.name}: {self.guidance} [found: {self.match!r}]"


class Rewriter(Protocol):
    """The one verb the editor calls. Given a sentence and the rules it broke, return a
    sentence that keeps the meaning and breaks none of them."""
    def rewrite(self, text: str, violations: list[Violation]) -> str: ...


class RewriteModel(Rewriter, Protocol):
    """The orchestrator's Model with one more verb. A single real client satisfies both
    this and slidi/orchestrator.py Model, so writing, judging, picking, and rewriting are
    the same model wearing four narrow hats."""
    def write_manuscript(self, topic: str, feedback: str) -> dict: ...
    def judge(self, principle: str, field_text: str) -> bool: ...
    def pick(self, options: list, context: str): ...


class NotConfigured:
    """Mirrors slidi/orchestrator.py NotConfigured, plus the editor's rewrite verb. It
    never guesses. Attach a real Claude Sonnet client (slidi/DECISIONS.md) whose rewrite
    sends build_rewrite_prompt to the model and returns the one sentence it gives back."""

    def _blocked(self, what: str):
        raise NotImplementedError(
            f"{what} needs the model client. Set credentials and attach a RewriteModel. "
            "editor.rewrite is the touch point. Its prompt is build_rewrite_prompt."
        )

    def write_manuscript(self, topic, feedback): self._blocked("write_manuscript")
    def judge(self, principle, field_text): self._blocked("judge")
    def pick(self, options, context): self._blocked("pick")
    def rewrite(self, text, violations): self._blocked("rewrite")


def build_rewrite_prompt(text: str, violations: list[Violation]) -> str:
    """The exact prompt a real rewrite call should send. Deterministic, so the model's
    input is fixed by the system and only its wording is free."""
    lines = [
        "Rewrite the sentence below so it breaks none of the listed rules.",
        "Change only what the rules point at. Keep the meaning, the facts, and a plain,",
        "human voice. Return only the rewritten sentence, with nothing before or after.",
        "",
        f"Sentence: {text}",
        "",
        "Rules it breaks:",
    ]
    for v in violations:
        lines.append(f"  - {v.brief()}")
    return "\n".join(lines)


# --- Deterministic sentence machinery. No model, no guessing. ---

_SENT_END = re.compile(r"[.!?]+")


def sentence_spans(text: str) -> list[tuple[int, int]]:
    """Tile the text into sentence spans that reconstruct it exactly. Each span carries
    its terminal punctuation and the whitespace that trails it, so joining every span
    returns the original string character for character."""
    spans: list[tuple[int, int]] = []
    start = 0
    n = len(text)
    for m in _SENT_END.finditer(text):
        end = m.end()
        while end < n and text[end].isspace():
            end += 1
        spans.append((start, end))
        start = end
    if start < n:
        spans.append((start, n))
    if not spans:
        spans.append((0, n))
    return spans


def _line_starts(text: str) -> list[int]:
    starts = [0]
    for i, ch in enumerate(text):
        if ch == "\n":
            starts.append(i + 1)
    return starts


def _offset_of(hit: Hit, starts: list[int], text: str) -> int:
    """Absolute offset of a hit from its 1-based line and column. The gate reports column
    as (match start in the line) + 1, so column minus one is the in-line offset."""
    line = hit.line
    if line < 1:
        return 0
    if line - 1 >= len(starts):
        return len(text)
    off = starts[line - 1] + max(0, hit.col - 1)
    return min(off, len(text))


def _span_index(spans: list[tuple[int, int]], off: int) -> int | None:
    for i, (s, e) in enumerate(spans):
        if s <= off < e:
            return i
    if spans and off >= spans[-1][1]:
        return len(spans) - 1
    return None


def _find_by_match(text: str, spans: list[tuple[int, int]], needle: str) -> int | None:
    if not needle:
        return None
    at = text.find(needle)
    if at < 0:
        return None
    return _span_index(spans, at)


def _to_violation(hit: Hit) -> Violation:
    name, guidance = GUIDANCE.get(hit.principle, (f"principle-{hit.principle}", hit.note))
    return Violation(hit.principle, name, hit.severity, hit.match, hit.note, guidance)


def map_hits_to_sentences(text: str, hits: Iterable[Hit]) -> dict[int, list[Violation]]:
    """Group hits by the sentence that holds them. A hit with no line (a whole-passage
    warn) belongs to no single sentence and is left out of the rewrite driver."""
    spans = sentence_spans(text)
    starts = _line_starts(text)
    groups: dict[int, list[Violation]] = {}
    for h in hits:
        if h.line <= 0:
            continue
        off = _offset_of(h, starts, text)
        idx = _span_index(spans, off)
        if idx is None:
            idx = _find_by_match(text, spans, h.match)
        if idx is None:
            continue
        s, e = spans[idx]
        if h.match and h.match not in text[s:e]:
            alt = _find_by_match(text, spans, h.match)
            if alt is not None:
                idx = alt
        groups.setdefault(idx, []).append(_to_violation(h))
    return groups


def _rewrite_offending(text: str, groups: dict[int, list[Violation]],
                       rewriter: Rewriter) -> str:
    """Rewrite only the sentences in groups. Every other sentence is copied through
    untouched, and the whitespace around a rewritten sentence is preserved."""
    spans = sentence_spans(text)
    out: list[str] = []
    for idx, (s, e) in enumerate(spans):
        seg = text[s:e]
        if idx in groups:
            core = seg.strip()
            lead = seg[: len(seg) - len(seg.lstrip())]
            trail = seg[len(seg.rstrip()):]
            new_core = rewriter.rewrite(core, groups[idx]).strip()
            out.append(lead + new_core + trail)
        else:
            out.append(seg)
    return "".join(out)


# --- The result of a pass and of the whole edit. ---

@dataclass
class Pass:
    attempt: int
    fails_before: list[Hit]
    warns_before: list[Hit]
    sentences_rewritten: int


@dataclass
class EditResult:
    text: str
    ok: bool
    attempts: int
    passes: list[Pass] = field(default_factory=list)
    remaining_fails: list[Hit] = field(default_factory=list)
    remaining_warns: list[Hit] = field(default_factory=list)

    @property
    def changed(self) -> bool:
        return self.attempts > 0 and bool(self.passes)


def _split(hits: list[Hit]) -> tuple[list[Hit], list[Hit]]:
    return ([h for h in hits if h.severity == "FAIL"],
            [h for h in hits if h.severity == "WARN"])


def edit(text: str, rewriter: Rewriter, max_attempts: int = DEFAULT_MAX_ATTEMPTS,
         drive_on_warn: bool = False) -> EditResult:
    """Run the gate, rewrite the offending sentences, run the gate again, until clean or
    out of attempts. Fails always drive the loop. Warns drive it too only if asked, but a
    warn sitting in a sentence being rewritten anyway is always handed along as guidance.

    The loop halts on three conditions, all deterministic: the gate reports no driver
    left, a full pass changes nothing (the model is not helping), or the attempt count
    runs out. The verdict ok is the gate's, not the model's: it is true only when no hard
    fail remains in the final text."""
    if max_attempts < 1:
        raise ValueError("max_attempts must be at least 1")

    passes: list[Pass] = []
    for attempt in range(1, max_attempts + 1):
        fails, warns = _split(prose_checker.check_text(text))
        drivers = fails + warns if drive_on_warn else list(fails)
        if not drivers:
            break
        groups = map_hits_to_sentences(text, drivers)
        # A sentence already being rewritten for a fail clears its warns in the same pass.
        _attach_colocated_warns(text, groups, warns, drive_on_warn)
        if not groups:
            break
        new_text = _rewrite_offending(text, groups, rewriter)
        passes.append(Pass(attempt, fails, warns, len(groups)))
        if new_text == text:
            break
        text = new_text

    fails, warns = _split(prose_checker.check_text(text))
    return EditResult(text=text, ok=not fails, attempts=len(passes), passes=passes,
                      remaining_fails=fails, remaining_warns=warns)


def _attach_colocated_warns(text: str, groups: dict[int, list[Violation]],
                            warns: list[Hit], drive_on_warn: bool) -> None:
    """A sentence already being rewritten for a fail should clear its warns in the same
    pass, so fold in any warn that lands on a sentence already in groups."""
    if drive_on_warn or not warns or not groups:
        return
    warn_groups = map_hits_to_sentences(text, warns)
    for idx, vs in warn_groups.items():
        if idx in groups:
            groups[idx].extend(vs)


def edit_document(fields: Iterable[tuple[str, str]], rewriter: Rewriter,
                  max_attempts: int = DEFAULT_MAX_ATTEMPTS,
                  drive_on_warn: bool = False) -> dict[str, EditResult]:
    """Run the editor over a set of labelled prose fields, for example every prose field
    of a manuscript idea or every text slot of a slide. Returns one result per label."""
    return {label: edit(text, rewriter, max_attempts, drive_on_warn)
            for label, text in fields}


# --- Reporting. ---

def report(result: EditResult, label: str = "text") -> None:
    tag = "CLEAN" if result.ok else "BLOCKED"
    print(f"{tag}  {label}  ({result.attempts} pass, "
          f"{len(result.remaining_fails)} fail left, {len(result.remaining_warns)} warn left)")
    for p in result.passes:
        print(f"  pass {p.attempt}: {len(p.fails_before)} fail, {len(p.warns_before)} warn, "
              f"rewrote {p.sentences_rewritten} sentence(s)")
    for h in result.remaining_fails:
        print(f"  [FAIL] p{h.principle:<2} {h.line}:{h.col}  {h.match!r}  {h.note}")


def preview(text: str, drive_on_warn: bool = False) -> int:
    """No model needed. Show the offending sentences and the exact brief a rewrite would
    get. This is what the editor would send, made visible for a human."""
    fails, warns = _split(prose_checker.check_text(text))
    drivers = fails + warns if drive_on_warn else list(fails)
    if not drivers:
        print(f"CLEAN  ({len(warns)} warn, nothing to rewrite)")
        return 0
    groups = map_hits_to_sentences(text, drivers)
    spans = sentence_spans(text)
    print(f"{len(fails)} fail, {len(warns)} warn across {len(groups)} sentence(s):\n")
    for idx in sorted(groups):
        s, e = spans[idx]
        print(f"  sentence: {text[s:e].strip()!r}")
        for v in groups[idx]:
            print(f"    - [{v.severity}] {v.brief()}")
        print()
    print("attach a model to rewrite these. build_rewrite_prompt shows the exact prompt.")
    return 1


# --- Fake rewriters for the selftest. Deterministic, no model. ---

class _CountingRewriter:
    """Wraps a plain function and counts how many times the editor asked for a rewrite."""

    def __init__(self, fn: Callable[[str, list[Violation]], str]):
        self.fn = fn
        self.calls = 0

    def rewrite(self, text: str, violations: list[Violation]) -> str:
        self.calls += 1
        return self.fn(text, violations)


class _SubstitutionRewriter:
    """Applies fixed whole-sentence substitutions. Stands in for a model that does the
    right thing, so the selftest can prove the loop converges to clean text."""

    def __init__(self, subs: dict[str, str]):
        self.subs = subs
        self.calls = 0

    def rewrite(self, text: str, violations: list[Violation]) -> str:
        self.calls += 1
        return self.subs.get(text, text)


class _IdentityRewriter:
    """Returns the sentence unchanged. Stands in for a model that cannot fix the fault,
    so the loop must stop on no progress rather than spin."""

    def __init__(self):
        self.calls = 0

    def rewrite(self, text: str, violations: list[Violation]) -> str:
        self.calls += 1
        return text


class _NeverCleanRewriter:
    """Returns a different still-failing sentence every call, so the loop never converges
    and never stalls. It must be stopped by the attempt cap alone."""

    def __init__(self):
        self.calls = 0

    def rewrite(self, text: str, violations: list[Violation]) -> str:
        self.calls += 1
        return f"It can be shown that step {self.calls} holds."


CLEAN = prose_checker.CLEAN
SLOP = prose_checker.SLOP

_SLOP_FIX = {
    "It's important to note that git is a revolutionary, cutting-edge tool; moreover, "
    "in this section we will delve into several groundbreaking concepts.":
        "Git is a small tool. It rests on three plain ideas.",
    "It can be shown that commits are seamless.":
        "Work one commit by hand and you get the same hash every time.",
}


def selftest() -> int:
    ok = True

    def check(cond: bool, msg: str):
        nonlocal ok
        mark = "ok  " if cond else "FAIL"
        if not cond:
            ok = False
        print(f"  [{mark}] {msg}")

    print("editor selftest\n")

    # 1. Clean text passes straight through. The model is never called, and the text is
    #    returned byte for byte.
    counting = _CountingRewriter(lambda t, v: t)
    r = edit(CLEAN, counting)
    check(r.ok, "clean text reports ok")
    check(counting.calls == 0, "clean text never calls the rewriter")
    check(r.attempts == 0, "clean text runs zero passes")
    check(r.text == CLEAN, "clean text is returned unchanged")

    # 2. Slop converges to clean text with a rewriter that fixes each sentence.
    subs = _SubstitutionRewriter(_SLOP_FIX)
    r = edit(SLOP, subs)
    fails, _ = _split(prose_checker.check_text(r.text))
    check(r.ok, "slop reaches ok")
    check(not fails, "final text has no hard fail from the gate")
    check(r.attempts >= 1, "at least one rewrite pass ran")
    check(subs.calls >= 2, "both offending sentences were sent to the rewriter")
    check(r.text != SLOP, "the text actually changed")

    # 3. Only offending sentences are touched. The clean neighbours stay byte identical.
    mixed = "This part is fine. It can be shown that commits work. This part is also fine."
    fix = _SubstitutionRewriter(
        {"It can be shown that commits work.": "Run the commit and read back the hash."})
    r = edit(mixed, fix)
    check(r.ok, "mixed text reaches ok")
    check(r.text.startswith("This part is fine. "), "leading clean sentence preserved")
    check(r.text.endswith(" This part is also fine."), "trailing clean sentence preserved")
    check("It can be shown" not in r.text, "the one offending sentence was replaced")

    # 4. Reconstruction is lossless when nothing needs a change: spans tile the text.
    for sample in (CLEAN, SLOP, mixed, "", "no terminal punctuation here"):
        spans = sentence_spans(sample)
        joined = "".join(sample[s:e] for s, e in spans)
        check(joined == sample, f"spans reconstruct sample of length {len(sample)}")

    # 5. A rewriter that cannot fix anything stops the loop on no progress, not the cap.
    ident = _IdentityRewriter()
    r = edit(SLOP, ident, max_attempts=9)
    check(not r.ok, "unfixable slop stays blocked")
    check(r.attempts == 1, "no-progress stops after a single pass")
    check(r.remaining_fails, "the fails are reported back, not swallowed")

    # 6. A rewriter that never converges is bounded by the attempt cap.
    never = _NeverCleanRewriter()
    r = edit(SLOP, never, max_attempts=3)
    check(not r.ok, "never-clean slop stays blocked")
    check(r.attempts == 3, "the attempt cap halts the loop")

    # 7. The NotConfigured stub raises the instant a rewrite is needed, and only then.
    stub = NotConfigured()
    r = edit(CLEAN, stub)
    check(r.ok and r.attempts == 0, "stub passes clean text without being called")
    raised = False
    try:
        edit(SLOP, stub)
    except NotImplementedError:
        raised = True
    check(raised, "stub raises on dirty text that needs a rewrite")

    # 8. Hits map to the sentence that holds them, so the right sentence gets rewritten.
    groups = map_hits_to_sentences(SLOP, prose_checker.check_text(SLOP))
    spans = sentence_spans(SLOP)
    hand_wave_here = any(
        "It can be shown" in SLOP[spans[i][0]:spans[i][1]] for i in groups
        if any(v.principle == 8 for v in groups[i]))
    check(hand_wave_here, "the hand-wave fail maps to the sentence that contains it")

    # 9. The rewrite prompt is well formed and carries the broken rules.
    sample_viols = [_to_violation(h) for h in prose_checker.check_text(SLOP)
                    if h.severity == "FAIL"][:2]
    prompt = build_rewrite_prompt("some sentence.", sample_viols)
    check("Sentence: some sentence." in prompt, "prompt carries the sentence")
    check(all(f"p{v.principle}" in prompt for v in sample_viols),
          "prompt names every broken principle")

    print("\nSELFTEST", "OK" if ok else "BROKEN")
    return 0 if ok else 1


def main(argv: list[str]) -> int:
    if not argv:
        print(__doc__)
        return 2
    if argv[0] == "--selftest":
        return selftest()
    worst = 0
    for path in argv:
        with open(path, encoding="utf-8") as f:
            text = f.read()
        print(f"== {path} ==")
        worst = max(worst, preview(text))
        print()
    return worst


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
