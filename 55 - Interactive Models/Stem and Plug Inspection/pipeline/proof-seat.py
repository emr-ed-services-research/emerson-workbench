# -*- coding: utf-8 -*-
"""Build the seating-surface animation proof.

    python pipeline/proof-seat.py

Writes `proof-seat-animation.html` beside the micro -- a standalone page,
NOT the micro itself and not on the Drafting Sheet. It exists to be
looked at and argued with before any of it goes into a lesson.

WHAT IT SHOWS. A balanced plug closing onto its seat ring; a gouge
across the seating cone; process passing through the gouge when the
valve is shut; and material lost from both parts as a result.

WHERE THE GEOMETRY COMES FROM. `partlib.plug_seat_profile()` and
`seat_ring_profile()` -- parametric, from the ED manual's own seating
detail, NOT from the Figure 20B trace. That trace draws the plug's
seating end as a square corner; Franz caught it by eye and it was then
measured: four points, zero diagonal segments, the only steps exactly
one pixel wide. The chamfer is simplified away at full-valve scale.

WHAT IS SOURCED AND WHAT IS NOT is `partlib.seat_declaration()`, and
this page prints it in full. Three of its five lines say "not
published". That is the honest shape of this drawing: the FORM is from
D100390X012 Figure 11, the ANGLE is as drawn on a schematic figure and
Franz accepted it as such on 2026-12-08, and the gouge and the erosion
are drawn to be legible because nothing published dimensions them.

The animation is therefore indicative of a MECHANISM, not a simulation
of one, and the page says so on its face rather than in a comment.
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
sys.path.insert(0, os.path.join(MODELS, "lib"))
import partlib                                         # noqa: E402

NL = chr(10)
OUT = os.path.join(ROOT, "proof-seat-animation.html")
D = partlib.SEAT_ED_NPS8

# ---------------------------------------------------------------- frame
#
# A DETAIL OF ONE SIDE, which is how D100390X012 Figure 11 draws this
# and for the same reason. The first cut framed the whole port: an 8.00
# inch bore put the two halves a thousand pixels apart with nothing
# between them, the chamfer was 35 px of a 966 px frame, and the thing
# read as two slabs rather than a valve. A seating surface is a detail.
#
# The axis is off the left edge and marked, so nobody reads this as the
# whole part.
R0 = 3.00                     # inches from the axis at the left edge
Y_TOP = 1.30                  # datum-relative inches at the top edge
R_SPAN = 2.60                 # how wide a window, in inches
Y_SPAN = 2.20
VB_W = 1480.0
VB_H = VB_W * Y_SPAN / R_SPAN
SCALE = VB_W / R_SPAN         # px per inch

# THE STROKE IS NOT ANIMATED IN FULL. Rated travel is 2.00 in and the
# chamfer is 0.25; at one scale either the stroke or the seat has to be
# illegible. The animation shows the final approach and the page PRINTS
# the real travel rather than implying it.
APPROACH_IN = 0.50


def xy(r, y, side=1):
    return ((r - R0) * SCALE, (Y_TOP - y) * SCALE)


def path(profile, side=1):
    pts = [xy(r, y, side) for r, y in profile]
    return "M " + " L ".join("%.1f,%.1f" % p for p in pts) + " Z"


def main():
    print("Seating animation proof -- build")
    print("  plug chamfer %.2f in at %.0f deg; seat chamfer at %.0f deg"
          % (D["chamferHIn"], D["plugAngleDeg"], D["seatAngleDeg"]))
    print("  contact circle at r %.3f, y %.3f -- a LINE, not a face"
          % partlib.seat_contact(D))

    # Sanity: the contact circle must be a VERTEX of the seat ring and
    # must lie ON the plug's chamfer segment. It is no longer a shared
    # pair of points -- two cones at different angles meet on one
    # circle, which is the whole reason the geometry changed.
    cr, cy = partlib.seat_contact(D)
    plug = partlib.plug_seat_profile(D)
    seat = partlib.seat_ring_profile(D)

    if not any(abs(cr - r) < 1e-6 and abs(cy - y) < 1e-6 for r, y in seat):
        raise SystemExit("build: the contact circle is not a seat vertex")

    lo, hi = partlib._cone_ends(D)
    t = (cy - lo[1]) / (hi[1] - lo[1])
    on = lo[0] + (hi[0] - lo[0]) * t
    if abs(on - cr) > 1e-6:
        raise SystemExit("build: the contact circle is %.5f off the plug's "
                         "chamfer" % (on - cr))
    print("  ok    the contact circle is a seat vertex and sits "
          "exactly on the plug's chamfer")

    # THE PAGE MIRRORS THESE PROFILES IN JS so the parts can move, which
    # means there are two implementations of the same arithmetic. So the
    # build emits partlib's OWN output at three states and the page
    # asserts its mirror reproduces them on load. Edit one side and not
    # the other and the page throws instead of quietly disagreeing with
    # the generator it came from -- the same guard Packing carries.
    GW = 0.09
    states = [
        {"name": "sound", "lift": 0.0, "wear": 0.0, "gouge": 0.0},
        {"name": "gouged", "lift": 0.0, "wear": 0.0, "gouge": 0.075},
        {"name": "eroded", "lift": 0.0, "wear": 0.085, "gouge": 0.075},
        {"name": "open", "lift": APPROACH_IN, "wear": 0.0, "gouge": 0.0},
    ]
    expect = []
    for st in states:
        expect.append({
            "name": st["name"], "gougeW": GW,
            "lift": st["lift"], "wear": st["wear"], "gouge": st["gouge"],
            "plug": [[round(r, 6), round(y, 6)] for r, y in
                     partlib.plug_seat_profile(
                         D, st["lift"], st["wear"], st["gouge"], GW)],
            "seat": [[round(r, 6), round(y, 6)] for r, y in
                     partlib.seat_ring_profile(D, st["wear"], GW)],
        })
    print("  ok    %d expected profiles emitted for the page to check"
          % len(expect))

    data = {
        "d": D,
        "frame": {"w": VB_W, "h": VB_H, "scale": SCALE,
                  "r0": R0, "yTop": Y_TOP, "approachIn": APPROACH_IN,
                  "gougeW": GW},
        "expect": expect,
        "declaration": [{"kind": k, "text": t}
                        for k, t in partlib.seat_declaration(D)],
    }

    # BY REPLACE, NOT %-FORMAT. The stylesheet is full of `width:100%`
    # and `%`-formatting a string like that dies on the first one --
    # the same trap Packing's build already carries a note about.
    page = TEMPLATE
    for token, value in (
            ("__DATA__", json.dumps(data, indent=1)),
            ("__SEAT_R__", path(seat, 1)),
            ("__PLUG_R__", path(plug, 1)),
            ("__VIEWBOX__", "0 0 %.0f %.0f" % (VB_W, VB_H))):
        if token not in page:
            raise SystemExit("build: template has no " + token)
        page = page.replace(token, value)
    for leftover in ("__DATA__", "__SEAT_", "__PLUG_", "__VIEWBOX__"):
        if leftover in page:
            raise SystemExit("build: " + leftover + " never substituted")
    io.open(OUT, "w", encoding="utf-8", newline=NL).write(page)
    print("  ok    wrote %s (%.0f KB)"
          % (os.path.basename(OUT), os.path.getsize(OUT) / 1024.0))

    # The declaration must reach the page. Three of its five lines say a
    # thing is not published; a page that quietly dropped them would be
    # asserting precision it does not have.
    body = io.open(OUT, encoding="utf-8").read()
    for _, t in partlib.seat_declaration(D):
        if t[:40] not in body:
            raise SystemExit("build: declaration line missing: " + t[:40])
    print("  ok    all %d declaration lines present"
          % len(partlib.seat_declaration(D)))
    return 0


TEMPLATE = r"""<!doctype html>
<html lang="en" data-theme="dark">
<head>
<!-- drafting-sheet: none -->
<!-- Deliberately NOT on the Drafting Sheet. This is a proof: it exists
     to be argued with before any of it goes into a lesson, and dressing
     it as a product first would defeat that. `check.py` reads this
     marker and reports the page as off-sheet rather than failing it. -->
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Seating surface -- animation proof</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@500;600;700&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
<style>
:root{
  --bg:#0d1117; --panel:#161b22; --ink:#e6edf3; --sub:#9aa7b4;
  --muted:#6e7b8a; --border:#232c37; --border-strong:#39424e;
  --accent:#4a9eff; --good:#3fb950; --warn:#d29922; --bad:#f85149;
  --display:'Barlow Condensed',system-ui,sans-serif;
  --body:'Inter',system-ui,sans-serif;
  --metal:#71808f; --metal-line:#2a323c; --plug:#b3c0ce;
}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font-family:var(--body);
  font-size:15px;line-height:1.55}
