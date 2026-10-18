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

HERE = os.path.dirname(os.path.abspath(__file__))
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
MAT = {
    1:   "#9fb8d8",   # upper diaphragm casing  <- --c-upper
    64:  "#b7cbe4",   # lower diaphragm casing  <- --c-lower
    73:  "#7e9cc4",   # yoke                    <- --c-yoke
    4:   "#2f6fb2",   # upper diaphragm plate   <- --c-plate
    71:  "#2f6fb2",   # lower diaphragm plate   <- --c-plate
    144: "#2a5f9e",   # actuator stem           <- --c-stem
    19:  "#3c74ab",   # lower spring seat       <- --c-seat
    74:  "#cdd9ea",   # spring adjuster         <- --c-adj
    3:   "#1d4f8c",   # diaphragm               <- --c-dia
    31:  "#6b7683",   # stem connector          <- --c-vstem
    32:  "#cdd9ea",   # travel indicator scale  <- --c-adj (engraved plate)
    34:  "#c25016",   # travel indicator disk   <- --c-anno (the pointer)
    7:   "#b08d57",   # seal bushing -- brass, per the IOM's own key
    17:  "#7d8894",   # vent assembly           <- --c-vnut
    2:   "#7d8894",   # travel stop spacer
}
HARDWARE = "#7d8894"     # screws, nuts, o-rings, gasket, snap ring
CAST_LINE = "#1c3350"

