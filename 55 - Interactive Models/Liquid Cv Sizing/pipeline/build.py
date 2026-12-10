"""Build the Liquid Cv Sizing microlearning.

    python pipeline/build.py

THE LESSON. Two lessons on one equation. The first establishes what a
required Cv IS against a rated Cv, then names each term and where it is
found. The second substitutes a real service -- the Sourcebook's own
propane problem -- and works it, including the NPS 3 trial that FAILS
because the required Cv exceeds the rated Cv. That failure is the point
where the floor built in lesson 1 does work.

The retention-critical decision is selection: a valve is suitable when
its rated Cv covers the Cv the service requires.

SOURCING. Every value is opened, not cited from an index.

  Control Valve Sourcebook -- Oil & Gas, Ch. 3 "Liquid Valve Sizing",
  printed pp. 3-1 to 3-8 (PDF pp. 40-48). The equation, the six-step
  procedure, and the Liquid Sizing Sample Problem with every
  intermediate value it prints.

  Control Valve Handbook, 6th ed. -- the Cv glossary definition, quoted
  rather than paraphrased.

  The two FIGURES are the course's own Chapter 8 slides, cve1-144 and
  cve1-147, lifted as inline SVG. See pipeline/body.html.

Competency eng.sizing.fundamentals-liquid-and-compressible.calculate-liquid-cv,
bloom **apply**, read from Curriculum -- CVE1.md, never decided here.
"""

from __future__ import annotations

import io
import json
import math
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
MODELS = os.path.dirname(ROOT)
SHEET = os.path.join(MODELS, "lib", "sheet")
sys.path.insert(0, SHEET)

from scaffold import build as scaffold_build          # noqa: E402

NL = "\n"
WPM = 145.0

# ===================================================================
# THE PROPANE CASE, as printed
# ===================================================================
# Control Valve Sourcebook -- Oil & Gas, "Liquid Sizing Sample Problem",
# printed p. 3-6. Opened and transcribed, not recalled.
CASE = {
    "q": 800.0,          # gpm
    "p1": 314.7,         # psia  (300 psig)
    "p2": 289.7,         # psia  (275 psig)
    "gf": 0.50,          # propane at flowing conditions
    "n1": 1.0,           # equation constants table, volumetric flow
}
CASE["dp"] = CASE["p1"] - CASE["p2"]        # 25 psi

# Fp and the rated capacities are read from the problem's own working.
# Fp is NOT derived here: deriving it needs SK from reducer geometry,
# which is a sizing lesson of its own and is out of scope -- said in
# Lesson Plan.md rather than left to be discovered.
TRIALS = [
    {"nps": 3, "fp": 0.90, "rated": 121},
    {"nps": 4, "fp": 0.93, "rated": 203},
    {"nps": 4, "fp": 0.97, "rated": 203, "refined": True},
]


def required_cv(fp):
    """Cv = q / (N1 * Fp * sqrt(dP / Gf)) -- the Sourcebook's equation."""
    return CASE["q"] / (CASE["n1"] * fp * math.sqrt(CASE["dp"] / CASE["gf"]))


# ===================================================================
# THE LESSONS
# ===================================================================
# The register is Franz's, revised with him 2026-12-09: objective
# statements, no second person, no asides, no sign-off -- and two
# corrections on top of that, both recorded in Lesson Plan.md: do not
# assert authority where a mechanism can be described, and do not reach
# for the closed phrase when the operational one exists.
#
# `fig` names which lifted figure is on screen. `on` is the part the
# narration is naming RIGHT NOW -- the deck's `.is-on`, filled accent.
# Parts are REVEALED cumulatively: once named, a part stays settled
# (`.is-revealed`) for the rest of the lesson, which is the deck's own
# rule and the reason its figures only ever gain labels.
#
# The part names are the DECK's, not ours:
#   144  figure q, dp, gf, fp, cv   equation + n1 and cv-intro
#   147  figure reducer, cv1, refine, cv
#
# `trial` sets 147's size label, because the trial size changes mid
# lesson and a fixed "NPS 4 valve" contradicts the narration while the
# NPS 3 trial is being worked.
#
# `figOff` WITHHOLDS A PART FROM THE FIGURE ONLY, and it exists because
# 147's artwork carries the NPS 4 numbers and nothing else. In that
# slide's equation the Fp term IS `data-part="reducer"`, so lighting Fp
# while the NPS 3 trial is on screen also revealed the margin's
# "Fp = 0.93" -- next to a header reading NPS 3 and narration saying
# 0.90. The equation term lights; the figure's label waits for the size
# it was drawn for. Not carried forward: the next beat releases it.

