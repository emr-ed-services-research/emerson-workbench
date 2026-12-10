# -*- coding: utf-8 -*-
"""The parts library: finished geometry, reused across models.

Franz, 2026-10-18: "you haven't taken the 657 spring adjuster 'part' and
put it in the 667. Same with the Spring seat 'part'. These are parts and
can be reused, don't you see."

THE POINT. A part that has been traced, refined and approved on one model
is an ASSET. The next actuator that has the same part should take the
geometry, not re-derive an equivalent from its own drawing -- that is how
the 667 ended up with a spring adjuster nobody could see, while a good
one sat finished in the 657.

WHAT TRANSFERS AND WHAT DOES NOT. The part's SHAPE transfers. Its size
and position do not: each model has its own master frame and its own
scale. So a part is placed by fitting its bounding box to a destination
box measured on the target drawing -- the shape is the 657's, the
dimensions are the 667's. That is rule zero (grammar transfers,
dimensions do not) applied to geometry instead of to method.

FLIPPING IS LEGITIMATE HERE, and it is not the mirroring mistake. A
vertical flip of a casing is the same casting entered from the other end,
which is a real difference in how the actuator is plumbed: the 657 is
direct-acting with pressure above the diaphragm, the 667 reverse-acting
with pressure below, so the deep chamber and the shallow dish swap ends.
Compare "mirroring a shape is not a functional difference", which is
about mirroring a shape and CLAIMING two configurations -- here the
configurations really are the same part the other way up.
"""
from __future__ import annotations

import math

import io
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.join(HERE, "parts")


def load(model="fisher-657"):
    with io.open(os.path.join(LIB, model + ".json"), encoding="utf-8") as fh:
        return json.load(fh)


def get(name, model="fisher-657"):
    lib = load(model)
    if name not in lib["parts"]:
        raise KeyError("%s has no part %r. It has: %s"
                       % (model, name, ", ".join(sorted(lib["parts"]))))
    return lib["parts"][name]


def _pts(d):
    out, cur = [], []
    for tok in re.findall(r"[MLZz]|-?\d+\.?\d*,-?\d+\.?\d*", d):
        if tok in "MLZz":
            if tok in "Zz" and cur:
                out.append(cur)
                cur = []
            elif tok == "M" and cur:
                out.append(cur)
                cur = []
            continue
        x, _, y = tok.partition(",")
        cur.append([float(x), float(y)])
    if cur:
        out.append(cur)
    return out


def _fmt(subs):
    return " ".join(
        "M " + " L ".join("%.1f,%.1f" % (x, y) for x, y in s) + " Z"
        for s in subs if len(s) >= 3)


def place(name, dst, model="fisher-657", flip_y=False, flip_x=False,
          keep_aspect=False, fit=None, anchor="top"):
    """Fit a library part into `dst` = [x0, y0, x1, y1] on the target.

    Returns an SVG path string in the TARGET model's coordinates.

    flip_y turns the part end for end -- a casing entered from the other
    end, which is a real configuration difference, not a cosmetic mirror.
    keep_aspect scales both axes by the smaller factor and centres the
    result in dst, for parts that must not be distorted.

    fit="width" (or "height") scales BOTH axes by that one dimension's
    ratio, so the part keeps its own proportions and the other dimension
    follows wherever it lands. This is what "the same part, sized
    appropriately" means -- Franz, 2026-10-18.

    Stretching a part to fill a box is NOT sizing it. Fitting the 657's
    spring adjuster (144 x 320) into the 667's painted box (118 x 160)
    squashed it 1.64x: 82% of its width but half its height, which is a
    different, squatter part wearing the same outline. A part whose
    proportions carry real geometry -- a threaded sleeve's lead, a hex
    across the flats -- must be scaled uniformly or it stops being the
    part that was approved.

    anchor says which end stays put when the other dimension runs long:
    "top", "bottom" or "centre".
    """
    part = get(name, model)
    sx0, sy0, sx1, sy1 = part["bbox"]
    dx0, dy0, dx1, dy1 = [float(v) for v in dst]
    sw, sh = max(sx1 - sx0, 1e-6), max(sy1 - sy0, 1e-6)
    kx, ky = (dx1 - dx0) / sw, (dy1 - dy0) / sh
    if keep_aspect:
        kx = ky = min(kx, ky)
        dx0 += ((dx1 - dx0) - sw * kx) / 2.0
        dy0 += ((dy1 - dy0) - sh * ky) / 2.0
    elif fit in ("width", "height"):
        kx = ky = kx if fit == "width" else ky
        dx0 += ((dx1 - dx0) - sw * kx) / 2.0
        run = (dy1 - dy0) - sh * ky
        if anchor == "bottom":
            dy0 += run
        elif anchor in ("centre", "center"):
            dy0 += run / 2.0

    subs = []
    for sub in _pts(part["d"]):
        out = []
        for x, y in sub:
            u = (sx1 - x) if flip_x else (x - sx0)
            v = (sy1 - y) if flip_y else (y - sy0)
            out.append((dx0 + u * kx, dy0 + v * ky))
        subs.append(out)
    return _fmt(subs)


def describe(model="fisher-657"):
    lib = load(model)
    rows = []
    for k, v in sorted(lib["parts"].items()):
        b = v["bbox"]
        rows.append("%-26s %3d pts  %4.0fx%-4.0f" % (k, v["points"],
                                                     b[2] - b[0],
                                                     b[3] - b[1]))
    return lib["note"], rows


def compare(name, mask, dst, model="fisher-657", flip_y=False,
            flip_x=False, size=(360, 360)):
    """Diff a library part against the target's own painted part.

    Franz, 2026-10-18: "The 657 and 667 have important differences in
    these parts, but you can diff/compare/contrast them."

    Both are normalised into the same box and overlaid, so the answer to
    "is this the same part" is a measurement rather than an impression.
    Returns (stats, overlay image) -- overlay channels are
    BLUE = library part only, RED = target only, WHITE = both.

    Reuse the part where they agree; keep the target's own geometry
    where they do not. A high IoU means the shape genuinely transfers.
    A low one means these are different parts that happen to share a
    name, and substituting would be inventing.
    """
    import cv2
    import numpy as np

    W, H = size
    d = place(name, [0, 0, W - 1, H - 1], model, flip_y, flip_x)
    lib_m = np.zeros((H, W), np.uint8)
    subs = [np.round(np.array(s)).astype(np.int32) for s in _pts(d)
            if len(s) >= 3]
    if subs:
        cv2.fillPoly(lib_m, subs, 255)

    x0, y0, x1, y1 = [int(v) for v in dst]
    crop = (mask[y0:y1 + 1, x0:x1 + 1] > 0).astype(np.uint8) * 255
    tgt_m = cv2.resize(crop, (W, H), interpolation=cv2.INTER_NEAREST)

    inter = int(((lib_m > 0) & (tgt_m > 0)).sum())
    union = int(((lib_m > 0) | (tgt_m > 0)).sum())
    stats = {
        "part": name, "iou": round(inter / float(union or 1), 4),
        "libOnlyPx": int(((lib_m > 0) & (tgt_m == 0)).sum()),
        "tgtOnlyPx": int(((tgt_m > 0) & (lib_m == 0)).sum()),
        "libPx": int((lib_m > 0).sum()), "tgtPx": int((tgt_m > 0).sum()),
    }
    ov = np.zeros((H, W, 3), np.uint8)
    ov[..., 0] = lib_m
    ov[..., 2] = tgt_m
    ov[(lib_m > 0) & (tgt_m > 0)] = (255, 255, 255)
    return stats, ov


# --------------------------------------------------------------------
# PARAMETRIC PARTS
#
# Franz, 2026-10-18: "Look at the Fisher 657 Calibration and Setup parts
# there. Yours are bad shapes, that one is the final form. You are not
# even close to it right now."
#
# He is right, and the 657's README says so outright: "parametric
# hardware (spring, seat, adjuster, scale...) is GENERATED IN THE BUILD
# from mask-measured dimensions, adopted with Franz's sign-off."
#
# So refined2-parts.js carries the raw TRACED contours for these parts
# and they are superseded -- taking them was exactly the stale-export
# mistake the vault's second hard rule exists to prevent. The final form
# is a construction, not an outline, and it is reused by GENERATING it
# with the target's own measured dimensions. That is also what makes
# "the same part, sized appropriately" exact rather than approximate.
#
# Each generator carries the 657's own dimensions as the reference, and
# the corrections Franz made to get them right.
# --------------------------------------------------------------------

# The 657's values, for reference and for proportions the target's own
# painting does not supply.
REF_657 = {
    "seat": {  # three tiers, rx 3
        "boss": (156, 40),    # locating boss, inside the coil
        "flange": (314, 29),  # the flange the spring rests on
        "hub": (166, 49),     # the hub that sits on the adjuster
    },
    "adjuster": {
        "rod": (118, 270),    # ONE uniform width the whole length
        "flats": (140, 48),   # wrench flats, below the rod
        "rx": (3, 4),
    },
}


