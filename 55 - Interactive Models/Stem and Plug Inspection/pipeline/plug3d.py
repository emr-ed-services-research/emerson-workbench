# -*- coding: utf-8 -*-
"""Build the plug inspection tour, in 3D.

    python pipeline/plug3d.py

Writes `plug-3d.html`. Off the Drafting Sheet and it says so.

WHAT THIS IS FOR, Franz 2026-12-08:

    "I am less concerned about leakage now, but about using the 3d
     animation to show the chamfered tip, the stem, and the seal ring
     area. Then I want to see an unbalanced plug."

Those three surfaces are not an arbitrary tour -- they are the
inspection, and they are already in his own lesson 1 narration. A
balanced plug has two leak paths and a stem to check; an unbalanced
plug has one leak path and the same stem. Switching between the two
parts is what makes that difference visible rather than asserted,
because on the unbalanced plug the seal ring area simply is not there.

TWO PARTS, BOTH FROM DRAFTED SECTIONS:

  balanced     the traced ED NPS 8 (D100390X012 Fig 20B) for the body,
               with the seating cone from Figure 11's detail
  unbalanced   Fisher ES D100397X012 Figure 14, drawing 40A3288-C --
               solid, no bore, no passages, no seal ring groove, stem
               pinned through a cross-drilled hole

BOTH ARE DRAWN AT ONE ENVELOPE, deliberately. The ES figure's plug
measures 0.61 tall-to-wide and the ED's is 0.62, so they are the same
proportion anyway -- and holding them to one size is the only way a
learner sees that the difference is the BORE and the GROOVE rather than
the size of the part.

A LATHE PRIMITIVE IS STILL NOT USED. A gouge occupies a few degrees of
one circumference and a surface of revolution cannot have one, so the
revolve is done by hand and only the seating cone's vertices are cut,
and only inside the gouge's angular window.

THREE.JS IS VENDORED AND INLINED. It was written against a CDN first,
as a deliberate exception to this folder's self-contained rule, and the
exception lasted about five minutes: a headless render came back with
"three.js did not load" and an empty stage on a machine that had loaded
it minutes earlier. See lib/vendor/README.md.
"""

from __future__ import annotations

import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
MODELS = os.path.dirname(ROOT)
sys.path.insert(0, os.path.join(MODELS, "lib"))
import partlib                                         # noqa: E402

NL = chr(10)
OUT = os.path.join(ROOT, "plug-3d.html")
TOKEN = "/*VENDORED_THREE_JS_HERE*/"
D = partlib.SEAT_ED_NPS8


def dedupe(profile):
    """Drop repeated points -- correct in a profile, degenerate in a
    revolve."""
    out = []
    for pt in profile:
        if not out or abs(pt[0] - out[-1][0]) > 1e-9 \
                or abs(pt[1] - out[-1][1]) > 1e-9:
            out.append(pt)
    return out


def split_cone(profile, cone_out, cone_in):
    """Give the seating cone its OWN top point, and return (profile, idx).

    THE BUG THIS FIXES. The cone's upper end is the same coordinate as
    the bottom of the skirt, so it is ONE point in the profile. Cutting
    it to make a gouge therefore pulled the skirt in with it: the whole
    wall above the chamfer tapered inward at the notch and the defect
    read as a dent in the entire plug. Franz, 2026-12-09: "You make the
    gouge a dent in the entire plug. Can you make it so that it is just
    the chamfer?"

    Duplicating that coordinate splits the two: the skirt keeps the
    first copy and stays put, the chamfer gets the second and is the
    only thing the cut moves. The duplicate pair revolves into a
    zero-height band, which costs nothing and bounds the gouge to the
    face it is actually in.
    """
    # EITHER ORDER. The plug walks the cone outer-to-inner (down the
    # skirt and in across the tip); the seat ring walks it the other way
    # (up the bore and out across the face). Duplicating the FIRST of the
    # pair is right in both cases -- it is the end shared with whatever
    # came before, which is the part that must not move.
    def same(p, q):
        return abs(p[0] - q[0]) < 1e-9 and abs(p[1] - q[1]) < 1e-9

    top = None
    for i in range(len(profile) - 1):
        a, b = profile[i], profile[i + 1]
        if (same(a, cone_out) and same(b, cone_in)) or            (same(a, cone_in) and same(b, cone_out)):
            top = i
            break
    if top is None:
        raise SystemExit("build: the cone is not an adjacent pair")
    out = profile[:top] + [profile[top]] + profile[top:]
    return out, [top + 1, top + 2]


def subdivide(profile, a, b, n):
    """Insert n-1 points between the two profile points at `a` and `b`.

    A scratch that is one straight channel of constant depth reads as a
    machined groove, not as damage. Depth and direction have to wander
    ALONG the surface, and they can only do that if the surface has
    points along it to vary. The sub-points are collinear, so the hard
    edges the revolve creates between them are invisible until a defect
    actually moves one.
    """
    ia, ib = find(profile, a[0], a[1]), find(profile, b[0], b[1])
    if abs(ia - ib) != 1:
        raise SystemExit("build: %r and %r are not adjacent" % (a, b))
    lo, hi = min(ia, ib), max(ia, ib)
    p0, p1 = profile[lo], profile[hi]
    mid = [(p0[0] + (p1[0] - p0[0]) * k / float(n),
            p0[1] + (p1[1] - p0[1]) * k / float(n)) for k in range(1, n)]
    return profile[:lo + 1] + mid + profile[hi:], list(
        range(lo, lo + n + 1))


def find(profile, r, y):
    """A profile point's index, BY COORDINATE.

    Regions are named by where they are, never by a hand-counted index
    that would rot the moment the profile gains a feature.
    """
    for i, (pr, py) in enumerate(profile):
        if abs(pr - r) < 1e-6 and abs(py - y) < 1e-6:
            return i
    raise SystemExit("build: no profile point at (%.4f, %.4f)" % (r, y))


