# -*- coding: utf-8 -*-
"""Start a new interactive microlearning. One command, born conformant.

    python lib/sheet/new-micro.py "Seat Ring Replacement" \\
        --competency mnt.valve-body.replace-seat-ring \\
        --bloom apply \\
        --kicker "FISHER EASY-E" \\
        --source "Fisher ET IM D100398X012"

WHY THIS EXISTS. "Start from the library, never from a copy of the last
model's folder" was a sentence in `Building a Model.md`, and a sentence
is not a mechanism -- four microlearnings were built from the library's
CODE and ended up sharing two structural elements with the 657.

This writes the folder, the pipeline and the gates, then builds and
verifies it before it hands anything back. What comes out already has the
sheet, the lessons rail, the title block, the theme toggle and the cover,
because `scaffold.py` emits them and `rendercheck.py` fails without them.

WHAT YOU THEN WRITE. `pipeline/body.html`, `pipeline/lesson.css` and
`pipeline/lesson.js` -- the drawing and the teaching. Nothing else. If
you find yourself laying out a page, stop: the page is already laid out,
and that instinct is what produced the three-column lessons this whole
mechanism exists to prevent.

BLOOM IS READ, NEVER CHOSEN. Pass the level from the curriculum that
owns the competency. This script will not guess one.
"""

from __future__ import annotations

import argparse
import io
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
MODELS = os.path.dirname(os.path.dirname(HERE))
NL = chr(10)


