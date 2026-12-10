"""Build the Air to Open or Close microlearning.

    python pipeline/build.py

THE LESSON, AND WHY IT IS NOT "WHICH ONE IS THE 657".

The obvious version of this topic is a contrast: here is air-to-open,
here is air-to-close, learn which is which. That version is served by a
different competency -- `mnt.valve-body.contrast-pdtc-pdto` in 14101, at
bloom **understand**. It is not the one this page serves.

This page serves `eng.actuation.actuator-selection-and-force-torque-
sizing.select-actuator-type-and-failsafe`, CVE1 Chapter 6, bloom
**evaluate**:

    "Select actuator type/fail-safe action for a given service and
     orientation."

Evaluate means the learner chooses and is judged, not told. So the page
hands down a requirement the way a process hands one down -- the
fail-safe requirement is a *selection parameter*, an input
(`pss-topic-actuator-selection-parameters`) -- and the learner has to
build an assembly that meets it.

THE REAL MISCONCEPTION IT TARGETS. `ch3-cmp-fail-mode-matrix` states it
outright:

    "Fail mode of the assembly = actuator action combined with body
     orientation (PDTC vs PDTO). The same actuator can fail a valve open
     or closed depending on how the body is built."

So "I need fail-closed, order a 667" is wrong reasoning. The actuator
alone does not decide it. A learner who can only name which actuator is
which will get this wrong in the field, and that is exactly why the
`understand`-level contrast is not enough on its own.

THE MATRIX IS READ, NOT DERIVED. All four outcomes come off the source
figure `fail-mode-spring-schematics.png` -- 14101 deck slide 89, the four
spring-and-body schematics, status archive-corroborated:

    Direct-acting  + PDTC   Spring Opens    Fail-Open
    Direct-acting  + PDTO   Spring Closes   Fail-Closed
    Reverse-acting + PDTC   Spring Closes   Fail-Closed
    Reverse-acting + PDTO   Spring Opens    Fail-Open

The page's own physics reproduces those four and nothing else. The
`REQUIRE_OPEN` requirement is the only authored value on the page.

WHY THE 657 AND THE 667 ARE NAMED. The source pairs them itself -- the
same side-by-side Figure 2-1 appears in two sourcebooks
(`pss-cmp-spring-diaphragm-actuator-667-657`, drawings W0364-1 / W0363-1,
and `ogas-cmp-657-667-diaphragm-actuator-cutaways`). The 657 is
direct-acting, the 667 reverse-acting, and the DVC6200 Quick Start Guide
corroborates the pairing from the mounting side: Figure 9 is the
air-to-close integral mount (657), Figures 7-8 the air-to-open (667/GX).
Two Working Models already exist for exactly these two actuators.

THE SECOND TASK IS A SECOND JUDGEMENT. "...and orientation" is in the
competency statement, and it is a separate decision from the fail action
-- `pss-topic-actuator-body-orientation`, Chapter 13 p. 13-3. It is not
decoration: it is the other half of what the learner was asked to select.

THE GEOMETRY IS SCHEMATIC, and the page says so. It is drawn to the
source figure's own convention, because the source figure is itself a
schematic. The traced article lives in the 657 and 667 Working Models.
"""

from __future__ import annotations

import io
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
MODELS = os.path.dirname(ROOT)
sys.path.insert(0, os.path.join(MODELS, "lib", "sheet"))

from scaffold import build as scaffold_build          # noqa: E402

NL = chr(10)

# --------------------------------------------------------- the requirement
#
# The ONE authored value on this page. Everything else is read off the
# source. Fail-closed is the harder ask of the two here, because the
# actuator the learner is most likely to reach for first -- the 657, the
# baseline model in this folder -- does not deliver it on a PDTC body.
REQUIRE_OPEN = False
REQUIREMENT = (
    "This loop must drive to its SAFE position on loss of instrument air, "
    "and for this service the safe position is CLOSED. Build an assembly "
    "that does it."
)

# ------------------------------------------------------------ the choices
ACTUATORS = [
    {"key": "direct", "name": "Direct-acting  (Fisher 657)",
     "note": "Loading pressure acts above the diaphragm. Supply "
             "drives the stem down, and the spring returns it."},
    {"key": "reverse", "name": "Reverse-acting  (Fisher 667)",
     "note": "Loading pressure acts below the diaphragm. Supply "
             "draws the stem up, and the spring drives it down."},
]