def _rect(x, y, w, h, r):
    """Rounded rect as a closed path, so it composes with traced parts."""
    r = max(0.0, min(float(r), w / 2.0, h / 2.0))
    x1, y1 = x + w, y + h
    return ("M %.1f,%.1f L %.1f,%.1f Q %.1f,%.1f %.1f,%.1f "
            "L %.1f,%.1f Q %.1f,%.1f %.1f,%.1f "
            "L %.1f,%.1f Q %.1f,%.1f %.1f,%.1f "
            "L %.1f,%.1f Q %.1f,%.1f %.1f,%.1f Z"
            % (x + r, y, x1 - r, y, x1, y, x1, y + r,
               x1, y1 - r, x1, y1, x1 - r, y1,
               x + r, y1, x, y1, x, y1 - r,
               x, y + r, x, y, x + r, y))


def spring_seat(cx, top, boss, flange, hub, rx=3.0):
    """The 657's three-tier spring seat, at the target's dimensions.

    boss/flange/hub are each (width, height), measured on the target's
    own mask. The 657's are 156x40, 314x29, 166x49 -- reference only.

    Franz moved the real seat geometry DOWN rather than propping it up
    with an invented shelf ("You can't add geometry!"), so a caller that
    needs it lower moves `top`; it does not add a part underneath.
    """
    out, y = [], float(top)
    for w, h in (boss, flange, hub):
        out.append(_rect(cx - w / 2.0, y, w, h, rx))
        y += h
    return " ".join(out)


def spring_adjuster(cx, top, rod, flats=None, rx=None):
    """The 657's adjuster: a uniform rod with wrench flats below it.

    rod is (width, length); flats is (width, height) and defaults to the
    657's proportions against the rod width, for a target whose painting
    does not show them.

    THE ROD IS ONE WIDTH THE WHOLE LENGTH. The boss and the threaded
    section are the same solid material and there is no step in the
    rod's own outline. A first pass on the 657 widened the threaded
    section's material and Franz caught it: "you actually widened the
    adjuster width, I just wanted the threads extended because I didn't
    want a smooth outer edge." Thread TEXTURE may poke past the rod's
    edge to give a toothed silhouette; the PART may not.
    """
    rw, rl = rod
    if flats is None:
        fw0, fh0 = REF_657["adjuster"]["flats"]
        rw0 = REF_657["adjuster"]["rod"][0]
        flats = (rw * fw0 / float(rw0), rw * fh0 / float(rw0))
    fw, fh = flats
    r1, r2 = rx or REF_657["adjuster"]["rx"]
    return " ".join([
        _rect(cx - rw / 2.0, top, rw, rl, r1),
        _rect(cx - fw / 2.0, top + rl, fw, fh, r2),
    ])


def hex_nut(cx, top, w, h, chamfer=None):
    """A hex nut in section, ACROSS CORNERS, as Fisher draws it.

    Franz, 2026-10-18: "I'm concerned you haven't been creating
    parametrically. Wouldn't that have been obvious to do?"

    It would, and a hex nut is the clearest case in the drawing. Tracing
    its painted mask gives a featureless rounded box, because the
    painter fills the nut as one region and its internal division lines
    go with the leader lines. The structure is lost in the trace while
    sitting in plain view in the source.

    WHAT THE SOURCE ACTUALLY SHOWS, measured on the 667's own figure at
    the lower hex nut (outer edges x 506 and 563, divisions at 520/521
    and 547/548):

        left 14 px (24%) | centre 26 px (45%) | right 15 px (26%)

    A regular hexagon seen across corners projects as 25% | 50% | 25%,
    so the drawing is that, within a pixel. The ratio is therefore
    measured AND derivable -- it is not a convention being invented
    here, which is the only reason it may be generated rather than
    traced.

    The ends are chamfered, which is what the trace rounds off into a
    radius. chamfer defaults to a twelfth of the width, close to the
    measured fall-off, and should be passed when the mask gives it.
    """
    w, h = float(w), float(h)
    c = float(chamfer) if chamfer is not None else w / 12.0
    c = max(0.0, min(c, w / 4.0, h / 3.0))
    x0, x1 = cx - w / 2.0, cx + w / 2.0
    y0, y1 = float(top), float(top) + h
    body = ("M %.1f,%.1f L %.1f,%.1f L %.1f,%.1f L %.1f,%.1f "
            "L %.1f,%.1f L %.1f,%.1f L %.1f,%.1f L %.1f,%.1f Z"
            % (x0 + c, y0, x1 - c, y0, x1, y0 + c, x1, y1 - c,
               x1 - c, y1, x0 + c, y1, x0, y1 - c, x0, y0 + c))
    return body


def hex_nut_faces(cx, top, w, h):
    """The two division lines between a hex nut's three visible faces.

    Returned separately from hex_nut() because they are LINES on the
    part, not holes in it -- putting them in the path would cut the
    nut's fill under evenodd.
    """
    w, h = float(w), float(h)
    y0, y1 = float(top), float(top) + h
    return [(cx - w / 4.0, y0, cx - w / 4.0, y1),
            (cx + w / 4.0, y0, cx + w / 4.0, y1)]


def seal(cx, cy, w, h, r=None):
    """An elastomeric seal in section: a solid, rounded RECTANGLE.

    NOT a circle, and this one is worth checking rather than assuming.
    Measured on the 667's figure, all six seals (two upper O-rings, two
    gasket, two lower O-rings) come out ~10 x 13.5 px with a fill ratio
    of 0.90-0.96 of their bounding box. A circle or an ellipse fills
    pi/4 = 0.785. So the drawing represents these as rounded rectangles,
    taller than wide -- generating the "obvious" O-ring circle would
    have put an error into the model.

    A section cuts a ring twice, so a seal is always a PAIR, one either
    side of the axis, and the two must be identical: same size, mirrored
    position. Six slightly different traced blobs is what the painted
    masks give and is not what the drawing means.
    """
    w, h = float(w), float(h)
    r = float(r) if r is not None else min(w, h) * 0.35
    r = max(0.0, min(r, w / 2.0, h / 2.0))
    return _rect(cx - w / 2.0, cy - h / 2.0, w, h, r)


def cap_screw(cx, top, head, shank, thread, chamfer=None):
    """A hex-head cap screw in section: hex head, plain shank, thread.

    Franz, 2026-10-18: "the cap screw is not centered and seems blobish.
    Maybe it needs parametric?"

    Both, and for the same reason as the nuts. Traced, it is one blob
    centred on wherever the painting put it -- measured at x 519.1
    against an axis of 524 -- and its three sections run together.

    The source draws it as three stacked parts: a hex head seen across
    corners (the same 25|50|25 faces as hex_nut), a plain shank, and a
    threaded shank entering the stem's socket. Each is (width, height),
    measured on the target's own mask.

    Returned as (body_path, face_lines, thread_span) so the caller can
    draw the head's faces and the thread texture as LINES -- holes under
    evenodd would cut the screw's own fill.
    """
    hw, hh = head
    sw, sh = shank
    tw, th = thread
    c = float(chamfer) if chamfer is not None else hw / 12.0
    y1 = top + hh
    y2 = y1 + sh
    y3 = y2 + th
    body = " ".join([
        hex_nut(cx, top, hw, hh, c),
        _rect(cx - sw / 2.0, y1, sw, sh, 1.5),
        _rect(cx - tw / 2.0, y2, tw, th, 1.5),
    ])
    return body, hex_nut_faces(cx, top, hw, hh), (y2, y3, tw)


# easy-e IOM D100397X012, Figure 8 "Typical Bonnets", PLAIN BONNET panel,
# keyed to Table 13. Proportions measured off that panel against its own
# valve stem (28 px there), so they carry to any model by its own stem.
#
#   key 1  Bonnet          key 5  Packing Flange Nut
#   key 3  Packing Flange  key 6  Packing set
#   key 4  Packing Flange Stud   key 13 Packing Follower
#   key 8  Spring          key 15 Yoke Locknut
#
# Table 11 of the same manual pairs a 3/8 in stem with a 2-1/8 in yoke
# boss -- which is exactly the 667's size 30, so this bonnet is the one
# that actuator mounts on.
BONNET_FIG8 = {
    "flange":    (8.0, 1.4),    # key 3,  x stem width / x stem width
    "flangeNut": (2.2, 1.0),    # key 5
    "stud":      (1.1, 5.0),    # key 4
    "studSpan":  6.6,           # centre-to-centre, x stem
    "follower":  (3.2, 2.2),    # key 13
    "locknut":   (2.4, 1.1),    # key 15
    "neck":      (6.9, 5.0),    # key 1, the cylinder the yoke wraps
    "lowerFlange": (8.8, 1.6),  # key 1's bolting flange
}


