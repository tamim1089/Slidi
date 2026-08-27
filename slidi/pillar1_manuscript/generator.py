#!/usr/bin/env python3
"""The manuscript generator: pillar 1's trigger and loop.

Given a topic, this asks the writer model for a manuscript that matches SCHEMA.md, runs
the deterministic gate over it, and feeds the exact failures back until the manuscript
passes or the attempts run out. The model writes. The gate decides. That split is the
whole design: a weak writer still ships a clean manuscript, because plain code, not the
model, says whether the work is good enough.

The writer never sees a loose instruction. It is handed the schema and all eighty
principles as rules, plus, on a retry, the precise list of what failed and where. So the
model's job shrinks to filling a known shape well, and the loop closes on structure.

What runs today with no credentials:
  - build_writer_prompt: the full instruction text, schema and principles included.
  - parse_manuscript: read the model's YAML reply into a dict.
  - the gate loop driven by any Model, including the FakeModel in the selftest.

What needs credentials:
  - a real SonnetClient inside WriterModel, to actually write a manuscript from a topic.

Usage:
    python3 generator.py --selftest                 # gate loop with a fake writer, no network
    python3 generator.py --prompt "Fourier series"  # print the writer prompt for a topic
    python3 generator.py --gate path/to/manuscript.yaml   # run the gate once over a file
"""
from __future__ import annotations

import os
import sys
from dataclasses import dataclass, field
from typing import Optional

try:
    import yaml
except ImportError:
    print("needs PyYAML: pip install pyyaml", file=sys.stderr)
    raise SystemExit(2)

HERE = os.path.dirname(os.path.abspath(__file__))
SLIDI = os.path.dirname(HERE)
ROOT = os.path.dirname(SLIDI)
sys.path.insert(0, os.path.join(SLIDI, "gate"))
sys.path.insert(0, SLIDI)
sys.path.insert(0, HERE)

import prose_checker          # noqa: E402
import manuscript_checker     # noqa: E402
import orchestrator           # noqa: E402  the pipeline owns the gate, we reuse it
from client import SonnetClient, NotConfiguredError  # noqa: E402

SCHEMA_PATH = os.path.join(HERE, "SCHEMA.md")
RUBRIC_PATH = os.path.join(ROOT, "rubric", "eighty-principles.yaml")

# The prose fields the deterministic writing gate runs over, the same set the orchestrator
# uses, so the loop here and the pipeline there agree on what counts.
PROSE_FIELDS = orchestrator.PROSE_FIELDS


# ---- The writer prompt. This is the whole instruction the model is handed. ----

WRITER_ROLE = """\
You write the teaching manuscript that a slide deck is later cut from. You are not writing
slides. You are writing the document that teaches, so the slides have something real to
carry. Your reader is named in the topic below and knows only what that line says they know.

You will produce one YAML document that matches the schema given here, and that passes the
rules given here. A machine, not a person, checks your work the moment you finish, so every
rule below is a hard gate, not advice. Write for that gate.
"""

WRITER_OUTPUT_CONTRACT = """\
Output rules, all hard:
  - Output only the YAML document. No prose before or after it. No code fence is needed,
    but if you use one, make it ```yaml.
  - The document must parse as YAML and must have the deck fields and the ideas list the
    schema shows.
  - Order the ideas so nothing is used before it is established, and difficulty rises with
    no early cliff.
  - Every idea must carry, in this order: analogy, plain, worked_example, figure, formal.
    Then keep_sentence and gain. Add narration, caveats, new_terms, depends_on, difficulty
    where the schema shows them.
  - Every figure names a need and a supports_claim and a source_hint that matches a real
    entry under sources. Every source carries a reachable url.
  - Define a technical term in plain words at its first use, and never use it in earlier
    prose than that first use.
"""

WRITER_WRITING_RULES = """\
Writing rules the deterministic gate enforces word by word. Break one and the draft comes
straight back:
  - No em dashes. No semicolons. Use short sentences instead.
  - No filler phrases: delve, tapestry, testament to, plethora, myriad, utilize, when it
    comes to, at the end of the day, it is important to note, in conclusion.
  - No announced explanations: let us explore, in this section we will, we will discuss,
    as you can see, without further ado, let me explain.
  - No hand-waved steps: it can be shown, clearly, obviously, trivially, left to the reader.
  - No empty connectors: moreover, furthermore, additionally, in addition.
  - No oversell: revolutionary, groundbreaking, breakthrough, seamless, state-of-the-art.
  - No vague quantifiers: several, various, a number of. Give the real amount.
  - Prefer short plain words. Prefer the active voice. Vary sentence length, and let some
    sentences be short.
  - Ask a question only when its answer is the very next thing you write.
Concrete before symbolic. Meaning before machinery. Walk each general rule once through a
real case with real values, and show the check.
"""


