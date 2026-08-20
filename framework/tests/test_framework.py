#!/usr/bin/env python3
"""Invariants that must hold for the framework to be worth anything.

Run: python3 tests/test_framework.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from slidi.blocks import M, Prose, Table, Figure, Callouts, Code
from slidi.templates import TEMPLATES, BY_NAME
from slidi.deck import Slide, Idea
from slidi.render import css
from slidi.suggest import suggest

fails = []


def check(name, cond, detail=""):
    print(f"  {'ok  ' if cond else 'FAIL'} {name} {detail if not cond else ''}")
    if not cond:
        fails.append(name)


print("geometry")
check("exactly 28 templates", len(TEMPLATES) == 28, len(TEMPLATES))
bad = [(t.name, s.name) for t in TEMPLATES for s in t.slots
       if s.px(M)[0] + s.px(M)[2] > M.canvas_w - M.pad_x + 1
       or s.px(M)[1] + s.px(M)[3] > M.canvas_h - M.pad_y_bottom + 1]
check("no slot leaves the safe area", not bad, bad[:3])
check("margin is in the coordinates",
      BY_NAME["FIGURE_FULL"].slots[0].px(M)[0] == M.pad_x)
ov = [(t.name, a.name, b.name) for t in TEMPLATES
      for i, a in enumerate(t.slots) for b in t.slots[i + 1:] if a.overlaps(b)]
check("zero slot overlaps anywhere", not ov, ov[:3])

print("rendering emits HTML, never markdown")
tb = Table(["a", "b"], [["1", "2"]])
check("table renders as <table>", tb.render().startswith("<table>"))
check("table has no pipes", "|" not in tb.render())
check("cells are escaped", "&lt;" in Table(["x"], [["<b>"]]).render())
check("maths in prose", "<Kt" in Prose(["cost is $e(A,B)$ here"]).render())
check("maths in a table cell", "<Kt" in Table(["x"], [["$g_2$"]]).render())
check("maths in a callout label",
      "<Kt" in Callouts([("$A$", "the signature")]).render())
code = Code(["$ a && b", "", "x <- y"], lang="bash").render()
check("code renders as <pre>, not a fence", code.startswith("<pre") and "```" not in code)
check("code has no blank source line", "\n\n" not in code)
check("code escapes angle brackets", "&lt;-" in code)
check("empty code line survives as a span", "&nbsp;" in code)
check("prose without maths is untouched",
      Prose(["plain words"]).render() == "<p>plain words</p>")
check("prose escapes angle brackets",
      "&lt;branch&gt;" in Prose(["use <branch> here"]).render())
check("backtick spans become code elements",
      "<code>git add</code>" in Prose(["run `git add` first"]).render())
check("no blank line between paragraphs",
      "\n\n" not in Prose(["one", "two", "three"]).render())
from slidi.render import render_slide
_s = Slide(BY_NAME["PROSE_SINGLE"], {"body": Prose(["one", "two"])}, notes="x")
check("rendered slide indents by two, not four",
      not any(l.startswith("    <") for l in render_slide(_s).split("\n")))

print("the stylesheet comes from the same geometry")
sheet = css(M)
x, y, w, h = BY_NAME["FIGURE_FULL"].slots[0].px(M)
check("slot rectangle appears verbatim in the CSS",
      f"left: {x}px; top: {y}px; width: {w}px; height: {h}px;" in sheet)
check("the container has no padding",
      "padding:" not in sheet.split(".slidi-box")[0])

print("the validator catches what it promises")
s = Slide(BY_NAME["PROSE_SINGLE"], {"body": Prose(["word " * 900])}, notes="x")
check("overflow is an error",
      any("height" in p and "needs" in p for p in s.problems()))
thin = Slide(BY_NAME["TABLE_LEDE"],
             {"lede": Prose(["short"]), "table": Table(["a"], [["1"]]),
              "note": Prose(["short"])}, notes="x")
check("emptiness is caught", any("empty space" in p or "dead space" in p
                                     for p in thin.problems()))
tallfig = Figure("/x", 800, 1600, glyph_px=8)
fs = Slide(BY_NAME["FIGURE_LEFT"],
           {"figure": tallfig, "note": Prose(["a"])}, notes="x")
check("illegible lettering is caught",
      any("lettering" in p for p in fs.problems()))

print("sequence rules")
op = Slide(BY_NAME["SECTION_OPEN"], {"header": Prose(["h"])}, notes="x")
one = Slide(BY_NAME["PROSE_SINGLE"], {"body": Prose(["a"])}, notes="x")
check("under three slides is not an idea",
      any("not an idea" in p for p in Idea("t", opener=op,
                                           slides=[one]).problems()))
check("over fifteen splits",
      any("split it" in p for p in Idea("t", opener=op,
                                        slides=[one] * 16).problems()))
check("a long idea owes an application",
      any("APPLICATION" in p for p in Idea("t", opener=op,
                                           slides=[one] * 6).problems()))
check("an idea with no opener warns",
      any("no header slide" in p for p in Idea("t", slides=[one] * 4).problems()))

print("the suggester")
res = suggest([Figure("/x", 1200, 700, glyph_px=20)])
check("a lone figure has somewhere to go", len(res) >= 1, len(res))
check("ranked best first",
      all(len(res[i]["problems"]) <= len(res[i + 1]["problems"])
          for i in range(len(res) - 1)))
check("more blocks than any template has slots returns nothing",
      suggest([Prose(["a"])] * 9) == [])

print()
if fails:
    print(f"{len(fails)} FAILED: {fails}")
    raise SystemExit(1)
print("all checks pass")
