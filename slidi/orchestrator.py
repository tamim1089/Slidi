#!/usr/bin/env python3
"""The orchestrator.

Slidi's control flow. It runs the pipeline and owns quality. The model is called at
exactly four touch points, and every one of them is a trigger or a pick, never a design
decision:

  trigger  write the manuscript from a topic
  pick     choose a figure variant the index returned
  pick     choose a template for an idea's step
  answer   say yes or no to one judge question about one field

Everything else here is deterministic. The gates that decide whether work is good enough
are plain code, so a slide cannot ship empty, unsourced, or off-voice no matter what the
model does.

Status today: the manuscript gate (stage 2) runs for real, it imports the two working
checkers. The model touch points are wired to a Model interface whose calls raise until a
model client with credentials is attached, and the figure, slide, and render stages are
stubs waiting on pillars 2 and 4. Run it on a manuscript to watch the live stage:

    python3 slidi/orchestrator.py slidi/pillar1_manuscript/examples/git.yaml
"""
from __future__ import annotations
import os
import sys
from typing import Protocol

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "gate"))
import prose_checker          # noqa: E402
import manuscript_checker     # noqa: E402

try:
    import yaml
except ImportError:
    print("needs PyYAML: pip install pyyaml", file=sys.stderr)
    raise SystemExit(2)

PROSE_FIELDS = ("analogy", "plain", "narration", "keep_sentence", "gain", "caveats")


class Model(Protocol):
    """The model's whole surface. Two verbs, trigger and pick, plus a narrow judge."""
    def write_manuscript(self, topic: str, feedback: str) -> dict: ...
    def judge(self, principle: str, field_text: str) -> bool: ...
    def pick(self, options: list, context: str): ...


class NotConfigured:
    """Stands in until a Bedrock or Anthropic client is attached. It never guesses."""
    def _blocked(self, what: str):
        raise NotImplementedError(
            f"{what} needs the model client. Set credentials and attach a Model. "
            "The generator itself is the next build inside pillar 1."
        )
    def write_manuscript(self, topic, feedback): self._blocked("write_manuscript")
    def judge(self, principle, field_text): self._blocked("judge")
    def pick(self, options, context): self._blocked("pick")


# ---- Stage 2, the manuscript gate. This runs for real. ----

def gate_manuscript(doc: dict) -> list:
    """Deterministic structural checks plus the deterministic prose gate over every prose
    field. Returns all hard fails. An empty list means the manuscript may proceed."""
    fails = [h for h in manuscript_checker.check(doc) if h.severity == "FAIL"]
    reported: list = list(fails)
    for idea in doc.get("ideas", []) or []:
        iid = idea.get("id", "?")
        for field in PROSE_FIELDS:
            text = idea.get(field)
            if isinstance(text, str):
                for h in prose_checker.check_text(text):
                    if h.severity == "FAIL":
                        reported.append((iid, field, h))
    return reported


# ---- The pipeline. Stage 2 is live, the rest are wired and marked pending. ----

def run(topic: str, model: Model, manuscript: dict | None = None) -> None:
    print(f"topic: {topic!r}\n")

    # 1. trigger: the model writes the manuscript, unless one was handed in.
    if manuscript is None:
        manuscript = model.write_manuscript(topic, feedback="")

    # 2. gate: rewrite until the manuscript passes. Live.
    for attempt in range(1, 6):
        fails = gate_manuscript(manuscript)
        if not fails:
            print(f"stage 2 manuscript gate: PASS on attempt {attempt}")
            break
        print(f"stage 2 manuscript gate: {len(fails)} fail on attempt {attempt}, re-planning")
        manuscript = model.write_manuscript(topic, feedback=_format(fails))
    else:
        raise SystemExit("manuscript never passed the gate")

    # 3. figures: pick a real variant for each request. Pending pillar 2.
    # 4. slides: project ideas onto templates, pick a template, run the fullness gate. Pending pillar 4.
    # 5. editor: prose gate and rewrite over every slide. Pending, sits on the prose gate.
    # 6. final gate: every check green before render.
    # 7. render: emit Slidev markdown, then PDF.
    raise NotImplementedError("stages 3 to 7 are pending pillars 2 and 4 and the generator")


def _format(fails: list) -> str:
    out = []
    for f in fails:
        if isinstance(f, tuple):
            iid, field, h = f
            out.append(f"idea {iid} field {field}: p{h.principle} {h.note}")
        else:
            out.append(f"{f.where}: p{f.principle} {f.note}")
    return "\n".join(out)


def main(argv: list[str]) -> int:
    print(__doc__.split("Status today")[0].strip() + "\n" + "-" * 60)
    if not argv:
        print("no manuscript given, so only the pipeline map is shown above.")
        print("pass a manuscript yaml to run the live manuscript gate.")
        return 0
    with open(argv[0], encoding="utf-8") as f:
        doc = yaml.safe_load(f)
    print(f"running the live manuscript gate on {argv[0]}\n")
    fails = gate_manuscript(doc)
    if not fails:
        print("manuscript gate: PASS. It would now proceed to figures, slides, editor, render.")
        return 0
    print(f"manuscript gate: {len(fails)} hard fails\n{_format(fails)}")
    return 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
