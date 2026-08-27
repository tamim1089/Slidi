#!/usr/bin/env python3
"""The model client for pillar 1, behind a NotConfigured stub.

Every call to a real model in pillar 1 goes through here. The class holds the network
and the credentials so the rest of pillar 1 stays plain and testable. It imports with no
credentials and its deterministic parts run today: prompt building and answer parsing are
pure functions with no network in them.

One model, straight from slidi/DECISIONS.md, in two roles:

  writer  Claude Sonnet 5     (claude-sonnet-5)  writes the manuscript
  judge   Claude Sonnet 5     (claude-sonnet-5)  one narrow yes or no per field

One model does both. The judge still answers one narrow question over one field, so the
judgment stays owned by the system, not the model. A cheaper model can take the judge role
later if the judge volume ever costs too much.

Providers: the Anthropic API, or Bedrock through boto3. The client picks one from the
environment on first call. With nothing configured, a call raises NotConfiguredError and
names what to set. Nothing here reaches the network until you call complete, judge_yesno,
or pick_index.

Usage:
    python3 client.py --selftest      # runs the pure parsers, no network
"""
from __future__ import annotations

import os
import re
import sys
from dataclasses import dataclass, field
from typing import Callable, Optional

# From slidi/DECISIONS.md, section 1. One model in two roles. The writer is checked by the
# system, and the judge answers one narrow question over one field.
WRITER_MODEL = "claude-sonnet-5"
JUDGE_MODEL = "claude-sonnet-5"


class NotConfiguredError(RuntimeError):
    """Raised when a real model call is made with no provider and no credentials set."""


# ---- Deterministic helpers. Pure functions, no network. Tested by the selftest. ----

def parse_yes_no(text: str) -> bool:
    """Read a yes or no answer from model text. True means yes, the field satisfies the
    question. A reply that starts with yes, y, true, or pass reads as yes. One that starts
    with no, n, false, or fail reads as no. A reply with a bare yes or no token also reads.
    Anything else raises ValueError, so a real run surfaces a bad answer rather than guess."""
    t = text.strip().lower()
    if not t:
        raise ValueError("empty judge answer")
    head = re.split(r"[^a-z]+", t, maxsplit=1)[0]
    if head in ("yes", "y", "true", "pass", "correct", "ok"):
        return True
    if head in ("no", "n", "false", "fail", "incorrect"):
        return False
    has_yes = re.search(r"\byes\b", t) is not None
    has_no = re.search(r"\bno\b", t) is not None
    if has_yes and not has_no:
        return True
    if has_no and not has_yes:
        return False
    raise ValueError(f"cannot read yes or no from: {text[:60]!r}")


def parse_pick_index(text: str, option_count: int) -> int:
    """Read a zero-based option number from model text. The pick prompt asks for one
    integer. This finds the first integer and checks it is in range."""
    m = re.search(r"-?\d+", text)
    if not m:
        raise ValueError(f"no integer in pick answer: {text[:60]!r}")
    i = int(m.group(0))
    if not 0 <= i < option_count:
        raise ValueError(f"pick index {i} out of range 0..{option_count - 1}")
    return i


def build_judge_prompt(question: str, field_text: str) -> tuple[str, str]:
    """Build the (system, user) pair for one judge question. The system message fixes the
    output shape to a single word, so a small model has almost no room to wander. The user
    message carries the one question and the one field it is asked about."""
    system = (
        "You are a strict yes or no checker for a teaching manuscript. "
        "You are given one question and one short passage. "
        "Answer only about that passage, using only what it says. "
        "Reply with a single word, yes or no, and nothing else. "
        "Answer yes when the passage satisfies the question. "
        "Answer no when it does not. "
        "When the question says to answer yes if something does not apply, follow that."
    )
    user = f"Question: {question}\n\nPassage:\n{field_text}\n\nAnswer yes or no:"
    return system, user


def build_pick_prompt(options: list, context: str) -> tuple[str, str]:
    """Build the (system, user) pair for one pick. The model chooses among options the
    system already found. It does not invent an option, it only points at one."""
    system = (
        "You choose one option from a numbered list that fits a context best. "
        "Reply with only the number of the option you choose, and nothing else."
    )
    lines = "\n".join(f"{i}. {o}" for i, o in enumerate(options))
    user = f"Context:\n{context}\n\nOptions:\n{lines}\n\nReply with one number:"
    return system, user


# ---- The client. The deterministic helpers above stand alone. This part needs a model. ----

