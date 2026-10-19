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