# THE 657'S OWN MOUNT, lifted verbatim and expressed against its valve
# stem (40 px there) so it carries to any model by that model's stem.
#
# Franz, 2026-10-18: "Why aren't you just using the 657 one. It's close
# enough for now." Quite right -- the first attempt rebuilt the whole of
# easy-e Figure 8 from scratch, got the assembly order wrong, and was
# still a pile of rectangles. The 657's mount is three parts, already
# signed off, and it is the baseline.
#
# Measured off the 657 (CX 742.5, valve stem 40 px):
#   bonnet neck      x 642.5 y 2028 w 200 h 140   -> 5.00 x 3.50 stems
#   yoke locknut     x 617.5 y 2052 w 250 h  46   -> 6.25 x 1.15 stems
#     hex faces at x 700 / 785                    -> +-1.06 stems
#   packing follower x 694.5 y 1972 w  96 h  10   -> 2.40 x 0.25 stems
#                    x 698.5 y 1975 w  88 h  60   -> 2.20 x 1.50 stems
# and their vertical spacing: follower top is 1.40 stems above the neck
# top, which is 0.60 stems above the locknut top.
MOUNT_657 = {
    "neck":       (5.00, 3.50),
    "locknut":    (6.25, 1.15),
    "faceAt":     1.06,
    "followerCap": (2.40, 0.25),
    "follower":   (2.20, 1.50),
    "neckAboveLocknut": 0.60,
    "followerAboveNeck": 1.40,
}


def bonnet_mount(cx, boss_top, boss_bottom, stem_w, prop=None):
    """The 657's bonnet mount, rebuilt on another model's valve stem.

    The actuator's yoke base rests on the bonnet and wraps the neck, so
    the LOCKNUT sits at the base's underside and the neck runs up behind
    it -- the neck and the follower are returned marked `behind` for the
    yoke to draw over.

    Returns (parts, bottom); each part is (name, key, path, behind),
    keys per easy-e IOM Table 13.
    """
    p = prop or MOUNT_657
    s = float(stem_w)
    out = []

    lw, lh = p["locknut"][0] * s, p["locknut"][1] * s
    nw, nh = p["neck"][0] * s, p["neck"][1] * s
    cw, ch = p["followerCap"][0] * s, p["followerCap"][1] * s
    ow, oh = p["follower"][0] * s, p["follower"][1] * s

    # THE LOCKNUT SITS ON TOP OF THE BASE.
    #
    # Franz, 2026-10-18: "The 657 had it wrong too. If you could put the
    # yoke lock nut on top of the actuator base, I think right now it
    # basically looks like it's below it, that would be more accurate."
    #
    # It follows from how the joint works, which he described earlier:
    # the neck rises out of the bonnet, the yoke base drops down over
    # it, and the locknut threads DOWN THE NECK FROM ABOVE to clamp the
    # base onto the bonnet. A nut under the base cannot tighten
    # anything -- there is nothing above it to pull against.
    #
    # So the locknut bears on the boss's TOP face, and the neck has to
    # run up past it for the nut to have thread to run on.
    lock_y = float(boss_top) - p["locknut"][1] * s
    neck_y = lock_y - p["neckAboveLocknut"] * s
    fol_y = neck_y - p["followerAboveNeck"] * s

    # the neck runs from above the locknut all the way down into the
    # bonnet, so it is what the base wraps AND what the nut threads on
    out.append(("Bonnet neck", 1,
                _rect(cx - nw / 2.0, neck_y, nw,
                      float(boss_bottom) + nh - neck_y, 2.0), True))
    out.append(("Packing Follower", 13,
                _rect(cx - cw / 2.0, fol_y, cw, ch, 1.0), True))
    out.append(("Packing Follower", 13,
                _rect(cx - ow / 2.0, fol_y + ch, ow,
                      neck_y - (fol_y + ch), 1.0), True))
    out.append(("Yoke Locknut", 15,
                _rect(cx - lw / 2.0, lock_y, lw, lh, 5.0), False))
    return out, float(boss_bottom) + nh


def locknut_faces(cx, boss_top, stem_w, prop=None):
    """The two lines that make the locknut read as a hex, as the 657 does."""
    p = prop or MOUNT_657
    s = float(stem_w)
    y0 = float(boss_top) - p["locknut"][1] * s
    y1 = float(boss_top)
    return [(cx - p["faceAt"] * s, y0, cx - p["faceAt"] * s, y1),
            (cx + p["faceAt"] * s, y0, cx + p["faceAt"] * s, y1)]


def _bonnet_stack_old(cx, top, stem_w, prop=None):

    """The plain-bonnet mounting stack, proportioned from Figure 8.

    Returns a list of (name, key, path) from the top down, so a caller
    can colour each by material and title it from Table 13.

    Everything scales off the TARGET's own valve stem width, because
    that is the one dimension both drawings share and the only one that
    can be measured on each. The IOM's physical sizes do not scale to
    either figure -- the 667's bore is 27 px where 3/8 in would be 57 --
    so they are recorded, not used.
    """
    p = prop or BONNET_FIG8
    s = float(stem_w)
    y = float(top)
    out = []

    nw, nh = p["neck"][0] * s, p["neck"][1] * s
    fw, fh = p["flange"][0] * s, p["flange"][1] * s
    sw, sh = p["stud"][0] * s, p["stud"][1] * s
    span = p["studSpan"] * s / 2.0
    ow, oh = p["follower"][0] * s, p["follower"][1] * s
    lw, lh = p["locknut"][0] * s, p["locknut"][1] * s
    bw, bh = p["lowerFlange"][0] * s, p["lowerFlange"][1] * s
    nut_w, nut_h = p["flangeNut"][0] * s, p["flangeNut"][1] * s

    # studs run from the flange down into the bonnet's shoulder
    sy = y + nut_h
    for sgn in (-1, 1):
        out.append(("Packing Flange Stud", 4,
                    _rect(cx + sgn * span - sw / 2.0, sy, sw, sh, 1.0)))
    for sgn in (-1, 1):
        out.append(("Packing Flange Nut", 5,
                    hex_nut(cx + sgn * span, y, nut_w, nut_h)))
    y += nut_h
    out.append(("Packing Flange", 3, _rect(cx - fw / 2.0, y, fw, fh, 2.0)))
    y += fh
    out.append(("Packing Follower", 13,
                _rect(cx - ow / 2.0, y, ow, oh, 1.5)))
    for sgn in (-1, 1):
        out.append(("Yoke Locknut", 15,
                    hex_nut(cx + sgn * (nw / 2.0 + lw / 2.0), y, lw, lh)))
    y += oh
    out.append(("Bonnet", 1, _rect(cx - nw / 2.0, y, nw, nh, 3.0)))
    y += nh
    out.append(("Bonnet flange", 1, _rect(cx - bw / 2.0, y, bw, bh, 2.0)))
    return out, y + bh


def neck_threads(cx, neck_w, y0, y1, stem_w):
    """Threads on the exposed run of the bonnet neck, as the 657 does.

    The 657 draws them only where the neck shows ABOVE the yoke base --
    3 lines at pitch 7 over y 2032-2050 on a 140-tall neck -- because
    that is the only part you can see, and it is what makes the neck
    read as a threaded cylinder the locknut screws down. Without them
    the neck is just a slab behind the base.

    Pitch scales with the stem: 7/40 on the 657.
    """
    pitch = max(3.0, 7.0 * float(stem_w) / 40.0)
    inset = max(1.0, 2.5 * float(stem_w) / 40.0)
    slant = max(1.0, 2.0 * float(stem_w) / 40.0)
    x0, x1 = cx - neck_w / 2.0 + inset, cx + neck_w / 2.0 - inset
    out, y = [], float(y0) + pitch
    while y < float(y1):
        out.append((x0, y + slant, x1, y - slant))
        y += pitch
    return out


def valve_silhouette(cx, top, stem_w, model="valve-silhouette-657"):
    """The muted, non-cutaway valve body, from the 657.

    The 657 draws the body deliberately plain -- no section, no
    hatching, its own flat --c-vsil tone -- so the eye stays on the
    actuator above it. The body is context, not the subject.

    700 x 410 there against a 40 px stem, so 17.5 x 10.25 stems.
    """
    with io.open(os.path.join(LIB, model + ".json"), encoding="utf-8") as fh:
        lib = json.load(fh)
    k = float(stem_w) / float(lib["stemWidthPx"])
    x0, y0, x1, _y1 = lib["bbox"]
    sx = cx - ((x0 + x1) / 2.0 - (x0 + x1) / 2.0)   # keep centred below

    def _m(mo):
        a, b = float(mo.group(1)), float(mo.group(2))
        return "%.1f,%.1f" % (cx + (a - (x0 + x1) / 2.0) * k,
                              float(top) + (b - y0) * k)

    return re.sub(r"(-?\d+\.?\d*),(-?\d+\.?\d*)", _m, lib["d"])


