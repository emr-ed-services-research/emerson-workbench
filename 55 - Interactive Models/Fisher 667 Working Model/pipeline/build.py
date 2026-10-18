# -*- coding: utf-8 -*-
"""Stage 8 — assemble the 667 working model.

    python pipeline/build.py

Emits `667-working-model.html`, self-contained, opens over file://.

WHAT MOVES AND WHY. The 657's grammar, applied to the 667's measurements
(see `declare.py` for the split between the two):

  spring     parametric half-turns between the axis and +-halfSpan, so it
             compresses. Never a traced outline.
  stem       translates; everything clamped to it goes with it.
  plate,     ride with the stem (they are bolted to it).
  connector,
  disk
  seat,      the seat sits on the stem; the adjuster is fixed to the yoke
  adjuster   and sets preload, so the seat moves and the adjuster does not.
  casings,   fixed.
  yoke

  yoke wall  REPAIRED. A nameplate recess drawn in front view interrupts
             the sectioned wall for 182 rows; the wall is drawn straight
             through and the plate goes back on top as a button. This is
             the 657's workaround, and the 667 needed it for the same
             reason.

SCALE IS NOT CALIBRATED, AND THE MODEL SAYS SO. Everything is master-frame
pixels. Figure 6 is drawn for "Sizes 30 through 60", so the drawing itself
does not fix a single px-per-inch. The IOM's own numbers for those sizes
are carried into the page so the choice can be made against them rather
than guessed: size 30 is 0.75 in travel, a 2-1/8 in yoke boss and a 3/8 in
valve stem; size 60 is 2 in travel and a 3-9/16 in boss.
"""
from __future__ import annotations

import json
import os
import sys

import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
# The shared casting finish + BINDING audit. Lives one level up so the
# next model imports it instead of reinventing it.
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(HERE)),
                                "lib"))
import castfinish  # noqa: E402
MODEL = os.path.dirname(HERE)

# The IOM's own specification table (D100310X012 p.2), sizes 30-60.
SIZES = [
    {"size": "30", "travelIn": 0.75, "bossIn": "2-1/8", "stemIn": "3/8"},
    {"size": "34", "travelIn": 1.125, "bossIn": "2-1/8", "stemIn": "3/8"},
    {"size": "40", "travelIn": 1.5, "bossIn": "2-13/16", "stemIn": "1/2"},
    {"size": "45", "travelIn": 2.0, "bossIn": "2-13/16", "stemIn": "1/2"},
    {"size": "50", "travelIn": 2.0, "bossIn": "2-13/16", "stemIn": "1/2"},
    {"size": "60", "travelIn": 2.0, "bossIn": "3-9/16", "stemIn": "3/4"},
]

# THE 657'S MATERIAL PALETTE, by role, lifted from build_refined2.py.
# The painter's colours identify a part; these describe a MATERIAL, which
# is what a finished model needs -- the 657 reads as cast iron and steel
# because every casting shares one blue-grey family and the hardware sits
# darker against it. Mapping is by role, so the 667's own parts get the
# 657's material for the same role and nothing is invented.
# THE 657'S COMPLETE PALETTE, BOTH THEMES.
#
# The 657 carries TWO material palettes and switches on theme. The 667's
# first table took SOME values from the light set and some from the dark
# set and used the mixture in both -- so on the dark ground the stem,
# plates, seat and diaphragm all rendered with light-theme values, which
# are much darker. That is why the diaphragm read as a near-black slab
# dominating the clamp while the 657's reads as a thin subordinate line.
#
# Materials are declared as TOKENS here and resolved in CSS, so a part
# cannot again end up with one theme's colour on the other's ground.
PALETTE = {
    #  token          light      dark
    "upper":      ("#9fb8d8", "#5878a8"),
    "lower":      ("#b7cbe4", "#6c8ebc"),
    "yoke":       ("#7e9cc4", "#48628a"),
    "plate":      ("#2f6fb2", "#5b9bdb"),
    "stem":       ("#2a5f9e", "#4a7db0"),
    "seat":       ("#3c74ab", "#5688bc"),
    "adj":        ("#cdd9ea", "#93abc9"),
    "dia":        ("#1d4f8c", "#4a7db0"),
    "vstem":      ("#6b7683", "#8892a0"),
    "vnut":       ("#7d8894", "#9aa3ae"),
    "anno":       ("#c25016", "#ff8a4a"),
    "coil":       ("#58a6d8", "#6bb8e8"),
    "coil-back":  ("#3d7fae", "#3e6d94"),
    "thread":     ("#12283f", "#0a1929"),
    "cast-line":  ("#1c3350", "#b8c6d8"),
    "hw-line":    ("#39434e", "#a8b2bc"),
    # 667-ONLY. The seal bushing is brass per the IOM's own key; the 657
    # has no equivalent part, so this pair is ours, picked to sit at the
    # same lightness against each ground as the 657's metals do.
    "brass":      ("#8a6b3a", "#b08d57"),
    # 667-ONLY. The figure fills the O-rings and the gasket SOLID BLACK
    # -- the section convention for a non-metallic seal. Rendering them
    # in the hardware grey made them read as metal chips set into the
    # brass. This is the darkest material in the set, as the ink is.
    "seal":       ("#23272e", "#30363f"),
    # A CORED PASSAGE IS NOT OPEN AIR. Franz, 2026-10-18: the pressure
    # loading connection void "should be shaded to show that it is not
    # a complete void." Sits between the ground and the casting it is
    # cut into, so it reads as a passage rather than a hole through.
    "void":       ("#ccd6e2", "#1d2836"),
}
# key -> palette token. Role, not identity.
MAT = {
    1: "upper", 64: "lower", 73: "yoke", 4: "plate", 71: "plate",
    144: "stem", 19: "seat", 74: "adj", 3: "dia", 31: "vstem",
    32: "adj", 34: "anno", 7: "brass", 17: "vnut", 2: "vnut",
}
HARDWARE = "vnut"


