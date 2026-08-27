#!/usr/bin/env python3
"""Structural gate for the manuscript.

The second brick of the health gate. It reads a manuscript (the schema in
slidi/pillar1_manuscript/SCHEMA.md) and runs the structural principles with no model in
the loop: the teaching order is present, the ideas form a dependency DAG, difficulty
rises, one new idea at a time, figures name a claim and resolve to a real source, terms
are defined before they are used.

A FAIL sends the manuscript back to pillar 1 to rewrite. It does not reach slides.

Usage:
    python3 manuscript_checker.py MANUSCRIPT.yaml
    python3 manuscript_checker.py --selftest
"""
from __future__ import annotations
import sys
from dataclasses import dataclass

try:
    import yaml
except ImportError:
    print("needs PyYAML: pip install pyyaml", file=sys.stderr)
    raise SystemExit(2)

TEACHING_ORDER = ["analogy", "plain", "worked_example", "figure", "formal"]  # principle 3


@dataclass
class Hit:
    principle: int
    severity: str
    where: str
    note: str


def check(doc: dict) -> list[Hit]:
    hits: list[Hit] = []
    deck_fields = ("spine", "map", "sources", "ideas")
    for f in deck_fields:
        if not doc.get(f):
            hits.append(Hit(10 if f == "map" else 74, "FAIL", "deck", f"missing deck field '{f}'"))
    sources = {s["id"]: s for s in doc.get("sources", []) if isinstance(s, dict) and "id" in s}
    for sid, s in sources.items():
        if not s.get("url"):
            hits.append(Hit(30, "FAIL", f"source:{sid}", "source has no reachable url"))

    ideas = doc.get("ideas", []) or []
    seen_ids: set[str] = set()
    seen_terms: set[str] = set()
    prior_prose: list[str] = []
    last_difficulty = None
    depended_on: set[str] = set()
    order: list[str] = []

    for idea in ideas:
        iid = idea.get("id", "?")

        # 3: the teaching order fields are all present.
        for f in TEACHING_ORDER:
            if f not in idea:
                hits.append(Hit(3, "FAIL", f"idea:{iid}", f"missing teaching step '{f}'"))

        # 75, 58: each idea carries a keep sentence and a named gain.
        for f, p in (("keep_sentence", 75), ("gain", 58)):
            if not idea.get(f):
                hits.append(Hit(p, "FAIL", f"idea:{iid}", f"missing '{f}'"))

        # 60: one idea unit is one idea by construction, so this is not a hard fail. Flag
        # only crowding, when an idea defines many new terms at once, as a soft warn to
        # consider splitting. The hard term rule is 31, first-use, below.
        new_terms = idea.get("new_terms", []) or []
        genuinely_new = [t for t in new_terms if t not in seen_terms]
        if len(genuinely_new) > 3:
            hits.append(Hit(60, "WARN", f"idea:{iid}",
                            f"defines {len(genuinely_new)} new terms at once, consider splitting: {genuinely_new}"))

        # 31: a new term must not have appeared in earlier prose.
        earlier = " ".join(prior_prose).lower()
        for t in genuinely_new:
            if t.lower() in earlier:
                hits.append(Hit(31, "FAIL", f"idea:{iid}",
                                f"term '{t}' is used before its first-use definition"))

        # 24, 26: a hard idea needs both an intuition pass and a mechanism pass.
        if idea.get("hard"):
            for f, p in (("intuition", 25), ("mechanism", 26)):
                if not idea.get(f):
                    hits.append(Hit(p, "FAIL", f"idea:{iid}", f"hard idea missing '{f}' pass"))

        # 28, 67, 27, 30: the figure names its claim and resolves to a real source.
        fig = idea.get("figure")
        if isinstance(fig, dict):
            if not fig.get("need"):
                hits.append(Hit(28, "FAIL", f"idea:{iid}", "figure has no 'need'"))
            if not fig.get("supports_claim"):
                hits.append(Hit(67, "FAIL", f"idea:{iid}", "figure states no claim it supports"))
            hint = fig.get("source_hint")
            if hint and hint not in sources:
                hits.append(Hit(27, "FAIL", f"idea:{iid}", f"figure source '{hint}' is not a real source"))

        # 44: a worked example carries a body.
        we = idea.get("worked_example")
        if isinstance(we, dict) and not we.get("body"):
            hits.append(Hit(44, "FAIL", f"idea:{iid}", "worked_example has no body"))

        # 33: dependencies point at earlier ideas and form a DAG.
        for dep in idea.get("depends_on", []) or []:
            if dep not in seen_ids:
                hits.append(Hit(33, "FAIL", f"idea:{iid}",
                                f"depends on '{dep}' which is not established earlier"))
            depended_on.add(dep)

        # 54: difficulty does not drop by more than one step.
        d = idea.get("difficulty")
        if isinstance(d, (int, float)) and last_difficulty is not None and d < last_difficulty - 1:
            hits.append(Hit(54, "WARN", f"idea:{iid}",
                            f"difficulty drops from {last_difficulty} to {d}"))
        if isinstance(d, (int, float)):
            last_difficulty = d

        seen_ids.add(iid)
        order.append(iid)
        seen_terms.update(new_terms)
        for f in ("analogy", "plain", "narration"):
            if isinstance(idea.get(f), str):
                prior_prose.append(idea[f])

    # 33: everything established should later be used. The final idea is exempt.
    for iid in order[:-1]:
        if iid not in depended_on:
            hits.append(Hit(33, "WARN", f"idea:{iid}", "established but never used by a later idea"))

    return hits