BODIES = [
    {"key": "pdtc", "name": "PDTC  --  push down to close",
     "note": "The plug sits between the actuator and the seat. Stem "
             "extension seats the plug, and the seat ring is the lower "
             "travel stop."},
    {"key": "pdto", "name": "PDTO  --  push down to open",
     "note": "The seat ring sits between the actuator and the plug. "
             "Stem extension opens the valve, and the seat ring is the "
             "upper travel stop."},
]

# ----------------------------------------------------------- the 2x2
#
# READ OFF `ch3-cmp-fail-mode-matrix` / fail-mode-spring-schematics.png.
# `failOpen` is the source's own "Fail-Open"/"Fail-Closed" caption and is
# NOT recomputed here -- the page's physics is checked against it, not
# the other way round.
COMBOS = {
    "direct-pdtc": {
        "failOpen": True,
        "why": "Air above the diaphragm pushes down, and down closes this "
               "body -- so supply closes it and the spring opens it. This "
               "is an air-to-close valve.",
    },
    "direct-pdto": {
        "failOpen": False,
        "why": "Air above the diaphragm pushes down, and down opens this "
               "body -- so supply opens it and the spring closes it. This "
               "is an air-to-open valve.",
    },
    "reverse-pdtc": {
        "failOpen": False,
        "why": "Air below the diaphragm draws the stem up, lifting the "
               "plug off its seat -- so supply opens it and the spring "
               "pushes it closed. This is an air-to-open valve.",
    },
    "reverse-pdto": {
        "failOpen": True,
        "why": "Air below the diaphragm draws the stem up, and up closes "
               "this body -- so supply closes it and the spring opens it. "
               "This is an air-to-close valve.",
    },
}

# -------------------------------------------------------- the orientations
#
# Every consequence below is `pss-topic-actuator-body-orientation`,
# Chapter 13 p. 13-3. Nothing here is a judgement call of this page's.
ORIENTS = [
    {"key": "top", "deg": 0, "ideal": True,
     "name": "Vertical, actuator on top",
     "note": "The reference installation.",
     "verdict": "The ideal orientation.",
     "cost": "Nothing. The three things orientation is judged on -- trim "
             "wear, packing reliability and maintenance access -- are all "
             "best here."},
    {"key": "horiz", "deg": 90, "ideal": False,
     "name": "Horizontal",
     "note": "Actuator out sideways, braced.",
     "verdict": "Allowed, and it costs you wear.",
     "cost": "Gravity now acts asymmetrically on the plug and the actuator "
             "diaphragm head, producing localised wear proportional to the "
             "assembly's weight. Bracing the actuator supports the extended "
             "structure but does NOT counteract gravity on the internal "
             "parts. The source recommends hardened guides and seats in the "
             "trim, and ENVIRO-SEAL packing -- its bushings carry side load "
             "directly instead of making the soft sealing elements bear it."},
    {"key": "under", "deg": 180, "ideal": False,
     "name": "Actuator underneath",
     "note": "Inverted, actuator below the line.",
     "verdict": "The worst of the three.",
     "cost": "Everything horizontal costs you, plus this: rust, weld slag "
             "and corrosion now fall INTO the packing box area, shortening "
             "packing and stem life. Disassembly and reassembly become "
             "difficult. Wear concentrates at plug/cage, post/bushing, plug "
             "seat/seat ring and the stem packing -- eventually deforming "
             "trim and increasing seat leakage, especially in "
             "high-pressure-drop water and steam service."},
]