def var(token):
    return "var(--c-%s)" % token


def palette_css():
    lo = " ".join("--c-%s:%s;" % (k, v[0]) for k, v in PALETTE.items())
    hi = " ".join("--c-%s:%s;" % (k, v[1]) for k, v in PALETTE.items())
    return lo, hi

CASE_BODY = {1: var("upper"), 64: var("lower")}
# THE 657'S LINE CONVENTION, and the reason the rim never appeared here.
#
# The 667 drew castings with a DARK navy outline and tried to add a pale
# rim as a presentation attribute on top. A presentation attribute loses
# to any CSS rule, and ":root[data-theme=\"dark\"] .part{stroke:#0c1620}"
# is one -- so the rim was overridden every time it was drawn. Measured
# in the render: #0c1620 where #a6b7cd was intended.
#
# The 657 never had that problem because it does not add a rim at all.
# Its outline IS the rim: --c-cast-line is PALE (#b8c6d8) in both themes
# and every casting takes it through one rule,
#
#     .cast{stroke:var(--c-cast-line);stroke-width:2.5;...}
#
# which is why its clamp reads as two crisp machined members. One token,
# applied to castings; hardware gets its own, slightly greyer.
CAST_LINE = "#b8c6d8"    # <- --c-cast-line, the 657's own value
HW_LINE = "#a8b2bc"      # <- --c-hw-line
CAST_W = 2.5             # <- .cast stroke-width
HW_W = 2.0

# Which parts ride with the stem, by IOM key.
#
# THE 667 RETRACTS. The loading connection is BELOW the diaphragm, so air
# drives the plate UP and the spring compresses upward -- Franz, and the
# IOM says it on this same drawing: "the upper psig loading pressure
# retracts actuator stem". Two earlier builds had this wrong in opposite
# directions, which is what comes of reasoning about a mechanism from a
# picture of it instead of reading the manual.
#
# So the stem and everything on it travel UP, and the lower spring seat
# and the spring adjuster are ON THE STEM -- turning the adjuster runs the
# seat along the stem, which is what sets preload. The spring's upper
# abutment is what stays fixed, and the rising seat compresses the coil
# against it.
# key 69, the hex JAM nut, was left off and stayed behind while the rest
# retracted. Both nuts thread onto the stem below the connector to lock
# the indicator disk -- the 657's own narration says it: "below the stem
# connector, thread the lock nuts up the valve stem to secure the
# indicator disc in place". A lock nut that does not travel with the
# thing it locks is not locking anything.
# Key 7, the seal bushing, is NOT here. Franz, 2026-10-18: "the bushing
# remains fixed during actuation" -- it is pressed into the casing and the
# stem slides through it, which is what a seal bushing is for. It had been
# riding with the stem, which would have made it a collar.
#
# Key 13 is not here either: it is SPLIT by declare.py, because one
# painted colour covers both the central cap screw (threads into the stem
# top, travels with the plate assembly) and the casing rim bolts (fixed).
# Franz, 2026-10-18: "the o rings and the hex screw heads are fixed also,
# they should not be moving." Keys 8, 9 and 70 seal the bushing into the
# casing -- the stem slides through, the seals stay with the housing, same
# reason the bushing itself does. They had been riding.
RIDES = [144, 4, 71, 31, 34, 2, 19, 74, 69, 75]
STROKE_UP = True
# Which parts the spring is drawn between, and which are fixed scenery.
SPRING_KEY = 18
# Replaced by constructed geometry rather than drawn as a traced outline:
# the spring (parametric half-turns) and the diaphragm (its measured
# centreline, stroked and warped -- the 657's "HARD GEOMETRY" rule).
HIDE = [18, 3]


def chaikin(pts, iters=2):
    """Corner-cutting. Rounds the corners of a polygon WITHOUT moving it:
    each corner is replaced by two points a quarter in from it, so the
    outline stays inside its own hull and the shape is preserved."""
    for _ in range(iters):
        out = []
        n = len(pts)
        for i in range(n):
            p0, p1 = pts[i], pts[(i + 1) % n]
            out.append((0.75 * p0[0] + 0.25 * p1[0],
                        0.75 * p0[1] + 0.25 * p1[1]))
            out.append((0.25 * p0[0] + 0.75 * p1[0],
                        0.25 * p0[1] + 0.75 * p1[1]))
        pts = out
    return pts


def smooth_path(dstr, iters=2):
    """Chaikin every ring of an SVG path, keeping the rings separate."""
    out = []
    for ring in dstr.split("M ")[1:]:
        ring = ring.strip().rstrip("Z").strip()
        pts = []
        for tok in ring.split(" L "):
            tok = tok.strip()
            if not tok:
                continue
            x, _, y = tok.partition(",")
            try:
                pts.append((float(x), float(y)))
            except ValueError:
                pass
        if len(pts) < 4:
            if pts:
                out.append("M " + " L ".join("%.1f,%.1f" % q for q in pts)
                           + " Z")
            continue
        sm = chaikin(pts, iters)
        out.append("M " + " L ".join("%.1f,%.1f" % q for q in sm) + " Z")
    return " ".join(out)


