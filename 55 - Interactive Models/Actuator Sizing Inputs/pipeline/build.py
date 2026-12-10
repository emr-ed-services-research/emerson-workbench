# -*- coding: utf-8 -*-
"""Build the Actuator Sizing Inputs microlearning.

    python pipeline/build.py

Writes `actuator-sizing-inputs.html` beside the pipeline folder -- one
self-contained file, openable from a plain folder or a link.

THE BUILD IS A GATE, NOT A COPY. It refuses to write unless:

  * the sizing model still reproduces the Handbook's published worked
    example (`pipeline/sizing.test.mjs`),
  * every figure it embeds is actually on disk, and
  * the page conforms to the Drafting Sheet (`lib/sheet/sync.py`)
  * the built page renders clean (`lib/sheet/rendercheck.py`).

The last one is wired in because it was NOT wired in for the 667, and
that is the whole reason the 667 drifted from the 657 and had to be
corrected by eye. See rule 3 in `55 - Interactive Models/CLAUDE.md`.
"""

from __future__ import annotations

import base64
import io
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)                       # the model folder
MODELS = os.path.dirname(ROOT)                     # 55 - Interactive Models
VAULT = os.path.dirname(MODELS)
SHEET = os.path.join(MODELS, "lib", "sheet")
OUT = os.path.join(ROOT, "actuator-sizing-inputs.html")

sys.path.insert(0, SHEET)
from scaffold import build as scaffold_build        # noqa: E402

FIGS = os.path.join(
    VAULT, "20 - Source Library", "Handbooks & Sourcebooks",
    "Control Valve Handbook — extracted-figures")

# Every figure this page shows, with the locator that proves it. A page
# that cannot name where a figure came from has no business showing it.
FIGURES = {
    "unbalance": ("ch5-table2-unbalance-areas.png",
                  "Figure 5.2, Typical Unbalance Areas of Control Valves, p.123"),
    "seatgraph": ("ch5-fig3-seat-load-graph.png",
                  "Figure 5.3, Minimum Required Seat Load, Class II-V, p.124"),
    "seatload":  ("ch5-table4-recommended-seat-load.png",
                  "Figure 5.4, Recommended Seat Load, p.124"),
    "packing":   ("ch5-table5-packing-friction-values.png",
                  "Figure 5.5, Typical Packing Friction, p.125"),
}


def fail(msg: str) -> None:
    safe = msg.encode("ascii", "backslashreplace").decode("ascii")
    sys.stdout.write("  FAIL  " + safe + chr(10))
    sys.exit(1)


def ok(msg: str) -> None:
    print("  ok    " + msg)


def data_uri(path: str) -> str:
    with open(path, "rb") as fh:
        return "data:image/png;base64," + base64.b64encode(fh.read()).decode("ascii")