def _load_schema() -> str:
    with open(SCHEMA_PATH, encoding="utf-8") as f:
        return f.read()


def _load_principles_block() -> str:
    """The eighty principles, rendered as a compact numbered list of rules for the writer.
    The rubric is the source. This hands the writer every principle, deterministic ones and
    judge ones alike, so the writer aims at all of them and the gate need only catch misses."""
    with open(RUBRIC_PATH, encoding="utf-8") as f:
        doc = yaml.safe_load(f)
    lines = []
    for p in doc.get("principles", []):
        lines.append(f"  {p['id']:>2}. {p['name']}: {p['rule']}")
    return "\n".join(lines)


def build_writer_prompt(topic: str, feedback: str = "") -> str:
    """The full instruction handed to the writer for one attempt. It carries the role, the
    output contract, the writing rules, the schema, all eighty principles, the topic, and,
    on a retry, the exact failures from the last attempt. Pure text, no network."""
    schema = _load_schema()
    principles = _load_principles_block()
    parts = [
        WRITER_ROLE,
        WRITER_OUTPUT_CONTRACT,
        WRITER_WRITING_RULES,
        "The schema your document must match:\n\n" + schema,
        "The eighty teaching principles, every one a rule to satisfy:\n\n" + principles,
        f"The topic:\n\n{topic.strip()}",
    ]
    if feedback.strip():
        parts.append(
            "Your last draft failed the gate on these exact points. Fix each one and change "
            "nothing else that was passing:\n\n" + feedback.strip()
        )
    parts.append("Now write the YAML manuscript.")
    return "\n\n".join(parts).strip() + "\n"


# ---- Reading the model's reply ----

def parse_manuscript(text: str) -> dict:
    """Read the writer's reply into a dict. Accepts a bare YAML body or one fenced in a
    ```yaml block. Raises ValueError when the reply is not a YAML mapping, so a bad reply
    fails loud instead of flowing on as an empty manuscript."""
    body = _strip_fence(text)
    try:
        doc = yaml.safe_load(body)
    except yaml.YAMLError as e:
        raise ValueError(f"writer reply is not valid YAML: {e}") from e
    if not isinstance(doc, dict):
        raise ValueError("writer reply did not parse to a mapping")
    return doc


def _strip_fence(text: str) -> str:
    t = text.strip()
    if "```" not in t:
        return t
    inside = []
    keep = False
    for line in t.splitlines():
        stripped = line.strip()
        if stripped.startswith("```"):
            keep = not keep
            continue
        if keep:
            inside.append(line)
    return "\n".join(inside) if inside else t


# ---- The gate. Reuse the pipeline's own gate so the loop agrees with the pipeline. ----

def gate(doc: dict) -> list:
    """Run the deterministic structural and prose gate over a manuscript. Returns the hard
    fails, a mix of manuscript Hit objects and (idea_id, field, prose_Hit) tuples, the same
    shape the orchestrator produces. An empty list means the manuscript may proceed."""
    return orchestrator.gate_manuscript(doc)


def format_feedback(fails: list) -> str:
    """Turn gate fails into precise, address-by-address feedback for the writer. Each line
    names the place, the principle, and what to do, so the writer's retry is aimed, not a
    blind rewrite."""
    lines = []
    for f in fails:
        if isinstance(f, tuple):
            iid, field_name, h = f
            where = f"idea '{iid}', field '{field_name}', line {h.line}"
            lines.append(f"- {where}: principle {h.principle} ({h.note}). "
                         f"Offending text: {h.match!r}. Rewrite so this rule passes.")
        else:
            lines.append(f"- {f.where}: principle {f.principle}. {f.note}. Fix this field.")
    return "\n".join(lines)


# ---- The loop ----

@dataclass
class Result:
    manuscript: Optional[dict]
    passed: bool
    attempts: int
    last_fails: list = field(default_factory=list)
    history: list = field(default_factory=list)   # (attempt, fail_count) per try