def scene_data(quiet=False):
    """The model, its regions and its declaration.

    Shared: the standalone proof and the microlearning both
    build from this, so the two cannot describe different
    parts.
    """
    def say(*a):
        if not quiet:
            print(*a)

    cone_in, cone_out = partlib._cone_ends(D)
    bal = dedupe(partlib.balanced_plug_profile(D))
    unb = dedupe(partlib.unbalanced_plug_profile(D))
    seat = dedupe(partlib.seat_ring_profile(D))
    PB, PU = partlib.PLUG_ED_NPS8, partlib.UNBAL_PLUG_ED_NPS8
    rs = PB["stemDiaIn"] / 2.0

    # The two surfaces that get scratched are subdivided so the damage
    # can vary along them rather than running as one straight channel.
    # 48, NOT 12. A scratch is drawn as one angular window per profile
    # point, so the band's point spacing IS the resolution of the mark:
    # at 12 the packing stretch got six points, 0.33 in apart, and a
    # slanted scratch came out as a two-step staircase that read as a
    # straight vertical bar. At 48 the spacing is 0.07 in and the slant
    # resolves. Measured 2026-12-09, against Franz's "less linear or
    # geometric, more jagged".
    STEM_BAND_N = 48

    def stem_band(profile, p, top_key, bot):
        """The stretch of stem that passes through the packing."""
        prof, idx = subdivide(profile, (rs, p[top_key]), (rs, bot),
                              STEM_BAND_N)
        # the packing sits low on the stem, not at the top of the view --
        # the same 5/12..11/12 of the run as before, at the new density
        lo = STEM_BAND_N * 5 // 12
        hi = STEM_BAND_N * 11 // 12
        return prof, idx[lo:hi]

    bal, bal_stem = stem_band(bal, PB, "stemTopIn", PB["bodyTopIn"])
    unb, unb_stem = stem_band(unb, PU, "stemTopIn", PU["plugTopIn"])
    say("  ok    stem scratch band: %d points balanced, %d unbalanced"
          % (len(bal_stem), len(unb_stem)))

    # GROOVE SECOND, and that order is load-bearing. The stem runs
    # earlier in the profile, so subdividing it shifts every index after
    # it. Taking the groove's indices first left them pointing eleven
    # places short -- into the stem -- and the groove's scratches were
    # being cut into the stem instead. Subdividing a LATER stretch
    # cannot disturb an earlier one, so stem then groove is safe in a
    # way that groove then stem is not.
    # 44, NOT 8. A scratch is one angular window per profile point, so
    # the floor's point spacing IS the resolution of the damage: at 8
    # the marks came out blocky. Franz, 2026-12-09: "The scratched seal
    # area look too low resolution, they are good shapes and locations
    # for scratches, but look low res."
    bal, groove_idx = subdivide(
        bal, (PB["grooveInnerIn"], PB["grooveTopIn"]),
        (PB["grooveInnerIn"], PB["grooveBotIn"]), 44)
    say("  ok    groove floor subdivided to %d points at r %.3f"
          % (len(groove_idx), PB["grooveInnerIn"]))


    # SPLIT THE CONE LAST. Subdividing returns new lists and inserts
    # points ahead of the cone, so any index taken before this point is
    # stale -- which is exactly how the first attempt failed. Named
    # lookups, not identity: a profile that is rebuilt is a different
    # object with the same meaning.
    s_lo, s_hi = partlib._seat_cone_ends(D)
    bal, bal_cone = split_cone(bal, cone_out, cone_in)
    unb, unb_cone = split_cone(unb, cone_out, cone_in)
    seat, seat_cone = split_cone(seat, s_hi, s_lo)
    # THE RADIUS TIP IS AN ARC, not an adjacent pair, so it is not
    # split. Its seating region is the run of arc points between the
    # chamfer's own two endpoints.
    CONE = {"bal": bal_cone, "unb": unb_cone, "seat": seat_cone}

    def cone_idx(which):
        return CONE[which]

    # ---- the three surfaces the inspection looks at ----------------
    #
    # Each is a RANGE of the profile, found by coordinate, so the
    # highlight IS the geometry rather than a stripe painted near it.
    bal_regions = [
        {"key": "tip", "label": "The chamfered tip",
         "from": cone_idx("bal")[0], "to": cone_idx("bal")[1],
         "cam": {"yaw": 0.55, "pitch": -0.21, "dist": 15.5, "ty": 1.6},
         "text": "The one surface every plug has. A properly operating "
                 "plug depends on this precisely machined chamfer to make "
                 "contact with the seat and meet its specified leakage "
                 "classification. Small gouges let jets of process "
                 "through, and those cut the plug, the seat and the "
                 "interior of the valve body."},
        # THE WHOLE C, NOT ONE SEGMENT OF ITS FLOOR. This read
        # groove_idx[0]..groove_idx[1] -- the first TWO points of the
        # subdivided floor, so the highlight was a narrow band at the
        # top of the inner surface and nothing else. Franz, 2026-12-09:
        # "The seal ring is a C shape, the only highlight I see is a
        # small band at the top of the inner surface." One index either
        # side of the floor picks up the groove's top and bottom faces
        # as well, which is the C.
        {"key": "seal", "label": "The seal ring area",
         "from": groove_idx[0] - 1, "to": groove_idx[-1] + 1,
         "cam": {"yaw": 0.55, "pitch": -0.17, "dist": 11.0, "ty": 4.86},
         "text": "The second leak path, and the one only a balanced plug "
                 "has. The seal rides here, against the cage bore. In "
                 "addition to the chamfered mating surface, this area "
                 "requires additional inspection for gouges and damage."},
        {"key": "stem", "label": "The stem",
         "from": find(bal, rs, PB["stemTopIn"]),
         "to": find(bal, rs, PB["bodyTopIn"]),
         "cam": {"yaw": 0.55, "pitch": 0.05, "dist": 15.0, "ty": 7.2},
         "text": "Inspect the stem for damage, especially the areas that "
                 "pass through the packing. Even small gouges can tear "
                 "PTFE or graphite packing, reducing the packing's seal "
                 "and allowing process to escape from the valve body."},
    ]
    unb_regions = [
        {"key": "tip", "label": "The chamfered tip",
         "from": cone_idx("unb")[0], "to": cone_idx("unb")[1],
         "cam": {"yaw": 0.55, "pitch": -0.21, "dist": 15.5, "ty": 1.6},
         "text": "An unbalanced plug has a single leak path, between its "
                 "chamfered tip and the seat. Everything the valve shuts "
                 "off to is this one band of contact."},
        {"key": "seal", "label": "No seal ring area",
         "from": None, "to": None,
         "cam": {"yaw": 0.55, "pitch": 0.10, "dist": 13.0, "ty": 4.60},
         "text": "There is nothing here to inspect. An unbalanced plug "
                 "carries no seal at its outside diameter and no "
                 "passages through its head — it is solid. That absence "
                 "is the whole difference between the two plugs, and it "
                 "is why the type has to be identified before the "
                 "inspection starts."},
        {"key": "stem", "label": "The stem",
         "from": find(unb, rs, PU["stemTopIn"]),
         "to": find(unb, rs, PU["plugTopIn"]),
         "cam": {"yaw": 0.55, "pitch": 0.05, "dist": 15.0, "ty": 7.2},
         "text": "The same inspection, and the same consequence. Note the "
                 "cross-drilled pin that fixes the stem to the plug: "
                 "replacing a stem means drilling a NEW pin hole, and "
                 "that drilling weakens it. A used valve plug may be "
                 "reused with a new valve stem, never the other way "
                 "round."},
    ]
    bal_regions.append(
        {"key": "scratch", "label": "Scratched by the screwdriver",
         "from": groove_idx[0] - 1, "to": groove_idx[-1] + 1,
         "cam": {"yaw": 0.30, "pitch": -0.17, "dist": 10.0, "ty": 4.86},
         "text": "The damage most likely to be on this surface is "
                 "damage you did yourself, getting the old seal off. The "
                 "manual's own words: “Use an appropriate tool such "
                 "as a flat-blade screwdriver to pry the C-seal plug "
                 "seal off the plug. Use caution to avoid scratches or "
                 "other damage to the sealing surfaces where the C-seal "
                 "plug seal makes contact with the valve plug.” "
                 "Which is why the next step is to inspect it."})
    unb_regions.append(
        {"key": "scratch", "label": "No seal ring area",
         "from": None, "to": None,
         "cam": {"yaw": 0.55, "pitch": 0.10, "dist": 13.0, "ty": 4.60},
         "text": "Nothing to pry off, so nothing to scratch. An "
                 "unbalanced plug has no seal at its outside diameter."})

    lap_text = (
        "The two cones are at different angles, so they meet on a "
        "CIRCLE, not across a face: the middle of the plug's chamfer "
        "lands on the seat ring's bore corner. Lapping works the two "
        "surfaces against each other until that circle opens into a "
        "band — and the band is the lap line. A solid even line "
        "all the way round is the target, and it is also the test. "
        "D100390X012: a good quality lapping compound of 280 to "
        "600-grit, applied to the bottom of the valve plug, and the "
        "plug rotated alternately in each direction. Deep nicks should "
        "be machined out rather than ground out.")
    for regions in (bal_regions, unb_regions):
        regions.append(
            {"key": "lap", "label": "The lap line",
             "from": None, "to": None,
             "cam": {"yaw": 0.55, "pitch": -0.26, "dist": 17.5, "ty": 1.7},
             "text": lap_text})

    def regions_for(profile, which):
        """The same four regions, found by coordinate on this profile."""
        out = []
        for r in bal_regions:
            q = dict(r)
            if r["key"] == "tip":
                q["from"], q["to"] = cone_idx(which)[0], cone_idx(which)[-1]
            elif r["from"] is not None:
                lo = find(profile, bal[r["from"]][0], bal[r["from"]][1])
                hi = find(profile, bal[r["to"]][0], bal[r["to"]][1])
                q["from"], q["to"] = lo, hi
            out.append(q)
        return out

    for r in bal_regions + unb_regions:
        say("  ok    %-11s %-22s profile %s..%s"
              % (r["key"], r["label"], r["from"], r["to"]))

    data = {
        "plugs": {
            "balanced": {
                "profile": [[round(a, 5), round(b, 5)] for a, b in bal],
                "coneIdx": cone_idx("bal"), "regions": bal_regions,
                "passages": partlib.plug_passages(PB), "pin": None,
                "grooveIdx": groove_idx,
                "stemIdx": bal_stem,
                "name": "Balanced",
                "note": "Traced ED NPS 8 · D100390X012 Fig 20B"},
            "unbalanced": {
                "profile": [[round(a, 5), round(b, 5)] for a, b in unb],
                "coneIdx": cone_idx("unb"), "regions": unb_regions,
                "passages": None, "pin": partlib.plug_pin(PU),
                "grooveIdx": None,
                "stemIdx": unb_stem,
                "name": "Unbalanced",
                "note": "Fisher ES · D100397X012 Fig 14 · dwg 40A3288-C"},
            # THE RADIUS TIP IS GONE FROM THIS MICRO. Franz,
            # 2026-12-09: "The radius plug is just wrong. Remove it
            # from this micro completely. We will cover stem and plug
            # inspection from the balanced and unbalanced plug
            # examples." Lesson 2 existed only to compare the two
            # seating forms and went with it.
            #
            # partlib still carries radius_plug_profile() and
            # radius_tip_arc(); no consumer calls them today.
        },
        "sealRing": [[round(a, 5), round(b, 5)]
                     for a, b in partlib.plug_seal_ring_profile(D, PB)],
        "contact": [round(v, 6) for v in partlib.seat_contact(D)],
        "lapWidthIn": 0.05,
        "lapBand": [[round(a, 6), round(b, 6)] for a, b in
                    partlib.seat_contact_band(D, 0.0, 0.05)],
        "seat": [[round(a, 5), round(b, 5)] for a, b in seat],
        "seatConeIdx": cone_idx("seat"),
        "d": D,
        "declaration": [{"kind": k, "text": t}
                        for k, t in partlib.seat_declaration(D)]
        + [{"kind": "sourced",
            "text": "The unbalanced plug is solid, with no bore, no "
                    "equalising passages and no seal ring groove. Fisher "
                    "ES instruction manual D100397X012 Figure 14, drawing "
                    "40A3288-C."},
           {"kind": "as drawn",
            "text": "Both plugs are drawn at one envelope so the "
                    "construction is the only visible difference. The ES "
                    "figure's plug is 0.61 tall-to-wide and the ED's is "
                    "0.62, so they are the same proportion; the ES NPS "
                    "8's own port, travel and stem are not transcribed."},
           {"kind": "as drawn",
            "text": "The ES figure draws a chamfer too, but it spans "
                    "about 26 px of a 2040 px page and a fit across it "
                    "wandered between 24 and 40 degrees. It does not "
                    "contradict 20 degrees; it cannot refine it."},
           {"kind": "sourced",
            "text": "The seal is pried off with a flat-blade screwdriver "
                    "and the manual cautions against scratching the "
                    "sealing surface while doing it. D100390X012, Valve "
                    "Plug Maintenance step 7."},
           {"kind": "sourced",
            "text": "The lap line is a circumferential ring around the "
                    "plug's conical seating chamfer, and an axial "
                    "section of a ring is not a V. Recorded with the "
                    "deck crop lap-line-on-plug.png, from the real "
                    "part."},
           {"kind": "not published",
            "text": "The lapped band is drawn 0.05 in wide. Nothing we "
                    "hold dimensions a lap line; what is sourced is "
                    "that it is a ring on the chamfer, and that a solid "
                    "even one all the way round is the target."},
           {"kind": "not published",
            "text": "The scratches are five marks of a few hundredths of "
                    "an inch, drawn. The manual warns about this damage "
                    "and tells you to inspect for it; it does not say "
                    "how deep or how many."},
           {"kind": "not published",
            "text": "The equalising passages, the stem boss and the pin "
                    "are drawn. The figures show all three; they "
                    "dimension none of them."}],
    }

    return data