# Which parts ride with the stem, by IOM key.
#
# THE LOWER SPRING SEAT DOES NOT RIDE. It was in this list on the first
# build and the spring then EXTENDED under travel instead of compressing.
# Read off the figure: the spring runs y 508-1147, the lower seat 1120-1209
# and the adjuster 1197-1357 below it. So the seat sits on the adjuster,
# which is threaded into the yoke and is what sets preload -- both are
# fixed to the casting. What the stem carries is the spring's TOP, so
# stroking down compresses the coil against a seat that stays put. That is
# also what makes the adjuster an adjuster.
RIDES = [144, 4, 71, 31, 34, 2, 8, 9, 70, 7]
# Which parts the spring is drawn between, and which are fixed scenery.
SPRING_KEY = 18
# Replaced by constructed geometry rather than drawn as a traced outline:
# the spring (parametric half-turns) and the diaphragm (its measured
# centreline, stroked and warped -- the 657's "HARD GEOMETRY" rule).
HIDE = [18, 3]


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

    fixed, moving = [], []
    for p in ref["parts"]:
        if p["key"] in HIDE:
            continue
        fill = MAT.get(p["key"], HARDWARE)
        el = ('<path id="p%d" class="part" d="%s" fill="%s" '
              'fill-rule="evenodd"><title>%d &#183; %s</title></path>'
              % (p["key"], p["d"], fill, p["key"], p["name"]))
        (moving if p["key"] in RIDES else fixed).append(el)

    wall = ""
    if rep:
        x = min(rep["xAbove"], rep["xBelow"])
        wall = ('<rect class="wallfix" x="%.1f" y="%d" width="%.1f" '
                'height="%d" fill="%s"/>'
                % (x, rep["yFrom"], rep["thickness"], rep["rows"], MAT[73]))
    plate = ""
    if btn:
        plate = ('<g id="np"><rect class="np-plate" x="%d" y="%d" width="%d" '
                 'height="%d" rx="6"/><rect class="np-face" x="%d" y="%d" '
                 'width="%d" height="%d" rx="4"/></g>'
                 % (btn["x"][0], btn["y"][0], btn["w"], btn["h"],
                    btn["x"][0] + 5, btn["y"][0] + 7,
                    btn["w"] - 10, btn["h"] - 14))

    html = TEMPLATE % {
        "W": W, "H": H,
        "fixed": "\n".join(fixed),
        "moving": "\n".join(moving),
        "wall": wall, "plate": plate,
        "axis": dec["axisX"],
        "spTop": sp["y"][0], "spBot": sp["y"][1],
        "spHalf": sp["halfSpan"], "spWire": sp["wire"], "spN": sp["nHalf"],
        "sizes": json.dumps(SIZES),
        "dia": json.dumps(d["diaphragm"]["centreline"]),
        "diaTh": d["diaphragm"]["medianThickness"],
        "diaCol": MAT[3],
        "plateX": json.dumps(next(q["bbox"] for q in ref["parts"]
                                  if q["key"] == 4)),
        "travelPx": max(40, int((sp["y"][1] - sp["y"][0]) * 0.22)),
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
  }
  @media (prefers-color-scheme: dark){ :root:not([data-theme="light"]){
    --bg:#12181f; --panel:#1a222c; --border:#2c3846; --border-strong:#3a4a5c;
    --ink:#e7edf3; --sub:#9fb0c0; --muted:#7e8ea0;
    --accent:#5b9bdb; --accent-alt:#ff8a4a; --good:#3ecb92; } }
  :root[data-theme="dark"]{
    --bg:#12181f; --panel:#1a222c; --border:#2c3846; --border-strong:#3a4a5c;
    --ink:#e7edf3; --sub:#9fb0c0; --muted:#7e8ea0;
    --accent:#5b9bdb; --accent-alt:#ff8a4a; --good:#3ecb92; }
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
  .part{stroke:#1c3350;stroke-width:1.1;vector-effect:non-scaling-stroke}
  :root[data-theme="dark"] .part{stroke:#0c1620}
  .wallfix{stroke:#1c3350;stroke-width:1.1;vector-effect:non-scaling-stroke}
  .np-plate{fill:#173a5c;stroke:#0c1620;stroke-width:1.2}
  .np-face{fill:#4f93d6;opacity:.9}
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
  <div><span class="val" id="tv">0</span><span style="color:var(--muted)">%% of rated</span></div>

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

  <p class="warn"><b>Scale is not calibrated.</b> Figure 6 is drawn for
  sizes 30&ndash;60, so the drawing does not fix one px-per-inch. Travel
  here is a fraction of rated, not inches. Pick a size and a sourced
  feature to calibrate against.</p>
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
%(plate)s
</svg>
</main>
<script>
"use strict";
var AXIS=%(axis).1f, SP_TOP=%(spTop)d, SP_BOT=%(spBot)d,
    HALF=%(spHalf).1f, WIRE=%(spWire).1f, NHALF=%(spN)d,
    TRAVEL=%(travelPx)d;
var SIZES=%(sizes)s;
var DIA=%(dia)s, DIA_TH=%(diaTh)d, PLATE=%(plateX)s;

/* The diaphragm, per the 657's rule: the MEASURED centreline rendered
   verbatim at rest and warped piecewise under stroke, never
   re-approximated. Clamped at the rim between the casings, so the rim
   stays; the span over the plate is carried by the plate; between them
   the flex is eased, which is what the rolling diaphragm actually does.
   Drawn as a traced outline instead, it simply detached from the casing
   the moment anything moved -- which is how this was caught. */
function diaphragm(dy){
  var x0=PLATE[0], x1=PLATE[2], d="", i, p, x, y, t;
  for(i=0;i<DIA.length;i++){
    p=DIA[i]; x=p[0]; y=p[1];
    if(x>=x0 && x<=x1) y+=dy;                 // on the plate: goes with it
    else{
      t=(x<x0)? (x-DIA[0][0])/Math.max(x0-DIA[0][0],1)
              : (DIA[DIA.length-1][0]-x)/Math.max(DIA[DIA.length-1][0]-x1,1);
      t=Math.max(0,Math.min(1,t));
      y+=dy*t*t*(3-2*t);                      // smoothstep from rim to plate
    }
    d+=(i?" L ":"M ")+x.toFixed(1)+","+y.toFixed(1);
  }
  var el=document.getElementById("dia");
  el.setAttribute("d",d);
  el.setAttribute("stroke","%(diaCol)s");
  el.setAttribute("stroke-width",DIA_TH);
  el.setAttribute("stroke-linecap","round");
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

function render(pct){
  var dy=TRAVEL*pct/100;
  document.getElementById("moving")
          .setAttribute("transform","translate(0,"+dy.toFixed(1)+")");
  /* The coil's TOP is what the stem carries; the lower seat is fixed on
     the adjuster. Stroking down therefore compresses the spring. */
  spring(SP_TOP+dy, SP_BOT);
  diaphragm(dy);
  document.getElementById("tv").textContent=Math.round(pct);
}

var sel=document.getElementById("sz"), spec=document.getElementById("spec");
SIZES.forEach(function(s,i){
  var o=document.createElement("option");
  o.value=i; o.textContent="Size "+s.size; sel.appendChild(o);
});
function showSpec(){
  var s=SIZES[+sel.value];
  spec.innerHTML="<tr><td>max travel</td><td>"+s.travelIn+" in</td></tr>"+
    "<tr><td>yoke boss</td><td>"+s.bossIn+" in</td></tr>"+
    "<tr><td>valve stem</td><td>"+s.stemIn+" in</td></tr>";
}
sel.addEventListener("change", showSpec);
document.getElementById("t").addEventListener("input", function(e){
  render(+e.target.value);
});
showSpec();
render(0);
</script>
</body>
</html>
"""

if __name__ == "__main__":
    sys.exit(main())
