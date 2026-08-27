#!/usr/bin/env python3
"""One selftest for all of pillar 1's deterministic wiring.

It runs the three module selftests, then drives the whole pillar end to end with fake
models and no network: a fake writer draft goes through the generator's gate loop, and the
passing manuscript goes through the judge harness. This proves the parts connect, so the
only thing left for a real run is a model with credentials.

    python3 selftest.py
"""
from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import client            # noqa: E402
import generator         # noqa: E402
import judge             # noqa: E402


def _banner(name: str) -> None:
    print(f"\n=== {name} ===")


def _end_to_end() -> bool:
    """A draft with two planted faults, fixed on the retry, then run past the judge."""
    ok = True

    def check(name, cond):
        nonlocal ok
        if not cond:
            ok = False
        print(f"  [{'ok' if cond else 'BROKEN'}] {name}")

    good = generator._good_manuscript()
    bad = generator._good_manuscript()
    bad["ideas"][0]["plain"] = "A commit is a snapshot; obviously simple."   # semicolon and obviously
    del bad["ideas"][1]["gain"]                                              # missing gain

    # Stage one: the generator loop closes on the deterministic gate.
    writer = generator._FakeWriter(first_bad=bad, then_good=good)
    result = generator.Generator(writer, max_attempts=3, verbose=False).generate("Git and GitHub fluency")
    check("generator reaches a passing manuscript", result.passed)
    check("generator used the feedback to fix the draft", result.attempts == 2)

    # Stage two: the judge harness runs over that passing manuscript.
    report = judge.run(result.manuscript, judge._FakeJudge(fail_marker="NOPE"))
    check("judge harness passes the clean manuscript", report.passed)
    check("judge harness asked real questions", report.asked > 0)

    # A judge fault flows back as writer feedback, in the same shape as the gate feedback.
    tainted = generator._good_manuscript()
    tainted["ideas"][0]["analogy"] = "This is FAILME an empty analogy."
    rep2 = judge.run(tainted, judge._FakeJudge(fail_marker="FAILME"))
    check("judge harness catches a bad field", not rep2.passed)
    check("judge feedback is writer-ready", "Rewrite it so the answer is yes" in judge.format_fails(rep2))

    return ok


def main() -> int:
    results = {}

    _banner("client.py")
    results["client"] = client.selftest() == 0

    _banner("generator.py")
    results["generator"] = generator.selftest() == 0

    _banner("judge.py")
    results["judge"] = judge.selftest() == 0

    _banner("end to end, generator then judge")
    results["end_to_end"] = _end_to_end()

    _banner("summary")
    for name, good in results.items():
        print(f"  {name:<12} {'OK' if good else 'BROKEN'}")
    all_ok = all(results.values())
    print("\nPILLAR 1 SELFTEST", "OK" if all_ok else "BROKEN")
    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
