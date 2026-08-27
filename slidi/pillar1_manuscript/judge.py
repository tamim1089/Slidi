#!/usr/bin/env python3
"""The judge harness: pillar 1's narrow yes-or-no checks.

The deterministic gate catches structure and banned words. It cannot see whether an analogy
lands, whether a voice sounds human, whether a result was worked rather than asserted. Those
are the forty-two principles marked judge in rubric/eighty-principles.yaml. This harness
poses each of them, but never as an open question.

The system does all the deciding here. For every judge principle it picks, in plain code:
  - the one field of the manuscript the question is asked about,
  - whether the question even applies to this manuscript,
  - the exact narrow wording, shaped so a small model can barely get it wrong.

The model does one thing: read one field, answer yes or no. It never designs, never rewrites,
never sees the whole deck at once. That is the thesis in miniature. A weak judge is enough,
because the question is narrow and the field is small.

A yes means the field satisfies the principle. A no is a fail, returned for a rewrite.

What runs today with no credentials:
  - build_plan: the full list of questions and the field each is asked about.
  - coverage: the check that every judge principle in the rubric has a question.
  - the run loop driven by any Model, including the FakeJudge in the selftest.

What needs credentials:
  - a real model behind Model.judge, to actually answer the questions.

Usage:
    python3 judge.py --selftest              # plan and run with a fake judge, no network
    python3 judge.py --plan examples/git.yaml    # print every question and its field
    python3 judge.py --coverage              # confirm all judge principles are posed
"""
from __future__ import annotations

import os
import re
import sys
from dataclasses import dataclass, field
from typing import Callable, Optional

try:
    import yaml
except ImportError:
    print("needs PyYAML: pip install pyyaml", file=sys.stderr)
    raise SystemExit(2)

HERE = os.path.dirname(os.path.abspath(__file__))
SLIDI = os.path.dirname(HERE)
ROOT = os.path.dirname(SLIDI)
RUBRIC_PATH = os.path.join(ROOT, "rubric", "eighty-principles.yaml")


# ---- Reading text out of a manuscript. Deterministic, no model. ----

def _get(idea: dict, *names: str) -> str:
    """First non-empty string field on an idea, in the order named."""
    for n in names:
        v = idea.get(n)
        if isinstance(v, str) and v.strip():
            return v.strip()
    return ""


def _worked(idea: dict) -> str:
    we = idea.get("worked_example")
    if isinstance(we, dict):
        parts = [we.get("body", ""), we.get("check", "")]
        return "\n".join(p for p in parts if isinstance(p, str) and p.strip())
    return ""


def _join_ideas(doc: dict, *names: str) -> str:
    """One field gathered across every idea, for a deck-wide or manuscript-wide question."""
    out = []
    for idea in doc.get("ideas", []) or []:
        t = _get(idea, *names)
        if t:
            out.append(t)
    return "\n".join(out)


def _last_idea(doc: dict) -> dict:
    ideas = doc.get("ideas", []) or []
    return ideas[-1] if ideas else {}


# Extractors share one signature: (doc, idea) -> str. For a deck or manuscript question,
# idea is None and the extractor reads the deck.

def x_analogy(doc, idea): return _get(idea, "analogy")
def x_plain(doc, idea): return _get(idea, "plain")
def x_formal(doc, idea): return _get(idea, "formal")
def x_worked(doc, idea): return _worked(idea)
def x_caveats(doc, idea): return _get(idea, "caveats")
def x_voice(doc, idea): return _get(idea, "narration", "plain")
def x_intuition(doc, idea): return _get(idea, "analogy", "intuition")
def x_narration(doc, idea): return _get(idea, "narration")
def x_plain_worked(doc, idea): return "\n".join(t for t in (_get(idea, "plain"), _worked(idea)) if t)
def x_plain_keep(doc, idea): return "\n".join(t for t in (_get(idea, "plain"), _get(idea, "keep_sentence")) if t)
def x_formal_plain(doc, idea): return "\n".join(t for t in (_get(idea, "formal"), _get(idea, "plain")) if t)
def x_idea_alone(doc, idea): return "\n".join(t for t in (_get(idea, "plain"), _get(idea, "keep_sentence"), _get(idea, "gain")) if t)


def x_spine_map_gains(doc, idea):
    return "\n".join(t for t in (doc.get("spine", ""), doc.get("map", ""), _join_ideas(doc, "gain")) if t)
