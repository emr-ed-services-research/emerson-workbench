"""Build the Packing Adjustment microlearning.

    python pipeline/build.py

THE LESSON: ONE PART, THREE MOMENTS OF ITS LIFE.

Rebuilt 2026-12-01 from the hard sources first. The previous pass
invented a schematic packing box while a labelled sectional and a
rendered bonnet cutaway both sat in the library, printed a grubby slide
photo beside it whose numbered arrows pointed at nothing, and anchored
its packing rings 226 px below the follower that was supposedly
compressing them. Franz: "you really took a lot of liberties." Correct.

Reading the held documents rather than the deck gives three things, and
they are not three topics -- they are the same part, specified, built
and adjusted, and they are in tension:

  1. A STACK WITH AN ORDER.  ET IM D100398X012 Figure 4: one ring at a
     time, each seated with the follower. CVH Figure 3.24 names the nine
     parts of a standard PTFE V-ring set in order. Orientation matters --
     the adapters face a particular way, the lantern ring sits at the
     leak-off port.

  2. A THING YOU SET, AND WHAT STOPS YOU DIFFERS.  Spring-loaded PTFE
     bottoms its follower. ENVIRO-SEAL goes spring-flat. Jam PTFE, jam
     graphite and HIGH-SEAL tell you nothing -- torque table, two-step,
     load scale.

  3. A FORCE.  CVH 5.11.1.3 makes packing friction force **C** in
     A+B+C+D and Figure 5.5 carries the values: 5/16" stem single PTFE
     is 20 lbf, 2" stem graphite at Class 2500 is 3245. Two orders of
     magnitude. The Handbook also says C, unlike A/B/D, is explicitly
     NOT 100% repeatable.

THE TENSION, AND WHY IT IS ONE LESSON. Tighter seals better and costs
you friction, and that friction is a force somebody already sized the
actuator for. Figure 5.5's own footnote closes the loop:

    "Values shown are frictional forces typically encountered when using
     standard packing flange bolt torquing procedures."

Force C is CONDITIONAL on the packing having been set by the printed
procedure. Set it any other way and the number the sizing rests on no
longer describes the valve in front of you. That is a maintenance action
with an engineering consequence, stated by the source rather than
inferred, and it is why this lesson reaches past
`mnt.valve-body.adjust-packing` into force C at the end instead of
stopping at "what tells you to stop".

DIVIDED BY MATERIAL -- PTFE, graphite, ENVIRO-SEAL. That is how
`ch2-cmp-stem-packing-by-service` divides it, and it is Franz's call
after catching an earlier pass filing spring-loaded PTFE under a
"live-loaded" umbrella the sources do not use. See the note above
MATERIALS for what was wrong and why. Material-first also means lesson
2's axis is the same axis as Figure 5.5's columns in lesson 3.

THE GEOMETRY IS NOT TRACED YET, AND THE PAGE SAYS SO. The drawing area
carries the proposed TRACE BASE in place, at scale, so the plan is
reviewable: CVH Figure 3.24 for the PTFE and graphite stacks (it carries both
columns) and Figure 3.31 for the ENVIRO-SEAL Belleville arrangement. Both are clean line cutaways,
both already extracted. Tracing needs Franz's painted masks; this page
does not approximate it and does not pretend to be finished.

NO TORQUE VALUES ARE PRINTED, AND A GATE ENFORCES IT.
`ch2-cmp-packing-adjustment-by-type`'s own note: torque and scale values
live in the manuals, not on the slide. The previous pass honoured that
by hand. A gate is what keeps it true.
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
VAULT = os.path.dirname(MODELS)
SHEET = os.path.join(MODELS, "lib", "sheet")
sys.path.insert(0, SHEET)

from scaffold import build as scaffold_build          # noqa: E402
sys.path.insert(0, os.path.join(MODELS, "lib"))
import partlib                                         # noqa: E402

NL = chr(10)

FIGURES = os.path.join(
    VAULT, "20 - Source Library", "Handbooks & Sourcebooks",
    "Control Valve Handbook — extracted-figures")


def data_uri(filename: str) -> str:
    """A figure from the Handbook's own extraction, as a data URI.

    From `extracted-figures/`, NOT from a course build folder -- the
    nearest-looking export is routinely a stale pre-refinement crop
    (vault CLAUDE.md rule 2).
    """
    path = os.path.join(FIGURES, filename)
    if not os.path.exists(path):
        raise SystemExit("build: missing extracted figure " + filename)
    with open(path, "rb") as fh:
        return "data:image/png;base64," + base64.b64encode(fh.read()).decode()


# ---------------------------------------------------------------- lesson 1
#
# The nine parts of a standard PTFE V-ring set, in the order CVH Figure
# 3.24 prints them, top of the box downward. The figure's own numbering.
#
# TERMINOLOGY. The figure's column header reads "Standard TFE
# V-Ring". TFE is strictly the monomer and PTFE the polymer the
# packing is actually made of; older Fisher and DuPont literature
# used TFE for both. The vault uses PTFE (325 occurrences against 13
# bare TFE, all of those quoting figure labels), so the page says
# PTFE and notes the figure's own wording rather than mixing the two
# in front of a learner.
STACK = [
    {"n": 1, "name": "Upper wiper",
     "note": "Keeps dirt off the top of the stack."},
    {"n": 2, "name": "Packing follower",
     "note": "What the flange pushes on -- and the tool each ring is "
             "seated with as the stack is built."},
    {"n": 3, "name": "Female adapter",
     "note": "Faces the V-rings. Orientation matters."},
    {"n": 4, "name": "V-ring",
     "note": "The seal itself."},
    {"n": 5, "name": "Male adapter",
     "note": "The other face. Backwards here and it will not seal."},
    {"n": 6, "name": "Washer",
     "note": "Spreads the spring's load across the stack."},
    {"n": 7, "name": "Spring",
     "note": "What makes this arrangement live-loaded: it keeps load on "
             "as the packing relaxes."},
    {"n": 8, "name": "Packing box",
     "note": "The bored recess itself -- not the bonnet casting."},
    {"n": 9, "name": "Lower wiper",
     "note": "Bottom of the stack, against the box floor."},
]

# ---------------------------------------------------------------- lesson 2
#
# DIVIDED BY MATERIAL, which is how `ch2-cmp-stem-packing-by-service`
# divides it (Franz's call, 2026-12-01):
#
#   "PTFE: low friction, below ~450 F, spring-loaded or jam.
#    Graphite: high temperature, high friction, jam or high-seal
#    live-loaded.  ENVIRO-SEAL / HIGH-SEAL: live-loaded for
#    fugitive-emission service."
#
# THE CORRECTION THIS REPLACES. The previous pass split them into "jam"
# and "live-loaded" as two top-level families, with spring-loaded PTFE
# filed under live-loaded. That umbrella was imposed, not sourced: the
# entry above puts spring-loaded and jam side by side as PTFE options and
# reserves live-loaded for ENVIRO-SEAL / HIGH-SEAL, and every IOM in the
# library tags `live-loaded packing` against those two and never against
# spring-loaded PTFE. Our own index disagrees with itself here --
# `ch2-cmp-packing-adjustment-by-type` does call single V-ring PTFE
# live-loaded -- and the previous pass took whichever entry suited a
# structure it had already chosen. Logged as an SMI defect to resolve.
#
# Material-first also makes lesson 2's axis the SAME axis as lesson 3's:
# Figure 5.5's columns are PTFE single / PTFE double / graphite ribbon
# or filament. The organising principle is the source table's own.
MATERIALS = [
    {
        "key": "ptfe",
        "name": "PTFE",
        "character": "PTFE has the lowest friction of the packing "
                     "materials. It is used below about 450 degrees "
                     "Fahrenheit.",
        "trace": "jam",
        "arrangements": [
            {"name": "Spring-loaded (single V-ring)",
             "visible": True,
             "stop": "Tighten the flange nuts until the follower shoulder "
                     "bottoms against the packing box face and the spring "
                     "is compressed. The stop is built into the part.",
             "doc": "CVH Figure 3.30, §3.4.5"},
            {"name": "Jam",
             "visible": False,
             "stop": "Torque the flange nuts to the value given in the "
                     "instruction manual. Nothing bottoms and nothing goes "
                     "flat, so the torque value is the only stopping "
                     "criterion.",
             "doc": "Fisher ET IM D100398X012, Table 4"},
        ],
    },
    {
        "key": "graphite",
        "name": "Graphite",
        "character": "Graphite is used at high temperature. Its friction "
                     "is an order of magnitude above PTFE on the same stem "
                     "size, and it relaxes after compression, so it is set "
                     "in two passes.",
        "trace": "jam",
        "arrangements": [
            {"name": "Jam (ribbon / filament)",
             "visible": False,
             "stop": "Torque the flange nuts in two passes. Graphite "
                     "relaxes after the first pass. A sacrificial zinc "
                     "washer is fitted under each ribbon ring.",
             "doc": "Fisher ET IM D100398X012, Table 4"},
            {"name": "HIGH-SEAL (live-loaded)",
             "visible": False,
             "stop": "Set a HIGH-SEAL pack with a load scale. It uses a "
                     "long-travel Belleville pack, and torque does not set "
                     "it.",
             "doc": "HIGH-SEAL bulletin D101453X012"},
        ],
    },
    {
        "key": "enviro",
        "name": "ENVIRO-SEAL",
        "character": "ENVIRO-SEAL is live-loaded for fugitive emission "
                     "service. A Belleville pack holds load on the packing "
                     "as it relaxes, so the seal is maintained without "
                     "repeated adjustment.",
        "trace": "enviro",
        "arrangements": [
            {"name": "ENVIRO-SEAL PTFE",
             "visible": True,
             "stop": "Tighten the flange nuts alternately and evenly, "
                     "keeping the packing flange parallel with the valve "
                     "flange, until the Belleville springs are compressed "
                     "completely flat -- detected by a rapid increase in "
                     "nut torque. Then loosen each nut half a turn for "
                     "PTFE or Duplex, or a quarter turn for Graphite ULF. "
                     "That backing-off is what sets the target load of 85 "
                     "per cent of maximum deflection. Flat is the step "
                     "before the setting, not the setting.",
             "doc": "ENVIRO-SEAL bulletin D101642X012, "
                    "Tightening Procedures"},
        ],
    },
]


# The drawing's placement, shared by the SVG and the JS mirror.
# TOP_D is the datum fraction at the top of the viewBox; the bonnet's own
# packing flange tops out at 0.831, so 0.87 leaves a little air above it.
# CROPPED TO THE PACKING REGION, and placed clear of the lesson card.
# The whole bonnet is 14.84 in wide, but that is its base flange --
# above datum 0.55 it is only 7.47 in, so cropping there doubles the
# scale for the part the lesson is actually about. Everything below
# 0.55 falls outside the viewBox and is clipped by it.
# CX sits right of centre because the lesson card overlays the left of
# the sheet; see the placement note in lesson.css.
PK_SCALE, PK_CX, PK_TOP_D = 110.0, 1009.0, 0.868
PK_Y0 = 430.0     # content starts here; above it is callout space

# where the packing sits, measured off the same figure (source pixels)
PK_BOX_TOP_PX, PK_BOX_BOT_PX = 480.0, 860.0


def packbox_data() -> dict:
    """What the page needs to redraw the moving parts.

    The bonnet is TRACED and static, so it is emitted once as plain SVG
    and never recomputed. Only the flange, the follower and the packing
    column move, which is why the JS mirror below is small.
    """
    d = dict(partlib.PACKING_BOX_ED20B)
    d.pop("source", None)
    f = partlib.bonnet_frame()
    return {
        "dims": d,
        "scale": PK_SCALE, "cx": PK_CX, "topDatum": PK_TOP_D,
        "yOffset": PK_Y0,
        "f2fIn": f["f2fIn"],
        "boxTopDatum": partlib.datum_of_px(PK_BOX_TOP_PX),
        "boxBotDatum": partlib.datum_of_px(PK_BOX_BOT_PX),
        "bands": {n: inches for n, px, inches
                  in partlib.PACKING_STACK_ED20B},
    }


# The stack as it is actually assembled: from the floor of the packing
# box upward, which is the order a technician builds it. Heights are the
# measured bands; the follower seats the lot once they are in.
BUILD_ORDER = [
    ("spring", "Spring"),
    ("male adapter", "Male adapter"),
    ("v-ring", "V-ring"),
    ("v-ring", "V-ring"),
    ("v-ring", "V-ring"),
    ("female adapter", "Female adapter"),
]


def _band_in(name):
    for n, px, inches in partlib.PACKING_STACK_ED20B:
        if n == name:
            return inches
    return partlib.PACKING_BOX_ED20B["springHIn"]


def moving_paths(compress: float, built: int = len(BUILD_ORDER)) -> list:
    """The parts that move, as [(id, path)] -- Python's answer.

    `built` is how many of BUILD_ORDER are in the box. The column grows
    from the packing box floor upward as parts are placed, which is how
    the set is actually assembled and what lesson 1 demonstrates. The
    follower only appears once the column is complete, because that is
    when it has something to seat on.
    """
    D = partlib.PACKING_BOX_ED20B
    SC, CX = PK_SCALE, PK_CX
    F = partlib.bonnet_frame()["f2fIn"]
    y_of = lambda dt: PK_Y0 + (PK_TOP_D - dt) * F * SC

    rs = D["stemDiaIn"] * SC / 2.0
    rb = D["boreDiaIn"] * SC / 2.0
    built = max(0, min(len(BUILD_ORDER), int(built)))
    full = (built >= len(BUILD_ORDER))
    travel = D["followerTravelIn"] * SC * (max(0.0, min(1.0, compress))
                                           if full else 0.0)

    floor = y_of(partlib.datum_of_px(PK_BOX_BOT_PX))
    out = []

    # from the floor upward
    y = floor
    for i in range(built):
        key = BUILD_ORDER[i][0]
        h = _band_in(key) * SC
        if key == "spring":
            h = D["springHIn"] * SC - travel
            solid = D["springTurns"] * D["springWireIn"] * SC
            h = max(solid, h)
            out.append(("pkSpring",
                        partlib._coil_pair(CX, y - h, h, rs, rb,
                                           D["springTurns"])))
        else:
            out.append(("pkBand%d" % i,
                        partlib._ring_pair(CX, y - h, h, rs, rb)))
        y -= h

    # the follower seats the completed column
    fh = D["followerHIn"] * SC
    out.append(("pkFollower",
                partlib._ring_pair(CX, y - fh, fh, rs, rb)
                if full else "M0 0"))
    return out


def packbox_expect() -> dict:
    """Python's own paths at sample states, for the page to check itself."""
    cases = {"0|6": (0.0, 6), "0.5|6": (0.5, 6), "1|6": (1.0, 6),
             "0|0": (0.0, 0), "0|3": (0.0, 3)}
    return {k: [[n, d] for n, d in moving_paths(c, b)]
            for k, (c, b) in cases.items()}


