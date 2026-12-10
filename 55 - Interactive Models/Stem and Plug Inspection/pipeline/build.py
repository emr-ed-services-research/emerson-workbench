# -*- coding: utf-8 -*-
"""Build the Stem and Plug Inspection microlearning.

    python pipeline/build.py

WHAT THIS IS, AND WHAT IT IS NOT (Franz, 2026-12-08):

    "This narrative is what will be spoken over images. We will not have
     any interaction for the micro, other than the navigation panes,
     bars, and lesson selection/pause and play."

So this is a NARRATED SEQUENCE, not an operable model. There is nothing
to click in the drawing: no pins, no switches, no sliders. The learner
picks a lesson, plays it, pauses it. That is the whole surface.

The build before this one was an interactive traced cutaway. It was the
wrong product, and the traced-geometry work is not lost -- it is still in
`lib/parts/ed-nps8-trim.json` and `partlib.archetype_section()`, which
Packing already uses.

ONE MEDIUM. All four lessons run on the model, rebuilt 2026-12-09.
Franz's photographs stay in the folder as reference -- the unbalanced
plug's waist ratio is measured off one of them -- but the page no
longer carries them, and the switching between media that produced
every defect in the previous build is gone with them.

IT RUNS ON THE 657's OWN ENGINE. `lib/sheet/playback.js` is the 657's
narration core, already extracted, with a five-function seam --
reset/focus/hl/setInput/update -- plus SECTIONS, TIMING and CHOREO.
This page supplies that seam and nothing else. It does not reimplement
playback, which was the standing failure mode here.

TIMING IS DERIVED, NOT AUTHORED. Every segment's duration is its own
word count at 145 words per minute, the rate Packing's rail times were
derived at. Rewrite a line and its segment re-times itself on the next
build, and so does the rail, and so does the cover.

NO AUDIO YET. Rendering narration spends Synthesia credits and that
needs Franz's written approval. Until then the page drives playback.js
from a silent clock of the same duration -- see `makeSilentClock` in
lesson.js -- and shows the line being spoken as a caption, so the pacing
is reviewable now. When the tracks land, point `audio` back at
`#pb-audio` and delete the clock. Nothing else changes.

LESSON 3 IS NOT BUILT. It is proposed in
`PROPOSAL -- lesson 3.md`, from sourced images the vault already holds.
Franz's instruction was lessons 1 and 2 built, lesson 3 proposed.
"""

from __future__ import annotations

import base64
import io
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
MODELS = os.path.dirname(ROOT)
SHEET = os.path.join(MODELS, "lib", "sheet")
sys.path.insert(0, SHEET)

from scaffold import build as scaffold_build          # noqa: E402
sys.path.insert(0, HERE)
from plug3d import scene_data                          # noqa: E402

NL = chr(10)
OUT = os.path.join(ROOT, "stem-plug-inspection.html")

WPM = 145.0          # the rate every run time in this folder is derived at
MIN_SEG = 2.4        # seconds; a four-word line still needs room to land


# THE FIGURE IS AN ANCHOR, NOT A DRAWING.
#
# Rebuilt 2026-12-09 as ONE medium. The micro used to carry Franz's
# photographs in an SVG for lessons 1 and 2 and the model for 3 and 4,
# and the switching between them was the source of every defect in that
# build -- a canvas sized to the wrong element, a canvas pinned to a
# rect that moved when the rail opened, plate placement that only
# applied to half the lessons. Franz, 2026-12-09: "The photo lessons
# could be replaced by our new 3d, why not do that."
#
# So the model carries all four lessons and the SVG carries nothing. It
# stays because the Drafting Sheet measures it: `.fig svg` height-fits
# and layout.js reads that rect to place the title block. The canvas is
# laid onto whatever box it ends up with.
#
# THE PHOTOGRAPHS REMAIN IN THE FOLDER as reference and as the source
# the model was checked against -- the unbalanced plug's waist ratio is
# measured off one of them. They are inputs now, not output.

# ---------------------------------------------------------------- frame
#
# `.fig svg` height-fits, so a viewBox wider than about 0.77 aspect has
# its sides clipped by overflow:hidden, silently. 1480x1930 is 0.767.
VIEWBOX = "0 0 1480 1930"
VB_W, VB_H = 1480.0, 1930.0