LESSON1 = [
    {"fig": "line", "eq": False, "text":
     "Sizing is a calculation that matches a valve body’s functional "
     "range to the demands of its process. It runs before a valve is "
     "specified, on the conditions the service is expected to see."},
    {"text":
     "A valve sized outside that range performs poorly in both "
     "directions. An undersized valve cannot pass rated flow at any "
     "opening. An oversized valve operates near its seat for most of its "
     "service life, leaving little control resolution to work with."},
    {"text":
     "A valve’s capacity is expressed as its flow coefficient, Cv. "
     "Rated Cv is determined by test and published by valve size and "
     "construction in the flow coefficient table, independent of any "
     "particular service."},
    {"text":
     "Required Cv draws from process variables — the flow rate, the "
     "pressure differential across the valve, and the specific gravity "
     "of the fluid — and must be calculated for each service."},
    {"text":
     "Selection compares the two values. A valve is suitable for a "
     "service when its rated Cv covers the Cv that service requires, and "
     "the sizing procedure works that comparison before a specification "
     "is issued."},
    {"eq": True, "text":
     "The equation below calculates required Cv from the service "
     "conditions."},
    {"on": 'cv-intro', "text":
     "Cv is a valve’s flow capacity — the number of U.S. gallons per "
     "minute of sixty degree Fahrenheit water it passes at a one psi "
     "drop."},
    {"on": 'q', "text":
     "The flow rate, q, is the volume the service requires the valve to "
     "pass. It is read from the service conditions, in gallons per "
     "minute."},
    {"on": 'dp', "text":
     "The pressure differential is the inlet pressure minus the outlet "
     "pressure, measured across the valve itself rather than across the "
     "system."},
    {"on": 'gf', "text":
     "Specific gravity is taken at flowing conditions rather than at "
     "standard conditions. For water it is one, and for a lighter liquid "
     "such as propane it is lower."},
    {"on": 'n1', "text":
     "N numerical one is an equation constant that carries the units of "
     "the calculation. It is read from the equation constants table "
     "according to the units in use, rather than calculated."},
    {"on": 'fp', "text":
     "The piping geometry factor corrects for fittings attached directly "
     "to the valve. On a line-sized valve, with no reducers, elbows or "
     "tees, it carries a value of one and has no effect on the result."},
    {"on": "cv", "text":
     "Each term now has a source in the service conditions, the fluid, "
     "or a published table. The same equation applied to a real service "
     "is worked in the next lesson."},
]

LESSON2 = [
    {"fig": "red", "eq": True, "trial": "NPS 3 valve", "text":
     "An NPS eight line carries liquid propane. A smaller valve is "
     "wanted now, sized for current demand rather than ultimate "
     "capacity, and it will be installed between standard concentric "
     "reducers."},
    {"text":
     "The service conditions are eight hundred gallons per minute, three "
     "hundred psig at the inlet and two hundred seventy five psig at the "
     "outlet. That gives a differential of twenty five psi, and the "
     "specific gravity of the propane is zero point five."},
    {"on": 'n1', "text":
     "For volumetric flow in these units, N numerical one is one point "
     "zero, read from the equation constants table."},
    {"on": "reducer", "figOff": ["reducer"], "text":
     "Because an NPS three valve is proposed in an NPS eight line, the "
     "piping geometry factor no longer carries a value of one. For this "
     "trial size it is zero point nine zero."},
    {"on": "cv-intro", "figOff": ["reducer"], "text":
     "Substituting those values gives a required Cv of about one hundred "
     "twenty six. The rated capacity of an NPS three valve in this "
     "construction is one hundred twenty one. The required Cv exceeds "
     "the rated Cv, so the trial size does not cover the service and the "
     "procedure repeats at a larger size."},
    {"on": "reducer", "trial": "NPS 4 valve", "text":
     "Reassuming an NPS four valve changes the piping geometry factor, "
     "which becomes zero point nine three."},
    {"on": "cv1", "text":
     "The required Cv is one hundred twenty one point seven, against a "
     "rated capacity of two hundred three. The rated Cv covers the "
     "requirement, so the NPS four valve is suitable for this service."},
    {"on": "refine", "also": ["cv"], "text":
     "Where a closer prediction is wanted, the piping geometry factor "
     "can be recomputed from the Cv just obtained. It becomes zero point "
     "nine seven, and the required Cv settles at one hundred sixteen "
     "point two."},
]

LESSONS = [
    {"name": "What Cv is, and the terms it needs", "segments": LESSON1},
    {"name": "The propane case", "segments": LESSON2},
]


def seconds_for(text):
    """Derived, never authored. Rewrite a line and it re-times."""
    return len(text.split()) / WPM * 60.0