def packing_svg() -> str:
    """The TRACED bonnet, with the moving parts inside its real bore."""
    D = partlib.PACKING_BOX_ED20B
    SC, CX = PK_SCALE, PK_CX
    F = partlib.bonnet_frame()["f2fIn"]
    y_of = lambda dt: PK_Y0 + (PK_TOP_D - dt) * F * SC

    out = []
    # --- the bonnet: traced, static, drawn once ----------------------
    for name, d in partlib.bonnet_section(CX, PK_TOP_D, SC,
                                          y_offset=PK_Y0):
        cls = "pk-flange" if name.startswith("packingFlange") else "pk-bonnet"
        out.append('<path class="%s" d="%s"/>' % (cls, d))

    # --- the stem ----------------------------------------------------
    rs = D["stemDiaIn"] * SC / 2.0
    out.append('<rect id="pkStem" x="%.1f" y="0" width="%.1f" height="%.1f" '
               'class="pk-stem"/>' % (CX - rs, rs * 2,
                                      y_of(partlib.datum_of_px(1200))))

    # --- the parts that move ----------------------------------------
    out.append('<g id="pkStack">')
    out.append('  <path id="pkSpring" class="pk-spring" d="M0 0"/>')
    for i in range(len(BUILD_ORDER)):
        cls = "pk-adapter" if "adapter" in BUILD_ORDER[i][0] else "pk-ring"
        out.append('  <path id="pkBand%d" class="%s" d="M0 0"/>' % (i, cls))
    out.append('  <path id="pkFollower" class="pk-follower" d="M0 0"/>')
    out.append("</g>")

    # --- the stop, where the measurement put it ----------------------
    faceY = y_of(partlib.datum_of_px(PK_BOX_TOP_PX))         + D["followerTravelIn"] * SC + D["followerHIn"] * SC
    out.append('<g id="pkBottomed" display="none">'
               '<path d="M%.1f %.1f H%.1f" stroke="var(--good)" '
               'stroke-width="5" stroke-dasharray="14 9"/>'
               '<text x="%.1f" y="%.1f" font-size="27" font-weight="700" '
               'fill="var(--good)">BOTTOMED</text></g>'
               % (CX - 300, faceY, CX + 250, CX - 298, faceY - 12))

    # force C, annotated against the column it belongs to
    out.append('<g id="pkForce" display="none">'
               '<text id="pkForceTxt" x="%.1f" y="%.1f" font-size="34" '
               'font-weight="700" fill="var(--accent)"></text>'
               '<rect x="%.1f" y="%.1f" width="0" height="16" rx="3" '
               'id="pkForceBar" fill="var(--accent)" opacity=".75"/>'
               '<rect x="%.1f" y="%.1f" width="300" height="16" rx="3" '
               'fill="none" stroke="var(--border-strong)"/>'
               '<text id="pkForceSub" x="%.1f" y="%.1f" font-size="21" '
               'fill="var(--muted)"></text></g>'
               % (600.0, 258.0, 600.0, 280.0, 600.0, 280.0, 600.0, 326.0))

    out.append('<text x="%.1f" y="150" font-size="26" fill="var(--muted)">'
               'STEM &#8709; %.3f in</text>' % (600.0, D["stemDiaIn"]))
    out.append('<text x="%.1f" y="190" font-size="26" fill="var(--muted)">'
               'PACKING BOX &#8709; %.3f in</text>'
               % (600.0, D["boreDiaIn"]))
    return (chr(10)).join(out)