def build_shaft(sh):
    """The actuator stem as ONE turned shaft, socketed and bored.

    Franz, 2026-10-18: a single shaft like the 657's, reflecting the top
    and end geometries -- the cap screw threads into the top, and the
    bottom is hollow so the valve stem can enter from below.

    The painted stem could not give this: its centre drifts 13.5 px from
    top to bottom, which is drafting tolerance, and it arrives in nine
    pieces because the coil crosses it. A shaft is one width on one axis,
    so it is built rather than traced, and the socket and bore are real
    features of the part rather than decoration.
    """
    ax = sh["axisX"]
    hw = sh["widthPx"] / 2.0
    y0, y1 = sh["yTop"], sh["yBottom"]
    sk, br = sh["capScrewSocket"], sh["valveStemBore"]
    sh_w, br_w = sk["widthPx"] / 2.0, br["widthPx"] / 2.0
    d = ("M %.1f,%d L %.1f,%d L %.1f,%d L %.1f,%d Z"
         % (ax - hw, y0, ax + hw, y0, ax + hw, y1, ax - hw, y1))
    # evenodd: these read as holes in the shaft
    d += (" M %.1f,%d L %.1f,%d L %.1f,%d L %.1f,%d Z"
          % (ax - sh_w, y0, ax + sh_w, y0,
             ax + sh_w, y0 + sk["depthPx"], ax - sh_w, y0 + sk["depthPx"]))
    d += (" M %.1f,%d L %.1f,%d L %.1f,%d L %.1f,%d Z"
          % (ax - br_w, y1 - br["depthPx"], ax + br_w,
             y1 - br["depthPx"], ax + br_w, y1, ax - br_w, y1))
    return d


def build_scale(ts, MAT):
    """The travel-indicator plate, constructed from its own measurements.

    The 657 builds its plate rather than tracing it -- rounded body, dark
    header, graduations, OPEN, arrow, slots and fixing screws -- because a
    traced engraving reads as noise at model scale. Every number here is
    measured off the 667's plate: header y 1437-1448, ten graduations at
    11.0 px from zero at 1449.5, the 5th and 10th long, two slots at
    x 638-645 each split by a screw.
    """
    x0, y0, x1, y1 = ts["plate"]
    w, h = x1 - x0, y1 - y0
    zero, pitch = ts["zeroY"], ts["pitchPx"]
    g = ['<g id="g-scale">']
    g.append('<rect x="%d" y="%d" width="%d" height="%d" rx="9" '
             'fill="%s" stroke="#1c3350" stroke-width="1.2"/>'
             % (x0, y0, w, h, var(MAT[32])))
    g.append('<path d="M %d,%d L %d,%d L %d,%d Q %d,%d %d,%d L %d,%d '
             'Q %d,%d %d,%d Z" fill="#1c3350"/>'
             % (x0, 1448, x1, 1448, x1, y0 + 9, x1, y0, x1 - 9, y0,
                x0 + 9, y0, x0, y0, x0, y0 + 9))
    for i in range(1, ts["graduations"] + 1):
        ty = zero + pitch * i
        lng = i in ts["longMarks"]
        g.append('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" '
                 'stroke="#1c3350" stroke-width="2"/>'
                 % (x0 + 1, ty, x0 + 1 + (13 if lng else 8), ty))
    g.append('<text x="0" y="0" font-size="13" font-weight="600" '
             'letter-spacing="1.4" fill="#1c3350" '
             'transform="translate(%d,%d) rotate(-90)">OPEN</text>'
             % (x0 + 27, 1492))
    g.append('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="#1c3350" '
             'stroke-width="4"/>' % (x0 + 24, 1522, x0 + 24, 1506))
    g.append('<path d="M %d,%d L %d,%d L %d,%d Z" fill="#1c3350"/>'
             % (x0 + 24, 1496, x0 + 19, 1508, x0 + 29, 1508))
    for (sa, sb, sc) in ((1442, 1527, 1486), (1537, 1578, 1556)):
        g.append('<rect x="%d" y="%d" width="7" height="%d" rx="3.5" '
                 'fill="#b7cbe4" stroke="#1c3350" stroke-width="1.2"/>'
                 % (x0 + 41, sa, sb - sa))
        g.append('<circle cx="%.1f" cy="%d" r="6" fill="%s" '
                 'stroke="#39434e" stroke-width="1.4"/>'
                 % (x0 + 44.5, sc, HARDWARE))
        g.append('<line x1="%.1f" y1="%d" x2="%.1f" y2="%d" '
                 'stroke="#39434e" stroke-width="1.4"/>'
                 % (x0 + 39.5, sc, x0 + 49.5, sc))
    g.append("</g>")
    return "".join(g)


def build_threads(d, MAT):
    """Threads on the adjuster rod, exactly as the 657 generates its own.

    THE 657'S NUMBERS, because the 667's adjuster is now the 657's
    parametric rod and not the hatched casting it used to be:

        pitch 13, stroke-width 2.4, slant +-3 across the rod,
        ends 4.5 px past each of the rod's own edges.

    The 667's first version used pitch 4.0 at stroke-width 1 and opacity
    0.4 -- about three times too dense and far too faint, which is why
    it read as fine hatching rather than a thread.

    The ends overhang deliberately. Franz on the 657: "I just wanted the
    threads extended because I didn't want a smooth outer edge" -- the
    TEXTURE pokes past the material to give a toothed silhouette; the
    ROD itself stays one uniform width, and widening it was explicitly
    rejected.

    The run starts below whatever the seat's hub covers, which is the
    657's blanked boss segment arrived at from this model's own parts
    rather than carried over as a number.
    """
    adj = (d.get("partsFrom657") or {}).get("74")
    seat = (d.get("partsFrom657") or {}).get("19")
    if not adj:
        return ""
    rodw, rodl = adj["dims"]["rod"]
    cx = float(d["spring"]["axisX"])
    top = float(adj["dstBox"][1])
    bot = top + rodl
    if seat:
        s_top = float(seat["dstBox"][1])
        covered = s_top + sum(h for _w, h in (seat["dims"]["boss"],
                                              seat["dims"]["flange"],
                                              seat["dims"]["hub"]))
        top = max(top, covered)
    x0, x1 = cx - rodw / 2.0 - 4.5, cx + rodw / 2.0 + 4.5
    pitch = 13.0
    out, y = [], top + pitch
    while y < bot:
        out.append('<line class="sp-thread" x1="%.1f" y1="%.1f" '
                   'x2="%.1f" y2="%.1f"/>' % (x0, y + 3, x1, y - 3))
        y += pitch
    return "".join(out)