.wrap{max-width:1500px;margin:0 auto;padding:26px 22px 60px}
h1{font-family:var(--display);font-weight:700;font-size:30px;margin:0 0 4px;
  letter-spacing:.01em}
.lede{color:var(--sub);margin:0 0 22px;max-width:70ch}
.stage{background:var(--panel);border:1px solid var(--border);
  border-radius:8px;padding:10px}
svg{display:block;width:100%;height:auto}
.part{stroke:var(--metal-line);stroke-width:2}
.seat{fill:var(--metal)}
.plug{fill:var(--plug)}
.axis{stroke:var(--border-strong);stroke-width:2;stroke-dasharray:14 10}
.band{stroke-width:9;stroke-linecap:round;fill:none}
.void{fill:var(--bg);stroke:var(--bad);stroke-width:2.5}
.band.sound{stroke:var(--good)}
.band.gouged{stroke:var(--warn)}
.band.eroded{stroke:var(--bad)}
.jet{stroke:var(--bad);fill:none;stroke-linecap:round}
.lbl{fill:var(--sub);font-family:var(--display);font-size:21px;
  letter-spacing:.08em}
.lbl.big{fill:var(--ink);font-size:26px}
.dim{stroke:var(--muted);stroke-width:1.5;fill:none}
.scalebar{stroke:var(--muted);stroke-width:3}