@dataclass
class Generator:
    """Drives the trigger and the gate loop. Hand it any Model from the orchestrator's
    interface. WriterModel below is the real one. FakeModel in the selftest stands in with
    no network, so the loop itself is proven without credentials."""

    model: object
    max_attempts: int = 5
    verbose: bool = True

    def _say(self, msg: str) -> None:
        if self.verbose:
            print(msg)

    def generate(self, topic: str, seed: Optional[dict] = None) -> Result:
        """Write, gate, and rewrite until the manuscript passes or the attempts run out.
        `seed` lets a caller hand in a first draft instead of triggering the model once."""
        history = []
        feedback = ""
        manuscript = seed
        for attempt in range(1, self.max_attempts + 1):
            if manuscript is None:
                manuscript = self.model.write_manuscript(topic, feedback)
            fails = gate(manuscript)
            history.append((attempt, len(fails)))
            if not fails:
                self._say(f"manuscript gate: PASS on attempt {attempt}")
                return Result(manuscript, True, attempt, [], history)
            self._say(f"manuscript gate: {len(fails)} fail on attempt {attempt}, re-planning")
            feedback = format_feedback(fails)
            manuscript = self.model.write_manuscript(topic, feedback)
        # One last gate on the final rewrite, so attempts and the reported fails line up.
        fails = gate(manuscript) if manuscript is not None else []
        passed = manuscript is not None and not fails
        if passed:
            self._say(f"manuscript gate: PASS on attempt {self.max_attempts}")
        else:
            self._say(f"manuscript never passed the gate in {self.max_attempts} attempts")
        return Result(manuscript, passed, self.max_attempts, fails, history)


# ---- The real writer, wired to the Model interface, behind the client's stub ----

@dataclass
class WriterModel:
    """A Model, per the orchestrator's Protocol, backed by the Sonnet client. It builds the
    writer prompt here in the generator, sends it through the client, and parses the reply.
    judge and pick delegate to the client, so this one object can serve the whole pipeline.
    With no credentials, the first real call raises NotConfiguredError from the client."""

    client: SonnetClient = field(default_factory=SonnetClient)

    def write_manuscript(self, topic: str, feedback: str = "") -> dict:
        prompt = build_writer_prompt(topic, feedback)
        text = self.client.complete(WRITER_ROLE, prompt, model=self.client.writer_model,
                                    max_tokens=8192, temperature=0.2)
        return parse_manuscript(text)

    def judge(self, principle: str, field_text: str) -> bool:
        return self.client.judge_yesno(principle, field_text)

    def pick(self, options: list, context: str):
        return options[self.client.pick_index(options, context)]


# ---- selftest: prove the loop and the parsers with a fake writer, no network ----

class _FakeWriter:
    """A stand-in Model that returns a fixed clean manuscript, then, once fed feedback,
    returns a version with the fault removed. It proves the loop closes on the gate without
    any credentials. It never reaches the network."""

    def __init__(self, first_bad: dict, then_good: dict):
        self.first_bad = first_bad
        self.then_good = then_good
        self.calls = 0

    def write_manuscript(self, topic, feedback=""):
        self.calls += 1
        return self.then_good if feedback.strip() else self.first_bad

    def judge(self, principle, field_text):
        return True

    def pick(self, options, context):
        return options[0]


def _good_manuscript() -> dict:
    return {
        "subject": "Git and GitHub fluency",
        "audience": "can use a computer and edit files, has never used version control",
        "spine": "Every git command adds a node to a graph or moves a pointer.",
        "map": "Version control is how a team edits the same files without overwriting each other.",
        "sources": [{"id": "progit", "title": "Pro Git", "url": "https://git-scm.com/book"}],
        "ideas": [
            {"id": "snapshots", "difficulty": 1, "new_terms": ["snapshot", "commit"],
             "analogy": "A row of photographs of your whole project, one per save.",
             "plain": "A commit is one photograph of every file at that moment, with a note that points at the commit before it.",
             "worked_example": {"body": "Save three files and commit. Change one file and commit again. The second commit reuses the two files that did not change."},
             "figure": {"need": "commits as snapshots over time", "supports_claim": "a commit is a snapshot, not a stored difference", "source_hint": "progit"},
             "formal": "a commit is a snapshot plus a pointer to the commit before it",
             "keep_sentence": "A commit is a snapshot with a pointer to the one before it.",
             "gain": "The reader can now say what a commit physically is."},
            {"id": "branches", "difficulty": 2, "depends_on": ["snapshots"], "new_terms": ["branch"],
             "analogy": "A sticky note you can move from one commit to another.",
             "plain": "A branch is a small pointer to one commit. Add a commit and the pointer moves to the new commit.",
             "worked_example": {"body": "Make a branch, commit once, and watch the branch pointer move to the new commit."},
             "figure": {"need": "a branch label pointing at a commit", "supports_claim": "a branch is only a movable pointer", "source_hint": "progit"},
             "formal": "a branch is a named reference that holds one commit identifier",
             "keep_sentence": "A branch is a movable pointer to a commit.",
             "gain": "The reader can now say what a branch is and why making one is cheap."},
        ],
    }