def main() -> None:
    print("Actuator Sizing Inputs -- build")

    # ---- gate 1: the model still agrees with the Handbook -------------
    r = subprocess.run(["node", os.path.join(HERE, "sizing.test.mjs")],
                       capture_output=True, text=True)
    if r.returncode:
        print(r.stdout)
        fail("the sizing model no longer reproduces the Handbook's worked "
             "example -- the Handbook wins, fix the model")
    ok("sizing model reproduces the published 275 / 300 lbf example")

    # ---- gate 2: every figure exists ----------------------------------
    uris = {}
    for key, (name, locator) in FIGURES.items():
        p = os.path.join(FIGS, name)
        if not os.path.exists(p):
            fail("missing figure " + name + " (" + locator + ")")
        uris[key] = data_uri(p)
    ok("all %d figures embedded as data URIs" % len(FIGURES))

    sizing_js = io.open(os.path.join(HERE, "sizing.js"), encoding="utf-8").read()

    body = BODY % {
        "unbalance": uris["unbalance"], "seatgraph": uris["seatgraph"],
        "seatload": uris["seatload"], "packing": uris["packing"],
        "loc_unbalance": FIGURES["unbalance"][1],
        "loc_seatgraph": FIGURES["seatgraph"][1],
        "loc_seatload": FIGURES["seatload"][1],
        "loc_packing": FIGURES["packing"][1],
    }

    scaffold_build(OUT, {
        "kicker": "CONTROL VALVE ENGINEERING",
        "title": "Actuator Sizing Inputs",
        "subtitle": "Interactive Microlearning",
        "competency": "eng.actuation.actuator-selection-and-force-torque-"
                      "sizing.calculate-sliding-stem-thrust",
        "bloom": "apply",
        "source": "Control Valve Handbook 6th ed. D101881X012 "
                  "§§5.11.1–5.11.2, pp.123–126",
        "lessons": [{"name": "Build the force, then check the actuator",
                     "seconds": 285}],
        "welcome": {"body": [
            "Four forces decide how much thrust a sliding-stem valve needs: "
            "unbalance, seat load, packing friction, and whatever else the "
            "construction adds. Add them up.",
            "Then the part that catches people — knowing the required "
            "force is not the same as selecting an actuator.",
        ]},
        "outro": {"kicker": "Complete", "title": "Actuator Sizing Inputs",
                  "body": ["A + B + C + D gives you a number. The bench set "
                           "and the operating range tell you whether an "
                           "actuator can deliver it."]},
        "head": STYLE,
        "body": body,
        "script": "<!--SIZING-->",
    })

    # inline the model after the scaffold has written the page, so the
    # scaffold stays ignorant of this lesson's physics
    html = io.open(OUT, encoding="utf-8").read()
    html = html.replace(
        "<!--SIZING-->",
        "/* ---- inlined from pipeline/sizing.js. Edit THAT file: the build\n"
        "   re-inlines it and sizing.test.mjs holds it to the Handbook. ---- */\n"
        + sizing_js + chr(10) + PAGE_JS)
    io.open(OUT, "w", encoding="utf-8", newline=chr(10)).write(html)
    ok("wrote %s (%.0f KB)" % (os.path.basename(OUT),
                               os.path.getsize(OUT) / 1024.0))

    # ---- gate 3: conformed to the Drafting Sheet ----------------------
    r = subprocess.run([sys.executable, os.path.join(SHEET, "sync.py"), OUT],
                       capture_output=True, text=True)
    print(r.stdout.rstrip())
    if r.returncode:
        fail("the page is not conformed to the Drafting Sheet")
    ok("conformed to the Drafting Sheet")

    # ---- the render gate ------------------------------------------
    #
    # sync.py proves the page carries the library byte-for-byte. It
    # cannot prove the page WORKS -- three defects shipped past it on
    # 2026-11-30 with every region green. This loads the built page in
    # headless Chrome, dismisses the cover and fails on a console error
    # or a broken page contract. See lib/sheet/rendercheck.py.
    sys.path.insert(0, SHEET)
    from rendercheck import check as render_check      # noqa: E402
    problems = render_check(OUT)
    if problems:
        for x in problems:
            print("          " + x)
        fail("the page does not render clean")
    ok("renders clean (1500x980, cover dismissed, console clean)")