@dataclass
class SonnetClient:
    """Talks to the writer and judge models. Construction never touches the network. The
    transport is built on the first real call, and if nothing is configured that call
    raises NotConfiguredError. A test can inject a fake transport through `transport`.

    transport, when set, is a callable (model, system, user, max_tokens, temperature) -> str.
    It stands in for the provider so the wiring can run with no credentials."""

    provider: Optional[str] = None        # "anthropic", "bedrock", or None to autodetect
    writer_model: str = WRITER_MODEL
    judge_model: str = JUDGE_MODEL
    region: Optional[str] = None
    transport: Optional[Callable[..., str]] = None
    _built: bool = field(default=False, repr=False)

    def _detect_provider(self) -> str:
        if self.provider:
            return self.provider
        if os.environ.get("ANTHROPIC_API_KEY"):
            return "anthropic"
        if os.environ.get("AWS_REGION") or os.environ.get("AWS_PROFILE") or self.region:
            return "bedrock"
        raise NotConfiguredError(
            "no model configured. Set ANTHROPIC_API_KEY for the Anthropic API, "
            "or AWS_REGION and AWS credentials for Bedrock, or pass a transport for a test."
        )

    def _ensure_transport(self) -> Callable[..., str]:
        if self.transport is not None:
            return self.transport
        provider = self._detect_provider()
        if provider == "anthropic":
            self.transport = self._anthropic_transport()
        elif provider == "bedrock":
            self.transport = self._bedrock_transport()
        else:
            raise NotConfiguredError(f"unknown provider {provider!r}")
        self._built = True
        return self.transport

    def _anthropic_transport(self) -> Callable[..., str]:
        try:
            import anthropic
        except ImportError as e:
            raise NotConfiguredError("the anthropic package is not installed") from e
        client = anthropic.Anthropic()

        def send(model, system, user, max_tokens, temperature):
            msg = client.messages.create(
                model=model,
                system=system,
                max_tokens=max_tokens,
                temperature=temperature,
                messages=[{"role": "user", "content": user}],
            )
            return "".join(b.text for b in msg.content if getattr(b, "type", "") == "text")

        return send

    def _bedrock_transport(self) -> Callable[..., str]:
        try:
            import json
            import boto3
        except ImportError as e:
            raise NotConfiguredError("boto3 is not installed for Bedrock") from e
        region = self.region or os.environ.get("AWS_REGION")
        rt = boto3.client("bedrock-runtime", region_name=region)

        def send(model, system, user, max_tokens, temperature):
            body = {
                "anthropic_version": "bedrock-2023-05-31",
                "system": system,
                "max_tokens": max_tokens,
                "temperature": temperature,
                "messages": [{"role": "user", "content": [{"type": "text", "text": user}]}],
            }
            resp = rt.invoke_model(modelId=model, body=json.dumps(body))
            payload = json.loads(resp["body"].read())
            return "".join(b.get("text", "") for b in payload.get("content", []))

        return send

    # -- the three call shapes pillar 1 needs --

    def complete(self, system: str, user: str, model: Optional[str] = None,
                 max_tokens: int = 4096, temperature: float = 0.0) -> str:
        """One completion from the writer model, or a named model. Raw text back."""
        send = self._ensure_transport()
        return send(model or self.writer_model, system, user, max_tokens, temperature)

    def judge_yesno(self, question: str, field_text: str) -> bool:
        """Pose one judge question over one field and read a yes or no. Uses the small
        judge model. The question and field are the whole surface the model sees."""
        send = self._ensure_transport()
        system, user = build_judge_prompt(question, field_text)
        text = send(self.judge_model, system, user, 8, 0.0)
        return parse_yes_no(text)

    def pick_index(self, options: list, context: str) -> int:
        """Pick one option among those the system handed in. Returns the chosen index."""
        send = self._ensure_transport()
        system, user = build_pick_prompt(options, context)
        text = send(self.judge_model, system, user, 8, 0.0)
        return parse_pick_index(text, len(options))


# ---- selftest: the pure parsers and prompt builders, no network ----

def selftest() -> int:
    ok = True

    def check(name, cond):
        nonlocal ok
        mark = "ok" if cond else "BROKEN"
        if not cond:
            ok = False
        print(f"  [{mark}] {name}")

    check("yes reads true", parse_yes_no("yes") is True)
    check("no reads false", parse_yes_no("No.") is False)
    check("y reads true", parse_yes_no("y") is True)
    check("word yes in a line reads true", parse_yes_no("The answer is yes here") is True)
    try:
        parse_yes_no("maybe possibly")
        check("ambiguous raises", False)
    except ValueError:
        check("ambiguous raises", True)

    check("pick reads 2", parse_pick_index("option 2", 3) == 2)
    check("pick reads 0", parse_pick_index("0", 3) == 0)
    try:
        parse_pick_index("5", 3)
        check("out of range raises", False)
    except ValueError:
        check("out of range raises", True)

    s, u = build_judge_prompt("Is this plain?", "A commit is a snapshot.")
    check("judge prompt carries the question", "Is this plain?" in u)
    check("judge prompt carries the field", "A commit is a snapshot." in u)
    check("judge system asks for one word", "single word" in s)

    s, u = build_pick_prompt(["a", "b"], "pick the first")
    check("pick prompt numbers options", "0. a" in u and "1. b" in u)

    # A client with an injected transport makes no network call.
    fake = SonnetClient(transport=lambda model, system, user, mt, temp: "yes")
    check("injected judge returns true", fake.judge_yesno("q", "field") is True)
    picker = SonnetClient(transport=lambda model, system, user, mt, temp: "1")
    check("injected pick returns index", picker.pick_index(["x", "y"], "ctx") == 1)

    # With nothing configured and no transport, a real call raises, and only then.
    bare = SonnetClient()
    saved = {k: os.environ.pop(k) for k in
             ("ANTHROPIC_API_KEY", "AWS_REGION", "AWS_PROFILE") if k in os.environ}
    try:
        bare.complete("s", "u")
        check("unconfigured call raises", False)
    except NotConfiguredError:
        check("unconfigured call raises", True)
    finally:
        os.environ.update(saved)

    print("SELFTEST", "OK" if ok else "BROKEN")
    return 0 if ok else 1


def main(argv: list[str]) -> int:
    if argv and argv[0] == "--selftest":
        return selftest()
    print(__doc__)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