def selftest() -> int:
    ok = True

    def check(name, cond):
        nonlocal ok
        if not cond:
            ok = False
        print(f"  [{'ok' if cond else 'BROKEN'}] {name}")

    # The prompt builder hands the writer the schema, the principles, and the topic.
    prompt = build_writer_prompt("Fourier series for a first course")
    check("prompt carries the topic", "Fourier series for a first course" in prompt)
    check("prompt carries the schema", "The manuscript schema" in prompt)
    check("prompt carries principle 1", "begin-from-what-reader-owns" in prompt)
    check("prompt carries principle 80", "single-standard" in prompt)
    check("prompt has no em dash", chr(0x2014) not in prompt)
    fb_prompt = build_writer_prompt("x", feedback="- idea 'a', field 'plain': principle 13")
    check("feedback lands in the retry prompt", "failed the gate" in fb_prompt)

    # The reply parser reads a fenced YAML body.
    doc = parse_manuscript("```yaml\nspine: one\nideas: []\n```")
    check("parser reads fenced yaml", doc.get("spine") == "one")
    doc2 = parse_manuscript("spine: two\nideas: []\n")
    check("parser reads bare yaml", doc2.get("spine") == "two")
    try:
        parse_manuscript("just a sentence, not a mapping")
        check("non-mapping reply raises", False)
    except ValueError:
        check("non-mapping reply raises", True)

    # A clean manuscript passes the gate with no hard fails.
    good = _good_manuscript()
    check("good manuscript passes the gate", gate(good) == [])

    # A broken one produces feedback the writer can act on.
    bad = _good_manuscript()
    bad["ideas"][0]["plain"] = "A commit is a snapshot; obviously it is simple."  # semicolon, break 13
    del bad["ideas"][1]["keep_sentence"]                                          # break 75
    bad_fails = gate(bad)
    check("broken manuscript is caught", len(bad_fails) >= 2)
    fb = format_feedback(bad_fails)
    check("feedback names a principle", "principle" in fb)
    check("feedback names the idea", "branches" in fb or "snapshots" in fb)

    # The loop closes: a fake writer fixes the fault once fed the feedback.
    gen = Generator(_FakeWriter(first_bad=bad, then_good=good), max_attempts=3, verbose=False)
    res = gen.generate("Git and GitHub fluency")
    check("loop reaches a passing manuscript", res.passed)
    check("loop took two attempts", res.attempts == 2)
    check("loop recorded its history", res.history == [(1, len(bad_fails)), (2, 0)])

    # The loop gives up cleanly when the writer never fixes the fault.
    stuck = Generator(_FakeWriter(first_bad=bad, then_good=bad), max_attempts=2, verbose=False)
    res2 = stuck.generate("x")
    check("loop reports failure after max attempts", res2.passed is False)
    check("loop returns the last fails", len(res2.last_fails) >= 2)

    # WriterModel imports and stays behind the stub until credentials arrive.
    wm = WriterModel()
    saved = {k: os.environ.pop(k) for k in
             ("ANTHROPIC_API_KEY", "AWS_REGION", "AWS_PROFILE") if k in os.environ}
    try:
        wm.write_manuscript("topic")
        check("WriterModel stays behind the stub", False)
    except NotConfiguredError:
        check("WriterModel stays behind the stub", True)
    finally:
        os.environ.update(saved)

    print("SELFTEST", "OK" if ok else "BROKEN")
    return 0 if ok else 1


def main(argv: list[str]) -> int:
    if not argv:
        print(__doc__)
        return 0
    if argv[0] == "--selftest":
        return selftest()
    if argv[0] == "--prompt":
        topic = argv[1] if len(argv) > 1 else "a topic goes here"
        print(build_writer_prompt(topic))
        return 0
    if argv[0] == "--gate":
        if len(argv) < 2:
            print("give a manuscript path", file=sys.stderr)
            return 2
        with open(argv[1], encoding="utf-8") as f:
            doc = yaml.safe_load(f)
        fails = gate(doc)
        if not fails:
            print(f"PASS  {argv[1]}")
            return 0
        print(f"FAIL  {argv[1]}  ({len(fails)} hard fails)\n{format_feedback(fails)}")
        return 1
    print(__doc__)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