def main():
    print("Plug inspection tour -- build")
    data = scene_data()

    three = os.path.join(MODELS, "lib", "vendor", "three.r128.min.js")
    if not os.path.exists(three):
        raise SystemExit("build: no " + three
                         + " -- three.js is vendored, see lib/vendor/README.md")
    lib = io.open(three, encoding="utf-8").read()
    if TOKEN in lib:
        raise SystemExit("build: the vendored library contains the token")
    print("  ok    three.js r128 inlined, %.0f KB" % (len(lib) / 1024.0))

    page = TEMPLATE
    for token, value in (("__DATA__", json.dumps(data, indent=1)),
                         (TOKEN, lib)):
        if token not in page:
            raise SystemExit("build: template has no " + token)
        page = page.replace(token, value)
    for leftover in ("__DATA__", TOKEN):
        if leftover in page:
            raise SystemExit("build: " + leftover + " never substituted")

    io.open(OUT, "w", encoding="utf-8", newline=NL).write(page)
    print("  ok    wrote %s (%.0f KB)"
          % (os.path.basename(OUT), os.path.getsize(OUT) / 1024.0))

    body = io.open(OUT, encoding="utf-8").read()
    for x in data["declaration"]:
        if x["text"][:40] not in body:
            raise SystemExit("build: declaration missing: " + x["text"][:40])
    print("  ok    all %d declaration lines present" % len(data["declaration"]))
    return 0