.bar{display:flex;align-items:center;gap:14px;margin:16px 0 8px;flex-wrap:wrap}
button{background:var(--panel);color:var(--ink);border:1px solid var(--border-strong);
  border-radius:5px;padding:9px 18px;font:inherit;font-weight:600;cursor:pointer}
button:hover{border-color:var(--accent);color:var(--accent)}
input[type=range]{flex:1;min-width:280px;accent-color:var(--accent)}
.beat{font-family:var(--display);font-size:15px;letter-spacing:.14em;
  text-transform:uppercase;color:var(--accent);min-width:19ch}
.caption{background:var(--panel);border:1px solid var(--border);
  border-left:3px solid var(--accent);border-radius:0 5px 5px 0;
  padding:13px 17px;margin:6px 0 22px;min-height:76px;max-width:92ch}
.caption b{display:block;font-size:16px;margin-bottom:3px}
.caption span{color:var(--sub)}

.decl{border-top:1px solid var(--border);padding-top:18px}
.decl h2{font-family:var(--display);font-size:16px;letter-spacing:.14em;
  text-transform:uppercase;color:var(--sub);margin:0 0 12px}
.decl li{list-style:none;display:flex;gap:13px;padding:8px 0;
  border-bottom:1px solid var(--border);align-items:baseline}
.decl ul{margin:0;padding:0}
.tag{flex:0 0 11ch;font-family:var(--display);font-size:12px;
  letter-spacing:.11em;text-transform:uppercase;text-align:right}
.tag.sourced{color:var(--good)}
.tag.asdrawn{color:var(--warn)}
.tag.notpub{color:var(--bad)}
.decl p{color:var(--muted);font-size:13.5px;margin:14px 0 0;max-width:86ch}
</style>
</head>
<body>
<div class="wrap">

<h1>Seating surface &mdash; animation proof</h1>
<p class="lede">A balanced plug closing onto its seat ring, a gouge across
the seating cone, and what passes through it. <b>Not built into the
micro.</b> This is here to be argued with first.</p>

<div class="stage">
<svg viewBox="__VIEWBOX__" id="fig" aria-label="Valve plug seating onto its seat ring in section">
  <g id="axisMark"></g>
  <g id="seatAsm">
    <path class="part seat" id="seat-r" d="__SEAT_R__"/>
  </g>
  <g id="plugAsm">
    <path class="part plug" id="plug-r" d="__PLUG_R__"/>
  </g>
  <g id="jets"></g>
  <g id="bands"></g>
  <g id="notes"></g>
</svg>
</div>

<div class="bar">
  <button id="play">Pause</button>
  <span class="beat" id="beat"></span>
  <input type="range" id="scrub" min="0" max="1000" value="0">