# ------------------------------------------------------------- narration
#
# LESSON 1 IS FRANZ'S OWN TEXT, from his mark-up of the review document
# on 2026-12-08. Three corrections, all flagged to him first:
#
#   "gauges" -> "gouges"  (3x; the manuals say nicks and scratches)
#   "An damaged" -> "A damaged"
#   one clause added naming what the instruction manual calls the two
#   surfaces, which is the structure he had already reached himself
#
# Nothing else of his was touched. Where I had reservations -- "meet its
# specified leakage classification" is the construction's property more
# than the chamfer's -- they are raised with him, not edited out here.
#
# `model` changes the beat when the SEGMENT STARTS, which is after the
# previous sentence has finished speaking -- Franz's rhythm rule, and
# why this runs on playback.js rather than a timer. A segment with no
# `model` holds the beat before it, so the view stays put while the
# narration finishes the thought.
#
# There used to be `img`, `pair` and `cue` here as well, for the two
# lessons that ran on photographs. The rebuild of 2026-12-09 put every
# lesson on the model -- Franz: "rebuild it as one medium, all model" --
# and they were left behind, setting null on all 35 choreography
# entries. Dead plumbing in a generated file is a trap for whoever reads
# it next, so it is gone.

# LESSON 1 IS FRANZ'S OWN TEXT, from his mark-up of 2026-12-08. Three
# corrections only, all flagged to him: "gauges" -> gouges (3x),
# "An damaged" -> "A damaged", and one clause of mine REMOVED on
# 2026-12-09 -- I had inserted "the instruction manual names them the
# lower and the upper seating surface", and narration does not talk
# about the manual. The provenance lives in the declaration.
#
# `model` names the plug and the beat the viewer moves to.

LESSON1 = [
    {"model": ("balanced", "part"), "text":
     "During installation or while conducting routine maintenance, "
     "valve plug and stem inspection is required to ensure proper "
     "functioning of a sliding stem control valve."},
    {"text":
     "A damaged stem can cause damage to packing, and a damaged plug "
     "can cause damage to the seat and the interior of the valve body."},

    {"model": ("unbalanced", "part"), "text":
     "An unbalanced plug has a single leak path, between its chamfered "
     "tip and the seat."},
    {"model": ("unbalanced", "tip"), "text":
     "A properly operating plug depends on its precisely machined "
     "chamfer to make contact with the seat and meet its specified "
     "leakage classification."},
    {"text":
     "Small gouges or damage can allow small jets of process to pass "
     "through, causing damage to the plug, the seat, and the interior "
     "of the valve body."},

    {"model": ("balanced", "part"), "text":
     "A balanced plug has two leak paths: between the chamfered tip "
     "and the seat, and between its seal ring and the cage."},
    {"model": ("balanced", "seal"), "text":
     "In addition to the chamfered mating surface, the seal ring area "
     "requires additional inspection for gouges and damage."},

    {"model": ("balanced", "stem"), "text":
     "The valve stem must also be inspected for damage, especially the "
     "areas that pass through the packing."},
    {"text":
     "Even small gouges can tear PTFE or graphite packing, reducing "
     "the packing's seal and allowing process to escape from the "
     "interior of the valve body."},
]

# LESSON 2 IS GONE, AND SO IS THE RADIUS PLUG. It compared the two
# seating forms on one body -- standard tip against radius tip -- and
# existed for no other reason. Franz, 2026-12-09: "The radius plug is
# just wrong. Remove it from this micro completely. We will cover stem
# and plug inspection from the balanced and unbalanced plug examples."
#
# Removing the plug removes the comparison, so the lesson went with it
# rather than being left as four segments about a part that is no
# longer on screen. Three lessons now, and the numbering closed up.

# LESSONS 3 AND 4 RUN ON THE MODEL, not on photographs. The register is
# Franz's, revised with him on 2026-12-09: objective statements, no
# second person, no asides, no sign-off. What to inspect, how, why it
# matters, and what to do with what is found. The sourcing is real and
# lives in the declaration; it is not narrated.
#
# `model` on a segment names the beat the viewer moves to. The camera
# is driven by the lesson. Nothing in the drawing is a target while a
# lesson is playing -- Franz: "Interaction here can simply be a way to
# hold and see when the lesson is not running."