TEMPLATE = r"""<!doctype html>
<html lang="en" data-theme="dark">
<head>
<!-- drafting-sheet: none -->
<!-- Deliberately off the Drafting Sheet: a proof of the PART. -->
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Plug Inspection</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@500;600;700&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
<script>/*VENDORED_THREE_JS_HERE*/</script>
<style>
:root{
  --bg:#0d1117; --panel:#161b22; --ink:#e6edf3; --sub:#9aa7b4;
  --muted:#6e7b8a; --border:#232c37; --border-strong:#39424e;
  --accent:#4a9eff; --good:#3fb950; --warn:#d29922; --bad:#f85149;
  --display:'Barlow Condensed',system-ui,sans-serif;
  --body:'Inter',system-ui,sans-serif;
}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);
  font-family:var(--body);font-size:15px;line-height:1.55}
.wrap{max-width:1500px;margin:0 auto;padding:26px 22px 60px}
h1{font-family:var(--display);font-weight:700;font-size:30px;margin:0 0 4px}
.lede{color:var(--sub);margin:0 0 18px;max-width:74ch}
.switch{display:flex;gap:9px;margin:0 0 14px}
.switch button{min-width:200px;text-align:left}
.switch button b{display:block;font-size:15px}
.switch button span{display:block;font-size:12px;color:var(--muted)}
#stage{position:relative;background:var(--panel);
  border:1px solid var(--border);border-radius:8px;
  height:60vh;min-height:440px;overflow:hidden}
#stage canvas{display:block;width:100%;height:100%}
#hint{position:absolute;left:14px;top:12px;font-family:var(--display);
  font-size:14px;letter-spacing:.12em;color:var(--muted);pointer-events:none}
#which{position:absolute;right:16px;top:12px;font-family:var(--display);
  font-size:20px;letter-spacing:.1em;color:var(--ink);pointer-events:none}
#prov{position:absolute;right:16px;bottom:12px;font-size:12px;
  color:var(--muted);pointer-events:none}
.bar{display:flex;align-items:center;gap:9px;margin:14px 0 8px;flex-wrap:wrap}
button{background:var(--panel);color:var(--ink);
  border:1px solid var(--border-strong);border-radius:5px;padding:9px 16px;
  font:inherit;font-weight:600;cursor:pointer}
button:hover{border-color:var(--accent);color:var(--accent)}
button.on{border-color:var(--accent);color:var(--accent)}
.caption{background:var(--panel);border:1px solid var(--border);
  border-left:3px solid var(--accent);border-radius:0 5px 5px 0;
  padding:14px 18px;margin:8px 0 22px;min-height:96px;max-width:94ch}
.caption b{display:block;font-size:17px;margin-bottom:4px}
.caption span{color:var(--sub)}
.decl{border-top:1px solid var(--border);padding-top:18px}
.decl h2{font-family:var(--display);font-size:16px;letter-spacing:.14em;
  text-transform:uppercase;color:var(--sub);margin:0 0 12px}
.decl ul{margin:0;padding:0}
.decl li{list-style:none;display:flex;gap:13px;padding:8px 0;
  border-bottom:1px solid var(--border);align-items:baseline}
.tag{flex:0 0 11ch;font-family:var(--display);font-size:12px;
  letter-spacing:.11em;text-transform:uppercase;text-align:right}
.tag.sourced{color:var(--good)}
.tag.asdrawn{color:var(--warn)}
.tag.notpub{color:var(--bad)}
#err{display:none;background:var(--bad);color:#000;padding:12px 16px;
  border-radius:5px;margin:0 0 16px;font-weight:600}
</style>
</head>
<body>
<div class="wrap">
<h1>Plug inspection</h1>
<p class="lede">The three surfaces an inspection looks at, on both plug
types. Drag to turn it, scroll to zoom. <b>Not built into the micro.</b></p>

<div id="err"></div>

<div class="switch">
  <button id="t-balanced" class="on"><b>Balanced</b><span>two leak paths</span></button>
  <button id="t-unbalanced"><b>Unbalanced</b><span>one leak path</span></button>
</div>

<div id="stage">
  <div id="hint">DRAG TO ROTATE &middot; SCROLL TO ZOOM</div>
  <div id="which"></div>
  <div id="prov"></div>
</div>

<div class="bar">
  <button id="b-part" class="on">The part</button>
  <button id="b-tip">Chamfered tip</button>
  <button id="b-seal">Seal ring area</button>
  <button id="b-stem">Stem</button>
  <button id="b-gouge">A gouge in the tip</button>
  <button id="b-scratch">Scratched seal area</button>
  <button id="b-lap">The lap line</button>
  <button id="b-spin">Spin</button>
  <button id="b-finish">Stainless</button>
</div>

<div class="caption" id="cap"></div>

<div class="decl">
  <h2>What is sourced, and what is not</h2>
  <ul id="decl"></ul>
</div>
</div>

<script>
const DATA = __DATA__;
const D_PLUG_ANGLE = DATA.d.plugAngleDeg;

function fail(m){
  const e = document.getElementById('err');
  e.style.display = 'block'; e.textContent = m;
  console.log('PLUG3D ERROR ' + m);
}
if (typeof THREE === 'undefined')
  fail('three.js did not initialise. It is inlined in this page, so this '
     + 'is a script error rather than a network one.');

/* ------------------------------------------------- the revolve ----
   NOT LatheGeometry. A gouge occupies a few degrees of one
   circumference and a surface of revolution cannot have one, so the
   seating cone's ring of vertices is cut back only inside the gouge's
   angular window. Everywhere else the cone is untouched -- which is
   why a gouged plug still seats and still leaks. */
/* 360 segments, not 180: a screwdriver scratch is a couple of degrees
   wide and at 2 degrees per segment it fell between vertices. */
const SEG = 360, GOUGE_DEG = 26;

/* A DEFECT is local in BOTH directions -- a range of profile points and
   a range of angle. One list covers a gouge across the seating cone and
   a handful of scratches down a seal groove; the only difference is how
   wide and how many. */
function wrap(d){
  return Math.abs(((d + Math.PI * 3) % (Math.PI * 2)) - Math.PI);
}

function revolve(profile, defects, rOffset, arc){
  const pos = [], idx = [], n = profile.length;
  /* `arc` revolves only part of the way round -- used to paint a defect
     a different colour from the surface it interrupts. */
  const a0 = arc ? arc[0] : 0, a1 = arc ? arc[1] : Math.PI * 2;
  const SEGS = arc ? 36 : SEG;
  const D = defects || [];

  function touched(j){
    for (let k = 0; k < D.length; k++){
      const q = D[k].pts[j];
      if (q && q.depth > 0) return true;
    }
    return false;
  }

  /* EVERY PROFILE SEGMENT GETS ITS OWN VERTICES, and that is the whole
     point of this loop rather than one shared grid.
     computeVertexNormals averages the normals of every face meeting at
     a vertex -- and a corner in the profile IS one vertex, shared by
     the cylinder wall and the flat face next to it. So every edge came
     out smoothed and the plug's three cylinders looked turned rather
     than machined. Franz, 2026-12-09: "it seems like the top cylinder
     is rounded, and really it should not be rounded."
     Splitting the segments keeps each face's normals to itself: hard
     along the profile, still smooth around the axis, because within a
     segment the ring of vertices is shared. */
  const keep = [];
  for (let j = 0; j < n - 1; j++){
    const same = Math.abs(profile[j][0] - profile[j+1][0]) < 1e-9 &&
                 Math.abs(profile[j][1] - profile[j+1][1]) < 1e-9;
    /* a zero-length pair is the cone split: degenerate until a defect
       pulls the two apart, and then it is the notch's own side wall */
    if (!same || touched(j) || touched(j + 1)) keep.push(j);
  }

  /* A defect carries ITS OWN parameters per profile point, so a scratch
     can wander and change depth along its length. One angle and one
     depth for the whole run drew a straight channel of constant
     section, which reads as a machined groove rather than damage. */
  function radius(j, a){
    let r = profile[j][0];
    if (r > 1e-9) r += (rOffset || 0);
    for (let k = 0; k < D.length; k++){
      const q = D[k].pts[j];
      if (!q || q.depth <= 0) continue;
      const da = wrap(a - q.at);
      if (da < q.half) r -= q.depth * Math.cos(da / q.half * Math.PI / 2);
    }
    return r;
  }

  keep.forEach(function(j){
    for (let s = 0; s <= SEGS; s++){
      const a = a0 + (a1 - a0) * (s / SEGS);
      const ca = Math.cos(a), sa = Math.sin(a);
      const r0 = radius(j, a), r1 = radius(j + 1, a);
      pos.push(ca * r0, profile[j][1], sa * r0);
      pos.push(ca * r1, profile[j + 1][1], sa * r1);
    }
  });
  for (let k = 0; k < keep.length; k++)
    for (let s = 0; s < SEGS; s++){
      const b = (k * (SEGS + 1) + s) * 2;
      idx.push(b, b + 2, b + 1, b + 1, b + 2, b + 3);
    }

  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setIndex(idx);
  g.computeVertexNormals();
  return g;
}

/* ------------------------------------------------------- the scene */
let scene, cam, rend, plugGrp, plugMesh, seatMesh, hiMesh, markGrp, markMat, jetGrp, envTex, lapMesh;
let type = 'balanced', region = 'part', gouge = 0, spin = true;
let scratched = false, stainless = true;
let lapAt = -1, lapW = 0;   /* when the lap beat began, and how wide the band is now */
const stage = document.getElementById('stage');
const JET_N = 14;

function buildScene(){
  scene = new THREE.Scene();
  scene.background = new THREE.Color(0x161b22);
  cam = new THREE.PerspectiveCamera(32, 1, 0.1, 400);
  rend = new THREE.WebGLRenderer({antialias:true});
  rend.outputEncoding = THREE.sRGBEncoding;
  rend.toneMapping = THREE.ACESFilmicToneMapping;
  rend.toneMappingExposure = 0.88;
  stage.appendChild(rend.domElement);

  /* WHY THE METAL READ DARK. A PBR metal has almost no diffuse
     response -- it is nearly all reflection -- so with no environment
     to reflect it renders near-black except where a light happens to
     glint off it. Lights alone cannot fix that; it needs something to
     see. This is a procedural sky: bright overhead, mid at the horizon,
     dark below, built on a canvas so the page stays self-contained. */
  const sky = document.createElement('canvas');
  sky.width = 8; sky.height = 256;
  const sg = sky.getContext('2d');
  const grad = sg.createLinearGradient(0, 0, 0, 256);
  grad.addColorStop(0.00, '#ffffff');
  grad.addColorStop(0.34, '#cfe0f2');
  grad.addColorStop(0.52, '#8fa3b8');
  grad.addColorStop(0.70, '#3c4654');
  grad.addColorStop(1.00, '#10151b');
  sg.fillStyle = grad; sg.fillRect(0, 0, 8, 256);
  envTex = new THREE.CanvasTexture(sky);
  envTex.mapping = THREE.EquirectangularReflectionMapping;
  envTex.encoding = THREE.sRGBEncoding;
  scene.environment = envTex;

  scene.add(new THREE.HemisphereLight(0xcfe3ff, 0x39434f, 0.55));
  const key = new THREE.DirectionalLight(0xffffff, 0.62);
  key.position.set(14, 20, 12); scene.add(key);
  const rim = new THREE.DirectionalLight(0x89b4ff, 0.5);
  rim.position.set(-16, 7, -11); scene.add(rim);
  const fill = new THREE.DirectionalLight(0xbcd2ea, 0.42);
  fill.position.set(2, -14, 9); scene.add(fill);

  seatMesh = new THREE.Mesh(
    revolve(DATA.seat, null, 0),
    new THREE.MeshStandardMaterial({color:0xaab4bf, metalness:0.90,
      roughness:0.36, envMapIntensity:0.7, side:THREE.DoubleSide}));
  scene.add(seatMesh);

  plugGrp = new THREE.Group();
  scene.add(plugGrp);

  /* polygonOffset as well as the radial offset: a highlight sits a
     few hundredths of an inch off a surface it follows exactly, and
     without a depth bias the two z-fight into stripes. */
  hiMesh = new THREE.Mesh(new THREE.BufferGeometry(),
    /* THE 657's BLUE, MEASURED. Rendering the 657 with its cover
     dismissed and counting pixels, #48628a is the largest blue area on
     the page by a wide margin -- 2.33 per cent against 1.38 for the
     next. Two earlier guesses were both too light: #3f87e0, then
     #5878a8 taken from the `--c-upper` token. Counting beat reading
     the stylesheet. */
  new THREE.MeshStandardMaterial({color:0x48628a, emissive:0x16263f,
      metalness:0.2, roughness:0.55, side:THREE.DoubleSide,
      polygonOffset:true, polygonOffsetFactor:-2, polygonOffsetUnits:-2}));
  hiMesh.visible = false;
  scene.add(hiMesh);

  /* DAMAGE, PAINTED. A notch cuts a few per cent of the radius and a
     scratch far less; head-on either is a depth change the eye does not
     catch, and the surface reads as sound. So every defect gets its own
     colour over the band it interrupts. */
  markGrp = new THREE.Group();
  markMat = new THREE.MeshStandardMaterial({color:0xf85149,
    emissive:0x6e1713, metalness:0.2, roughness:0.6,
    side:THREE.DoubleSide,
    polygonOffset:true, polygonOffsetFactor:-4, polygonOffsetUnits:-4});
  scene.add(markGrp);

  /* THE LAP LINE. It starts as the contact circle -- a line, because
     the two cones are at different angles -- and opens into a band as
     lapping works it. Its ends come from partlib (DATA.lapBand), so
     the band lies on the plug's own chamfer rather than near it. */
  lapMesh = new THREE.Mesh(new THREE.BufferGeometry(),
    new THREE.MeshStandardMaterial({color:0x48628a, emissive:0x16263f,
      metalness:0.2, roughness:0.55, side:THREE.DoubleSide,
      polygonOffset:true, polygonOffsetFactor:-3, polygonOffsetUnits:-3}));
  lapMesh.visible = false;
  scene.add(lapMesh);

  /* pooled: looping for minutes should not churn GPU buffers */
  jetGrp = new THREE.Group();
  const jg = new THREE.SphereGeometry(1, 8, 6);
  const jm = new THREE.MeshBasicMaterial({color:0xf85149});
  for (let i = 0; i < JET_N; i++){
    const s = new THREE.Mesh(jg, jm); s.visible = false; jetGrp.add(s);
  }
  scene.add(jetGrp);

  makePlug();
  resize();
}

/* THE SCRATCHES. Deterministic, not random: the same five marks every
   time the page is opened, so what a learner sees can be talked about.
   Angles are in radians round the plug, depths in inches. Both are
   DRAWN -- the manual warns about this damage and tells you to inspect
   for it; it does not dimension it. */
/* A small deterministic hash, so the same five scratches appear every
   time the page is opened and what a learner sees can be talked about.
   Random-per-load damage cannot be discussed. */
function jit(a, b){
  const x = Math.sin(a * 127.1 + b * 311.7) * 43758.5453;
  return x - Math.floor(x);                /* 0..1 */
}

const SCRATCH_N = 5;

/* The scratches WANDER. Each one gets a base angle, then every point
   along its run shifts that angle a little, changes width a little and
   changes depth a lot -- so the channel is crooked and uneven along its
   length instead of a straight constant-section groove. */
function scratchSet(idx, seed, baseDepth){
  const out = [];
  for (let sIdx = 0; sIdx < SCRATCH_N; sIdx++){
    const base = -1.15 + 0.58 * sIdx + 0.30 * (jit(seed, sIdx) - 0.5);
    /* EACH SCRATCH HAS ITS OWN LENGTH AND ITS OWN STRETCH of the
       surface. Five marks of identical length, evenly spaced, read as
       machining rather than damage -- "more jagged, less linear or
       geometric" (Franz, 2026-12-09). */
    const n = idx.length;
    const start = Math.floor(jit(seed + 101, sIdx) * (n - 2));
    const len = 2 + Math.floor(jit(seed + 211, sIdx) * (n - start - 1));
    const pts = {};
    for (let k = start; k < Math.min(n, start + len); k++){
      const j = idx[k];
      const t = (k - start) / Math.max(1, len - 1);
      /* the channel wanders across the surface as it runs */
      const wander = (jit(seed + sIdx * 13, j) - 0.5) * 0.26
                   + Math.sin(t * 5.3 + sIdx) * 0.045;
      const taper = Math.sin(Math.PI * Math.min(1, Math.max(0, t)));
      pts[j] = {
        at: base + wander,
        half: 0.014 + 0.020 * jit(seed + 7 + sIdx, j),
        depth: baseDepth * (0.20 + 0.80 * jit(seed + 31 + sIdx, j))
                         * (0.30 + 0.70 * taper)
      };
    }
    out.push({pts: pts});
  }
  return out;
}

function defectsFor(P){
  const out = [];
  if (gouge > 0){
    const pts = {};
    P.coneIdx.forEach(function(j){
      pts[j] = {at: 0, half: GOUGE_DEG * Math.PI / 360, depth: gouge};
    });
    out.push({pts: pts});
  }
  /* Each surface carries its own damage on its own beat. The stem beat
     shows stem scratches -- Franz, 2026-12-09: "the Stem does not show
     any scratches on it either" -- and the seal beat shows the ones the
     screwdriver made. */
  if (region === 'scratch' && P.grooveIdx)
    scratchSet(P.grooveIdx, 11, 0.075).forEach(function(x){ out.push(x); });
  if (region === 'stem' && P.stemIdx)
    scratchSet(P.stemIdx, 29, 0.028).forEach(function(x){ out.push(x); });
  return out;
}

function makePlug(){
  while (plugGrp.children.length) plugGrp.remove(plugGrp.children[0]);
  const P = DATA.plugs[type];
  plugMesh = new THREE.Mesh(revolve(P.profile, defectsFor(P), 0),
    new THREE.MeshStandardMaterial({color:0xb9c4d0, metalness:0.62,
      roughness:0.46, side:THREE.DoubleSide}));
  plugGrp.add(plugMesh);

  const dark = new THREE.MeshStandardMaterial({
    color:0x0b0f14, metalness:0.1, roughness:0.95});

  /* the equalising passages -- what makes a plug BALANCED, and the one
     feature of it that is not a surface of revolution */
  if (P.passages){
    const q = P.passages;
    for (let i = 0; i < q.count; i++){
      const a = i / q.count * Math.PI * 2;
      const c = new THREE.Mesh(new THREE.CylinderGeometry(
        q.boreR, q.boreR, q.topY - q.botY + 0.05, 20), dark);
      c.position.set(Math.cos(a)*q.circleR, (q.topY+q.botY)/2,
                     Math.sin(a)*q.circleR);
      plugGrp.add(c);
    }
  }
  /* the cross-drilled pin: the thing the stem CAUTION is about */
  if (P.pin){
    const c = new THREE.Mesh(new THREE.CylinderGeometry(
      P.pin.r, P.pin.r, P.pin.lenR * 2, 18), dark);
    c.rotation.z = Math.PI / 2;
    c.position.y = P.pin.y;
    plugGrp.add(c);
  }
  document.getElementById('which').textContent = P.name.toUpperCase();
  document.getElementById('prov').textContent = P.note;
  applyRegion();
}

/* The band at width `w`, centred on the contact and lying ALONG the
   plug's chamfer -- the same construction partlib uses, so the two
   cannot describe different bands. */
function lapProfile(w){
  const [cr, cy] = DATA.contact;
  const t = Math.tan(D_PLUG_ANGLE * Math.PI / 180);
  const half = Math.min(w, DATA.d.chamferHIn) / 2;
  return [[cr - half * t, cy - half], [cr + half * t, cy + half]];
}

function regionOf(key){
  return DATA.plugs[type].regions.filter(function(r){
    return r.key === key; })[0];
}

function applyRegion(){
  const P = DATA.plugs[type];
  /* The two damage beats highlight the surface the damage is IN, and
     the highlight carries the same defects the part does -- otherwise
     the band is a clean ring over a cut surface and hides the thing it
     is meant to point at. */
  const key = (region === 'gouge') ? 'tip'
            : (region === 'scratch') ? 'seal' : region;
  const r = regionOf(key) || regionOf(region);

  hiMesh.visible = false;
  while (markGrp.children.length){
    const m = markGrp.children.pop();
    m.geometry.dispose();
  }

  if (r && r.from !== null && r.to !== null){
    const lo = Math.min(r.from, r.to), hi = Math.max(r.from, r.to);
    const sub = P.profile.slice(lo, hi + 1);
    if (sub.length >= 2){
      /* the defects are indexed against the WHOLE profile; re-index
         them against this slice, dropping any that fall outside it */
      const local = defectsFor(P).map(function(d){
        const pts = {};
        let any = false;
        for (const j in d.pts){
          const k = (+j) - lo;
          if (k >= 0 && k < sub.length){ pts[k] = d.pts[j]; any = true; }
        }
        return any ? {pts: pts} : null;
      }).filter(Boolean);

      hiMesh.geometry.dispose();
      hiMesh.geometry = revolve(sub, local, 0.030);
      hiMesh.visible = true;

      /* paint each defect, so an interruption reads as an interruption
         rather than as a few per cent of radius the eye cannot catch */
      /* PAINT ONLY THE POINTS THE DEFECT TOUCHES. Revolving the whole
         slice over the defect's angular window painted red across the
         entire stem rather than along the scratch -- the mark has to be
         clipped in BOTH directions, not just around the axis. */
      local.forEach(function(d){
        let lo2 = 9, hi2 = -9, j0 = 1e9, j1 = -1e9;
        for (const j in d.pts){
          const q = d.pts[j];
          lo2 = Math.min(lo2, q.at - q.half * 1.15);
          hi2 = Math.max(hi2, q.at + q.half * 1.15);
          j0 = Math.min(j0, +j); j1 = Math.max(j1, +j);
        }
        if (hi2 < lo2 || j1 <= j0) return;
        const strip = sub.slice(j0, j1 + 1);
        const shifted = {pts: {}};
        for (const j in d.pts) shifted.pts[(+j) - j0] = d.pts[j];
        markGrp.add(new THREE.Mesh(
          revolve(strip, [shifted], 0.034, [lo2, hi2]), markMat));
      });
    }
  }

  const cap = document.getElementById('cap');
  if (region === 'part'){
    cap.innerHTML = '<b>' + P.name + ' plug</b><span>' +
      (type === 'balanced'
        ? 'One profile, revolved. Passages through the crown and a seal '
        + 'ring groove at the outside diameter are the two features that '
        + 'make it balanced, and the second surface to inspect.'
        : 'Solid. No bore, no passages through the head, no seal ring '
        + 'groove. One sealing surface and a stem, and that is the whole '
        + 'part.') + '</span>';
  } else if (region === 'gouge'){
    cap.innerHTML = '<b>A gouge in the chamfered tip</b><span>One local '
      + 'defect, a few degrees of the circumference, drawn exaggerated. '
      + 'Turn the plug: the contact band is unbroken all the way round '
      + 'except here. That is why a gouged plug still seats, and still '
      + 'leaks.</span>';
  } else {
    const rr = regionOf(region);
    if (rr) cap.innerHTML = '<b>' + rr.label + '</b><span>' + rr.text
                          + '</span>';
  }
}

/* --------------------------------------------------- the camera --- */
let yaw = 0.7, pitch = 0.22, dist = 27, ty = 3.4;
let want = {yaw:0.7, pitch:0.22, dist:27, ty:3.4};
let drag = null;

function goTo(key){
  region = key;
  ['part','tip','seal','stem','gouge','scratch','lap'].forEach(function(k){
    const b = document.getElementById('b-' + k);
    if (b) b.classList.toggle('on', k === key);
  });
  gouge = (key === 'gouge') ? 0.22 : 0;
  scratched = (key === 'scratch');
  /* THE SEAT RING IS ONLY SHOWN WHEN THE PLUG IS IN THE VALVE.
     Inspecting the chamfered tip means the plug is out and in your
     hands, and on the tip beat the seat ring sat directly in front of
     the surface being inspected -- Franz, 2026-12-09: "The seat is in
     the way to see the chamfered tip." It belongs on the overview and
     on the gouge, where the leak path needs something to leak past. */
  /* The gouge beat lost its seat too (Franz, 2026-12-09: "I can't see
     the guage in the tip because the seat is in the way too"). The
     point of that beat is the NOTCH, and the seat ring sits directly
     across it. So the seat is only on the overview now. */
  seatMesh.visible = (key === 'part');
  lapAt = (key === 'lap') ? -1 : -2;   /* -1 arms it, -2 off */
  /* -1, not 0: the first computed width IS 0, so a "has it changed"
     test against 0 was false on the first frame and the band's
     geometry was never built at all. */
  lapW = -1;
  lapMesh.visible = (key === 'lap');
  makePlug();
  if (key === 'part') want = {yaw:0.7, pitch:0.22, dist:27, ty:3.4};
  else if (key === 'gouge'){
    /* FACE THE NOTCH. revolve() centres the gouge at angle 0, which is
       the +X axis, and the camera sits at (sin(yaw), .., cos(yaw)) --
       so yaw 0 was looking down +Z, ninety degrees away from the one
       feature the beat exists to show. It was invisible for that
       reason as much as for the seat. */
    want = {yaw:Math.PI/2, pitch:-0.26, dist:17.0, ty:1.7};
    spin = false;
    document.getElementById('b-spin').classList.remove('on');
  }
  else {
    const r = regionOf(key);
    want = {yaw:r.cam.yaw, pitch:r.cam.pitch, dist:r.cam.dist, ty:r.cam.ty};
    if (key === 'scratch'){
      /* the scratches sit around angle 0, which is the +X axis */
      want.yaw = Math.PI / 2;
      spin = false;
      document.getElementById('b-spin').classList.remove('on');
    }
  }
}

stage.addEventListener('pointerdown', function(e){
  drag = {x:e.clientX, y:e.clientY, yaw:yaw, pitch:pitch};
  stage.setPointerCapture(e.pointerId);
});
stage.addEventListener('pointermove', function(e){
  if (!drag) return;
  spin = false; document.getElementById('b-spin').classList.remove('on');
  yaw = want.yaw = drag.yaw + (e.clientX - drag.x) * 0.008;
  pitch = want.pitch = Math.max(-1.25, Math.min(1.25,
            drag.pitch + (e.clientY - drag.y) * 0.006));
});
stage.addEventListener('pointerup', function(){ drag = null; });
stage.addEventListener('wheel', function(e){
  e.preventDefault();
  want.dist = dist = Math.max(6, Math.min(60, dist + e.deltaY * 0.02));
}, {passive:false});

function resize(){
  const w = stage.clientWidth, h = stage.clientHeight;
  rend.setPixelRatio(Math.min(2, devicePixelRatio || 1));
  rend.setSize(w, h, false);
  cam.aspect = w / h; cam.updateProjectionMatrix();
}
addEventListener('resize', function(){ if (rend) resize(); });

/* ----------------------------------------------------- the loop --- */
function frame(now){
  requestAnimationFrame(frame);
  if (!rend) return;
  const clock = now / 1000;
  if (spin && !drag) want.yaw += 0.0045;

  const k = 0.085;
  yaw += (want.yaw - yaw) * k;
  pitch += (want.pitch - pitch) * k;
  dist += (want.dist - dist) * k;
  ty += (want.ty - ty) * k;

  /* the band opens over two and a half seconds, then holds */
  if (region === 'lap'){
    if (lapAt < 0) lapAt = clock;
    const u = Math.min(1, (clock - lapAt) / 2.5);
    const w = DATA.lapWidthIn * u;
    if (Math.abs(w - lapW) > 0.0008){
      lapW = w;
      lapMesh.geometry.dispose();
      /* at w = 0 this is two coincident points: a LINE, which is the
         honest starting state and the thing lapping widens */
      lapMesh.geometry = revolve(lapProfile(Math.max(w, 0.0015)), null, 0.030);
    }
  }

  const d = DATA.d, rb = d.portDiaIn / 2;
  for (let i = 0; i < JET_N; i++){
    const s = jetGrp.children[i];
    s.visible = false;   /* the seat is gone on this beat, so a leak
                            path would be leaking past nothing */
    if (!s.visible) continue;
    const u = ((clock * 0.55) + i / JET_N) % 1;
    const a = ((i % 5) / 4 - 0.5) * (GOUGE_DEG * Math.PI / 180) * 0.7;
    const r = rb + 0.7 - 1.4 * u, yy = d.seatTopIn + 0.5 - 1.4 * u;
    s.position.set(Math.cos(a) * r, yy, Math.sin(a) * r);
    const sc = 0.07 + 0.11 * u;
    s.scale.set(sc, sc, sc);
  }

  const cy = Math.cos(pitch), sy = Math.sin(pitch);
  cam.position.set(Math.sin(yaw)*dist*cy, ty + sy*dist, Math.cos(yaw)*dist*cy);
  cam.lookAt(0, ty, 0);
  rend.render(scene, cam);
}

/* ------------------------------------------------------ the wiring */
/* ONE function sets the type, so the buttons cannot disagree with what
   is on screen. They did: the class toggle lived in the click handler,
   so setPlug() changed the part and left "Balanced" lit. */
function setType(t){
  type = t;
  /* AN UNBALANCED PLUG HAS NO SEAL RING, so those two beats are not
     offered on it. They used to be present and answer "there is
     nothing here", which is a worse way to say the same thing than
     simply not having the button. Franz, 2026-12-09. */
  const has = !!DATA.plugs[t].grooveIdx;
  ['seal', 'scratch'].forEach(function(k){
    document.getElementById('b-' + k).style.display = has ? '' : 'none';
  });
  if (!has && (region === 'seal' || region === 'scratch')) region = 'part';
  document.getElementById('t-balanced').classList.toggle('on', t === 'balanced');
  document.getElementById('t-unbalanced').classList.toggle('on', t === 'unbalanced');
  goTo(region);
}
['balanced','unbalanced'].forEach(function(t){
  document.getElementById('t-' + t).addEventListener('click', function(){
    setType(t);
  });
});
['part','tip','seal','stem','gouge','scratch','lap'].forEach(function(k){
  document.getElementById('b-' + k).addEventListener('click', function(){
    goTo(k);
  });
});
document.getElementById('b-spin').addEventListener('click', function(){
  spin = !spin; this.classList.toggle('on', spin);
});
document.getElementById('b-spin').classList.add('on');

document.getElementById('b-finish').addEventListener('click', function(){
  stainless = !stainless;
  this.textContent = stainless ? 'Stainless' : 'Machined';
  this.classList.toggle('on', stainless);
  makePlug();
});
document.getElementById('b-finish').classList.add('on');

DATA.declaration.forEach(function(x){
  const TAG = {'sourced':'sourced','as drawn':'asdrawn',
               'not published':'notpub'};
  const li = document.createElement('li');
  const k = document.createElement('span');
  k.className = 'tag ' + TAG[x.kind]; k.textContent = x.kind;
  const v = document.createElement('span'); v.textContent = x.text;
  li.appendChild(k); li.appendChild(v);
  document.getElementById('decl').appendChild(li);
});

if (typeof THREE !== 'undefined'){
  buildScene();
  setType('balanced');
  goTo('part');
  requestAnimationFrame(frame);
}
window.setPlug = setType;
window.setRegion = function(k){ goTo(k); };
window.snap = function(){ yaw = want.yaw; pitch = want.pitch;
  dist = want.dist; ty = want.ty; spin = false; };
</script>
</body>
</html>
"""


if __name__ == "__main__":
    sys.exit(main())