</div>

<div class="caption" id="cap"></div>

<div class="decl">
  <h2>What is sourced, and what is not</h2>
  <ul id="decl"></ul>
  <p>Three of these five say <b>not published</b>. That is the honest
  shape of this drawing. The form of the seating surface is the
  manual's; the angle is what its draughtsman drew on a schematic
  figure; the gouge and the material loss are drawn to be legible
  because nothing we hold dimensions them. This animation is indicative
  of a mechanism. It is not a simulation of one, and no rate is implied
  by how fast anything moves on screen.</p>
</div>

</div>

<script>
const DATA = __DATA__;
const D = DATA.d, F = DATA.frame;
const $ = (id) => document.getElementById(id);
const NS = 'http://www.w3.org/2000/svg';

function xy(r, y){ return [(r - F.r0)*F.scale, (F.yTop - y)*F.scale]; }
function el(tag, at){ const n = document.createElementNS(NS, tag);
  for (const k in at) n.setAttribute(k, at[k]); return n; }

/* The profiles are rebuilt in JS so the parts can move, and they mirror
   partlib's own functions exactly. Only the arithmetic is duplicated --
   every NUMBER arrives in DATA.d from the generator. */
const RAD = Math.PI / 180;
const TAN = (deg) => Math.tan(deg * RAD);
const POS = 0.5;                       /* where along the cone the gouge is */

/* THE TWO CONES ARE AT DIFFERENT ANGLES, so they meet on a CIRCLE --
   the seat ring's bore corner -- and the plug's chamfer straddles it,
   half above and half below. Mirrors partlib exactly; the page checks
   itself against partlib's own output at load. */
function contact(){ return [D.portDiaIn/2, D.contactYIn]; }

function coneEnds(){            /* the PLUG's chamfer */
  const [cr, cy] = contact(), half = D.chamferHIn/2, t = TAN(D.plugAngleDeg);
  return [[cr - half*t, cy - half], [cr + half*t, cy + half]];
}
function seatConeEnds(){        /* the SEAT's, lower end IS the contact */
  const [cr, cy] = contact(), h = D.seatTopIn - cy;
  return [[cr, cy], [cr + h*TAN(D.seatAngleDeg), D.seatTopIn]];
}
const run = () => coneEnds()[1][0] - coneEnds()[0][0];

/* A V cut NORMAL to a cone. `into` is +1 for the plug (material above
   the cone) and -1 for the seat ring.

   A GOUGE IS LOCAL. An earlier cut of this page set the whole cone back
   by the gouge depth, which draws a plug too short all the way round --
   it lifts clear of the seat everywhere. The cone has to stay in
   contact either side of the notch, because that is exactly why a
   gouged plug still seats and still leaks. */
function notch(depth, width, into, ends){
  const [[r0,y0],[r1,y1]] = ends || coneEnds();
  const dr = r1-r0, dy = y1-y0, L = Math.hypot(dr, dy);
  const ur = dr/L, uy = dy/L;
  const nr = -uy*into, ny = ur*into;
  const mr = r0 + dr*POS, my = y0 + dy*POS;
  const half = Math.min(width, L*0.8)/2;
  return [[mr-ur*half, my-uy*half],
          [mr+nr*depth, my+ny*depth],
          [mr+ur*half, my+uy*half]];
}

function seatProfile(wear, gougeW){
  const ro = D.seatOuterDiaIn/2, yb = D.seatBotIn;
  const [lo, hi] = seatConeEnds();
  let cone = [lo];
  if (wear > 1e-9)
    cone = cone.concat(notch(wear, Math.max(gougeW, wear*2), -1,
                             [lo, hi]));
  cone.push(hi);
  return [[lo[0], yb]].concat(cone, [[ro, hi[1]], [ro, yb]]);
}

function plugProfile(lift, wear, gouge, gougeW){
  const ri = D.plugBoreDiaIn/2;
  const [lo, hi] = coneEnds();
  const rw = hi[0], ri2 = rw - D.plugWallIn, top = hi[1] + D.plugSkirtIn;
  const cut = gouge + wear;
  let cone = [lo];
  if (cut > 1e-9)
    cone = cone.concat(notch(cut, Math.max(gougeW, cut*2), 1, [lo, hi]));
  cone.push(hi);
  /* no clearance step: the seat's wider chamfer gives it for free */
  const out = [[ri2, lo[1]]].concat(cone,
    [[rw, hi[1]], [rw, top], [ri2, top]]);
  return out.map(function(q){ return [q[0], q[1] + lift]; });
}