def x_spine_keeps(doc, idea):
    return "\n".join(t for t in (doc.get("spine", ""), _join_ideas(doc, "keep_sentence")) if t)
def x_map_keeps(doc, idea):
    return "\n".join(t for t in (doc.get("map", ""), _join_ideas(doc, "keep_sentence")) if t)
def x_map(doc, idea): return (doc.get("map", "") or "").strip()
def x_spine_map(doc, idea):
    return "\n".join(t for t in (doc.get("spine", ""), doc.get("map", "")) if t)
def x_end(doc, idea):
    last = _last_idea(doc)
    return "\n".join(t for t in (_get(last, "gain"), _get(last, "keep_sentence")) if t)
def x_all_keeps(doc, idea): return _join_ideas(doc, "keep_sentence")
def x_all_narration(doc, idea): return _join_ideas(doc, "narration")
def x_all_gains_keeps(doc, idea):
    return "\n".join(t for t in (_join_ideas(doc, "gain"), _join_ideas(doc, "keep_sentence")) if t)
def x_history_pool(doc, idea):
    return "\n".join(t for t in (_join_ideas(doc, "narration"), _join_ideas(doc, "plain")) if t)


# ---- Applies predicates ----

def always(text: str) -> bool:
    return bool(text.strip())


def has_digit(text: str) -> bool:
    return any(c.isdigit() for c in text)


_HISTORY = re.compile(r"\b(18|19|20)\d\d\b|\b(history|historically|originally|invented|"
                      r"first introduced|was created|came from)\b", re.IGNORECASE)


def has_history(text: str) -> bool:
    return _HISTORY.search(text) is not None


# ---- The plan: one spec per judge principle. The system, not the model, wrote these. ----

@dataclass
class JudgeSpec:
    pid: int
    scope: str                 # "idea", "manuscript", or "deck"
    question: str
    extract: Callable
    applies: Callable = always