STYLE = """<style>
/* This lesson's own furniture. The sheet, the cover and the rail are the
   library's and are not restyled here -- see CLAUDE.md rule 3. */
.sz{max-width:980px;margin:0 auto;padding:4px 18px 28px}
.sz h2{font-family:var(--display);font-size:22px;margin:26px 0 4px;color:var(--ink)}
.sz p.lede{color:var(--sub);max-width:70ch;margin:0 0 14px;font-size:14.5px}
.sz .grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(176px,1fr));
  gap:10px;margin:0 0 14px}
.sz .f{display:flex;flex-direction:column;gap:4px}
.sz label{font-size:10.5px;letter-spacing:.09em;text-transform:uppercase;
  color:var(--muted)}
.sz select,.sz input{background:var(--panel);color:var(--ink);
  border:1px solid var(--border);border-radius:3px;padding:7px 9px;font:inherit;
  font-size:14px}
.sz select:focus,.sz input:focus{outline:2px solid var(--accent);outline-offset:1px}
.terms{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));
  gap:10px;margin:0 0 10px}
.term{background:var(--panel);border:1px solid var(--border);border-radius:3px;
  padding:10px 12px;border-left:3px solid var(--accent)}
.term .k{font-size:10.5px;letter-spacing:.09em;text-transform:uppercase;
  color:var(--muted)}
.term .v{font-size:22px;font-variant-numeric:tabular-nums;color:var(--ink)}
.term .u{font-size:11px;color:var(--sub);margin-left:3px}
.term .w{font-size:11px;color:var(--sub);line-height:1.4;margin-top:4px}
.term.unknown{border-left-color:var(--accent-alt)}
.term.unknown .v{color:var(--accent-alt);font-size:15px}
.total{background:var(--panel);border:1px solid var(--border-strong);
  border-radius:3px;padding:13px 15px;margin:0 0 16px}
.total .v{font-size:30px;font-variant-numeric:tabular-nums;color:var(--ink)}
.verdict{border-left:3px solid var(--border-strong);padding:11px 14px;
  background:var(--panel);border-radius:0 3px 3px 0;font-size:14px;
  line-height:1.5;color:var(--sub)}
.verdict.good{border-left-color:var(--good)}
.verdict.bad{border-left-color:var(--accent-alt)}
.verdict b{color:var(--ink)}
.figs{display:grid;grid-template-columns:repeat(auto-fit,minmax(248px,1fr));
  gap:14px;margin-top:8px}
.fig-c{background:var(--panel);border:1px solid var(--border);border-radius:3px;
  padding:9px}
.fig-c img{width:100%;height:auto;display:block;background:#fff;border-radius:2px}
.fig-c .cap{font-size:10.5px;color:var(--muted);margin-top:6px;line-height:1.4}
.note{border-left:3px solid var(--accent-alt);background:var(--panel);
  padding:11px 14px;margin:14px 0;font-size:13px;color:var(--sub);line-height:1.5}
.note b{color:var(--ink)}
.sz button.preset{background:var(--panel);color:var(--ink);
  border:1px solid var(--accent);border-radius:3px;padding:8px 14px;
  cursor:pointer;font:inherit;font-size:13px}
</style>"""