def timed(lesson):
    """Carry the figure, the equation's visibility and the trial label
    forward, and accumulate revealed parts: once a part is named it
    stays settled for the rest of the lesson, which is the deck's own
    rule -- its figures only ever gain labels, never reset."""
    out, fig, eq, trial, seen = [], None, False, None, []
    for seg in lesson["segments"]:
        fig = seg.get("fig", fig)
        if fig is None:
            raise SystemExit("build: the first segment of %r names no figure"
                             % lesson["name"])
        eq = seg.get("eq", eq)
        trial = seg.get("trial", trial)
        on = [p for p in ([seg["on"]] if seg.get("on") else [])
              + seg.get("also", []) if p]
        for p in on:
            if p not in seen:
                seen.append(p)
        off = seg.get("figOff", [])
        out.append({"text": seg["text"],
                    "seconds": seconds_for(seg["text"]),
                    "fig": fig, "eq": bool(eq), "trial": trial,
                    "on": list(on), "revealed": list(seen),
                    "figOn": [p for p in on if p not in off],
                    "figRevealed": [p for p in seen if p not in off]})
    return out


# ===================================================================
# THE GATE THAT MATTERS
# ===================================================================
def check_arithmetic():
    """The Sourcebook prints every intermediate value, so this lesson
    can be WRONG in a way a gate catches. It is checked against the
    printed result, not against itself.

    THE BOOK PRINTS Fp TO TWO DECIMALS AND COMPUTES WITH MORE, and this
    gate found that on its first run rather than being written around
    it. Fp 0.97 taken literally gives Cv 116.64; the book prints 116.2,
    which needs Fp 0.9736. Both are right -- 0.9736 prints as 0.97.

    So the check is consistency AT THE PRECISION PRINTED: Fp is read as
    the band it could have been rounded from, and the printed Cv must
    fall inside the band that produces. A fixed tolerance would have
    had to be widened to 0.5 to pass, which would also have passed a
    genuine transcription error. This would not.
    """
    half = 0.005                     # Fp is printed to two decimals
    printed = [(0.90, 125.7, "NPS 3 trial"),
               (0.93, 121.7, "NPS 4, first pass"),
               (0.97, 116.2, "NPS 4, Fp refined")]
    for fp, want, label in printed:
        hi = required_cv(fp - half)  # smaller Fp -> larger Cv
        lo = required_cv(fp + half)
        implied = CASE["q"] / (want * math.sqrt(CASE["dp"] / CASE["gf"]))
        if not (lo <= want <= hi):
            print("  BUILD FAILED: %s -- Fp %.2f admits Cv %.1f to %.1f, "
                  "the Sourcebook prints %.1f (implied Fp %.4f)"
                  % (label, fp, lo, hi, want, implied))
            return False
        print("  ok    %-20s Fp %.2f -> Cv %5.1f..%5.1f   printed %5.1f "
              "(Fp %.4f)" % (label, fp, lo, hi, want, implied))
    if required_cv(0.90) <= TRIALS[0]["rated"]:
        print("  BUILD FAILED: the NPS 3 trial must EXCEED its rated Cv; "
              "that failure is lesson 2's whole hinge.")
        return False
    print("  ok    the NPS 3 trial fails against its rated Cv of %d"
          % TRIALS[0]["rated"])
    return True