# Marginal questions carry an explicit not-applicable out, so the small model does not fail a
# field for lacking something the field was never meant to hold.
SPECS: list[JudgeSpec] = [
    # Per idea.
    JudgeSpec(1, "idea", "Does this connect the idea to something a beginner already knows, using no unexplained technical term?", x_analogy),
    JudgeSpec(5, "idea", "Does this give each part of the expression a plain-language name beside it? Answer yes if it introduces no symbol.", x_formal),
    JudgeSpec(7, "idea", "Is the result worked step by step here, rather than only stated as true?", x_worked),
    JudgeSpec(9, "idea", "Does the main point come out of the steps shown, rather than being announced for the reader to memorize?", x_worked),
    JudgeSpec(12, "idea", "Does this read like a person thinking clearly, not a machine imitating one?", x_voice),
    JudgeSpec(15, "idea", "Is this free of grand openers, importance claims, and self-praise?", x_voice),
    JudgeSpec(17, "idea", "Does every sentence here add a fact, build intuition, or link two ideas, with none idle?", x_plain),
    JudgeSpec(18, "idea", "Is a real person present behind these words?", x_voice),
    JudgeSpec(19, "idea", "If something here is surprising or easy to get wrong, is it named openly rather than hidden? Answer yes if nothing here is surprising.", x_narration),
    JudgeSpec(20, "idea", "Is the limit or exception stated directly and in plain words, not buried?", x_caveats),
    JudgeSpec(25, "idea", "Does the intuitive picture get a chance to land before any formal statement?", x_intuition),
    JudgeSpec(36, "idea", "Does this keep the claim accurate, even where a smoother sentence would bend the truth?", x_plain),
    JudgeSpec(37, "idea", "Would this leave a beginner able to rebuild the idea on their own?", x_plain_worked),
    JudgeSpec(38, "idea", "Does this explain fully without talking down and without padding?", x_voice),
    JudgeSpec(43, "idea", "Is a specific, picturable value given before it is turned into a general rule? Answer yes if no quantity appears.", x_worked, has_digit),
    JudgeSpec(46, "idea", "If a wrong turn is mentioned, is its fix shown rather than smoothed away? Answer yes if no wrong turn is mentioned.", x_narration),
    JudgeSpec(47, "idea", "Is the raw result kept apart from the meaning read into it?", x_worked),
    JudgeSpec(52, "idea", "Is it clear which fact here is the one to keep and which is background?", x_plain_keep),
    JudgeSpec(53, "idea", "Where a symbol or convention is chosen, is the reason given briefly? Answer yes if none is chosen.", x_formal),
    JudgeSpec(55, "idea", "Does the formal statement stay tied to what it means in plain terms?", x_formal_plain),
    JudgeSpec(56, "idea", "Is the tone one colleague explaining honest work to another, not an authority handing down verdicts?", x_voice),
    JudgeSpec(57, "idea", "Are the hard or satisfying parts named plainly, without drama crowding out the substance?", x_narration),
    JudgeSpec(62, "idea", "Is this the simplest case that still shows the essential feature, rather than an over-general one?", x_worked),
    JudgeSpec(63, "idea", "Where a quantity appears, is it given a real number or range? Answer yes if no quantity appears.", x_worked, has_digit),
    JudgeSpec(64, "idea", "Is the general shape of the result described before the exact numbers? Answer yes if there are no numbers.", x_worked, has_digit),
    JudgeSpec(65, "idea", "Is the real behavior kept separate from any side effect of the tool or method? Answer yes if this distinction does not arise.", x_plain_worked),
    JudgeSpec(69, "idea", "Is the behavior shown first and the name attached to what was just shown?", x_plain),
    JudgeSpec(70, "idea", "Are the starting point, the direction of change, and the end state kept clear?", x_plain),
    JudgeSpec(73, "idea", "Is the idea itself explained here, rather than left to a citation to carry?", x_plain_worked),
    JudgeSpec(76, "idea", "Is the ordinary work of running and checking shown, not skipped over?", x_worked),
    JudgeSpec(79, "idea", "Does this idea make sense read on its own, restating what it needs from earlier?", x_idea_alone),
    # Once over the whole manuscript.
    JudgeSpec(22, "manuscript", "Where history is told, is it a chain of cause and effect rather than a list of names and dates? Answer yes if no history is told.", x_history_pool, has_history),
    JudgeSpec(23, "manuscript", "Is any history here kept only where it explains a present result? Answer yes if no history is told.", x_history_pool, has_history),
    JudgeSpec(32, "manuscript", "Across these ideas, are central facts restated where they are needed rather than assumed remembered?", x_all_keeps),
    JudgeSpec(66, "manuscript", "If a first explanation that did not hold is mentioned, is it shown being replaced rather than hidden? Answer yes if none is mentioned.", x_all_narration),
    JudgeSpec(77, "manuscript", "When an earlier fact finally explains a later result, is that payoff allowed to land?", x_all_gains_keeps),
    # Once over the deck.
    JudgeSpec(39, "deck", "Taken together, does this leave the reader with the means to reach answers, not only the answers themselves?", x_spine_map_gains),
    JudgeSpec(40, "deck", "Could a reader rebuild these ideas without the deck in front of them?", x_spine_keeps),
    JudgeSpec(59, "deck", "Do consistent wording and plain restatements make any part easy to find and understand later?", x_map_keeps),
    JudgeSpec(72, "deck", "Does the opening map place the topic without turning into a list or catalogue?", x_map),
    JudgeSpec(78, "deck", "Does the ending state what was achieved and what still limits it, with no victory lap?", x_end),
    JudgeSpec(80, "deck", "Is everything here shaped by the one aim that the reader can reach the answer alone?", x_spine_map),
]

SPEC_BY_ID = {s.pid: s for s in SPECS}


def judge_principle_ids(rubric_path: str = RUBRIC_PATH) -> list[int]:
    """The ids of every principle marked judge in the rubric. The rubric is the source."""
    with open(rubric_path, encoding="utf-8") as f:
        doc = yaml.safe_load(f)
    return [p["id"] for p in doc.get("principles", []) if p.get("check") == "judge"]


def coverage(rubric_path: str = RUBRIC_PATH) -> tuple[list[int], list[int]]:
    """Which judge principles have a question and which do not. A missing one is a hole in
    the harness, so the selftest and the pipeline can refuse to run until it is filled."""
    wanted = set(judge_principle_ids(rubric_path))
    have = set(SPEC_BY_ID)
    missing = sorted(wanted - have)
    extra = sorted(have - wanted)
    return missing, extra


# ---- Building the plan and running it ----

@dataclass
class Question:
    pid: int
    scope: str
    where: str          # "deck", "manuscript", or "idea:<id>"
    question: str
    field_text: str
    applies: bool


@dataclass
class Fail:
    pid: int
    where: str
    question: str
    field_text: str
    note: str = "judge answered no"


