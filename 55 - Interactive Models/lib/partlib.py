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