def main() -> int:
    print("Liquid Cv Sizing -- build")

    if not check_arithmetic():
        return 1

    lessons, total, choreo, timing, t = [], 0.0, [], [], 0.0
    for les in LESSONS:
        segs = timed(les)
        secs = sum(s["seconds"] for s in segs)
        total += secs
        # SEGMENTS, NOT A TOTAL. scaffold.py builds SECTIONS and TIMING
        # from these, and TIMING is what pbFrame() steps through. Passing
        # `{"name", "seconds"}` instead produced a TIMING of length 2 --
        # one entry per LESSON -- so the engine had nothing to advance
        # through and the caption never populated. Found by reading
        # TIMING.length in the page rather than by looking at the code.
        lessons.append({"name": les["name"],
                        "segments": [{"text": s["text"],
                                      "seconds": s["seconds"]} for s in segs]})
        print("  ok    lesson %-36s %2d segments  %5.1f s  (%d:%02d)"
              % (les["name"], len(segs), secs,
                 int(secs) // 60, int(secs) % 60))
        for s in segs:
            choreo.append({"fig": s["fig"], "eq": s["eq"],
                           "trial": s["trial"], "on": s["on"],
                           "revealed": s["revealed"],
                           "figOn": s["figOn"],
                           "figRevealed": s["figRevealed"]})
            timing.append({"start": round(t, 3),
                           "duration": round(s["seconds"], 3),
                           "text": s["text"]})
            t += s["seconds"]
        les["_timed"] = segs
    print("  ok    %d:%02d total, every duration derived at %g wpm"
          % (int(total) // 60, int(total) % 60, WPM))

    sdir = os.path.join(ROOT, "synthesia")
    if not os.path.isdir(sdir):
        os.makedirs(sdir)
    for i, les in enumerate(LESSONS, 1):
        body = (NL + NL).join(s["text"] for s in les["_timed"])
        io.open(os.path.join(sdir, "lesson-%02d-script.txt" % i), "w",
                encoding="utf-8", newline=NL).write(body + NL)
        print("  ok    wrote synthesia/lesson-%02d-script.txt (%d words)"
              % (i, len(body.split())))
    for f in sorted(os.listdir(sdir)):
        if (f.startswith("lesson-") and f.endswith("-script.txt")
                and int(f[7:9]) > len(LESSONS)):
            os.remove(os.path.join(sdir, f))
            print("  ok    removed stale synthesia/%s" % f)

    data = NL.join([
        "/* Generated by pipeline/build.py. CHOREO is index-aligned with",
        "   TIMING because both come out of the same pass. */",
        "const CHOREO_BEATS = " + json.dumps(choreo, indent=1) + ";",
        "const CASE = " + json.dumps(CASE) + ";",
        "",
    ])

    out = os.path.join(ROOT, "liquid-cv-sizing.html")
    scaffold_build(out, {
        "kicker": "FISHER CONTROL VALVE SOURCEBOOK",
        "title": "Liquid Cv Sizing",
        "subtitle": "Interactive Microlearning",
        "competency": "eng.sizing.fundamentals-liquid-and-compressible"
                      ".calculate-liquid-cv",
        "bloom": "apply",
        "source": "Control Valve Sourcebook &mdash; Oil &amp; Gas, Ch. 3 "
                  "&middot; figures after CVE1 slides 144 and 147",
        # Measured, not guessed: the drawing's own bbox is
        # 0,0 -> 1600,674 with both figures shown.
        "viewbox": "0 0 1600 500",
        "playback": True,
        "asm": io.open(os.path.join(HERE, "body.html"),
                       encoding="utf-8").read(),
        # The term chips. Real buttons rather than SVG hit areas, so
        # they are focusable and reachable from the keyboard. They are
        # live only between lessons -- see lesson.css.
        "body": io.open(os.path.join(HERE, "equation.html"),
                        encoding="utf-8").read() + NL + NL.join(
            ['<div id="eqNote"></div>', '<div id="eqChips">'] +
            ['  <button data-term="%s">%s</button>' % (tid, label)
             for tid, label in (
                 ("cv-intro", "C&#8341; &mdash; what is solved for"),
                 ("q",  "q &mdash; flow rate"),
                 ("dp", "&Delta;P &mdash; across the valve"),
                 ("gf", "G&#8347; &mdash; specific gravity"),
                 ("n1", "N&#8321; &mdash; equation constant"),
                 ("fp", "F&#8346; &mdash; piping geometry"))] +
            ['</div>']),
        "lessons": lessons,
        "welcome": {"body": [
            "Liquid Cv Sizing.",
            "Two lessons. What a required Cv is against a valve’s rated "
            "Cv and where each term of the sizing equation comes from, "
            "then the Sourcebook’s own propane case worked through to a "
            "valve size.",
            "Continue to begin.",
        ]},
        "outro": {
            "kicker": "Complete",
            "title": "Liquid Cv Sizing",
            "body": ["A valve is suitable for a service when its rated Cv "
                     "covers the Cv that service requires. The sizing "
                     "equation produces the second number; the flow "
                     "coefficient table carries the first."],
        },
        "head": io.open(os.path.join(HERE, "lesson.css"),
                        encoding="utf-8").read(),
        "script": data + io.open(os.path.join(HERE, "lesson.js"),
                                 encoding="utf-8").read(),
    })
    print("  ok    wrote %s (%.0f KB)"
          % (os.path.basename(out), os.path.getsize(out) / 1024.0))

    html = io.open(out, encoding="utf-8").read()
    if len(choreo) != len(timing):
        print("  BUILD FAILED: %d choreography entries for %d segments"
              % (len(choreo), len(timing)))
        return 1
    print("  ok    %d choreography entries, one per narration segment"
          % len(choreo))
    for gid in ("figLine", "figRed", "eqLine", "eqRed"):
        if ('id="%s"' % gid) not in html:
            print("  BUILD FAILED: the drawing lost #%s" % gid)
            return 1
    print("  ok    both lifted figures and the equation are present")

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