def friction_table() -> dict:
    """Figure 5.5, read out of the Actuator Sizing lesson's own model.

    NOT retyped. `Actuator Sizing Inputs/pipeline/sizing.js` already
    transcribes the printed table and its test suite checks it against
    the Handbook; a second copy here would be a second thing to drift.
    Parsing that file means the two lessons cannot disagree about a
    number.
    """
    src = io.open(os.path.join(MODELS, "Actuator Sizing Inputs", "pipeline",
                               "sizing.js"), encoding="utf-8").read()
    m = re.search(r"const PACKING_FRICTION = \{(.*?)\n  \};", src, re.S)
    if not m:
        raise SystemExit("build: could not find PACKING_FRICTION in sizing.js")
    out = {}
    for row in re.finditer(
            r"'([^']+)':\s*\{\s*ptfeSingle:\s*([\d.]+),\s*"
            r"ptfeDouble:\s*([\d.]+),\s*graphite:\s*\{([^}]*)\}", m.group(1)):
        stem, single, double, graph = row.groups()
        out[stem] = {
            "ptfeSingle": float(single),
            "ptfeDouble": float(double),
            "graphite": {k: float(v)
                         for k, v in re.findall(r"(\d+):\s*([\d.]+)", graph)},
        }
    if len(out) != 8:
        raise SystemExit("build: Figure 5.5 prints 8 stem sizes, parsed %d "
                         "-- sizing.js transcription is incomplete"
                         % len(out))
    return out


