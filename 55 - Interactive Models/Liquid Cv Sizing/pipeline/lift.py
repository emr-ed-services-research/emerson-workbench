"""Lift the Chapter 8 figures and equations out of the CVE1 deck.

    python pipeline/lift.py     # rewrites body.html and equation.html

WHY THIS IS A SCRIPT. The figures and the equations are the course's own
slides, taken VERBATIM -- Franz, 2026-12-09: "use the slide graphics".
A one-time hand copy rots; this re-runs, so the lift is reproducible and
every edit applied on the way through is listed in one place.

THE DECK ALREADY HAS THE REVEAL, and the first build missed it. Each
figure is organised into `data-part` groups and each slide carries its
own equation, in HTML, whose terms carry the SAME part names:

    cve1-144   figure q, dp, gf, fp, cv      equation cv-intro, q, fp,
                                                      dp, gf, cv
    cve1-147   figure reducer, cv1, refine,  equation cv-intro, reducer,
                      cv                              cv

and gallery.css gives a part three states, not two: unrevealed (dim),
`.is-revealed` (settled), `.is-on` (current step, filled accent). The
first build drew its own SVG equation with two states and everything on
screen at once -- "The Cv needs to reveal like on the slides of CVE1.
You can't have everything on the page at the same time", and "The Cv
equation is a strange font, is it the same as in CVE1?" It was not: the
deck's equation is HTML and inherits the slide's face. Both now come
from the deck, so the font, the reveal and the states are the course's.

WHAT IS EDITED ON THE WAY THROUGH, and nothing else:

  the backdrop rect   144 and 147 paint a white 1600x480 rect behind the
                      figure, for white paper. On the sheet it was being
                      stroked and read as two horizontal rules above and
                      below the valve -- "the horizontal lines above and
                      below the valve are clutter". Given a class so the
                      CSS can leave it alone.

  the flow arrow      markerWidth/Height 7 is invisible at sheet scale --
                      "the arrow on the flow line is too small to really
                      see". Raised to 11.

  144's header        "Line-sized control valve" removed. The figure
                      already says Fp = 1.0 (line-sized) in its margin.

  147's header        given an id. The TRIAL SIZE CHANGES during lesson
                      2, and a fixed "NPS 4 valve" contradicts the
                      narration while the NPS 3 trial is on screen.

  N1 in the equation  given data-part="n1". The deck treats N1 as a
                      constant rather than a term to introduce; the
                      lesson names it, so it needs a part to light.

No geometry is touched anywhere.
"""

from __future__ import annotations

import io
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
VAULT = os.path.dirname(os.path.dirname(ROOT))
DECK = os.path.join(VAULT, "10 - Courses", "Control Valve Engineering 1",
                    "Presentation", "build")


def slide(n):
    p = os.path.join(DECK, "slides", "cve1-%d.html" % n)
    if not os.path.exists(p):
        raise SystemExit("lift: no such slide -- %s" % p)
    return io.open(p, encoding="utf-8", errors="replace").read()


def figure_of(src, n):
    m = re.search(r'<svg[^>]*viewBox="0 0 1600 480"[^>]*>(.*?)</svg>',
                  src, re.S)
    if not m:
        raise SystemExit("lift: cve1-%d has no 1600x480 figure" % n)
    body = m.group(1)
    body = re.sub(r'<rect x="0" y="0" width="1600" height="480"[^>]*>',
                  '<rect class="fig-backdrop" x="0" y="0" width="1600" '
                  'height="480"/>', body, count=1)
    body = re.sub(r'markerWidth="7"\s+markerHeight="7"',
                  'markerWidth="11" markerHeight="11"', body)
    return body


def equation_of(src, n):
    m = re.search(r'<div class="tpl-eq-wrap">.*?</div>\s*</div>', src, re.S)
    if not m:
        raise SystemExit("lift: cve1-%d has no equation block" % n)
    eq = m.group(0)
    # N1 is a constant on the slide; the lesson names it, so give it a part
    eq = eq.replace('<span class="tpl-eq-const">N<sub>1</sub></span>',
                    '<span class="tpl-eq-const tpl-eq-term tpl-tok" '
                    'data-part="n1">N<sub>1</sub></span>', 1)
    return eq


def parts_in(markup):
    return sorted(set(re.findall(r'data-part="([^"]+)"', markup)))


def main():
    syms = io.open(os.path.join(DECK, "assets", "symbol-library.svg"),
                   encoding="utf-8", errors="replace").read()
    keep = []
    for sid in ("sym-valve-actuator", "sym-pipe-reducer"):
        m = re.search(r'<symbol[^>]*id="%s".*?</symbol>' % sid, syms, re.S)
        if not m:
            raise SystemExit("lift: symbol %s is gone from the library" % sid)
        keep.append(m.group(0))

    s144, s147 = slide(144), slide(147)

    f144 = figure_of(s144, 144)
    hdr = re.search(r'<text[^>]*>Line-sized control valve</text>', f144)
    if not hdr:
        raise SystemExit("lift: 144's header moved; check before removing")
    f144 = f144[:hdr.start()] + f144[hdr.end():]

    f147 = figure_of(s147, 147)
    hdr = re.search(r'(<text\b[^>]*?)(>)(NPS 4 valve)(</text>)', f147)
    if not hdr:
        raise SystemExit("lift: 147's header moved; check before editing")
    f147 = (f147[:hdr.start()] + hdr.group(1) + ' id="trialSize"'
            + hdr.group(2) + hdr.group(3) + hdr.group(4) + f147[hdr.end():])

    e144, e147 = equation_of(s144, 144), equation_of(s147, 147)

    head = ("<!-- GENERATED by pipeline/lift.py from the CVE1 deck.\n"
            "     Do not hand-edit: re-run the script. Every edit it\n"
            "     applies is listed in its docstring, and no geometry\n"
            "     is touched. -->\n")
    io.open(os.path.join(HERE, "body.html"), "w", encoding="utf-8",
            newline="\n").write(
        head + "\n<defs>\n" + "\n".join(keep) + "\n</defs>\n\n"
        + '<g id="figLine">\n' + f144 + "\n</g>\n\n"
        + '<g id="figRed" display="none">\n' + f147 + "\n</g>\n")

    io.open(os.path.join(HERE, "equation.html"), "w", encoding="utf-8",
            newline="\n").write(
        head
        + '<div id="eqLine" class="eqwrap slide--role-nomenclature-equation">\n'
        + e144 + "\n</div>\n"
        + '<div id="eqRed" class="eqwrap slide--role-nomenclature-equation" '
        'hidden>\n' + e147 + "\n</div>\n")

    print("  ok    body.html      figLine parts %s" % (parts_in(f144),))
    print("                       figRed  parts %s" % (parts_in(f147),))
    print("  ok    equation.html  eqLine  parts %s" % (parts_in(e144),))
    print("                       eqRed   parts %s" % (parts_in(e147),))
    return 0


if __name__ == "__main__":
    sys.exit(main())