def build_plan(doc: dict, ask_all: bool = False) -> list[Question]:
    """Every question the harness will pose, and the field each reads. Deterministic. When
    a question does not apply and ask_all is False, it is still listed, marked applies=False,
    and later skipped without a model call, so the model surface stays as small as it can."""
    plan: list[Question] = []
    ideas = doc.get("ideas", []) or []
    for spec in SPECS:
        if spec.scope == "idea":
            for idea in ideas:
                text = spec.extract(doc, idea)
                applies = bool(text.strip()) and spec.applies(text)
                plan.append(Question(spec.pid, spec.scope, f"idea:{idea.get('id', '?')}",
                                     spec.question, text, applies or ask_all))
        else:
            text = spec.extract(doc, None)
            applies = bool(text.strip()) and spec.applies(text)
            where = "deck" if spec.scope == "deck" else "manuscript"
            plan.append(Question(spec.pid, spec.scope, where, spec.question, text,
                                 applies or ask_all))
    return plan


@dataclass
class JudgeReport:
    fails: list           # list[Fail]
    asked: int            # model calls made
    skipped: int          # questions that did not apply
    errors: list = field(default_factory=list)   # (pid, where, message)

    @property
    def passed(self) -> bool:
        return not self.fails and not self.errors


def run(doc: dict, model, ask_all: bool = False, verbose: bool = False) -> JudgeReport:
    """Pose every applicable judge question to the model, one field at a time, and collect
    the fails. A model that cannot read its own answer is recorded as an error, not a pass,
    so a broken judge never waves a manuscript through."""
    plan = build_plan(doc, ask_all=ask_all)
    fails: list[Fail] = []
    errors: list = []
    asked = 0
    skipped = 0
    for q in plan:
        if not q.applies or not q.field_text.strip():
            skipped += 1
            continue
        try:
            satisfied = model.judge(q.question, q.field_text)
        except Exception as e:   # a bad or unreadable answer is a hard stop for this field
            errors.append((q.pid, q.where, str(e)))
            if verbose:
                print(f"  [err ] p{q.pid:<2} {q.where:<16} {e}")
            continue
        asked += 1
        if satisfied:
            if verbose:
                print(f"  [pass] p{q.pid:<2} {q.where:<16}")
        else:
            fails.append(Fail(q.pid, q.where, q.question, q.field_text))
            if verbose:
                print(f"  [FAIL] p{q.pid:<2} {q.where:<16} {q.question}")
    return JudgeReport(fails, asked, skipped, errors)


def format_fails(report: JudgeReport) -> str:
    """The judge fails as feedback for the writer, the same address-by-address shape the
    generator uses for the deterministic gate."""
    lines = []
    for f in report.fails:
        snippet = f.field_text.strip().replace("\n", " ")
        if len(snippet) > 90:
            snippet = snippet[:87] + "..."
        lines.append(f"- {f.where}: principle {f.pid}. {f.question} "
                     f"The field reads: {snippet!r}. Rewrite it so the answer is yes.")
    for pid, where, msg in report.errors:
        lines.append(f"- {where}: principle {pid} could not be judged ({msg}).")
    return "\n".join(lines)


# ---- selftest: plan, coverage, and a run with a fake judge, no network ----

class _FakeJudge:
    """A stand-in Model. It answers no when a field carries a planted marker, yes otherwise,
    so the run loop can be proven to catch a fail and to pass a clean field. No network."""

    def __init__(self, fail_marker: str = "FAILME"):
        self.fail_marker = fail_marker
        self.calls = 0

    def write_manuscript(self, topic, feedback=""):
        raise NotImplementedError

    def judge(self, principle, field_text):
        self.calls += 1
        return self.fail_marker not in field_text

    def pick(self, options, context):
        return options[0]


def _sample_doc() -> dict:
    return {
        "subject": "Git and GitHub fluency",
        "audience": "has never used version control",
        "spine": "Every git command adds a node to a graph or moves a pointer.",
        "map": "Version control is how a team edits the same files without overwriting each other.",
        "sources": [{"id": "progit", "title": "Pro Git", "url": "https://git-scm.com/book"}],
        "ideas": [
            {"id": "snapshots", "difficulty": 1, "new_terms": ["commit"],
             "analogy": "A row of photographs of your project, one per save.",
             "plain": "A commit is one photograph of every file, with a note pointing at the one before.",
             "worked_example": {"body": "Save three files and commit. Change one and commit again."},
             "figure": {"need": "commits over time", "supports_claim": "a commit is a snapshot", "source_hint": "progit"},
             "formal": "a commit is a snapshot plus a pointer to the commit before it",
             "keep_sentence": "A commit is a snapshot with a pointer to the one before it.",
             "gain": "The reader can say what a commit is.",
             "narration": "Ask who has saved a file named report final v3. That instinct is the idea."},
            {"id": "branches", "difficulty": 2, "depends_on": ["snapshots"], "new_terms": ["branch"],
             "analogy": "A sticky note you move from one commit to another.",
             "plain": "A branch is a small pointer to one commit.",
             "worked_example": {"body": "Make a branch, commit once, watch the pointer move."},
             "figure": {"need": "a branch label", "supports_claim": "a branch is a pointer", "source_hint": "progit"},
             "formal": "a branch is a named reference that holds one commit identifier",
             "keep_sentence": "A branch is a movable pointer to a commit.",
             "gain": "The reader can say what a branch is."},
        ],
    }