def slug(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


BUILD_PY = '''"""Build the {title} microlearning.

    python pipeline/build.py

THE LESSON. <!-- say what the learner DOES, and what the retention-
critical decision is. A microlearning that only tells is the wrong
shape -- see ../../00 - Project/teaching-philosophy.md. -->

SOURCING. <!-- every figure, value and convention traces to a held
document. Name the SMI ids and the locators. If you cannot source it,
say so here instead of drawing it. -->

Competency {competency}, bloom **{bloom}**, read from the curriculum that
owns it -- never decided here.
"""

from __future__ import annotations

import io
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
MODELS = os.path.dirname(ROOT)
SHEET = os.path.join(MODELS, "lib", "sheet")
sys.path.insert(0, SHEET)

from scaffold import build as scaffold_build          # noqa: E402


def main() -> int:
    print("{title} -- build")

    out = os.path.join(ROOT, "{slug}.html")
    scaffold_build(out, {{
        "kicker": "{kicker}",
        "title": "{title}",
        "subtitle": "Interactive Microlearning",
        "competency": "{competency}",
        "bloom": "{bloom}",
        "source": "{source}",

        # The drawing. It becomes <svg id="asm"> inside the sheet, and
        # layout.js measures it to place the title block and any
        # instrument cards. Leave asm empty for a lesson that is not a
        # drawing (a calculator, say) and use `body` instead.
        "viewbox": "0 0 1480 2250",
        "asm": io.open(os.path.join(HERE, "body.html"),
                       encoding="utf-8").read(),

        # One entry per lesson. chrome.js builds the rail from these.
        "lessons": [{{"name": "<the one thing this teaches>",
                     "seconds": 240}}],

        "welcome": {{"body": [
            "<the cover: what this is, in one or two sentences>",
        ]}},
        "outro": {{
            "kicker": "Complete",
            "title": "{title}",
            "body": ["<what the learner should walk away holding>"],
        }},

        "head": io.open(os.path.join(HERE, "lesson.css"),
                        encoding="utf-8").read(),
        "script": io.open(os.path.join(HERE, "lesson.js"),
                          encoding="utf-8").read(),
    }})
    print("  ok    wrote %s (%.0f KB)"
          % (os.path.basename(out), os.path.getsize(out) / 1024.0))

    # ---- the gates. Do not remove them; a build that cannot fail is
    # ---- not a gate. See ../../CLAUDE.md rules 3 and 4.
    r = subprocess.run([sys.executable, os.path.join(SHEET, "sync.py"), out],
                       capture_output=True, text=True)
    print(r.stdout.rstrip())
    if r.returncode:
        print("  BUILD FAILED: not conformed to the Drafting Sheet.")
        return 1

    from rendercheck import check as render_check      # noqa: E402
    problems = render_check(out)
    if problems:
        print("  BUILD FAILED: the page does not render clean.")
        for x in problems:
            print("          " + x)
        return 1
    print("  ok    renders clean (1500x980, cover dismissed, console clean)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
'''

BODY_HTML = '''<!-- The DRAWING, and nothing else.

     This is injected as the contents of <svg id="asm"> inside the sheet,
     so do not write a page here: no wrapper divs, no columns, no panels.
     The sheet, the rail, the title block and the theme toggle already
     exist and are not yours to lay out.

     Before drawing anything, read ../../CLAUDE.md rule 2 -- the spring
     seat, spring adjuster, bonnet mount, hex nuts, seals and valve
     silhouette already exist in lib/partlib.py, and rebuilding one by
     hand is the single most repeated mistake in this folder. If the part
     you need is traced geometry that does not exist yet, it needs
     Franz's painted masks; it does not need you to approximate it. -->

<text x="740" y="1100" text-anchor="middle" font-size="64"
      fill="var(--muted)">the drawing goes here</text>
'''

LESSON_CSS = '''<style>
/* This lesson's own layer, and only that.

   Tokens, the sheet, the chrome and the cards all come from the library.
   If you are writing a grid, a column layout or a page-level container
   here, stop and read ../../CLAUDE.md rule 3 -- that is the drift this
   file is most likely to reintroduce. */
</style>
'''

LESSON_JS = '''/* The lesson: its physics, its interaction, its verdict.

   Available to you from the library, already wired:
     SECTIONS / TIMING      the rail is built from these
     playSection(i)         set window.onPlaySection to react to a click
     Cards.show/hide        the cover and any card
     layoutAll()            re-run after you change the drawing's size

   SVG DOES NOT HONOUR `hidden`. Use setAttribute('display','none') --
   the gate fails a page that gets this wrong, because a group that was
   meant to be hidden and is not makes the drawing contradict the lesson.
*/

window.onPlaySection = function(i){
  /* a rail click lands here */
};
'''

README_MD = '''# {title}

<!-- One paragraph: what the learner does, and why it is worth their
     time. Not what the page contains. -->

Class <!-- 14101 / 13101 / ... -->, competency `{competency}`, bloom
**{bloom}**.

- **Open:** `{slug}.html` -- one self-contained file, no server.
- **Build:** `python pipeline/build.py`

---

## What is real here

<!-- Every figure, value and convention, with its source. Where the page
     refuses to state something because the source does not give it, say
     so here -- that refusal is a feature and reviewers should see it. -->

---

## The gates

| | What it checks |
|---|---|
| `lib/sheet/sync.py` | the embedded library files are byte-identical |
| `lib/sheet/rendercheck.py` | the built page renders, with the full page contract present |

Both run from `python pipeline/build.py`. A build that fails either
writes no page.

---

## Known gaps

<!-- Number them. An honest gap list is worth more than a clean one. -->
'''

LESSON_PLAN_MD = '''---
title: {title} — lesson plan
type: lesson-plan
tags:
  - microlearning
updated: <!-- date -->
---

# {title} — lesson plan

## The lesson

| | |
|---|---|
| Competency | `{competency}` |
| Bloom | **{bloom}** |
| Statement | <!-- quote the curriculum verbatim --> |
| Read from | <!-- the curriculum file and line --> |

## The misconception it targets

<!-- What does a learner who has only been TOLD this get wrong in the
     field? That is the lesson. -->

## What the learner does

<!-- Steps. The learner acts; the page judges. -->

## Sources

| Source | What it carries | Status |
|---|---|---|

## What the page deliberately does not do

<!-- Refusals, and why. -->

## Known gaps
'''


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Start a new microlearning.")
    ap.add_argument("name")
    ap.add_argument("--competency", required=True)
    ap.add_argument("--bloom", required=True,
                    choices=["remember", "understand", "apply",
                             "analyze", "evaluate", "create"])
    ap.add_argument("--kicker", default="FISHER")
    ap.add_argument("--source", default="<name the held document>")
    a = ap.parse_args(argv)

    root = os.path.join(MODELS, a.name)
    if os.path.exists(root):
        raise SystemExit("new-micro: %s already exists" % a.name)
    os.makedirs(os.path.join(root, "pipeline"))

    fields = dict(title=a.name, slug=slug(a.name), competency=a.competency,
                  bloom=a.bloom, kicker=a.kicker, source=a.source)

    files = {
        os.path.join("pipeline", "build.py"): BUILD_PY.format(**fields),
        os.path.join("pipeline", "body.html"): BODY_HTML,
        os.path.join("pipeline", "lesson.css"): LESSON_CSS,
        os.path.join("pipeline", "lesson.js"): LESSON_JS,
        "README.md": README_MD.format(**fields),
        "Lesson Plan.md": LESSON_PLAN_MD.format(**fields),
    }
    for rel, text in files.items():
        # LF, always -- see the vault CLAUDE.md conventions
        io.open(os.path.join(root, rel), "w", encoding="utf-8",
                newline=NL).write(text)
        print("  wrote  %s" % os.path.join(a.name, rel).replace(os.sep, "/"))

    print()
    print("Building it now, so it is conformant before you touch it.")
    r = subprocess.run([sys.executable, os.path.join("pipeline", "build.py")],
                       cwd=root)
    if r.returncode:
        print()
        print("  The generated lesson did not pass its own gates. That is a")
        print("  bug in the generator, not in your new lesson -- report it")
        print("  rather than editing around it.")
        return 1

    print()
    print("Ready. Now write, in this order:")
    print("  1. pipeline/body.html   the drawing -- check lib/partlib.py first")
    print("  2. pipeline/lesson.js   the physics and the judgement")
    print("  3. pipeline/lesson.css  only what this lesson adds")
    print("  4. Lesson Plan.md       what it teaches and where it came from")
    print()
    print("Do not lay out a page. The sheet, the rail and the title block")
    print("are already there and are not yours to re-approximate.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