# ---------------------------------------------------------------- packing box
#
# MEASURED, NOT INVENTED, AND NOT TRACED EITHER.
#
# Every dimension below was measured off `45 - Process Core/trace/
# ground-truth/ed-fig20-nps8-B.png` -- the ED NPS 8 section from the ED/EAD
# instruction manual D100390X012, already registered by that pipeline --
# and converted through its own datum: faceToFacePx 1429 over
# faceToFaceIn 24.0, so 59.54 px/in.
#
# THE CHECK THAT MAKES IT TRUSTWORTHY. The stem measures 60 px = 1.008 in.
# `catalogue/parts.json` carries a PUBLISHED Fisher stem diameter of
# 1.000 in (25.4 mm). 0.8% against a number that was not used to calibrate
# the scale. Same discipline as the catalogue's printed-beside-canonical
# rule: the measurement states its pixels so the arithmetic can be redone.
#
# THE RING IDENTITIES are Franz's, confirmed 2026-12-01: female adapter on
# top, male adapter on bottom, bracketing the V-rings. The measurement
# agrees independently -- the three middle bands are 14 px exactly and the
# two outer ones are 16 and 12, so the parts that differ are the two that
# bracket, which is what adapters are.
#
# WHAT THIS IS NOT. It is not a contour trace of that figure: the ring
# profiles (the chevron angle, which way each V points) are 2-3 px here
# and were NOT read. A ring is drawn as its measured band. Say so on any
# page that uses this.

PX_PER_IN_ED20B = 1429.0 / 24.0          # the trace pipeline's own datum

# (name, measured px, inches) -- top of the box downward
PACKING_STACK_ED20B = [
    ("female adapter", 16, 16 / PX_PER_IN_ED20B),
    ("v-ring",         14, 14 / PX_PER_IN_ED20B),
    ("v-ring",         14, 14 / PX_PER_IN_ED20B),
    ("v-ring",         14, 14 / PX_PER_IN_ED20B),
    ("male adapter",   12, 12 / PX_PER_IN_ED20B),
]

PACKING_BOX_ED20B = {
    "stemDiaIn":      60 / PX_PER_IN_ED20B,     # 1.008  (published 1.000)
    "boreDiaIn":     110 / PX_PER_IN_ED20B,     # 1.847
    "followerHIn":   140 / PX_PER_IN_ED20B,     # 2.351
    "springHIn":     166 / PX_PER_IN_ED20B,     # 2.788
    "stackHIn":       70 / PX_PER_IN_ED20B,     # 1.176
    "springTurns": 8.5,        # 17 ink crossings / 2 (a sectioned helix
                               # shows the near and far side of each turn)
    "springPitchIn": 20 / PX_PER_IN_ED20B,      # 0.336
    "springWireIn": 4 / PX_PER_IN_ED20B,        # 0.067
    # THE STOP, measured. At x=942 (just outside the bore) the ink
    # transitions are 480, 522, 548, 552: the follower collar ends at
    # 522, then 26 px of nothing, then the box face at 548. That gap IS
    # "tighten until the follower shoulder bottoms".
    "followerTravelIn": 26 / PX_PER_IN_ED20B,   # 0.437
    "source": "ED NPS 8, D100390X012 Figure 20B, via 45 - Process Core/"
              "trace (registered 1429 px = 24.0 in)",
}


def packing_box(cx, top, scale, compress=0.0, arrangement="spring"):
    """The packing box in section, as a list of (name, path) pairs.

    `compress` 0..1 is FOLLOWER TRAVEL, not an abstract squeeze: 1.0 is
    the shoulder against the box face, 0.437 in down, which is where a
    spring-loaded arrangement stops by construction.

    `cx`      axis, in the caller's units
    `top`     y of the top of the follower
    `scale`   units per INCH -- the dimensions above are real inches
    `compress` 0..1, how far the stack has been driven down
    `arrangement` 'spring' (coil below the stack, ED Fig 20B as drawn)
                  or 'jam'  (no spring; the stack fills the box)

    A section cuts a ring twice, so every ring is returned as a PAIR of
    rectangles, one either side of the axis -- same rule as seal().
    Returns pairs so a caller can colour, name and animate each band.
    """
    d = PACKING_BOX_ED20B
    rs = d["stemDiaIn"] * scale / 2.0            # stem radius
    rb = d["boreDiaIn"] * scale / 2.0            # bore radius
    out = []

    squeeze0 = max(0.0, min(1.0, float(compress)))
    y = float(top) + d["followerTravelIn"] * scale * squeeze0
    fh = d["followerHIn"] * scale
    out.append(("follower", _ring_pair(cx, y, fh, rs, rb)))
    y += fh

    # WHAT ACTUALLY MOVES, and it is measured rather than chosen.
    #
    # An earlier pass had the rings losing 28% of their height and the
    # spring 45%. Both were invented, and both mis-taught: measured off
    # the figure, the follower has 0.437 in of travel before its
    # shoulder meets the box face, while the spring needs 2.217 in to
    # reach solid. So over the whole adjustment the SPRING takes the
    # travel and the rings essentially do not compress at all -- which
    # is why the stopping criterion is the follower bottoming and not
    # the spring going solid. The source says exactly that; the geometry
    # now says it too.
    squeeze = max(0.0, min(1.0, float(compress)))
    travel = d["followerTravelIn"] * scale * squeeze

    for name, px, inches in PACKING_STACK_ED20B:
        h = inches * scale
        out.append((name, _ring_pair(cx, y, h, rs, rb)))
        y += h

    if arrangement == "spring":
        # the spring absorbs the whole of the follower's travel
        sh = d["springHIn"] * scale - travel
        solid = d["springTurns"] * d["springWireIn"] * scale
        sh = max(solid, sh)
        out.append(("spring", _coil_pair(cx, y, sh, rs, rb,
                                         d["springTurns"])))
        y += sh

    return out


def _ring_pair(cx, y, h, r_in, r_out):
    """One ring, cut twice: the annulus either side of the axis."""
    left = _rect(cx - r_out, y, r_out - r_in, h, 0)
    right = _rect(cx + r_in, y, r_out - r_in, h, 0)
    return left + " " + right


def _coil_pair(cx, y, h, r_in, r_out, turns):
    """A coil spring in section: a zigzag, not a rectangle.

    A helix cut lengthwise draws as a zigzag across the annulus, which is
    what the ED figure shows and what a rectangle emphatically is not --
    an unfilled box where a spring should be reads as a hole. Turn count
    is measured: 17 ink crossings over the spring band, halved because a
    sectioned helix shows the near and far side of each turn.
    """
    segs = []
    for sign in (-1, 1):
        a = cx + sign * r_in
        b = cx + sign * r_out
        n = max(2, int(turns) * 2)
        step = float(h) / n
        d = "M%.1f %.1f" % (a, y)
        for i in range(1, n + 1):
            d += " L%.1f %.1f" % (b if i % 2 else a, y + step * i)
        segs.append(d)
    return " ".join(segs)


# ------------------------------------------------------- the traced bonnet
#
# `parts/ed-nps8-bonnet.json`, vendored from the Process Core's trace of
# Franz's painted masks of ED NPS 8, D100390X012 Figure 20B.
#
# THE FRAME, AND THE MISTAKE IT CAUSED. Its y is DATUM-RELATIVE and
# increases UPWARD from the seat ring, not downward like an image. Read
# as image coordinates it draws the bonnet upside down -- which it did,
# on 2026-12-02, with the packing flange at the bottom. A source pixel
# converts as (portYPx - py) / faceToFacePx, NOT py / faceToFacePx.
#
# This is the geometry the packing lesson draws. It is TRACED, so its
# stepped bore -- wide at the packing box, narrow down the neck -- is the
# real profile rather than one constant annulus.

def archetype_frame(model="ed-nps8-bonnet"):
    """A vendored archetype part file's datum, so callers share one
    conversion.

    `model` is any file in `lib/parts/` traced from the same registered
    drawing -- `ed-nps8-bonnet` (bonnet + packing flange),
    `ed-nps8-trim` (seat ring, plug, plug seal, cage, cage window).
    They share a datum, so two files drawn with the same `top_datum`,
    `cx` and `scale` register against each other exactly.
    """
    d = load(model)
    return {
        "f2fIn": d["faceToFaceIn"],
        "f2fPx": d["datum"]["faceToFacePx"],
        "portYPx": d["datum"]["portYPx"],
        "parts": d["parts"],
    }


def datum_of_px(py, model="ed-nps8-bonnet"):
    """Source-image pixel y -> datum fraction. y UP from the seat ring."""
    f = archetype_frame(model)
    return (f["portYPx"] - float(py)) / f["f2fPx"]