def selftest() -> int:
    ok = True

    def check(name, cond):
        nonlocal ok
        if not cond:
            ok = False
        print(f"  [{'ok' if cond else 'BROKEN'}] {name}")

    # Coverage: every judge principle in the rubric has a question, and there are no strays.
    missing, extra = coverage()
    check(f"every judge principle is posed (missing {missing})", missing == [])
    check(f"no stray questions (extra {extra})", extra == [])
    check("forty-two judge principles are covered", len(judge_principle_ids()) == 42)

    doc = _sample_doc()
    plan = build_plan(doc)
    check("plan has deck questions", any(q.scope == "deck" for q in plan))
    check("plan has per-idea questions for both ideas",
          len({q.where for q in plan if q.scope == "idea"}) == 2)
    # History does not apply to this deck, so those questions are marked not applicable.
    hist = [q for q in plan if q.pid in (22, 23)]
    check("history questions do not apply here", all(not q.applies for q in hist))

    # A clean manuscript passes with a fake judge that always says yes.
    rep = run(doc, _FakeJudge(fail_marker="NOPE_NOT_PRESENT"))
    check("clean manuscript passes the judge", rep.passed)
    check("the judge asked real questions", rep.asked > 0)
    check("some questions were skipped as not applicable", rep.skipped > 0)

    # Plant a marker in one field and the matching question fails.
    bad = _sample_doc()
    bad["ideas"][0]["plain"] = "A commit is a snapshot. FAILME this line is idle filler."
    rep2 = run(bad, _FakeJudge(fail_marker="FAILME"))
    check("a planted fault is caught", not rep2.passed)
    check("the fail names the idea", any(f.where == "idea:snapshots" for f in rep2.fails))
    fb = format_fails(rep2)
    check("fails render as writer feedback", "principle" in fb and "Rewrite" in fb)

    # A judge that cannot answer is recorded as an error, never as a pass.
    class Broken:
        def judge(self, q, t): raise ValueError("garbled answer")
        def write_manuscript(self, *a, **k): raise NotImplementedError
        def pick(self, *a, **k): raise NotImplementedError
    rep3 = run(doc, Broken())
    check("an unreadable judge is an error, not a pass", not rep3.passed and rep3.errors)

    # ask_all forces even the not-applicable questions to the model.
    rep4 = run(doc, _FakeJudge(fail_marker="NOPE"), ask_all=True)
    check("ask_all poses more questions than the default", rep4.asked > rep.asked)

    print("SELFTEST", "OK" if ok else "BROKEN")
    return 0 if ok else 1


def _print_plan(path: str) -> int:
    with open(path, encoding="utf-8") as f:
        doc = yaml.safe_load(f)
    plan = build_plan(doc)
    posed = [q for q in plan if q.applies and q.field_text.strip()]
    print(f"{path}: {len(posed)} questions posed, {len(plan) - len(posed)} not applicable\n")
    for q in plan:
        mark = "ask " if (q.applies and q.field_text.strip()) else "skip"
        print(f"[{mark}] p{q.pid:<2} {q.where:<16} {q.question}")
    return 0


def main(argv: list[str]) -> int:
    if not argv:
        print(__doc__)
        return 0
    if argv[0] == "--selftest":
        return selftest()
    if argv[0] == "--coverage":
        missing, extra = coverage()
        n = len(judge_principle_ids())
        print(f"judge principles in rubric: {n}")
        print(f"covered: {n - len(missing)}   missing: {missing}   extra: {extra}")
        return 0 if not missing else 1
    if argv[0] == "--plan":
        if len(argv) < 2:
            print("give a manuscript path", file=sys.stderr)
            return 2
        return _print_plan(argv[1])
    print(__doc__)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