def report(path: str, hits: list[Hit]) -> int:
    fails = [h for h in hits if h.severity == "FAIL"]
    warns = [h for h in hits if h.severity == "WARN"]
    if not hits:
        print(f"PASS  {path}  (no violations)")
        return 0
    print(f"{'FAIL' if fails else 'pass'}  {path}  ({len(fails)} fail, {len(warns)} warn)")
    for h in sorted(hits, key=lambda h: (h.severity != "FAIL", h.where)):
        print(f"  [{h.severity}] p{h.principle:<2} {h.where:<16} {h.note}")
    return 1 if fails else 0


GOOD = {
    "spine": "Every git command adds a node to a graph or moves a pointer.",
    "map": "Version control is how a team edits the same files without overwriting each other.",
    "sources": [{"id": "progit", "title": "Pro Git", "url": "https://git-scm.com/book"}],
    "ideas": [
        {"id": "snapshots", "difficulty": 1, "new_terms": ["snapshot", "commit"],
         "analogy": "a row of photographs of your project", "plain": "a commit is one photograph plus a note",
         "worked_example": {"body": "save three files, commit, change one, commit again"},
         "figure": {"need": "commits as snapshots over time", "supports_claim": "a commit is a snapshot", "source_hint": "progit"},
         "formal": "commit = (tree, parent, message)", "keep_sentence": "a commit is a snapshot with a parent pointer",
         "gain": "the reader can say what a commit is"},
        {"id": "branches", "difficulty": 2, "depends_on": ["snapshots"], "new_terms": ["branch"],
         "analogy": "a sticky note you move from commit to commit", "plain": "a branch is a pointer to a commit",
         "worked_example": {"body": "make a branch, commit, watch the pointer move"},
         "figure": {"need": "a branch label pointing at a commit", "supports_claim": "a branch is just a pointer", "source_hint": "progit"},
         "formal": "branch = ref -> commit hash", "keep_sentence": "a branch is a movable pointer to a commit",
         "gain": "the reader can say what a branch is"},
    ],
}


def selftest() -> int:
    good_hits = check(GOOD)
    bad = {k: v for k, v in GOOD.items()}
    bad_ideas = [dict(GOOD["ideas"][0]), dict(GOOD["ideas"][1])]
    del bad_ideas[0]["keep_sentence"]              # break 75
    del bad_ideas[1]["formal"]                     # break 3, a missing teaching step
    bad_ideas[1]["depends_on"] = ["nonexistent"]   # break 33
    bad["ideas"] = bad_ideas
    bad_hits = check(bad)
    ok = True
    if [h for h in good_hits if h.severity == "FAIL"]:
        ok = False
        print("SELFTEST FAIL: the good manuscript produced hard fails:")
        report("good", good_hits)
    else:
        print(f"good manuscript: PASS ({len(good_hits)} warn)")
    bad_fails = [h for h in bad_hits if h.severity == "FAIL"]
    if len(bad_fails) < 3:
        ok = False
        print("SELFTEST FAIL: the broken manuscript was not fully caught")
    else:
        print(f"broken manuscript: correctly caught {len(bad_fails)} hard fails")
        report("broken", bad_hits)
    print("SELFTEST", "OK" if ok else "BROKEN")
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
            worst = max(worst, report(path, check(yaml.safe_load(f))))
    return worst


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
