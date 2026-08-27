#!/usr/bin/env python3
"""The licensing gate, as plain code.

slidi/DECISIONS.md section 4 fixes the rule and this module is its only enforcement.
Two rights are kept apart. Ingest means download and index for internal search. Reuse
means embed the figure in a published deck. We ingest widely and reuse narrowly.

Reuse is allowed only for these classes:

    public domain, CC0, CC BY, CC BY-SA, CC BY-NC

Everything else is reference only. The system draws its own figure instead of embedding
a copyrighted one. A citation line is not a reuse license, so an unknown or missing
license is treated as reference only, never as permission.

Note on CC BY-NC-SA and CC BY-ND. DECISIONS.md lists the safe set above and neither one
is in it, so both are reference only here. This is the conservative reading and the safe
one for a startup, so the code follows the document to the letter rather than widening it.

`classify` turns a raw license string into a normalized class. `may_reuse` turns a class
into a yes or no. No model is involved, so the decision is the same every run.
"""
from __future__ import annotations

import re

# Normalized classes that permit embedding. Keep this set exactly as DECISIONS.md states.
REUSABLE_CLASSES = frozenset({
    "public-domain",
    "cc0",
    "cc-by",
    "cc-by-sa",
    "cc-by-nc",
})

# Classes we recognize but must not embed. Listed so the reason is explicit in a log.
REFERENCE_ONLY_CLASSES = frozenset({
    "cc-by-nc-sa",   # ShareAlike plus NonCommercial, not in the DECISIONS.md safe set
    "cc-by-nd",      # NoDerivatives, drawing on top would be a derivative
    "cc-by-nc-nd",
    "all-rights-reserved",
    "unknown",
})


def classify(license_str: str | None) -> str:
    """Fold a raw license string into one normalized class. Version numbers and
    punctuation are dropped, so `CC BY 4.0`, `cc-by-4.0`, and `Creative Commons
    Attribution 4.0` all land on `cc-by`. An empty or unrecognized string is `unknown`,
    which the gate treats as reference only."""
    if not license_str:
        return "unknown"
    s = license_str.strip().lower()

    # Public domain and CC0 first, since they are the most permissive and easiest to name.
    if "cc0" in s or "public domain" in s or s in {"pd", "public-domain"}:
        return "cc0" if "cc0" in s else "public-domain"

    # Is there any sign this is a Creative Commons license at all. Without one, a bare
    # word `by` in prose must not be read as a CC BY grant, since that would wrongly
    # permit reuse. `attribution` and `creative commons` both count as the sign.
    has_cc_signal = bool(re.search(r"\bcc\b|creative commons|attribution", s))

    # Spell out the long form so `attribution sharealike noncommercial` maps too.
    long_form = s
    long_form = long_form.replace("creative commons", "cc")
    long_form = re.sub(r"\battribution\b", "by", long_form)
    long_form = re.sub(r"\bsharealike\b", "sa", long_form)
    long_form = re.sub(r"\bnoncommercial\b", "nc", long_form)
    long_form = re.sub(r"\bnon-commercial\b", "nc", long_form)
    long_form = re.sub(r"\bnoderiv(ative|atives|s)?\b", "nd", long_form)

    # Pull the CC token sequence out of whatever surrounds it. The cc prefix is required
    # unless an attribution signal was already seen, which keeps stray prose from matching.
    pat = (r"(?:cc[\s\-_]*)?by((?:[\s\-_]*(?:sa|nc|nd))*)" if has_cc_signal
           else r"cc[\s\-_]*by((?:[\s\-_]*(?:sa|nc|nd))*)")
    m = re.search(pat, long_form)
    if m:
        tail = re.findall(r"sa|nc|nd", m.group(1))
        # Keep a stable order so nc-sa and sa-nc both normalize the same way.
        order = {"nc": 0, "sa": 1, "nd": 2}
        tail = sorted(set(tail), key=lambda t: order[t])
        return "-".join(["cc", "by", *tail])

    if "all rights reserved" in s or "copyright" in s or "(c)" in s or "©" in s:
        return "all-rights-reserved"
    return "unknown"


def may_reuse(license_str: str | None) -> bool:
    """The gate. True only when the normalized class is in the reusable set."""
    return classify(license_str) in REUSABLE_CLASSES


def reason(license_str: str | None) -> str:
    """A one-line human reason for a log or a candidate note."""
    cls = classify(license_str)
    if cls in REUSABLE_CLASSES:
        return f"{cls} permits reuse, may embed"
    return f"{cls} is reference only, draw an original instead"


def _selftest() -> int:
    cases = [
        ("CC BY 4.0", "cc-by", True),
        ("cc-by-4.0", "cc-by", True),
        ("Creative Commons Attribution 4.0 International", "cc-by", True),
        ("CC BY-SA 3.0", "cc-by-sa", True),
        ("CC BY-NC 2.0", "cc-by-nc", True),
        ("CC0 1.0", "cc0", True),
        ("public domain", "public-domain", True),
        ("CC BY-NC-SA 3.0", "cc-by-nc-sa", False),   # deliberately reference only
        ("CC BY-ND 4.0", "cc-by-nd", False),
        ("All rights reserved", "all-rights-reserved", False),
        ("", "unknown", False),
        (None, "unknown", False),
        ("Attribution-NonCommercial-ShareAlike", "cc-by-nc-sa", False),
    ]
    ok = True
    for raw, want_cls, want_reuse in cases:
        got_cls = classify(raw)
        got_reuse = may_reuse(raw)
        line = f"{raw!r:52} -> {got_cls:18} reuse={got_reuse}"
        if got_cls != want_cls or got_reuse != want_reuse:
            ok = False
            print("MISMATCH", line, f"(wanted {want_cls}, reuse={want_reuse})")
        else:
            print("ok      ", line)
    print("policy selftest", "OK" if ok else "BROKEN")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(_selftest())