function d(profile){
  return 'M ' + profile.map(function(p){
    const q = xy(p[0], p[1]); return q[0].toFixed(1)+','+q[1].toFixed(1);
  }).join(' L ') + ' Z';
}

/* ---------------------------------------------------- the beats ----
   Each is a span of the timeline with its own caption. The picture is
   driven from `t` alone, so scrubbing and playing cannot disagree. */
const BEATS = [
  {at:0.00, name:'Open',        title:'Open',
   text:'The plug is clear of the seat and flow passes through the port. '
      + 'Rated travel is 2.00 inches; only the final approach is shown, '
      + 'because at one scale either the stroke or the seating surface '
      + 'has to be illegible.'},
  {at:0.16, name:'Closing',     title:'Closing',
   text:'The plug descends. Nothing is in contact yet; the shutoff class '
      + 'the valve was bought with has not been tested.'},
  {at:0.34, name:'Seated',      title:'Seated, and sound',
   text:'The cone on the plug meets the matching cone on the seat ring. '
      + 'A continuous band of contact all the way round is what shuts '
      + 'the valve off.'},
  {at:0.50, name:'A gouge',     title:'A gouge across the seating cone',
   text:'One local defect, drawn exaggerated and sectioned through the '
      + 'gouge itself. The band is no longer continuous, and the plug '
      + 'still seats: nothing about the stroke tells you this is here.'},
  {at:0.66, name:'Leakage',     title:'Shut, and leaking',
   text:'With the valve closed the full shutoff pressure drop sits across '
      + 'that notch. Process passes through the one place the two cones '
      + 'no longer touch.'},
  {at:0.82, name:'Erosion',     title:'And it gets worse',
   text:'Material is carried away from both parts, because both sides of '
      + 'the leak path are in it. The gouge becomes a wider gap, which '
      + 'passes more, which widens it further.'},
];

function beatAt(t){
  let b = BEATS[0];
  for (const x of BEATS) if (t >= x.at) b = x;
  return b;
}

/* --------------------------------------------------- the drawing --- */
function lerp(a, b, u){ return a + (b-a)*Math.max(0, Math.min(1, u)); }
function seg(t, a, b){ return Math.max(0, Math.min(1, (t-a)/(b-a))); }

function line(a, b, cls, extra){
  const at = {'class':cls,
    d:'M'+a[0].toFixed(1)+' '+a[1].toFixed(1)+'L'+b[0].toFixed(1)+' '+b[1].toFixed(1)};
  for (const k in (extra||{})) at[k] = extra[k];
  return el('path', at);
}