def main() -> int:
    print("Packing Adjustment -- build")

    friction = friction_table()
    print("  ok    Figure 5.5 read from sizing.js: %d stem sizes, not retyped"
          % len(friction))

    trace = {
        "jam": data_uri("ch3-fig24-packing-material-arrangements.png"),
        "enviro": data_uri("ch3-fig31-enviroseal-ptfe-packing-system.png"),
    }
    print("  ok    2 trace-base figures embedded from extracted-figures/")

    data = NL.join([
        "const STACK = " + json.dumps(STACK, indent=2) + ";",
        "const MATERIALS = " + json.dumps(MATERIALS, indent=2) + ";",
        "const FRICTION = " + json.dumps(friction, indent=2) + ";",
        "const TRACE = " + json.dumps(trace) + ";",
        "",
        "/* The measured geometry, and partlib's OWN output at three",
        "   compressions. lesson.js recomputes the paths in JS so the stack",
        "   can move; these let the page prove the two agree. Edit one and",
        "   not the other and the render gate fails on the mismatch. */",
        "const PACKBOX = " + json.dumps(packbox_data(), indent=2) + ";",
        "const BUILD_ORDER = " + json.dumps(
            [{"key": k, "label": l} for k, l in BUILD_ORDER]) + ";",
        "const PACKBOX_EXPECT = " + json.dumps(packbox_expect()) + ";",
        "",
    ])

    out = os.path.join(ROOT, "packing-adjustment.html")
    scaffold_build(out, {
        "kicker": "FISHER EASY-E",
        "title": "Packing Adjustment",
        "subtitle": "Interactive Microlearning",
        "competency": "mnt.valve-body.adjust-packing",
        "bloom": "apply",
        "source": "CVH Fig 3.24 / 3.31 / 5.5 "
                  "&middot; ET IM D100398X012 &middot; D101642X012 "
                  "&middot; D101453X012",
        # .fig height-fits the SVG (`height:100%;width:auto`), so a
        # viewBox wider than about 0.77 aspect has its sides clipped
        # by overflow:hidden. The 657 is 1480x2250 for the same
        # reason. Content sits in y 0..860; the headroom above it
        # carries the callouts.
        "viewbox": "0 0 1480 1930",
        "asm": packing_svg() + io.open(os.path.join(HERE, "body.html"),
                                      encoding="utf-8").read(),
        # Run times are DERIVED from the narration scripts in
        # synthesia/ at 145 words per minute, not chosen. The
        # rail advertised 3:00 / 3:30 / 3:00 while nothing played
        # and no script existed; the 657's own lessons run 0:35
        # to 1:28. Rewrite a script and re-derive these with it.
        "lessons": [
            {"name": "Build the stack", "seconds": 45},
            {"name": "Compress it by its own method", "seconds": 85},
            {"name": "Force C, and what it costs", "seconds": 75},
        ],
        "welcome": {"body": [
            "Welcome to Packing Adjustment.",
            "In three short lessons you will see how a packing set is "
            "built, how each material is compressed by its own method, and "
            "what that compression costs the actuator that has to overcome "
            "it.",
            "You will not only watch. You will order the parts of a packing "
            "set, tighten a packing flange until it stops, and read the "
            "friction your choice creates.",
            "When you are ready, continue to the packing box.",
        ]},
        "outro": {
            "kicker": "Complete",
            "title": "Packing Adjustment",
            "body": [
                "That is Packing Adjustment.",
                "You have built a packing set in order, compressed each "
                "material by its own method, and read the friction that "
                "compression creates.",
                "One thing to carry back to the shop. The torque and load "
                "scale values are published in the instruction manuals. A "
                "packing set adjusted without them is being guessed at.",
                "Well done.",
            ],
        },
        "head": io.open(os.path.join(HERE, "lesson.css"),
                        encoding="utf-8").read(),
        "script": data + io.open(os.path.join(HERE, "lesson.js"),
                                 encoding="utf-8").read(),
    })
    print("  ok    wrote %s (%.0f KB)"
          % (os.path.basename(out), os.path.getsize(out) / 1024.0))

    # ---- no torque or scale value may reach the page -----------------
    page = io.open(out, encoding="utf-8").read()
    hits = re.findall(r"\b\d{2,4}\s*(?:lb\.?-?ft|ft-?lbs?|N\W?m|in-?lbs?)\b",
                      page, re.I)
    if hits:
        print("  BUILD FAILED: a torque value reached the page: "
              + ", ".join(sorted(set(hits))[:5]))
        return 1
    print("  ok    no torque or scale value printed (the source's own rule)")

    # ---- the gates ---------------------------------------------------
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