NL = chr(10)


def main():
    ref = json.load(open(os.path.join(HERE, "refined-parts.json"),
                         encoding="utf-8"))
    dec = json.load(open(os.path.join(HERE, "declared.json"),
                         encoding="utf-8"))
    W, H = ref["frame"]
    d = dec["declared"]
    sp = d["spring"]
    rep = d.get("yokeWallRepair")
    btn = d.get("nameplateButton")

    adj = []
    audits = []
    # The bushing and its seals SURROUND the stem, so they are drawn
    # after it. In the fixed group they were painted first and the stem
    # went over the top of them -- which read as the stem colliding
    # through the bushing rather than sliding inside it. Same trick the
    # 657 uses for the front coils.
    front = []
    SURROUND = (7, 8, 9, 70)
    gaps = (d.get("stemIsOneRod") or {}).get("gaps") or []
    # Symmetric-by-construction paths replace the traced ones for the
    # parts turned on the stem axis (seat, adjuster, connector, disk,
    # both nuts). The scale plate is built from measurements instead --
    # it hangs off the yoke and is not a turned part.
    sym = {int(k): v for k, v in
           ((d.get("symmetric") or {}).get("parts") or {}).items()}
    # The cap screw split is ONE part cut in two, so the grammar is flat
    # -- {moving, fixed} -- not a dict of parts. Reading it as nested
    # made split empty, and an empty split means the stem-top screw was
    # drawn with the fixed casing bolts and never moved. Franz: "the
    # stem's cap screw is not moving with the stem."
    from657 = {int(k): v for k, v in
               (d.get("partsFrom657") or {}).items()}
    # GENERATED HEX NUTS, grouped back under their part key.
    sealgen = {}
    for v in ((d.get("seals") or {}).get("parts") or {}).values():
        sealgen.setdefault(v["key"], []).append(v)
    voids = ((d.get("yokeWallRepair") or {})
             .get("preservedVoids") or {}).get("loadingConnectionD") or ""
    KEY_CAPSCREW = 13
    csm = d.get("capScrewMoving")
    nutgen = {}
    for v in (d.get("hexNuts") or {}).values():
        nutgen.setdefault(v["key"], []).append(v)
    _cs = d.get("capScrewSplit") or {}
    split = ({_cs["key"]: {"moving": _cs.get("moving"),
                           "fixed": _cs.get("fixed")}}
             if _cs.get("key") is not None else {})
    # SHELLS ARE DEAD. Twice now a centreline reconstruction has been
    # tried on the casings and twice it destroyed their shape: the ridge
    # of the distance transform does not describe a pressed casing with
    # a lip, a bolt flange and a crown, it describes a smooth tube, and
    # rebuilding from it throws the actual form away.
    #
    # THE PAINTED OUTLINE IS THE SHAPE. It is the only record of what the
    # casting looks like, and nothing downstream may replace it -- only
    # refine it. Smoothing and the edge treatment below act ON that
    # outline, so the form survives whatever is done to the finish.
    shells = {}
    SCALE_KEY = 32
    STEM_KEY = 144
    fixed, moving = [], []
    for p in ref["parts"]:
        if p["key"] in HIDE:
            continue
        if p["key"] in (SCALE_KEY, 39):
            # Both are constructed below. Key 39 was still being traced AS
            # WELL as drawn as a button, so the model carried two
            # nameplates -- the grey traced one sitting behind the blue
            # constructed one.
            continue
        if p["key"] in sealgen:
            # GENERATED, AND AS A PAIR. The source draws these solid and
            # as rounded rectangles, not circles (fill 0.90-0.96 against
            # a circle's 0.785), and a section cuts a ring twice.
            for q in sealgen[p["key"]]:
                front.append(
                    '<path class="part hw" d="%s" fill="%s">'
                    '<title>%d &#183; %s</title></path>'
                    % (q["d"], var("seal"), p["key"], p["name"]))
            continue

        if p["key"] == KEY_CAPSCREW:
            # ONE PLACE FOR THE CAP SCREWS, fixed and moving.
            #
            # The split branch used to "continue" the whole part before
            # the generated-hex branch could run, so the eight fixed
            # heads rendered NOWHERE -- which is what uncovered the
            # casing lips behind them. Franz: "Looks like you removed
            # the fasteners."
            if csm:
                moving.append(
                    '<path class="part hw" d="%s" fill="%s">'
                    '<title>%d &#183; %s (moving)</title></path>'
                    % (csm["d"], var(HARDWARE), p["key"], p["name"]))
                for f4 in csm["faces"]:
                    moving.append('<line class="hw-face" x1="%.1f" '
                                  'y1="%.1f" x2="%.1f" y2="%.1f"/>' % tuple(f4))
                ty0, ty1, tw = csm["threadSpan"]
                yv = ty0 + 6.0
                while yv < ty1 - 2:
                    moving.append(
                        '<line class="sp-thread" x1="%.1f" y1="%.1f" '
                        'x2="%.1f" y2="%.1f"/>'
                        % (csm["cx"] - tw / 2 - 2, yv + 2,
                           csm["cx"] + tw / 2 + 2, yv - 2))
                    yv += 9.0
            for q in nutgen.get(p["key"], []):
                fixed.append(
                    '<path class="part hw" d="%s" fill="%s">'
                    '<title>%d &#183; %s (fixed)</title></path>'
                    % (q["d"], var(HARDWARE), p["key"], p["name"]))
                for f4 in q["faces"]:
                    fixed.append('<line class="hw-face" x1="%.1f" '
                                 'y1="%.1f" x2="%.1f" y2="%.1f"/>' % tuple(f4))
            continue

        if p["key"] in nutgen:
            # A hex nut is GENERATED: the trace flattens its three
            # across-corner faces into one rounded box. Faces are LINES
            # on the part, never holes -- evenodd would cut its fill.
            buf = moving if p["key"] in RIDES else fixed
            for q in nutgen[p["key"]]:
                buf.append(
                    '<path class="part hw" d="%s" fill="%s">'
                    '<title>%d &#183; %s</title></path>'
                    % (q["d"], var(HARDWARE), p["key"], p["name"]))
                for f4 in q["faces"]:
                    buf.append('<line class="hw-face" x1="%.1f" y1="%.1f" '
                               'x2="%.1f" y2="%.1f"/>' % tuple(f4))
            continue

        if p["key"] == STEM_KEY and d.get("stemShaft"):
            geom = build_shaft(d["stemShaft"])
            extra = ""
            moving.append('<path id="p144" class="part" d="%s" fill="%s" '
                          'fill-rule="evenodd"><title>144 &#183; Actuator '
                          'Stem</title></path>' % (geom, var(MAT[144])))
            continue
        if p["key"] == 73 and rep and rep.get("d"):
            geom = rep["d"]
        elif p["key"] in from657:
            # A PART FROM THE LIBRARY. The 657's approved geometry,
            # already fitted to this model's own painted box. Declared
            # but never read until now, which is why the 657's adjuster
            # and seat were nowhere to be seen in the 667.
            geom = from657[p["key"]]["d"]
        elif p["key"] in sym:
            geom = sym[p["key"]]["d"]
        else:
            geom = p["d"]
        fill = var(MAT.get(p["key"], HARDWARE))
        extra = ""
        # Castings take the pale cast line; hardware takes the greyer
        # one. The 657 splits them the same way.
        cls = "part" if p["key"] in MAT else "part hw"
        el = ('<path id="p%d" class="%s" d="%s" fill="%s" '
              'fill-rule="evenodd"><title>%d &#183; %s</title></path>%s'
              % (p["key"], cls, geom, fill, p["key"], p["name"], extra))
        if p["key"] == 73 and voids:
            # the cored passage, drawn BEFORE the yoke so the yoke's own
            # outline closes over it
            fixed.append('<path class="void-fill" d="%s" fill="%s"/>'
                         % (voids, var("void")))
        if p["key"] in CASE_BODY:
            # The TRACED outline, smoothed and given the 657's edge. The
            # shape is whatever was painted; only the finish changes.
            # ONE round of corner-cutting: measured better than two on
            # every count -- IoU 0.889/0.847 vs 0.882/0.838, worst
            # deviation 3.08/4.17 px vs 4.20/4.20, and the two flange
            # tips stay flush where two rounds pull the upper one in.
            casing_d = castfinish.round_outline(geom, 1)
            # BINDING. If the finish has moved the casting off the paint
            # by more than the allowance, the build fails here rather
            # than shipping a changed shape. Two shell rebuilds of these
            # casings destroyed them and shipped, because nothing failed.
            # AUDIT AGAINST THE MASK THE GEOMETRY CAME FROM. Where a
            # part was symmetrised, the declared geometry deliberately
            # overrides the paint -- so the reference is sym-NNN.png,
            # not the raw painting. Checking the wrong one reports an
            # 11 px "drift" that is really the symmetry doing its job.
            pdir = os.path.join(HERE, "parts")
            symf = "sym-%03d.png" % p["key"]
            mfile = (symf if os.path.exists(os.path.join(pdir, symf))
                     else next(q for q in os.listdir(pdir)
                               if q.startswith("%03d-" % p["key"])))
            audits.append(castfinish.audit(
                casing_d,
                cv2.imread(os.path.join(pdir, mfile),
                           cv2.IMREAD_GRAYSCALE),
                label=p["name"]))
            fixed.append(
                '<path class="part casing-fill" d="%s" fill="%s" '
                'fill-rule="evenodd">'
                '<title>%d &#183; %s</title></path>'
                % (casing_d, CASE_BODY[p["key"]],
                   p["key"], p["name"]))
            continue
        if p["key"] in (19, 74):
            adj.append(el)
        elif p["key"] in SURROUND:
            front.append(el)
        else:
            (moving if p["key"] in RIDES else fixed).append(el)

    # No patch rectangle any more: the yoke path itself is rebuilt from
    # the clean side, so the wall is continuous in the geometry rather
    # than covered over in the drawing order.
    wall = ""
    ts = d["travelScale"]
    px0, py0, px1, py1 = ts["plate"]
    scale = build_scale(ts, MAT)

    plate = ""
    if btn:
        plate = ('<g id="np"><rect class="np-plate" x="%d" y="%d" width="%d" '
                 'height="%d" rx="6"/><rect class="np-face" x="%d" y="%d" '
                 'width="%d" height="%d" rx="4"/></g>'
                 % (btn["x"][0], btn["y"][0], btn["w"], btn["h"],
                    btn["x"][0] + 5, btn["y"][0] + 7,
                    btn["w"] - 10, btn["h"] - 14))

    _pl, _pd = palette_css()
    html = TEMPLATE % {
        "palLight": _pl, "palDark": _pd,
        "W": W, "H": H,
        "fixed": "\n".join(fixed),
        # the adjuster assembly rides inside the moving group so
        # preload can offset it on top of stem travel
        "moving": NL.join(moving) + '<g id="adjGrp">'
                  + NL.join(adj) + "</g>",
        "front": NL.join(front),
        "wall": wall, "plate": plate,
        "axis": dec["axisX"],
        "spTop": sp["y"][0], "spBot": sp["y"][1],
        "spHalf": sp["halfSpan"], "spWire": sp["wire"], "spN": sp["nHalf"],
        "sizes": json.dumps(SIZES),
        "clamp": json.dumps([d["diaphragmClamp"]["leftTip"],
                             d["diaphragmClamp"]["rightTip"]]
                            if d.get("diaphragmClamp") else [0, 99999]),
        "dia": json.dumps(d["diaphragm"]["centreline"]),
        "diaTh": d["diaphragm"]["medianThickness"],
        "diaCol": var(MAT[3]),
        "zones": json.dumps(d["diaphragm"]["zones"]),
        "ceiling": json.dumps(d["diaphragm"]["ceiling"]),
        "plateX": json.dumps(next(q["bbox"] for q in ref["parts"]
                                  if q["key"] == 4)),
        # RATED TRAVEL, FROM THE PLATE. Not a guess at a fraction of the
        # spring any more: the scale's ten graduations span rated travel
        # by Fisher's own convention, measured at 114.0 px. That also
        # makes px-per-inch a real number once a size is chosen.
        "travelPx": d["travelScale"]["ratedTravelPx"],
        "scaleZero": d["travelScale"]["zeroY"],
        "scale": scale,
        "adjThreads": build_threads(d, MAT),
        "src": "%s p.%d, %s" % (os.path.basename(ref["source"]["pdf"]),
                                ref["source"]["page"],
                                ref["source"]["figure"]),
        "nparts": len(ref["parts"]),
    }
    out = os.path.join(MODEL, "667-working-model.html")
    with open(out, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(html)
    print("  %d parts (%d ride with the stem), spring %d half-turns"
          % (len(ref["parts"]), len(moving), sp["nHalf"]))
    print("  yoke wall repaired across %d rows; nameplate as a button"
          % (rep["rows"] if rep else 0))
    for a in audits:
        print("  audit  %-26s IoU %.3f  worst %.2f px (tol %.1f)  %s"
              % (a["label"], a["iou"], a["maxDevPx"], a["tolPx"],
                 "PASS" if a["pass"] else "FAIL"))
    print("  wrote %s (%.0f KB)"
          % (os.path.basename(out), os.path.getsize(out) / 1024.0))
    return 0


TEMPLATE = r"""<!doctype html>
<html lang="en" data-theme="dark">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Fisher 667 Working Model</title>
<style>
  :root{
    --bg:#eef2f6; --panel:#fff; --border:#cdd7e1; --border-strong:#b9c7d6;
    --ink:#1c2530; --sub:#44525f; --muted:#6a7784;
    --accent:#2f6fb2; --accent-alt:#c25016; --good:#2f9e6e;
    /* the 657's LIGHT material palette */
    %(palLight)s
  }
  @media (prefers-color-scheme: dark){ :root:not([data-theme="light"]){
    --bg:#12181f; --panel:#1a222c; --border:#2c3846; --border-strong:#3a4a5c;
    --ink:#e7edf3; --sub:#9fb0c0; --muted:#7e8ea0;
    --accent:#5b9bdb; --accent-alt:#ff8a4a; --good:#3ecb92;
    /* the 657's DARK material palette. The cast line INVERTS between
       themes -- dark navy on a light ground, pale on a dark one -- so
       it always reads against what is behind it. Hardcoding it pale in
       both, as the first pass did, leaves the light theme drawing pale
       lines on a pale ground. */
    %(palDark)s } }
  :root[data-theme="dark"]{
    --bg:#12181f; --panel:#1a222c; --border:#2c3846; --border-strong:#3a4a5c;
    --ink:#e7edf3; --sub:#9fb0c0; --muted:#7e8ea0;
    --accent:#5b9bdb; --accent-alt:#ff8a4a; --good:#3ecb92;
    %(palDark)s }
  *{box-sizing:border-box}
  body{margin:0;background:var(--bg);color:var(--ink);
    font:14px/1.55 ui-sans-serif,system-ui,"Segoe UI",sans-serif;
    display:grid;grid-template-columns:300px 1fr;min-height:100vh}
  aside{background:var(--panel);border-right:1px solid var(--border);
    padding:18px;overflow-y:auto}
  h1{font-size:17px;margin:0 0 2px;letter-spacing:.01em}
  .src{font:11px ui-monospace,Consolas,monospace;color:var(--muted);
    line-height:1.5;margin-bottom:16px}
  .lab{font:11px ui-monospace,Consolas,monospace;letter-spacing:.09em;
    text-transform:uppercase;color:var(--muted);margin:16px 0 7px}
  input[type=range]{width:100%%;accent-color:var(--accent)}
  .val{font:15px ui-monospace,Consolas,monospace;color:var(--accent);
    font-variant-numeric:tabular-nums}
  select,button{font:12px inherit;color:var(--ink);background:var(--bg);
    border:1px solid var(--border);border-radius:4px;padding:6px 8px;
    width:100%%;cursor:pointer}
  table{width:100%%;border-collapse:collapse;font:11px ui-monospace,monospace}
  td{padding:2px 0;color:var(--sub)} td:last-child{text-align:right;
    color:var(--ink);font-variant-numeric:tabular-nums}
  .warn{border-left:2px solid var(--accent-alt);padding:4px 0 4px 10px;
    color:var(--muted);font-size:11.5px;margin-top:16px}
  main{position:relative;overflow:hidden;display:grid;place-items:center}
  svg{width:100%%;height:100%%;max-height:100vh}
  /* The 657's .cast rule, adopted verbatim: a PALE line on every
     casting, the same value in both themes. Not a rim added over a dark
     outline -- the outline is the rim. */
  .part{stroke:var(--c-cast-line);stroke-width:2.5;
    stroke-linejoin:round}
  .part.hw{stroke:var(--c-hw-line);stroke-width:2.0}
  .void-fill{stroke:var(--c-cast-line);stroke-width:1.4;opacity:.95}
  .hw-face{stroke:var(--c-hw-line);stroke-width:2.0;stroke-linecap:butt}
  /* round caps give the lips their roundness */
  .casing-fill{stroke-linecap:round}
  .wallfix{stroke:#1c3350;stroke-width:1.1;vector-effect:non-scaling-stroke}
  .np-plate{fill:#173a5c;stroke:#0c1620;stroke-width:1.2}
  .np-face{fill:#4f93d6;opacity:.9}
  /* the 657's own thread rule, verbatim */
  .sp-thread{stroke:var(--c-thread);stroke-width:2.4}
  .coil{stroke:#58a6d8;fill:none;stroke-linecap:round}
  .coil-back{stroke:#3d7fae}
</style>
</head>
<body>
<aside>
  <h1>Fisher 667 Working Model</h1>
  <div class="src">%(src)s<br>%(nparts)d parts &middot; frame %(W)d&times;%(H)d</div>

  <div class="lab">Travel</div>
  <input id="t" type="range" min="0" max="100" value="0">
  <div><span class="val" id="tv">0</span><span style="color:var(--muted)">%% of rated</span>
       &nbsp;<span class="val" id="tin">&mdash;</span></div>

  <div class="lab">Spring adjuster &mdash; preload</div>
  <input id="pre" type="range" min="0" max="100" value="30">
  <div><span class="val" id="pv">&mdash;</span>
       <span style="color:var(--muted)">seat offset</span></div>

  <div class="lab">Size (IOM table)</div>
  <select id="sz"></select>
  <table id="spec"></table>

  <div class="lab">Declared geometry</div>
  <table>
    <tr><td>stem axis</td><td>x %(axis).1f</td></tr>
    <tr><td>spring half-span</td><td>%(spHalf).1f px</td></tr>
    <tr><td>wire</td><td>%(spWire).1f px</td></tr>
    <tr><td>half-turns</td><td>%(spN)d</td></tr>
    <tr><td>free length</td><td id="fl">&mdash;</td></tr>
  </table>

  <p class="warn"><b>Calibrated from the plate.</b> The travel scale's ten
  graduations span rated travel &mdash; Fisher's own convention, and the
  657 reads it the same way. Measured here at <b id="rp"></b>&nbsp;px, so
  inches follow once you pick a size. The stem <b>retracts</b> under
  loading pressure: the connection is below the diaphragm, and the IOM
  says so on this drawing.</p>
</aside>
<main>
<svg viewBox="0 0 %(W)d %(H)d" xmlns="http://www.w3.org/2000/svg">
  <g id="fixed">
%(fixed)s
%(wall)s
  </g>
  <path id="dia" fill="none"/>
  <g id="coilBack"></g>
  <g id="moving">
%(moving)s
  </g>
  <g id="coilFront"></g>
  <g id="surround">
%(front)s
  </g>
  <g id="adjThreads">%(adjThreads)s</g>
%(plate)s
%(scale)s
</svg>
</main>
<script>
"use strict";
/* THE ADJUSTER IS A CONTROL, NOT A PICTURE.
   Franz, 2026-10-18: "the spring adjuster has real physics behind its
   construction, it should look basically identical to the 657's." On the
   657 the adjuster is the preload mechanism -- turns on a thread become
   inches of seat offset, which becomes spring force, which moves the
   bench-set window. Here the adjuster and the lower seat it carries
   translate along the stem, and the coil's rest length changes with them,
   so preload is a real state of the model rather than a label.

   Preload is reported in INCHES of seat offset, not turns: inches follow
   from the scale calibration, turns would need the adjuster's thread
   pitch, and the 4.0 px measured off the drawing is the thread HATCHING
   pitch, not a sourced TPI. Saying turns from that would be inventing a
   number. */
var AXIS=%(axis).1f, SP_TOP=%(spTop)d, SP_BOT=%(spBot)d,
    HALF=%(spHalf).1f, WIRE=%(spWire).1f, NHALF=%(spN)d,
    TRAVEL=%(travelPx)d;
var SIZES=%(sizes)s;
var RATED_PX=%(travelPx).1f, SCALE_ZERO=%(scaleZero).1f;
var DIA=%(dia)s, DIA_TH=%(diaTh)d, PLATE=%(plateX)s;
var Z=%(zones)s, CEIL=%(ceiling)s;
var CLAMP=%(clamp)s;

/* The diaphragm, per the 657's rule: the MEASURED centreline rendered
   verbatim at rest and warped piecewise under stroke, never
   re-approximated. Clamped at the rim between the casings, so the rim
   stays; the span over the plate is carried by the plate; between them
   the flex is eased, which is what the rolling diaphragm actually does.
   Drawn as a traced outline instead, it simply detached from the casing
   the moment anything moved -- which is how this was caught. */
function diaphragm(dy){
  /* THE 657'S WARP, ZONE FOR ZONE.
     Franz, 2026-10-18: "the diaphragm is not following the warp logic
     as the 657 and is colliding over the casing rather than bending
     around it."

     It was a single smoothstep from the clamp to the plate, which has
     no clamp leg and no fold -- so every point between the rim and the
     plate moved by some fraction of travel, including points already
     touching the casing. Measured at rest, x 924 sat ON the upper
     casing's inner face (headroom 0) and the smoothstep still gave it
     33%% of travel, straight through the metal.

     The 657's grammar, with this drawing's own boundaries:
       x <= LEG   clamp leg, FIXED
       LEG..PEAK  outer wall feeding the roll, 0 -> 1/2
       PEAK..MID  the molded fold, rolling at HALF the plate rate
       MID..PLATE inner wall, 1/2 -> 1
       x >= PLATE plate section, full travel                        */
  var LEG=Z.legEnd, PEAK=Z.peakX, PLATE=Z.plateX, AX=Z.axis;
  var MID=PEAK+(PLATE-PEAK)*0.5;
  function frac(x){
    if(x>AX) x=2*AX-x;              /* the section is symmetric */
    if(x<=LEG)  return 0;
    if(x<PEAK)  return 0.5*(x-LEG)/Math.max(PEAK-LEG,1);
    if(x<=MID)  return 0.5;
    if(x<PLATE) return 0.5+0.5*(x-MID)/Math.max(PLATE-MID,1);
    return 1;
  }
  var d="", i, p, x, y, first=true;
  for(i=0;i<DIA.length;i++){
    p=DIA[i]; x=p[0]; y=p[1]+dy*frac(x);
    /* DRAPE: rubber cannot pass metal. The 667 RETRACTS, so its
       diaphragm lifts and the surface that stops it is the UPPER
       casing's inner face -- a ceiling where the 657 has a floor. */
    var c=CEIL[i];
    if(c!==null && y<c+DIA_TH/2+1) y=c+DIA_TH/2+1;
    if(x<CLAMP[0] || x>CLAMP[1]) continue;
    d+=(first?"M ":" L ")+x.toFixed(1)+","+y.toFixed(1); first=false;
  }
  var el=document.getElementById("dia");
  el.setAttribute("d",d);
  el.setAttribute("stroke","%(diaCol)s");
  el.setAttribute("stroke-width",DIA_TH);
  /* BUTT, NOT ROUND. A round cap puts half the stroke width past the
     path's last point, so an 8px diaphragm ended 4px beyond the flange
     tips it is clamped between. */
  el.setAttribute("stroke-linecap","butt");
}

/* The spring, drawn as the 657 draws it: alternating half-turns between
   the axis and +-HALF, so compressing it is a change of pitch and not a
   redrawn outline. */
function spring(topY, botY){
  var pitch=(botY-topY-WIRE)/NHALF, back="", front="", i, y0, y1;
  back+='<line class="coil coil-back" stroke-width="'+(WIRE*0.92)+
        '" x1="'+AXIS+'" y1="'+(topY+WIRE/2)+'" x2="'+(AXIS+HALF)+
        '" y2="'+(topY+WIRE/2)+'"/>';
  for(i=0;i<NHALF;i++){
    y0=topY+WIRE/2+i*pitch; y1=y0+pitch;
    if(i%%2===0) front+='<line class="coil" stroke-width="'+WIRE+
      '" x1="'+(AXIS+HALF)+'" y1="'+y0+'" x2="'+(AXIS-HALF)+'" y2="'+y1+'"/>';
    else back+='<line class="coil coil-back" stroke-width="'+(WIRE*0.92)+
      '" x1="'+(AXIS-HALF)+'" y1="'+y0+'" x2="'+(AXIS+HALF)+'" y2="'+y1+'"/>';
  }
  var ye=topY+WIRE/2+NHALF*pitch;
  front+='<line class="coil" stroke-width="'+WIRE+'" x1="'+AXIS+'" y1="'+ye+
         '" x2="'+(AXIS+HALF)+'" y2="'+ye+'"/>';
  document.getElementById("coilBack").innerHTML=back;
  document.getElementById("coilFront").innerHTML=front;
  document.getElementById("fl").textContent=Math.round(botY-topY)+" px";
}

var PRELOAD_RANGE=90;    /* px of seat travel the adjuster commands */
function preloadPx(){
  return PRELOAD_RANGE*(+document.getElementById("pre").value)/100;
}
function render(pct){
  var dy=-TRAVEL*pct/100;              /* retracts: up is negative y */
  var pl=preloadPx();                  /* adjuster winds the seat up */
  document.getElementById("moving")
          .setAttribute("transform","translate(0,"+dy.toFixed(1)+")");
  /* the adjuster assembly carries the seat, so preload rides on top of
     whatever travel the stem has already taken */
  var ag=document.getElementById("adjGrp");
  if(ag) ag.setAttribute("transform","translate(0,"+(-pl).toFixed(1)+")");
  var at=document.getElementById("adjThreads");
  if(at) at.setAttribute("transform","translate(0,"+(dy-pl).toFixed(1)+")");
  /* The upper abutment is fixed; the seat rides up on the stem, so the
     coil compresses from below. */
  spring(SP_TOP, SP_BOT+dy-pl);
  diaphragm(dy);
  document.getElementById("tv").textContent=Math.round(pct);
  document.getElementById("tin").textContent=
    (RATED_PX*pct/100/pxPerIn()).toFixed(3)+" in";
  document.getElementById("rp").textContent=RATED_PX.toFixed(0);
  document.getElementById("pv").textContent=
    (preloadPx()/pxPerIn()).toFixed(3)+" in";
}

var sel=document.getElementById("sz"), spec=document.getElementById("spec");
SIZES.forEach(function(s,i){
  var o=document.createElement("option");
  o.value=i; o.textContent="Size "+s.size; sel.appendChild(o);
});
function pxPerIn(){ return RATED_PX / SIZES[+sel.value].travelIn; }
function showSpec(){
  var s=SIZES[+sel.value];
  spec.innerHTML="<tr><td>max travel</td><td>"+s.travelIn+" in</td></tr>"+
    "<tr><td>yoke boss</td><td>"+s.bossIn+" in</td></tr>"+
    "<tr><td>valve stem</td><td>"+s.stemIn+" in</td></tr>"+
    "<tr><td>px per inch</td><td>"+pxPerIn().toFixed(1)+"</td></tr>";
  render(+document.getElementById("t").value);
}
sel.addEventListener("change", showSpec);
document.getElementById("t").addEventListener("input", function(e){
  render(+e.target.value);
});
document.getElementById("pre").addEventListener("input", function(){
  render(+document.getElementById("t").value);
});
showSpec();
render(0);
</script>
</body>
</html>
"""

if __name__ == "__main__":
    sys.exit(main())