BODY = """
<div class="sz">

  <h2>A + B + C + D</h2>
  <p class="lede">The force required to operate a globe valve is the sum of
  four terms. Change an input and watch which term moves.</p>

  <div class="grid">
    <div class="f"><label for="port">Port diameter (in)</label>
      <select id="port"></select></div>
    <div class="f"><label for="bal">Valve style</label>
      <select id="bal">
        <option value="0">Single-seated, unbalanced</option>
        <option value="1">Balanced</option>
      </select></div>
    <div class="f"><label for="dp">Shutoff differential (psi)</label>
      <input id="dp" type="number" value="100" min="0" step="10"></div>
    <div class="f"><label for="lk">Leak class</label>
      <select id="lk">
        <option>I</option><option>II</option><option>III</option>
        <option selected>IV</option><option>V</option><option>VI</option>
      </select></div>
    <div class="f"><label for="stem">Stem size (in)</label>
      <select id="stem"></select></div>
    <div class="f"><label for="pack">Packing</label>
      <select id="pack">
        <option value="ptfe-single">PTFE, single</option>
        <option value="ptfe-double">PTFE, double</option>
        <option value="graphite">Graphite ribbon / filament</option>
      </select></div>
    <div class="f" id="clsWrap" hidden><label for="cls">Pressure class</label>
      <select id="cls"></select></div>
    <div class="f"><label for="addl">Additional, D (lbf)</label>
      <input id="addl" type="number" value="0" min="0" step="25"></div>
  </div>

  <div class="terms" id="terms"></div>
  <div class="total"><div class="k" style="font-size:10.5px;letter-spacing:.09em;
    text-transform:uppercase;color:var(--muted)">Total force required</div>
    <div><span class="v" id="total">&mdash;</span><span class="u">lbf</span></div>
  </div>

  <h2>Now select an actuator</h2>
  <p class="lede">Knowing the required force is not the same as selecting an
  actuator. For a spring-and-diaphragm air-to-open actuator, what is
  available at the start of travel is the <em>precompression</em> &mdash; and
  the Handbook is specific about which two pressures set it.</p>

  <div class="grid">
    <div class="f"><label for="area">Diaphragm area (sq in)</label>
      <input id="area" type="number" value="100" min="1" step="5"></div>
    <div class="f"><label for="bsLo">Bench set, lower (psig)</label>
      <input id="bsLo" type="number" value="6" min="0" step="1"></div>
    <div class="f"><label for="bsHi">Bench set, upper (psig)</label>
      <input id="bsHi" type="number" value="15" min="0" step="1"></div>
    <div class="f"><label for="opLo">Operating range start (psig)</label>
      <input id="opLo" type="number" value="3" min="0" step="1"></div>
  </div>

  <div class="verdict" id="verdict">&mdash;</div>

  <div class="note">
    <b>Bigger is not safer.</b> The Handbook names the opposite risk in the
    same section: an actuator that supplies too much force can buckle the
    stem, bend it enough to cause a leak, or damage valve internals. Actuator
    selection is a match to a target, not a maximum.
  </div>

  <p style="margin:14px 0 0"><button class="preset" id="preset" type="button">
    Load the Handbook&rsquo;s worked example</button></p>

  <h2>Where every number comes from</h2>
  <p class="lede">Nothing on this page is interpolated. These are the printed
  tables the inputs read from.</p>
  <div class="figs">
    <div class="fig-c"><img src="%(unbalance)s" alt="Typical unbalance areas">
      <div class="cap">%(loc_unbalance)s</div></div>
    <div class="fig-c"><img src="%(seatload)s" alt="Recommended seat load">
      <div class="cap">%(loc_seatload)s</div></div>
    <div class="fig-c"><img src="%(seatgraph)s" alt="Minimum required seat load">
      <div class="cap">%(loc_seatgraph)s</div></div>
    <div class="fig-c"><img src="%(packing)s" alt="Typical packing friction">
      <div class="cap">%(loc_packing)s</div></div>
  </div>

</div>
"""