function draw(t){
  /* Only the final approach is animated -- see APPROACH_IN in the
     generator. The real travel is printed instead of implied. */
  const lift  = lerp(F.approachIn, 0, seg(t, 0.16, 0.34));
  const gouge = lerp(0, 0.075, seg(t, 0.50, 0.58));
  const wear  = lerp(0, 0.085, seg(t, 0.82, 1.00));

  const GW = 0.09;
  $('seat-r').setAttribute('d', d(seatProfile(wear, GW)));
  $('plug-r').setAttribute('d', d(plugProfile(lift, wear, gouge, GW)));

  const rb = D.portDiaIn/2, yt = D.seatTopIn, h = D.chamferHIn;
  const [cA, cB] = coneEnds(), [sA, sB] = seatConeEnds();
  const rOut = cB[0];
  const seated = lift < 0.004;

  /* THE AXIS IS OFF THE LEFT EDGE. Marked, with a break, so nobody
     reads a detail of one side as the whole part. */
  const ax = $('axisMark'); ax.textContent = '';
  ax.appendChild(line(xy(D.plugBoreDiaIn/2, F.yTop), xy(D.plugBoreDiaIn/2, -0.9),
                      'axis'));
  const an = el('text', {'class':'lbl', x:'14',
                         y:(F.h-56).toFixed(1)});
  an.textContent = 'TOWARD THE VALVE AXIS';
  ax.appendChild(an);

  /* THE CONTACT IS A LINE, so the marker is a LINE -- a narrow lap
     band centred on the seat's bore corner, lying along the plug's own
     chamfer. It used to span the whole chamfer, which drew face
     contact and would have taught that a lap line is as wide as the
     chamfer. It is not: it is this circle, worked. */
  const LAP = 0.09;
  const bands = $('bands'); bands.textContent = '';
  if (seated){
    const cls = wear > 0.001 ? 'eroded' : (gouge > 0.001 ? 'gouged' : 'sound');
    const t = Math.tan(D.plugAngleDeg * RAD), h2 = LAP / 2;
    const [cr, cy] = contact();
    bands.appendChild(line(xy(cr - h2*t, cy - h2),
                           xy(cr + h2*t, cy + h2), 'band ' + cls));
  }

  /* THE LEAK PATH FOLLOWS THE GEOMETRY, through the notch, and it runs
     with the flow -- FLOW DOWN on this construction: in from the body
     above and outside the seat, along the one place the cones no longer
     touch, and out into the bore below.

     The first cut drew it as a straight line from outside-above to
     inside-below, which passed clean through solid metal on the way. */
  const jets = $('jets'); jets.textContent = '';
  if (seated && gouge > 0.004){
    const n = notch(gouge + wear, Math.max(GW, (gouge+wear)*2), 1);
    /* Down the clearance gap between the plug skirt and the seat
       ring's top face, into the cone, through the notch, and out into
       the bore. Every leg of it is in a space that actually exists --
       the first cut ran straight through the plug. */
    /* Down the wedge the angle differential opens between the two
       chamfers above the contact, through the notch, out into the
       bore. Every leg is in a space that actually exists. */
    const route = [[sB[0] + 0.30, sB[1] + 0.34], [sB[0] + 0.04, sB[1]],
                   [cB[0] + 0.02, cB[1] - 0.01], n[1],
                   [cA[0], cA[1]], [cA[0] - 0.34, cA[1] - 0.34]]
                  .map(function(q){ return xy(q[0], q[1]); });

    let dd = 'M' + route[0][0].toFixed(1) + ' ' + route[0][1].toFixed(1);
    for (let i = 1; i < route.length; i++)
      dd += 'L' + route[i][0].toFixed(1) + ' ' + route[i][1].toFixed(1);
    jets.appendChild(el('path', {'class':'jet', d:dd, opacity:'0.45',
      'stroke-width':'4', 'stroke-dasharray':'12 14'}));

    /* particles walk the polyline by arc length, so they do not bunch
       up on the short segments through the notch */
    const segs = [], cum = [0];
    for (let i = 1; i < route.length; i++){
      const L = Math.hypot(route[i][0]-route[i-1][0], route[i][1]-route[i-1][1]);
      segs.push(L); cum.push(cum[i-1] + L);
    }
    const total = cum[cum.length-1];
    const at = function(u){
      const s = u * total;
      let i = 1; while (i < cum.length-1 && cum[i] < s) i++;
      const f = segs[i-1] ? (s - cum[i-1]) / segs[i-1] : 0;
      return [lerp(route[i-1][0], route[i][0], f),
              lerp(route[i-1][1], route[i][1], f)];
    };
    const phase = (t * 26) % 1;
    for (let i = 0; i < 7; i++){
      const u = (phase + i/7) % 1;
      const p = at(u);
      jets.appendChild(el('circle', {cx:p[0].toFixed(1), cy:p[1].toFixed(1),
        r: (5 + 8*u).toFixed(1), fill:'var(--bad)',
        opacity:(0.9*(1 - u*0.45)).toFixed(2)}));
    }
    const fp = xy(sB[0] + 0.26, sB[1] + 0.52);
    const fl = el('text', {'class':'lbl', x:fp[0].toFixed(1), y:fp[1].toFixed(1)});
    fl.textContent = 'FLOW DOWN';
    jets.appendChild(fl);
  }

  const notes = $('notes'); notes.textContent = '';
  function label(text, r, y, cls){
    const p = xy(r, y);
    const n = el('text', {'class':'lbl '+(cls||''),
                          x:p[0].toFixed(1), y:p[1].toFixed(1)});
    n.textContent = text; notes.appendChild(n);
  }
  /* All four sit INSIDE the frame. The first cut put the status line at
     r = rb - 1.05, which is left of R0, and it rendered as "ATED". */
  const LX = F.r0 + 0.06;
  label('VALVE PLUG', F.r0 + 0.62, yt + 1.00 + lift);
  label('SEAT RING', sB[0] + 0.26, D.seatBotIn + 0.26);
  label(seated ? 'SEATED'
               : 'CLOSING — ' + lift.toFixed(2) + ' IN TO GO',
        LX, F.yTop - 0.17, 'big');
  label('PLUG ' + D.plugAngleDeg.toFixed(0) + '° · SEAT '
        + D.seatAngleDeg.toFixed(0) + '° · CONTACT ON A LINE',
        LX, D.seatBotIn - 0.10);
  /* Up by the status line, not under the drawing: at seatBotIn - 0.34
     this sat below the frame's own bottom edge and never rendered. */
  if (gouge > 0.004)
    label('SECTION TAKEN THROUGH THE GOUGE', LX, F.yTop - 0.42);

  const b = beatAt(t);
  $('beat').textContent = b.name;
  $('cap').innerHTML = '<b>' + b.title + '</b><span>' + b.text + '</span>';
  $('scrub').value = Math.round(t * 1000);
}