LESSON3 = [
    {"model": ("balanced", "tip"), "text":
     "The chamfered tip is the seating surface of the valve plug and "
     "requires inspection whenever the trim is removed."},
    {"text":
     "Process passing across a closed seat erodes the chamfer and "
     "carries metal away with it."},
    {"text":
     "Particulates trapped under seat load score the contact band."},
    {"text":
     "Minor defects can be lapped out; deep gouges require machining, "
     "and a tip that cannot be returned to its seating geometry is "
     "replaced."},

    {"model": ("balanced", "seal"), "text":
     "The sealing surface under the seal ring requires inspection "
     "during installation and seal replacement."},
    {"text":
     "Metal particulates in the process fluid can wedge into and gouge "
     "this surface."},
    {"model": ("balanced", "scratch"), "text":
     "Blunt tools used to remove the seal can also cause damage."},
    {"text":
     "Deep gouges that appear to degrade the quality of the seal may "
     "require a plug replacement."},

    {"model": ("balanced", "stem"), "text":
     "The valve stem requires inspection along the length that passes "
     "through the packing."},
    {"text":
     "Particulates carried into the packing box can score this length."},
    {"text":
     "Handling damage and corrosion can do the same."},
    {"text":
     "Scoring deep enough to tear PTFE or graphite packing requires "
     "replacement of the stem, and will not be corrected by tightening "
     "the packing flange."},
]

LESSON4 = [
    {"model": ("balanced", "lap"), "text":
     "Lapping the plug against the seat ring leaves a visible mark on "
     "the seating surface."},
    {"text":
     "That mark is the inspection."},
    {"text":
     "It should run solid and even all the way around, which shows the "
     "plug is seating evenly."},
    {"text":
     "A break in it shows a defect the lapping has not removed, and "
     "deep nicks require machining rather than further lapping."},

    {"model": ("balanced", "gouge"), "text":
     "A gouge breaks the seal where it sits."},
    {"text":
     "The plug seats normally everywhere else, so stroking the valve "
     "gives no indication the gouge is there."},
    {"text":
     "With the valve shut, process passes through the break at full "
     "shutoff pressure and erodes both the plug and the seat ring."},
    {"text":
     "Erosion widens the break, and the leak grows with it."},
]

LESSONS = [
    {"name": "Identification", "segments": LESSON1},
    {"name": "The three surfaces", "segments": LESSON3},
    {"name": "Lapping and what interrupts it", "segments": LESSON4},
]


def seconds_for(text):
    """A segment's own word count at 145 wpm, floored so a short line
    still has room to land."""
    return max(MIN_SEG, round(len(text.split()) / WPM * 60.0, 1))


def timed(lesson):
    """Fill in each segment's duration and carry the beat forward.

    A segment with no `model` keeps the beat before it -- which is the
    point: the view holds while the narration finishes the thought.
    """
    out, model = [], None
    for seg in lesson["segments"]:
        model = seg.get("model", model)
        if model is None:
            raise SystemExit("build: the first segment of %r names no "
                             "model beat" % lesson["name"])
        out.append({"text": seg["text"],
                    "seconds": seconds_for(seg["text"]),
                    "model": list(model)})
    return out


# ----------------------------------------------------------------- the SVG
# ----------------------------------------------------------------- gates
CUT = re.compile(
    r"(never\s+field[-\s]?lapped"
    r"|re[-\s]?machined,?\s+not\s+field[-\s]?lapped"
    r"|lapping\s+a\s+radius\s+tip)",
    re.I)


