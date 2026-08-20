#!/usr/bin/env python3
"""Command line front door, so the layout catalogue and the suggester are
reachable without writing a script.

    python -m slidi templates          # the 28, with when to use each
    python -m slidi css > deck.css     # the generated stylesheet
    python -m slidi geometry TITLE     # one template's slot rectangles
"""
import sys

from .blocks import M
from .render import css, layout_index
from .templates import BY_NAME, TEMPLATES


def main(argv: list[str]) -> int:
    cmd = argv[1] if len(argv) > 1 else "templates"

    if cmd == "templates":
        print(layout_index())
    elif cmd == "css":
        print(css(), end="")
    elif cmd == "geometry":
        if len(argv) < 3 or argv[2] not in BY_NAME:
            print("usage: python -m slidi geometry <TEMPLATE>", file=sys.stderr)
            print("names:", ", ".join(t.name for t in TEMPLATES), file=sys.stderr)
            return 2
        t = BY_NAME[argv[2]]
        print(f"{t.name}   density={t.density}  header={t.has_header}")
        if t.note:
            print(f"  {t.note}")
        for s in t.slots:
            x, y, w, h = s.px(M)
            req = "required" if s.required else "optional"
            print(f"  {s.name:12s} {w:4d}x{h:3d} at ({x:3d},{y:3d})  "
                  f"{'/'.join(s.accepts):22s} {req:8s} "
                  f"size={s.size:5s} align={s.alignment():6s} {s.role}")
    else:
        print(__doc__, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