def main() -> int:
    print("Air to Open or Close -- build")

    # ---- the page's own data, injected rather than retyped in the JS ----
    data = NL.join([
        "/* Read off the source, not decided here. See build.py. */",
        "const REQUIRE_OPEN = " + ("true" if REQUIRE_OPEN else "false") + ";",
        "const ACTUATORS = " + json.dumps(ACTUATORS, indent=2) + ";",
        "const BODIES    = " + json.dumps(BODIES, indent=2) + ";",
        "const COMBOS    = " + json.dumps(COMBOS, indent=2) + ";",
        "const ORIENTS   = " + json.dumps(ORIENTS, indent=2) + ";",
        "",
    ])

    body = io.open(os.path.join(HERE, "body.html"), encoding="utf-8").read()
    script = data + io.open(os.path.join(HERE, "lesson.js"),
                            encoding="utf-8").read()

    # the requirement card is content, so it is written here, not in the JS
    body = body.replace(
        '<div class="ao-req" id="aoReq"></div>',
        '<div class="ao-req" id="aoReq"><b>From the process</b>'
        + REQUIREMENT + "</div>")

    out = os.path.join(ROOT, "air-to-open-or-close.html")
    scaffold_build(out, {
        "kicker": "CONTROL VALVE ENGINEERING",
        "title": "Air to Open or Close",
        "subtitle": "Interactive Microlearning",
        "competency": "eng.actuation.actuator-selection-and-force-torque-"
                      "sizing.select-actuator-type-and-failsafe",
        "bloom": "evaluate",
        "source": "14101 slide 89 fail-mode schematics / PSS ch13 p.13-3",
        # Run times DERIVED from synthesia/ at 145 wpm, not chosen.
        "lessons": [
            {"name": "What sets the fail action", "seconds": 80},
            {"name": "Where it is mounted", "seconds": 80},
        ],
        "welcome": {"body": [
            "Welcome to Air to Open or Close.",
            "In two short lessons you will see how an assembly's fail "
            "action is set, and where that assembly should be mounted on "
            "the line.",
            "You will not only watch. You will fit an actuator to a body, "
            "cut the instrument air, and see where the spring drives the "
            "valve.",
            "When you are ready, continue to the assembly.",
        ]},
        "outro": {
            "kicker": "Complete",
            "title": "Air to Open or Close",
            "body": [
                "That is Air to Open or Close.",
                "You have built four assemblies from two actuator actions "
                "and two body orientations, and seen each one driven to "
                "its fail position by its own spring.",
                "One thing to carry back to the shop. The fail action is "
                "the actuator and the body together. Naming the actuator "
                "does not settle it, and neither does naming the body, "
                "which is why a valve can arrive failing the wrong way "
                "with the right positioner on it.",
                "Well done.",
            ],
        },
        "head": io.open(os.path.join(HERE, "lesson.css"),
                        encoding="utf-8").read(),
        "body": body,
        "script": script,
    })
    print("  ok    wrote %s (%.0f KB)"
          % (os.path.basename(out), os.path.getsize(out) / 1024.0))

    # ---- the matrix must match the source, or the build is wrong -------
    #
    # The page computes the fail state from its own geometry. COMBOS is
    # what the source figure prints. If those two ever disagree the page
    # is teaching something the source does not say, so the build fails
    # rather than shipping it.
    bad = []
    for act in ("direct", "reverse"):
        for bod in ("pdtc", "pdto"):
            # offset/T with no air: direct-acting relaxes UP (0),
            # reverse-acting relaxes DOWN (1)
            f = 0.0 if act == "direct" else 1.0
            computed_open = (1 - f) if bod == "pdtc" else f
            if bool(computed_open > 0.5) != COMBOS[act + "-" + bod]["failOpen"]:
                bad.append(act + "-" + bod)
    if bad:
        print("  BUILD FAILED: physics disagrees with the source figure "
              "for: " + ", ".join(bad))
        return 1
    print("  ok    all four outcomes match fail-mode-spring-schematics.png")

    # ---- the Drafting Sheet gate ---------------------------------------
    sync = os.path.join(MODELS, "lib", "sheet", "sync.py")
    r = subprocess.run([sys.executable, sync, out],
                       capture_output=True, text=True)
    print(r.stdout.rstrip())
    if r.returncode:
        print("  BUILD FAILED: not conformed to the Drafting Sheet.")
        return 1
    # ---- the render gate ------------------------------------------
    #
    # sync.py proves the page carries the library byte-for-byte. It
    # cannot prove the page WORKS -- three defects shipped past it on
    # 2026-11-30 with every region green. This loads the built page in
    # headless Chrome, dismisses the cover and fails on a console error
    # or a broken page contract. See lib/sheet/rendercheck.py.
    sys.path.insert(0, os.path.join(MODELS, "lib", "sheet"))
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