def archetype_section(cx, top_datum, scale, model="ed-nps8-bonnet",
                      y_offset=0.0, parts=None):
    """A vendored archetype file's parts in section, as [(name, path)].

    `cx`          axis in caller units
    `top_datum`   the datum fraction that sits at `y_offset`
    `y_offset`    where that datum lands, so a caller can leave
                  headroom above the drawing for callouts
    `scale`       caller units per INCH
    `parts`       names to emit, in drawing order. None means every part
                  in the file, in file order.
    """
    f = archetype_frame(model)
    F = f["f2fIn"]

    def pt(p):
        return (cx + p[0] * F * scale,
                y_offset + (top_datum - p[1]) * F * scale)

    want = list(f["parts"].keys()) if parts is None else list(parts)
    missing = [n for n in want if n not in f["parts"]]
    if missing:
        raise SystemExit(
            "archetype_section: %s has no part %s. It has: %s"
            % (model, ", ".join(missing), ", ".join(f["parts"])))

    out = []
    for name in want:
        rings = f["parts"][name]
        for i, ring in enumerate(rings):
            pts = ring if isinstance(ring, list) else ring.get("points", [])
            if not pts:
                continue
            d = "M " + " L ".join("%.1f,%.1f" % pt(q) for q in pts) + " Z"
            out.append((name if len(rings) == 1 else "%s-%d" % (name, i), d))
    return out


# The two names this used to carry. Packing Adjustment calls them, and the
# bonnet is not a special case -- it was only the first part file vendored.
def bonnet_frame(model="ed-nps8-bonnet"):
    return archetype_frame(model)


def bonnet_section(cx, top_datum, scale, model="ed-nps8-bonnet",
                   y_offset=0.0):
    return archetype_section(cx, top_datum, scale, model, y_offset)


# ===================================================================
# THE SEATING SURFACES, PARAMETRIC
# ===================================================================
#
# WHY THIS EXISTS WHEN THERE IS ALREADY A TRACE.
#
# `ed-nps8-trim.json` carries the ED NPS 8 trim traced from Franz's
# painted masks of D100390X012 Figure 20B. Measured 2026-12-08, that
# trace's plug has FOUR points at its seating end and ZERO diagonal
# segments: a flat bottom face at y 0.487 running x 3.50 to 4.01, then
# straight up. The only steps in it are 0.0168 in, which is exactly one
# pixel at the trace's 59.5 px per inch -- quantisation, not geometry.
#
# That is not a tracer defect, and it was checked rather than assumed:
# the plug reads as a square-cornered face in the lineart AND in the
# paint, and the diagonals visible there are section HATCHING. The
# draughtsman simplified the chamfer away at full-valve scale. Franz
# spotted it by eye before any of this was measured.
#
# So a lesson about the seating surface cannot be drawn from that trace.
# This builds the seating end from the manual's own DETAIL instead.
#
# WHAT IS SOURCED AND WHAT IS NOT. This distinction is the point of the
# module, and `seat_declaration()` exists so a page cannot drop it.
#
#   SOURCED
#     port diameter 8.00 in    D100390X012, the NPS 8 ED valve
#     travel 2.00 in           the trace pipeline's own ED NPS 8 render
#     the FORM of the seating  D100390X012 Figure 11, drawing A6781,
#       surface: a cone on       draws the lower seating surface as an
#       the plug meeting a       angled face on BOTH plug and seat ring
#       matching cone on the     and dimensions the machining allowance
#       seat ring                across it
#     radii either side of     the trace: plug wall, plug bore, seat
#       the cone                 ring outer and top and bottom faces
#
#   DECLARED AS DRAWN -- Franz's call, 2026-12-08
#     seat angle 20 degrees    measured off Figure 11 by fitting the
#       from the valve axis      drawn line, dx/dy -0.361, 19.8 deg,
#                                +/- 3. Figure 11 is captioned "Example
#                                of Machining" and carries a break
#                                symbol, so it is schematic: this is
#                                the angle as drawn, not a published
#                                specification.
#
#   NOT PUBLISHED ANYWHERE WE HOLD, so chosen and SAID so
#     chamfer height           Figure 11 prints no dimension for it, and
#                                its own 0.010 callout is drawn
#                                exaggerated -- 11 px for 0.010 in
#                                against a plug some 100 px tall -- so
#                                no length can be lifted from it at all
#     gouge width and depth    no figure of a gouge exists anywhere we
#                                hold; drawn exaggerated on purpose
#     erosion rate or pattern  nothing published; a drawing can show
#                                material lost, never how fast

SEAT_ED_NPS8 = {
    "portDiaIn": 8.00,          # sourced -- and it is the CONTACT circle
    "travelIn": 2.00,           # sourced
    # MEASURED OFF FIGURE 11, AND THE OLD NUMBER WAS WRONG.
    #
    # This read 20.0, with "measured off Figure 11 by fitting the drawn
    # line, dx/dy -0.361, 19.8 deg". That fit is not reproducible from
    # the figure. Re-measured 2026-12-09 at 300 dpi, least squares over
    # 113 points down the solid lower seating line of drawing A6781:
    #
    #     lower seating surface   dx/dy -0.6081   31.3 deg from the axis
    #     upper seating surface   dx/dy -0.5589   29.2 deg
    #
    # Neither surface in that figure is anywhere near 20 degrees, so the
    # old value did not come from the document it cited. It is corrected
    # here rather than averaged away, and the fit is stated so the next
    # reader can repeat it.
    "plugAngleDeg": 31.3,       # measured, Fig 11, dx/dy -0.6081
    # THE DIFFERENTIAL IS STILL FRANZ'S, NOT THE FIGURE'S. Figure 11
    # draws plug and seat ring as one mating line, so it cannot give a
    # differential at all. The +5 degrees is unchanged in kind from the
    # 20/25 pair it replaces -- it is what makes the contact a circle at
    # the seat's bore corner instead of a face.
    "seatAngleDeg": 36.3,       # declared: plug + 5, Franz 2026-12-09
    # THE CHAMFER'S EXTENT IS TRACED, NOT CHOSEN -- and this is the
    # second half of the same mistake. The height used to be an input,
    # 0.25 in, written down as "chosen" because Figure 11 prints no
    # dimension for it. But it was never free: the trace already gives
    # the radius at each end of the cone, and those two radii with the
    # angle above FIX the height. Choosing a third number overrode the
    # two sourced ones and shrank the seating face to 0.091 in of
    # inward travel on a plug 8.09 in across -- which is why it did not
    # read as a chamfer at any zoom. `chamferHIn` and `contactYIn` are
    # now DERIVED below and written back into this dict, so every
    # consumer that reads them keeps working.
    # HEIGHT IS DECLARED; THE ANGLE IS NOT. Running the cone across the
    # whole traced wall, 3.50 to 4.022, made it 0.859 in tall and Franz
    # called it: "The chamfer is too tall" (2026-12-09). It also put the
    # contact circle 96 per cent of the way out, so the lap line sat at
    # the top of the chamfer instead of across the middle of it -- which
    # he called out in the same breath.
    #
    # Both are the same mistake, and it is the mirror of the one before:
    # the cone's SPAN is not sourced either. What is sourced is the
    # angle (measured, above) and the contact circle (the port radius).
    # His description fixes the rest: the contact lands on the MIDDLE of
    # the plug's chamfer. So the cone straddles the contact, half above
    # and half below, and only its height is a drawing decision.
    #
    # The plug's outer radius then follows from the cone rather than
    # from the trace's 4.022 -- 4.122 against 4.022, 2.5 per cent wide.
    # That is the same resolution this module always used, and it is
    # the only one available: a cone that straddles a contact at r 4.000
    # cannot also stop at r 4.022, because that leaves 0.022 in above
    # the contact and so 0.044 in of chamfer in total.
    "chamferHIn": 0.40,         # DECLARED -- no figure we hold dimensions it
    "coneBotYIn": 0.230,        # datum: the plug's lowest point, unmoved
    "seatOuterDiaIn": 9.154,    # trace: seat ring outer radius 4.577
    "seatTopIn": 0.605,         # trace: seat ring top, datum-relative
    "seatBotIn": -0.605,        # trace: seat ring bottom
    "plugBoreDiaIn": 7.00,      # trace: plug bottom face runs in to 3.50
    "plugWallIn": 0.69,         # trace: plug wall 3.33 to 4.02
    "plugSkirtIn": 2.60,        # how much of the plug the detail shows
}