/* ------------------------------------------------------ playback --- */
let t = 0, playing = true, last = null;
const PERIOD = 17000;   /* ms for one pass; it is a drawing, not a clock */

function frame(now){
  if (last === null) last = now;
  if (playing){
    t += (now - last) / PERIOD;
    if (t > 1.06) t = 0;
  }
  last = now;
  draw(Math.min(1, t));
  requestAnimationFrame(frame);
}

$('play').addEventListener('click', function(){
  playing = !playing;
  $('play').textContent = playing ? 'Pause' : 'Play';
});
$('scrub').addEventListener('input', function(){
  playing = false; $('play').textContent = 'Play';
  t = (+$('scrub').value) / 1000;
  draw(t);
});

/* the declaration, printed from the generator's own words */
const TAG = {'sourced':'sourced', 'as drawn':'asdrawn',
             'not published':'notpub'};
DATA.declaration.forEach(function(x){
  const li = document.createElement('li');
  const k = document.createElement('span');
  k.className = 'tag ' + TAG[x.kind];
  k.textContent = x.kind;
  const v = document.createElement('span');
  v.textContent = x.text;
  li.appendChild(k); li.appendChild(v);
  $('decl').appendChild(li);
});

/* ------------------------------------------- the mirror check -----
   partlib generated DATA.expect from its own functions. These are the
   JS mirror's output for the same four states. If they disagree, say so
   on the page and in the console rather than drawing something that
   quietly differs from the generator. */
(function verify(){
  const bad = [];
  DATA.expect.forEach(function(x){
    const got = {plug: plugProfile(x.lift, x.wear, x.gouge, x.gougeW),
                 seat: seatProfile(x.wear, x.gougeW)};
    ['plug','seat'].forEach(function(k){
      const want = x[k];
      if (got[k].length !== want.length){
        bad.push(x.name + '.' + k + ': ' + got[k].length + ' points, expected '
                 + want.length);
        return;
      }
      for (let i = 0; i < want.length; i++){
        if (Math.abs(got[k][i][0] - want[i][0]) > 1e-4 ||
            Math.abs(got[k][i][1] - want[i][1]) > 1e-4){
          bad.push(x.name + '.' + k + '[' + i + ']: ' +
            got[k][i].map(function(v){return v.toFixed(4);}).join(',') +
            ' vs ' + want[i].join(','));
          break;
        }
      }
    });
  });
  if (bad.length){
    console.log('PROFILE MISMATCH ' + JSON.stringify(bad));
    const w = document.createElement('div');
    w.style.cssText = 'background:#f85149;color:#000;padding:12px 16px;'
      + 'margin:0 0 16px;border-radius:5px;font-weight:600';
    w.textContent = 'The drawing disagrees with partlib: ' + bad[0];
    document.querySelector('.wrap').prepend(w);
  } else {
    console.log('PROFILE OK ' + DATA.expect.length + ' states match partlib');
  }
})();

/* exposed so a headless check can hold a single frame */
window.setT = function(v){ playing = false; t = v; draw(v); };

draw(0);
requestAnimationFrame(frame);
</script>
</body>
</html>
"""


if __name__ == "__main__":
    sys.exit(main())