PAGE_JS = """
/* ---- the lesson's own wiring -------------------------------------- */
(function(){
  var $ = function(id){ return document.getElementById(id); };
  var fmt = function(v, d){ return (v === null || v === undefined ||
    !isFinite(v)) ? '\\u2014' : v.toFixed(d === undefined ? 0 : d); };

  Sizing.UNBALANCE_AREA.forEach(function(r){
    var o = document.createElement('option');
    o.value = r.port; o.textContent = r.port;
    if (r.port === '4-3/8') o.selected = true;
    $('port').appendChild(o);
  });
  Object.keys(Sizing.PACKING_FRICTION).forEach(function(s){
    var o = document.createElement('option');
    o.value = s; o.textContent = s;
    if (s === '3/4') o.selected = true;
    $('stem').appendChild(o);
  });

  function refreshClasses(){
    var stem = $('stem').value;
    var g = Sizing.PACKING_FRICTION[stem].graphite;
    var keys = Object.keys(g);
    $('clsWrap').hidden = ($('pack').value !== 'graphite');
    $('cls').innerHTML = '';
    keys.forEach(function(k){
      var o = document.createElement('option');
      o.value = k; o.textContent = k; $('cls').appendChild(o);
    });
    if (!keys.length && $('pack').value === 'graphite'){
      var o = document.createElement('option');
      o.value = ''; o.textContent = 'none listed'; $('cls').appendChild(o);
    }
  }

  function term(k, lbf, why, cls){
    return '<div class="term' + (cls ? ' ' + cls : '') + '">' +
      '<div class="k">' + k + '</div>' +
      '<div><span class="v">' + (lbf === null ? 'not knowable' : fmt(lbf)) +
      '</span>' + (lbf === null ? '' : '<span class="u">lbf</span>') + '</div>' +
      '<div class="w">' + why + '</div></div>';
  }

  function render(){
    var spec = {
      port: $('port').value,
      balanced: $('bal').value === '1',
      netDifferentialPsi: Number($('dp').value) || 0,
      leakClass: $('lk').value,
      stemSize: $('stem').value,
      packingType: $('pack').value,
      pressureClass: Number($('cls').value) || undefined,
      additionalLbf: Number($('addl').value) || 0
    };
    var out = [], r = null;
    try {
      r = Sizing.requiredForce(spec);
      out.push(term('A \\u00b7 unbalance', r.A.lbf,
        spec.netDifferentialPsi + ' psi \\u00d7 ' + r.A.area_sqin +
        ' sq in, Figure 5.2'));
      out.push(term('B \\u00b7 seat load', r.B.lbf,
        r.B.lbf === null ? r.B.reason
          : r.B.perInch + ' lb/in \\u00d7 ' + r.B.circumference.toFixed(2) +
            ' in circumference',
        r.B.lbf === null ? 'unknown' : ''));
      out.push(term('C \\u00b7 packing friction', r.C.lbf,
        'Figure 5.5, ' + spec.stemSize + ' in stem'));
      out.push(term('D \\u00b7 additional', r.D,
        'supplied by the manufacturer, \\u00a75.11.1.4'));
      $('total').textContent = r.total === null ? 'withheld' : fmt(r.total);
    } catch (e) {
      out.push(term('refused', null, e.message, 'unknown'));
      $('total').textContent = 'withheld';
    }
    $('terms').innerHTML = out.join('');

    var area = Number($('area').value) || 0;
    var p = Sizing.precompression(Number($('bsLo').value) || 0,
                                  Number($('opLo').value) || 0, area);
    var v = $('verdict');
    if (!r || r.total === null){
      v.className = 'verdict';
      v.innerHTML = 'Precompression is <b>' + fmt(p.differentialPsi, 1) +
        ' psig \\u00d7 ' + fmt(area) + ' sq in = ' + fmt(p.lbf) + ' lbf</b>' +
        ' \\u2014 but the required force is not knowable from the inputs above,' +
        ' so there is nothing to compare it against.';
    } else {
      var c = Sizing.check(r.total, p.lbf);
      v.className = 'verdict ' + (c.adequate ? 'good' : 'bad');
      v.innerHTML = 'Precompression is the difference between the lower end of' +
        ' the bench set and the start of the operating range: <b>' +
        fmt(Number($('bsLo').value), 0) + ' \\u2212 ' +
        fmt(Number($('opLo').value), 0) + ' = ' +
        fmt(p.differentialPsi, 0) + ' psig</b>, so <b>' +
        fmt(p.differentialPsi, 0) + ' \\u00d7 ' + fmt(area) + ' = ' +
        fmt(p.lbf) + ' lbf</b> is available. ' +
        (c.adequate
          ? 'That exceeds the ' + fmt(r.total) + ' lbf required by ' +
            fmt(c.marginLbf) + ' lbf \\u2014 an adequate selection.'
          : 'That is ' + fmt(Math.abs(c.marginLbf)) + ' lbf SHORT of the ' +
            fmt(r.total) + ' lbf required.');
    }
  }

  ['port','bal','dp','lk','stem','pack','cls','addl','area','bsLo','bsHi','opLo']
    .forEach(function(id){
      $(id).addEventListener('input', function(){
        if (id === 'stem' || id === 'pack') refreshClasses();
        render();
      });
    });

  $('preset').addEventListener('click', function(){
    /* The Handbook's own example, \\u00a75.11.2 p.126. The required force
       there is SUPPOSED (275 lbf), not derived -- so this sets the
       actuator side to the published figures and leaves the force build
       where the learner had it. */
    $('area').value = 100; $('bsLo').value = 6; $('bsHi').value = 15;
    $('opLo').value = 3;
    render();
  });

  refreshClasses();
  render();
})();
"""


if __name__ == "__main__":
    main()