# THE TWO CONES ARE NOT THE SAME ANGLE, AND THAT IS THE WHOLE POINT.
#
# Until 2026-12-09 this module built the plug's chamfer and the seat's
# from one angle, so two identical cones met FACE TO FACE across the
# whole chamfer. Franz asked whether the model could show the knife-edge
# contact a lap line comes from, and it could not: with face contact a
# lap line would be the entire chamfer width, which teaches the opposite
# of the truth.
#
# His description of the real geometry, 2026-12-09:
#
#   "The seat essentially has a chamfer also. That's ... just slightly
#    different angle than the plug. And so the middle of the chamfer on
#    the plug ends up being the making contact with the inner diameter
#    of the seat, which is also the bottom edge of the chamfer of the
#    seat."
#
# So the contact is a CIRCLE at the seat's bore corner, the plug's
# chamfer straddles it half above and half below, and the lap line is
# that circle worked into a narrow band.
#
# WHICH WAY THE DIFFERENTIAL HAS TO GO is not a matter of taste. Above
# the contact both surfaces rise with radius; for the plug to clear the
# seat rather than bind on it, the plug's surface must sit above the
# seat's at every radius beyond the contact, which needs
#
#     tan(plug angle) < tan(seat angle)   ->   plug angle < seat angle
#
# measured from the valve axis. 20 against 25 satisfies it. Below the
# contact the plug's tip simply enters the bore, which it clears by
# construction.
#
# SOURCING. The 20 degrees is as drawn on D100390X012 Figure 11. The
# DIFFERENTIAL is Franz's, stated 2026-12-09 -- Figure 11 draws the two
# faces coincident because it is showing machining allowances, not
# contact mechanics, so no figure we hold dimensions it. 25 degrees is
# chosen to make the relationship visible; the sign is forced, the size
# is not.

def seat_declaration(d=None):
    """One line per claim, for a page to print verbatim.

    Returned rather than retyped, so no page can carry half of it.
    """
    d = d or SEAT_ED_NPS8
    return [
        ("sourced",
         "Port diameter %.2f in and travel %.2f in, Fisher ED NPS 8. The "
         "port radius is also the contact circle."
         % (d["portDiaIn"], d["travelIn"])),
        ("sourced",
         "The seating surface is a cone on the valve plug meeting a cone "
         "on the seat ring. D100390X012 Figure 11, drawing A6781."),
        ("as drawn",
         "The plug's chamfer is %.0f degrees from the valve axis, "
         "measured off that figure. Figure 11 is an example of machining "
         "and is schematic, so this is the angle as drawn, not a "
         "published specification." % d["plugAngleDeg"]),
        ("as drawn",
         "The seat's chamfer is at a DIFFERENT angle, %.0f degrees, so "
         "the two meet on a line rather than across a face: the middle "
         "of the plug's chamfer lands on the seat's bore corner. Stated "
         "by Franz, 2026-12-09. Figure 11 draws the two faces "
         "coincident, so no figure we hold dimensions the differential "
         "-- its SIGN is forced by the geometry, its size is chosen."
         % d["seatAngleDeg"]),
        ("not published",
         "The chamfer height is drawn at %.2f in. No figure we hold "
         "dimensions it." % d["chamferHIn"]),
        ("not published",
         "The gouge, the leak path and the material loss are drawn to be "
         "legible. Nothing published states a size, a shape or a rate."),
    ]


def _tan(deg):
    return math.tan(math.radians(deg))


def _cone_ends(d):
    """The PLUG's chamfer, (lower, upper) as (r, y) in inches.

    Straddles the contact circle, half its height above and half below,
    at the angle measured off Figure 11. Its lower end sits on the
    plug's own bottom datum, so changing the height does not move the
    plug.
    """
    t = _tan(d["plugAngleDeg"])
    half = d["chamferHIn"] / 2.0
    cr = d["portDiaIn"] / 2.0
    y0 = d["coneBotYIn"]
    return ((cr - half * t, y0), (cr + half * t, y0 + d["chamferHIn"]))


def seat_contact(d=None):
    """The contact CIRCLE: (radius, y) in inches.

    The seat ring's bore corner. It lies on the MIDDLE of the plug's
    chamfer -- Franz, 2026-12-09 -- which is what puts the lap line
    across the middle of the seating face rather than at its edge.
    """
    d = d or SEAT_ED_NPS8
    return (d["portDiaIn"] / 2.0, d["coneBotYIn"] + d["chamferHIn"] / 2.0)


def _derive_cone(d):
    """`contactYIn` is read off the cone, never declared beside it."""
    d["contactYIn"] = seat_contact(d)[1]


_derive_cone(SEAT_ED_NPS8)


def _seat_cone_ends(d):
    """The SEAT's chamfer, (lower, upper). Its lower end IS the contact;
    its upper end is the seat ring's top face."""
    cr, cy = seat_contact(d)
    h = d["seatTopIn"] - cy
    return ((cr, cy), (cr + h * _tan(d["seatAngleDeg"]), d["seatTopIn"]))


def _cone_run(d):
    """Kept for callers that only want the plug chamfer's radial run."""
    lo, hi = _cone_ends(d)
    return hi[0] - lo[0]


def _notch(d, depth, width, pos=0.5, into=1, ends=None):
    """A V cut normal to the seating cone, as three points.

    `into` is +1 to cut into the PLUG (the material above the cone) and
    -1 to cut into the SEAT RING (the material below it).

    Returned as [entry, apex, exit] along the cone, so a profile can
    splice them in without knowing the geometry.
    """
    (r0, y0), (r1, y1) = ends if ends else _cone_ends(d)
    dr, dy = r1 - r0, y1 - y0
    L = math.hypot(dr, dy)
    ur, uy = dr / L, dy / L               # along the cone, inner -> outer
    nr, ny = -uy * into, ur * into        # normal, into the chosen part

    mr = r0 + dr * pos
    my = y0 + dy * pos
    half = min(width, L * 0.8) / 2.0
    return [
        (mr - ur * half, my - uy * half),
        (mr + nr * depth, my + ny * depth),
        (mr + ur * half, my + uy * half),
    ]


def gouge_apex(d=None, depth=0.0, width=0.0, lift=0.0, pos=0.5):
    """Where the notch bottoms out, so a page can route a leak path
    through the real geometry instead of guessing at it."""
    d = d or SEAT_ED_NPS8
    p = _notch(d, depth, width, pos, into=1)[1]
    return (p[0], p[1] + lift)


def seat_ring_profile(d=None, wear=0.0, gougeW=0.0, pos=0.5):
    """Half-section of the seat ring, as [(r, y)] in INCHES.

    `r` is radius from the valve axis and `y` is datum-relative,
    increasing upward -- the archetype files' own frame.

    The bore runs up to the contact circle; the chamfer runs from there
    out to the top face at the SEAT's own angle.
    """
    d = d or SEAT_ED_NPS8
    ro = d["seatOuterDiaIn"] / 2.0
    yb = d["seatBotIn"]
    lo, hi = _seat_cone_ends(d)

    cone = [lo]
    if wear > 1e-9:
        cone += _notch(d, wear, max(gougeW, wear * 2.0), pos, into=-1,
                       ends=(lo, hi))
    cone += [hi]
    # CLOSE THE SECTION. `revolve` strips between CONSECUTIVE profile
    # points and never joins the last back to the first, so a section
    # that does not return to where it started has an open face. This
    # one ran bore -> cone -> top -> outer wall and stopped at the
    # bottom outer corner, leaving the whole bottom annulus missing:
    # Franz, 2026-12-09, "the last one I saw had no bottom and I could
    # see through into it from the bottom." The plug never showed this
    # because both its ends sit on the axis, where the closing strip is
    # degenerate anyway.
    return [(lo[0], yb)] + cone + [(ro, hi[1]), (ro, yb), (lo[0], yb)]


def plug_seat_profile(d=None, lift=0.0, wear=0.0, gouge=0.0, gougeW=0.0,
                      pos=0.5):
    """Half-section of the PLUG's seating end, as [(r, y)] in INCHES.

    `lift`   how far the plug sits above seated
    `gouge`  depth of a notch cut across the cone
    `wear`   extra depth, as the notch erodes
    `gougeW` how wide the notch is along the cone

    A gouge is a LOCAL feature, so a section showing one is a section
    taken AT the gouge -- which is how a sectional drawing shows a local
    defect. The cone still meets the seat either side of it. A page that
    draws this must say so, because the section cannot.
    """
    d = d or SEAT_ED_NPS8
    lo, hi = _cone_ends(d)
    # THE SKIRT'S OUTER RADIUS IS THE CHAMFER'S TOP, not that plus the
    # wall. `plugWallIn` is a THICKNESS -- the trace's 3.33 to 4.02 --
    # and adding it outward drew the plug 0.69 in too wide, overhanging
    # the seat ring's whole outside diameter. Caught when the seat was
    # given its own chamfer and the two finally had to fit together.
    rw = hi[0]
    ri = rw - d["plugWallIn"]
    top = hi[1] + d["plugSkirtIn"]
    cut = float(gouge) + float(wear)

    cone = [lo]
    if cut > 1e-9:
        cone += _notch(d, cut, max(gougeW, cut * 2.0), pos, into=1)
    cone += [hi]

    # NO CLEARANCE STEP ANY MORE, and that is the differential doing its
    # job. While both cones shared one angle the plug's skirt ran out
    # across the seat ring's top face and had to be stepped up off it by
    # hand. With the seat's chamfer opening wider than the plug's, the
    # skirt is already inside the seat's bore corner at every height --
    # the clearance is a consequence of the geometry rather than a patch
    # on top of it.
    out = [(ri, lo[1])] + cone + [(rw, hi[1]), (rw, top), (ri, top)]
    return [(r, y + lift) for r, y in out]


