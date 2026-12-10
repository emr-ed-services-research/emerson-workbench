# -*- coding: utf-8 -*-
"""Build the Drafting Sheet template proof.

    python lib/sheet/template-proof.py

WHAT THIS IS FOR. Franz asked for "a visual proposal template I can
navigate, so that I can be sure you are starting from the correct
starting point." This is that, and it is deliberately built by the REAL
`scaffold.py` through the REAL `furniture.py`, running the REAL
`chrome.js` -- not a mockup. A drawn picture of a rail would prove
nothing; a rail that expands because `chrome.js` built it from
`SECTIONS` proves the starting point.

Everything teaching-shaped on this page is OBVIOUS PLACEHOLDER. There is
no sourced content here and there must never be: the moment this page
carries real lesson material it stops being a template proof and becomes
an unreviewed lesson.

WHAT IT IS MEANT TO DEMONSTRATE

  * the index rail: a 58px strip on the right that expands to a 330px
    lessons pane, built from SECTIONS, with Play all and the numbered
    lesson list
  * the sheet border and the drawing centred inside it as `#asm`
  * the page head and the theme toggle, light and dark
  * the title block along the foot, with the title centred on the
    drawing by `layout.js` rather than on leftover flex space
  * the cover card, and Begin dismissing it
  * the mobile lesson list below 700px

WHAT IT CANNOT DEMONSTRATE YET. Instrument-card placement. `layout.js`
places two controls BY ID -- `adjCtl` and `pressrow` -- which are the
657's own pressure band and bench-set adjuster. It is not generic, and
making it generic is a real decision, not a tidy-up. Guarded on
2026-12-01 so a page without them lays out correctly instead of throwing;
see the note in `layout.js`.
"""

from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
MODELS = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)

from scaffold import build as scaffold_build          # noqa: E402

NL = chr(10)

# A placeholder drawing. Plainly not a valve: a labelled frame with a
# centre mark, so the title block's centring on #asm is visible and
# nobody mistakes this for traced geometry.
ASM = NL.join([
    '  <rect x="40" y="40" width="1400" height="2170" rx="18"',
    '        fill="none" stroke="var(--border-strong)" stroke-width="4"',
    '        stroke-dasharray="26 18"/>',
    '  <line x1="740" y1="40" x2="740" y2="2210"',
    '        stroke="var(--border)" stroke-width="2" stroke-dasharray="10 14"/>',
    '  <text x="740" y="1020" text-anchor="middle" font-size="86"',
    '        font-weight="700" fill="var(--muted)">DRAWING AREA</text>',
    '  <text x="740" y="1120" text-anchor="middle" font-size="44"',
    '        fill="var(--muted)">this is where #asm goes</text>',
    '  <text x="740" y="1240" text-anchor="middle" font-size="34"',
    '        fill="var(--accent)">the dashed centreline is what layout.js',
    '        centres the title block on</text>',
    '  <circle cx="740" cy="1400" r="16" fill="var(--accent)"/>',
])


def main() -> int:
    print("Drafting Sheet -- template proof")
    out = os.path.join(HERE, "_template-proof.html")

    scaffold_build(out, {
        "kicker": "DRAFTING SHEET",
        "title": "Template Proof",
        "subtitle": "Not a lesson - placeholder content only",
        "competency": "none - this page teaches nothing",
        "bloom": "n/a",
        "source": "lib/sheet/furniture.py, emitted by scaffold.py",
        "viewbox": "0 0 1480 2250",
        "asm": ASM,
        # four entries so the rail's numbered strip and its panel list
        # both have something real to render
        "lessons": [
            {"name": "A lesson sits here", "seconds": 120},
            {"name": "And another here", "seconds": 150},
            {"name": "The rail builds these from SECTIONS", "seconds": 90},
            {"name": "Click the strip on the right", "seconds": 60},
        ],
        "welcome": {"body": [
            "This is the Drafting Sheet template, not a lesson. Every word "
            "on it is placeholder.",
            "What is real: the rail on the right, the sheet, the page head "
            "and theme toggle, the title block, and this cover. All of it "
            "is the 657's own markup, emitted by the library.",
            "Press Begin, then click the narrow strip on the right edge.",
        ]},
        "outro": {
            "kicker": "Template",
            "title": "Nothing to complete",
            "body": ["This page exists to be navigated, not finished."],
        },
        "head": STYLE,
        "script": SCRIPT,
    })
    print("  ok    wrote %s" % os.path.basename(out))

    from rendercheck import check as render_check      # noqa: E402
    problems = render_check(out)
    if problems:
        print("  BUILD FAILED: the proof does not render clean.")
        for x in problems:
            print("          " + x)
        return 1
    print("  ok    renders clean (1500x980, cover dismissed, console clean)")
    return 0


STYLE = """<style>
/* The proof adds nothing but a tint that makes the placeholder obviously
   placeholder. No layout of its own -- that is the whole point. */
.pagehead h1::after{content:" - template proof";color:var(--accent-alt);
  font-weight:400;font-size:0.7em;letter-spacing:.04em}
</style>"""

SCRIPT = """
/* Clicking a lesson in the rail should visibly do something, or the
   reviewer cannot tell the rail is wired. It writes to the status line --
   no lesson content, because this page has none. */
window.onPlaySection = function(i){
  var s = document.getElementById('statusline');
  if (s && typeof SECTIONS !== 'undefined' && SECTIONS[i])
    s.textContent = 'Rail clicked lesson ' + (i + 1) + ': ' + SECTIONS[i].name
                  + '  (a real lesson would start here)';
};
"""

if __name__ == "__main__":
    sys.exit(main())