def main():
    print("Stem and Plug Inspection -- build")
    print("  one medium: every lesson runs on the model")

    lessons, total = [], 0.0
    for les in LESSONS:
        segs = timed(les)
        secs = sum(s["seconds"] for s in segs)
        total += secs
        lessons.append({"name": les["name"],
                        "segments": [{"text": s["text"],
                                      "seconds": s["seconds"]} for s in segs]})
        print("  ok    lesson %-28s %2d segments  %5.1f s  (%d:%02d)"
              % (les["name"], len(segs), secs, int(secs) // 60, int(secs) % 60))
        for n, sg in enumerate(segs, 1):
            print("        %2d  %5.1fs  %s" % (
                n, sg["seconds"], "/".join(sg["model"])))
        les["_timed"] = segs
    print("  ok    %d:%02d total, every duration derived at %g wpm"
          % (int(total) // 60, int(total) % 60, WPM))

    # CHOREO is one entry per TIMING entry, in the same flat order the
    # scaffold builds TIMING in. Index drift between the two is the
    # whole class of bug this shape avoids: they are generated together.
    choreo = []
    for les in LESSONS:
        for s in les["_timed"]:
            choreo.append({"model": s["model"]})

    # The narration scripts are WRITTEN from the same lists the page is
    # built from, so there is no second copy to drift. Editing a script
    # by hand has no effect; edit the LESSON lists above and rebuild.
    sdir = os.path.join(ROOT, "synthesia")
    if not os.path.isdir(sdir):
        os.makedirs(sdir)
    for i, les in enumerate(LESSONS, 1):
        body = (NL + NL).join(s["text"] for s in les["_timed"])
        path = os.path.join(sdir, "lesson-%02d-script.txt" % i)
        io.open(path, "w", encoding="utf-8", newline=NL).write(body + NL)
        print("  ok    wrote synthesia/lesson-%02d-script.txt (%d words)"
              % (i, len(body.split())))

    # AND REMOVE THE ONES IT NO LONGER WRITES. Dropping a lesson used to
    # leave its script sitting in the folder -- lesson-04-script.txt
    # survived the cut from four lessons to three, and a narration
    # script for a lesson that does not exist is exactly the kind of
    # thing that gets voiced by mistake. A generated directory should
    # match what the generator produced, so stale scripts go.
    for f in sorted(os.listdir(sdir)):
        if not (f.startswith("lesson-") and f.endswith("-script.txt")):
            continue
        if int(f[7:9]) > len(LESSONS):
            os.remove(os.path.join(sdir, f))
            print("  ok    removed stale synthesia/%s" % f)

    # THE MODEL, from the same generator the standalone proof uses.
    model = scene_data(quiet=True)
    three = os.path.join(MODELS, "lib", "vendor", "three.r128.min.js")
    view = os.path.join(MODELS, "lib", "plugview.js")
    for f in (three, view):
        if not os.path.exists(f):
            raise SystemExit("build: missing " + f)
    three_js = io.open(three, encoding="utf-8").read()
    view_js = io.open(view, encoding="utf-8").read()
    print("  ok    three.js r128 (%.0f KB) and lib/plugview.js (%.0f KB) "
          "inlined" % (len(three_js) / 1024.0, len(view_js) / 1024.0))

    svg = '<g id="figAnchor"></g>'   # the sheet measures the SVG

    data = NL.join([
        "/* From pipeline/build.py. CHOREO is index-aligned with TIMING",
        "   because both are generated in the same pass. */",
        "const CHOREO_BEATS = " + json.dumps(choreo, indent=1) + ";",
        "const MODEL = " + json.dumps(model) + ";",
        "",
    ])

    scaffold_build(OUT, {
        "kicker": "FISHER EASY-E",
        "title": "Stem and Plug Inspection",
        "subtitle": "Interactive Microlearning",
        "competency": "mnt.valve-body.assess-trim-reuse",
        "bloom": "analyze",
        "source": "Photographs supplied by Emerson Educational Services "
                  "&middot; ET IM D100398X012 Table 2",
        "viewbox": VIEWBOX,
        "playback": True,
        "asm": svg,
        # THE CANVAS LIVES BESIDE THE DRAWING, not instead of it. The
        # Drafting Sheet's figure slot is SVG-shaped -- `.fig svg`
        # height-fits, and layout.js measures that rect to centre the
        # title block -- so the SVG stays, keeps its viewBox and carries
        # the photographs, and the canvas is laid over the same rect for
        # the model lessons. No library change, and nothing the sheet
        # measures moves.
        # THE INTRO IS THE PROOF'S OWN BUTTONS. Franz, 2026-12-09:
        # "Can you make the 3d model we had before moving it to the
        # micro template the interactive intro, just not include all
        # the extraneous text that was below the model. Just switching
        # between the buttons was good."
        #
        # So: the two rows plug-3d.html carries, and not its `.decl`
        # block -- "What is sourced, and what is not" -- which is the
        # text that was below the model. The declaration is not lost;
        # it lives in partlib.seat_declaration() and in the README.
        #
        # SPIN is gone because nothing spins. STAINLESS is gone because
        # the part is always stainless now. RADIUS TIP never arrives:
        # the plug it switched to is out of this micro.
        "body": NL.join([
            '<canvas id="plugCanvas" aria-hidden="true"></canvas>',
            '<div id="turnHint">Drag to turn &middot; scroll to zoom</div>',
            '<div id="plugControls">',
            '  <div class="pc-row pc-type">',
            '    <button data-plug="balanced" class="on">'
            '<b>Balanced</b><span>two leak paths</span></button>',
            '    <button data-plug="unbalanced">'
            '<b>Unbalanced</b><span>one leak path</span></button>',
            '  </div>',
            '  <div class="pc-row pc-view">',
            '    <button data-region="part" class="on">The part</button>',
            '    <button data-region="tip">Chamfered tip</button>',
            '    <button data-region="seal">Seal ring area</button>',
            '    <button data-region="stem">Stem</button>',
            '    <button data-region="gouge">A gouge in the tip</button>',
            '    <button data-region="scratch">Scratched seal area</button>',
            '    <button data-region="lap">The lap line</button>',
            '  </div>',
            '</div>',
        ]),
        "lessons": lessons,
        "welcome": {"body": [
            "Stem and Plug Inspection.",
            "Three lessons. The trim that comes out of a valve body, "
            "the three surfaces an inspection covers, and the mark "
            "lapping leaves behind.",
            "Continue to begin.",
        ]},
        "outro": {
            "kicker": "Complete",
            "title": "Stem and Plug Inspection",
            "body": [
                "An unbalanced plug seals on one surface. A balanced plug "
                "seals on two, and carries a seal ring that must be "
                "removed before the surface under it can be inspected.",
                "The plug, the seat ring and the seal ring are specified "
                "as a set. Identification precedes inspection, and "
                "inspection precedes any decision to lap, machine or "
                "replace.",
            ],
        },
        "head": io.open(os.path.join(HERE, "lesson.css"),
                        encoding="utf-8").read(),
        "script": NL.join([
            "/* three.js, vendored and inlined -- see lib/vendor/README.md */",
            three_js,
            "/* >>> lib/plugview.js */",
            view_js,
            "/* <<< lib/plugview.js */",
            data,
            io.open(os.path.join(HERE, "lesson.js"),
                    encoding="utf-8").read(),
        ]),
    })
    print("  ok    wrote %s (%.1f MB)"
          % (os.path.basename(OUT), os.path.getsize(OUT) / 1048576.0))

    page = io.open(OUT, encoding="utf-8").read()
    bad = CUT.findall(page)
    if bad:
        print("  BUILD FAILED: the unsourced tip-repair claim is back: "
              + ", ".join(sorted(set(b if isinstance(b, str) else b[0]
                                     for b in bad))[:3]))
        print("        ET IM D100398X012 Table 2 note 2 gives the Class V")
        print("        CONFIGURATION and says nothing about repair.")
        return 1
    print("  ok    the unsourced tip-repair claim is absent")

    # Every segment must have a plate behind it, and every plate a slot.
    if len(choreo) != sum(len(l["segments"]) for l in lessons):
        print("  BUILD FAILED: CHOREO and TIMING are different lengths")
        return 1
    print("  ok    %d choreography entries, one per narration segment"
          % len(choreo))

    r = subprocess.run([sys.executable, os.path.join(SHEET, "sync.py"), OUT],
                       capture_output=True, text=True)
    print(r.stdout.rstrip())
    if r.returncode:
        print("  BUILD FAILED: not conformed to the Drafting Sheet.")
        return 1

    from rendercheck import check as render_check      # noqa: E402
    problems = render_check(OUT)
    if problems:
        print("  BUILD FAILED: the page does not render clean.")
        for x in problems:
            print("          " + x)
        return 1
    print("  ok    renders clean (1500x980, cover dismissed, console clean)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