def seat_contact_band(d=None, lift=0.0, lap=0.0):
    """The contact, as [(r, y), (r, y)] in inches.

    With `lap` zero this is the contact CIRCLE twice over -- a line, not
    a band, which is the honest answer for two cones at different
    angles. Give it a lap width and it opens into the band lapping
    actually produces, centred on that circle and lying along the plug's
    own chamfer.

    Derived from the same numbers the parts are, so a page's marker
    cannot drift away from the geometry it marks.
    """
    d = d or SEAT_ED_NPS8
    cr, cy = seat_contact(d)
    if lap <= 0:
        return [(cr, cy + lift), (cr, cy + lift)]
    t = _tan(d["plugAngleDeg"])
    half = min(lap, d["chamferHIn"]) / 2.0
    return [(cr - half * t, cy - half + lift),
            (cr + half * t, cy + half + lift)]


# ===================================================================
# THE WHOLE BALANCED PLUG, AS A LATHE PROFILE
# ===================================================================
#
# Franz, 2026-12-08: "It is literally just 3 cylinders with the bottom
# one being chamfered on its bottom edge. Then the stem is just a
# cylinder." That is the right read: a valve plug is a SOLID OF
# REVOLUTION, so the whole part is one half-profile spun about the stem
# axis. No modeller needed, and a generator rather than a mesh file.
#
# The seating end is `plug_seat_profile`'s cone -- same numbers, so the
# two cannot disagree. Everything above it is the traced ED NPS 8
# balanced plug from `ed-nps8-trim.json`, read off its own extents:
#
#   skirt outer    r 4.022      trace, plug ring0
#   skirt bore     r 3.334      trace, plug ring0 inner
#   body top       y 5.442      trace, plug crown
#   crown underside y 3.493     trace, plug ring1 lower edge
#   seal groove    r 3.50..4.01, y 4.69..5.21   trace, plugSeal
#   stem           dia 1.008    measured off Fig 20B; published 1.000
#
# The equalising passages through the crown are what make it a BALANCED
# plug, and they are visible in Franz's own photograph. They are not a
# surface of revolution, so they are drawn as separate bores rather
# than folded into the profile.

PLUG_ED_NPS8 = {
    # THE SKIRT OUTER AND THE CONE'S OUTER END ARE NOW THE SAME NUMBER.
    # This used to read "the skirt outer is the cone's own outer end,
    # NOT the trace's 4.022", because the cone was built outward from a
    # chosen chamfer height and landed at 4.045 -- 0.069 in proud of the
    # traced wall. That was the chosen height talking. The cone is now
    # run BETWEEN the traced radii (SEAT_ED_NPS8), so its outer end IS
    # 4.022 and there is nothing left to reconcile.
    "skirtOuterIn": None,       # derived; see balanced_plug_profile
    "skirtBoreIn": 3.334,       # trace
    "bodyTopIn": 5.442,         # trace
    "crownUnderIn": 3.493,      # trace
    "grooveOuterIn": 4.010,     # trace, plugSeal outer
    "grooveInnerIn": 3.500,     # trace, plugSeal inner
    # LOWERED 1/8 IN FROM THE TRACE, and that is a drawing decision
    # rather than a measurement. The trace puts the seal at 4.690-5.210,
    # which leaves only 0.232 in of land above it on an 8.18 in plug --
    # Franz, 2026-12-09: "it just looks like it's a very thin part above
    # it ... that whole seal area can be lowered ... like 1/8 of an
    # inch". Dropping both edges by 0.125 keeps the groove's own height
    # exactly and takes the land above to 0.357 in.
    "grooveBotIn": 4.565,       # trace 4.690, lowered 0.125
    "grooveTopIn": 5.085,       # trace 5.210, lowered 0.125
    "grooveLoweredIn": 0.125,
    "stemDiaIn": 1.008,         # measured; published 1.000
    "stemTopIn": 9.400,         # how much stem the view shows
    "passageCount": 6,          # drawn; the figure shows passages, not a count
    "passageDiaIn": 0.62,       # drawn, not published
    "passageCircleIn": 2.30,    # drawn, not published
}


def balanced_plug_profile(d=None, p=None):
    """The whole plug as a half-profile, [(r, y)] in INCHES.

    Ordered from the axis at the top, out over the crown, down the
    skirt through the seal groove, across the seating cone, in along
    the bottom face and back up the bore to the axis -- a closed
    section that a lathe can revolve directly.

    The seating cone is `_cone_ends`, so this part and
    `plug_seat_profile` cannot drift apart.
    """
    d = d or SEAT_ED_NPS8
    p = p or PLUG_ED_NPS8
    (cone_in, cone_out) = _cone_ends(d)
    rs = p["stemDiaIn"] / 2.0
    ro = p["skirtOuterIn"] or cone_out[0]
    rb = p["skirtBoreIn"]

    return [
        (0.0, p["stemTopIn"]),
        (rs, p["stemTopIn"]),
        (rs, p["bodyTopIn"]),
        (ro, p["bodyTopIn"]),
        (ro, p["grooveTopIn"]),
        (p["grooveInnerIn"], p["grooveTopIn"]),
        (p["grooveInnerIn"], p["grooveBotIn"]),
        (ro, p["grooveBotIn"]),
        (ro, cone_out[1]),
        (cone_out[0], cone_out[1]),
        (cone_in[0], cone_in[1]),
        (rb, cone_in[1]),
        (rb, p["crownUnderIn"]),
        (0.0, p["crownUnderIn"]),
    ]


def plug_seal_ring_profile(d=None, p=None, clear=0.012):
    """The C-seal that sits in the plug's groove, as [(r, y)] in INCHES.

    DRAWN TO FRANZ'S DESCRIPTION, 2026-12-09: "The seal ring is a C
    shape." Same provenance as the unbalanced plug's capital I -- he is
    the subject-matter source and it is said here rather than implied.
    No figure we hold sections this part: D100390X012 names the C-seal
    and its retainer and draws neither in section.

    It exists so the seal can be taken AWAY and the sealing surface
    under it shown -- which is the thing lesson 3 actually inspects.

    The mouth of the C faces INWARD, toward the groove floor, so the
    back of it is the face that rides the cage bore.
    """
    d = d or SEAT_ED_NPS8
    p = p or PLUG_ED_NPS8
    ro = _cone_ends(d)[1][0] - clear      # just inside the plug OD
    ri = p["grooveInnerIn"] + clear       # just off the groove floor
    yt = p["grooveTopIn"] - clear
    yb = p["grooveBotIn"] + clear
    t = (yt - yb) * 0.28                  # lip thickness, drawn
    w = (ro - ri) * 0.42                  # how deep the mouth cuts in
    return [
        (ri, yt), (ro, yt), (ro, yb), (ri, yb),
        (ri, yb + t), (ro - w, yb + t), (ro - w, yt - t), (ri, yt - t),
        (ri, yt),
    ]


def plug_passages(p=None):
    """The equalising passages, as (count, bore radius, circle radius,
    top y, bottom y) -- the holes a BALANCED plug has through its crown.

    Not a surface of revolution, so they are the one feature of this
    part that is not in the profile. Their number and size are DRAWN:
    the figure shows passages, it does not dimension them.
    """
    p = p or PLUG_ED_NPS8
    return {
        "count": p["passageCount"],
        "boreR": p["passageDiaIn"] / 2.0,
        "circleR": p["passageCircleIn"] / 2.0,
        "topY": p["bodyTopIn"],
        "botY": p["crownUnderIn"],
    }


# ===================================================================
# THE UNBALANCED PLUG
# ===================================================================
#
# Sourced from a DRAFTED SECTION, not a rendered one: Fisher ES valve
# instruction manual D100397X012, Figure 14, "NPS 8 Fisher ES Valve
# with Optional Drain Plug", drawing 40A3288-C. Read off that figure:
#
#   the plug is SOLID            no bore, no equalising passages --
#                                  which is the whole of what makes it
#                                  unbalanced
#   NO seal ring groove          nothing at the outside diameter; the
#                                  only sealing surface is the tip
#   bottom edge CHAMFERED        the same cone form the ED detail gives
#   stem PINNED into the plug    a cross-drilled hole, visible in the
#                                  figure and in Franz's photograph
#
# PROPORTION, CHECKED. The ES figure's plug measures 174 px tall
# against 286 px across: 0.61. The ED NPS 8 balanced plug is 5.09 in
# against 8.18: 0.62. The two constructions are the same envelope, so
# drawing them at one size is not a liberty -- and it is the only way a
# learner sees that the DIFFERENCE is the bore and the groove rather
# than the size.
#
# THE CHAMFER ANGLE IS STILL THE ED's 20 DEGREES. The ES figure draws a
# chamfer there, but it is about 26 px of a 2040 px page and a fit
# across it wandered between 24 and 40 degrees with 7 px of residual --
# too short to measure. It does not contradict 20; it cannot refine it.
# So the sourced number stays the one Franz accepted, and this is said
# rather than quietly averaged.
#
# NOT TRANSCRIBED: the ES NPS 8's own port, travel and stem. The
# envelope here is the ED's, declared, so the two plugs can be compared.

# THE SHAPE IS A CAPITAL I, measured off Franz's own photograph.
#
# The first cut had a narrow boss sitting on top of a full-width body --
# a T. Franz, 2026-12-09: "it's got a bottom cylinder that's the full
# width of the plug. It's got a top cylinder that's the full width of
# the plug. And then ... in between those two cylinders, is a narrower
# cylinder that's wider than the stem, but not as wide as the full
# cylinder ... kind of like capital I shape ... even though the top and
# bottom cylinders or serifs of the I are not the same height."
#
# `Unbalance Plug.png`'s alpha silhouette says the same thing, measured
# row by row -- half-width 7.5 px for the stem, 47.5 for both lands and
# about 29.5 for the waist between them. So:
#
#   waist radius / full radius  =  29.5 / 47.5  =  0.621
#
# THE RADIUS RATIO IS A REAL MEASUREMENT; the band HEIGHTS are not. It
# is a photograph taken at an angle, so vertical extents are
# foreshortened and its head is proportionally much taller than an NPS
# 8's anyway. The heights below split the ED envelope in the order and
# the rough proportion the photograph shows, and are declared as drawn.

UNBAL_PLUG_ED_NPS8 = {
    "plugTopIn": 5.442,         # the ED envelope, declared
    "stemDiaIn": 1.008,         # measured off ED Fig 20B; published 1.000
    "stemTopIn": 9.400,         # how much stem the view shows
    "waistRatio": 0.621,        # MEASURED off the photograph's silhouette
    # The photograph's own split of its head: top band 26 px, waist 31,
    # bottom land 41 of 98 -- 27 / 32 / 42 per cent. The first cut used
    # 30 / 25 / 45 and the waist came out too short to read.
    "bottomLandFrac": 0.42,     # of the head above the chamfer
    "waistFrac": 0.32,
    "pinDiaIn": 0.50,           # drawn; the figure shows a pin, undimensioned
    "pinFrac": 0.50,            # up the waist -- drawn
}


def unbalanced_plug_profile(d=None, p=None):
    """The unbalanced plug as a half-profile, [(r, y)] in INCHES.

    SOLID. The profile closes on the axis at the bottom rather than
    turning back up a bore, and that single difference is what the
    lesson is about: no bore, no passages, no seal ring, one sealing
    surface.
    """
    d = d or SEAT_ED_NPS8
    p = p or UNBAL_PLUG_ED_NPS8
    (cone_in, cone_out) = _cone_ends(d)
    rs = p["stemDiaIn"] / 2.0
    ro = cone_out[0]
    rw = ro * p["waistRatio"]

    top = p["plugTopIn"]
    base = cone_out[1]                       # the top of the chamfer
    head = top - base
    land_b = base + head * p["bottomLandFrac"]
    waist_t = land_b + head * p["waistFrac"]

    return [
        (0.0, p["stemTopIn"]),
        (rs, p["stemTopIn"]),
        (rs, top),
        (ro, top),              # top land, full width
        (ro, waist_t),
        (rw, waist_t),          # step in to the waist
        (rw, land_b),
        (ro, land_b),           # step back out
        (ro, base),             # bottom land, full width
        (cone_out[0], cone_out[1]),
        (cone_in[0], cone_in[1]),
        (0.0, cone_in[1]),
    ]


def plug_pin(p=None):
    """The cross-drilled pin that fixes the stem to the plug.

    Worth drawing: it is the thing the manual's stem CAUTION is about.
    Replacing a stem means drilling a NEW pin hole, and that drilling
    weakens it -- which is why a used plug may be reused with a new
    stem and never the other way round.
    """
    p = p or UNBAL_PLUG_ED_NPS8
    d = SEAT_ED_NPS8
    ro = _cone_ends(d)[1][0]
    base = _cone_ends(d)[1][1]
    head = p["plugTopIn"] - base
    land_b = base + head * p["bottomLandFrac"]
    waist = head * p["waistFrac"]
    # ONE SIDE, AND IT ENDS IN THE METAL. This used to return a half
    # length of `waist radius + 0.10`, and the mesh is a cylinder
    # centred on the axis -- so the pin ran right through the plug and
    # stood 0.10 in proud on BOTH faces. Franz, 2026-12-09: "The black
    # cylinder in the unbalanced plug should just be on one side and
    # should not stick out of the plug surface like it is now."
    #
    # `outR` is where the pin ENDS, a hair inside the waist so it does
    # not z-fight the surface it sits in, and `lenR` is now its full
    # length rather than a half length.
    # ENDING 0.004 IN INSIDE THE METAL BURIED IT. The waist is a
    # cylinder of radius `rw`, so a flat end face set BELOW that radius
    # is occluded by the surface it is supposed to sit in -- and
    # because the face is flat and the surface is curved, it came back
    # as a clipped arc rather than a circle. Franz, 2026-12-09: "The
    # cylinder hole on the side of the unbalanced plug is not a full
    # circle anymore."
    #
    # The sagitta of the pin's own circle across the waist is
    # r^2 / 2R, about 0.012 in here. Standing the end face that far
    # proud puts the WHOLE circle at or outside the surface, so it
    # reads as a full disc, and 0.012 in on a plug 8 in across is not
    # a protrusion anyone can see.
    rw = ro * p["waistRatio"]
    pr = p["pinDiaIn"] / 2.0
    proud = pr * pr / (2.0 * rw)
    return {"r": pr,
            "y": land_b + waist * p["pinFrac"],
            "outR": rw + proud,
            "lenR": rw}


# ===================================================================
# THE RADIUS TIP
# ===================================================================
#
# ET IM D100398X012 Table 2 note 2 is the whole of what is sourced:
# Class V shutoff requires a spring-loaded seal ring, a RADIUSED-SEAT
# plug and a wide-bevel seat ring, together. The note says the form
# exists and says nothing about its radius.
#
# So this is the standard tip's own chamfer with the straight face
# replaced by a convex arc through the SAME two endpoints. Everything
# else -- the plug's outside diameter, the height of the seating
# region, the skirt above it -- is unchanged, which is the point: the
# lesson is that the two are told apart by the SHAPE of the seating
# surface, and holding the rest identical is what makes that visible.
#
# The crown stands `crownIn` proud of the chamfer's midpoint, so the
# contact circle sits on the crown rather than on a flat band. That
# number is DRAWN. Nothing we hold dimensions it.

RADIUS_TIP_IN = 0.020          # crown height above the straight chamfer
RADIUS_TIP_PTS = 9             # points along the arc


def radius_tip_arc(d=None, crown=None, n=None):
    """The radius tip's seating surface, as [(r, y)] in INCHES.

    A circular arc through the standard chamfer's two endpoints,
    bulging outward by `crown` at its middle. Returned inner-end first,
    the same order `_cone_ends` gives, so a profile can splice it in
    where the straight chamfer was.
    """
    d = d or SEAT_ED_NPS8
    crown = RADIUS_TIP_IN if crown is None else crown
    n = RADIUS_TIP_PTS if n is None else n
    lo, hi = _cone_ends(d)

    # chord and its outward normal
    dr, dy = hi[0] - lo[0], hi[1] - lo[1]
    L = math.hypot(dr, dy)
    nr, ny = dy / L, -dr / L            # points outward, away from the axis
    if nr < 0:
        nr, ny = -nr, -ny

    out = []
    for i in range(n):
        t = i / float(n - 1)
        # a parabola through the endpoints is within a hair of a
        # circular arc at this sagitta, and has no centre to solve for
        bulge = crown * 4.0 * t * (1.0 - t)
        out.append((lo[0] + dr * t + nr * bulge,
                    lo[1] + dy * t + ny * bulge))
    return out


def radius_plug_profile(d=None, p=None):
    """The balanced plug with a radius tip instead of a chamfer."""
    d = d or SEAT_ED_NPS8
    base = balanced_plug_profile(d, p)
    lo, hi = _cone_ends(d)

    def same(a, b):
        return abs(a[0] - b[0]) < 1e-9 and abs(a[1] - b[1]) < 1e-9

    for i in range(len(base) - 1):
        if same(base[i], hi) and same(base[i + 1], lo):
            arc = list(reversed(radius_tip_arc(d)))   # outer end first
            return base[:i] + arc + base[i + 2:]
        if same(base[i], lo) and same(base[i + 1], hi):
            return base[:i] + radius_tip_arc(d) + base[i + 2:]
    raise SystemExit("partlib: the chamfer is not an adjacent pair in the "
                     "balanced plug profile")
