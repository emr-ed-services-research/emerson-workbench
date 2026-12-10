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
import json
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


NL = chr(10)
WPM = 145.0

# ===================================================================
# THE LESSON
# ===================================================================
# ONE lesson, and the scope is the request: the A + B + C + D force
# build, where each number comes from, and the Handbook's own closing
# check. Franz, 2026-12-10: "let's make sure that we keep our scope
# narrow on this topic and make the micro about what we have
# specifically been asked to accomplish."
#
# The draft in `REVIEW -- outline, storyboard, narration.md` had three
# lessons -- "The four terms", "Build the force", "An adequate
# selection". Those split one idea into an exposition, a repeat and a
# different subject. They are superseded by this.
#
# THE TABLE IS THE LESSON. Each beat lights one term and says three
# things: what the force is, where its number is printed, and what
# moves it. `set` changes a real control so the learner WATCHES a term
# move rather than being told it would -- which is the only thing here
# that is doing rather than telling.
#
# The register is Franz's: objective statements, no second person, no
# asides, no sign-off; describe a mechanism rather than assert
# authority; prefer the operational phrase to the closed one.

# FIVE LESSONS, ONE PER LETTER, AND THE CHECK. Franz, 2026-12-10: "we
# need 4 lessons, 1 for each letter, A, B, C, and D." He was right and
# the single 3:12 stream this replaces was not: it ran four distinct
# subjects together, so the rail -- which is this micro's table of
# contents -- indexed nothing. Narrow scope does not mean one lesson.
#
# The fifth exists because precompression belongs to no letter and the
# build plan asks for it explicitly. Burying it in an end card loses
# the point the whole calculation is for.
#
# Each lesson stands alone and sets the state it needs, because the
# rail lets a learner enter at any of them.
#
# `set` writes into the page's OWN control and fires the `input` event
# the page already listens to, so a demonstration is the calculator
# changing, not a claim about what it would do.

LESSON_A = [
    {"focus": None, "set": [["bal", "0"], ["lk", "IV"],
                            ["pack", "ptfe-single"]], "text":
     "The total force a globe valve requires is the sum of four terms. "
     "The Handbook prints it as an equation: total force required "
     "equals A plus B plus C plus D."},
    {"focus": 0, "text":
     "When the valve is shut, the process fluid is still pushing on the "
     "plug. Pressure is higher on one side than the other, and that "
     "difference acts to move the plug off its seat. The actuator holds "
     "against it. The term is called unbalance because the pressure "
     "across the plug is not balanced."},
    {"focus": 0, "text":
     "Its size is the net pressure differential at shutoff acting on "
     "the net unbalance area of the plug. Figure five point two "
     "publishes that area by port diameter, for unbalanced valves in a "
     "flow-up configuration and balanced valves in a flow-down one."},
    {"focus": 0, "set": [["bal", "1"]], "text":
     "A balanced plug carries passages that let pressure equalise "
     "across it, and the standard arrangement puts the flow down. At "
     "shutoff the process force then acts across the plug rather than "
     "along the stem against the actuator. The area does not fall to "
     "nothing, because the stem still occupies part of it."},
]

LESSON_B = [
    {"focus": 1, "set": [["bal", "0"], ["lk", "IV"]], "text":
     "Closing a valve is not only a matter of bringing the plug to the "
     "seat. The plug has to be pressed into the seat hard enough to "
     "stop process passing. B is that press: the total force exerted "
     "against a fully closed plug."},
    {"focus": 1, "text":
     "How hard depends on the shutoff class the valve is specified to. "
     "A tighter shutoff is bought with more force. Figure five point "
     "four quotes the quantity in pounds per lineal inch of port "
     "circumference, so a larger port costs more force for the same "
     "tightness."},
    {"focus": 1, "set": [["lk", "VI"]], "text":
     "Class two asks twenty pounds per lineal inch. Class four asks "
     "forty up to a four and three-eighths inch port, and eighty above "
     "it. Class six, a metal seat, asks three hundred."},
    {"focus": 1, "set": [["lk", "V"]], "text":
     "Two classes carry no figure of their own. Class one is whatever a "
     "user specification requires, and class five is referred to the "
     "valve’s own unbalance area. Where the source prints no number, "
     "the total is withheld rather than estimated."},
]

LESSON_C = [
    {"focus": 2, "set": [["lk", "IV"], ["pack", "ptfe-single"]], "text":
     "The packing is the seal where the stem passes out through the "
     "bonnet, and it is what keeps process from escaping along the "
     "stem. It grips the stem to do that, and the actuator has to move "
     "the stem through that grip. C is the force needed to overcome "
     "it."},
    {"focus": 2, "text":
     "Figure five point five publishes typical values by stem size and "
     "packing type. The value is typical rather than fixed, because the "
     "grip depends on how hard the packing is compressed by the process "
     "and by the bolting."},
    {"focus": 2, "set": [["pack", "graphite"]], "text":
     "Packing choice therefore carries a force cost. Graphite and "
     "live-loaded designs grip harder than a single PTFE arrangement, "
     "and the term rises with them."},
]

LESSON_D = [
    {"focus": 3, "set": [["pack", "ptfe-single"]], "text":
     "Some constructions require force beyond the first three terms. A "
     "bellows seal has to be flexed. Unusual seals add friction of "
     "their own. Soft metal seats need extra force to seat properly. D "
     "collects whatever a particular construction adds."},
    {"focus": 3, "text":
     "No table covers these, because they belong to the construction "
     "rather than to the service. Section five point eleven point one "
     "point four assigns the figure to the manufacturer, who either "
     "supplies it or accounts for it when sizing the actuator. On this "
     "page D is a value to enter rather than a value to look up."},
]

LESSON_E = [
    {"focus": "total", "set": [["lk", "IV"], ["pack", "ptfe-single"],
                               ["bal", "0"]], "text":
     "A plus B plus C plus D gives the force the valve demands. It says "
     "nothing about whether a given actuator can supply it."},
    {"focus": "actuator", "text":
     "The actuator’s own numbers come from a different place. "
     "Effective diaphragm area is published for an actuator size. Bench "
     "set is stated for a particular valve and actuator assembly. "
     "Neither is calculated from the service."},
    {"focus": "actuator", "text":
     "For a spring-and-diaphragm air-to-open actuator, what is "
     "available at the start of the stroke is set by how far the spring "
     "is already compressed: the difference between the lower end of "
     "the bench set and the start of the operating range, acting across "
     "the diaphragm area."},
    {"focus": "verdict", "preset": True, "text":
     "The Handbook works its example at one hundred square inches, a "
     "bench set of six to fifteen psig, and an operating range starting "
     "at three. Six minus three is three psig, and three psig across "
     "one hundred square inches gives three hundred pounds."},
    {"focus": "verdict", "text":
     "That covers the two hundred and seventy five pounds the example "
     "supposes. The build on screen is a different valve asking for "
     "more, and the same actuator falls short. The page shows by how "
     "much."},
]

LESSONS = [
    {"name": "A · Unbalance force", "segments": LESSON_A},
    {"name": "B · Seat load", "segments": LESSON_B},
    {"name": "C · Packing friction", "segments": LESSON_C},
    {"name": "D · Additional forces", "segments": LESSON_D},
    {"name": "Is the actuator adequate?", "segments": LESSON_E},
]


def seconds_for(text):
    """Derived, never authored. Rewrite a line and it re-times."""
    return len(text.split()) / WPM * 60.0



LESSON_JS = """
/* ---- the lesson -------------------------------------------------
   playback.js is the 657's engine, embedded whole. This supplies the
   five functions it asks for, plus CHOREO, which build.py generates
   index-aligned with TIMING.

   A BEAT DRIVES THE REAL CONTROLS. `set` writes a value into the
   page's own input and dispatches the `input` event the page already
   listens to, so the lesson changes the calculator the same way a
   learner would and the page re-renders itself. Nothing is simulated,
   and there is no second copy of the model to drift.

   NOTHING MOVES ON ITS OWN -- carried from Stem and Plug: a beat is a
   still state and a change of beat is a cut.
*/
(function(){
  var $ = function(id){ return document.getElementById(id); };

  /* TEMPORARY, AND IT DELETES CLEANLY. playback.js clocks itself off an
     <audio> element and no narration has been rendered -- that spends
     Synthesia credits and needs written approval. When the tracks land,
     set SECTIONS[0].audioSrc and delete this. */
  function makeSilentClock(){
    var t = 0, running = false, timer = null, src = '', attrs = {};
    return {
      get currentTime(){ return t; },
      set currentTime(v){ t = Number(v) || 0; },
      get src(){ return src; },
      set src(v){ src = v; },
      play: function(){
        running = true;
        if (!timer) timer = setInterval(function(){ if (running) t += 0.05; }, 50);
        return Promise.resolve();
      },
      pause: function(){ running = false; },
      getAttribute: function(k){ return attrs[k]; },
      setAttribute: function(k, v){ attrs[k] = v; }
    };
  }
  audio = makeSilentClock();

  function setControl(id, value){
    var el = $(id);
    if (!el) return;
    el.value = value;
    el.dispatchEvent(new Event('input', {bubbles: true}));
  }

  function applyBeat(c){
    (c.set || []).forEach(function(pair){ setControl(pair[0], pair[1]); });
    if (c.preset && $('preset')) $('preset').click();

    /* the four term cards are rendered in A B C D order into #terms */
    var terms = document.querySelectorAll('#terms .term');
    Array.prototype.forEach.call(terms, function(el, i){
      el.classList.toggle('is-on', c.focus === i);
    });
    [['total', 'totalWrap'], ['actuator', 'actWrap'],
     ['verdict', 'verdict']].forEach(function(pair){
      var el = $(pair[1]);
      if (el) el.classList.toggle('is-on', c.focus === pair[0]);
    });
  }

  function reset(){ }
  function focus(){ }
  function hl(){ }
  function setInput(){ }
  function update(){ }
  window.reset = reset; window.focus = focus; window.hl = hl;
  window.setInput = setInput; window.update = update;

  window.CHOREO = CHOREO_BEATS.map(function(c){
    return { enter: function(){ applyBeat(c); } };
  });

  applyBeat({focus: null, set: [], preset: false});
})();
"""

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

    # ---- the lesson, timed and written out ---------------------------
    # Durations are DERIVED from word count at 145 wpm, never authored,
    # so a rewrite re-times the rail and the cover with it.
    total = 0.0
    for les in LESSONS:
        secs = sum(seconds_for(g["text"]) for g in les["segments"])
        total += secs
        ok("lesson %-38s %2d segments  %5.1f s  (%d:%02d)"
           % (les["name"], len(les["segments"]), secs,
              int(secs) // 60, int(secs) % 60))
    ok("%d:%02d total, every duration derived at %g wpm"
       % (int(total) // 60, int(total) % 60, WPM))

    sdir = os.path.join(ROOT, "synthesia")
    if not os.path.isdir(sdir):
        os.makedirs(sdir)
    for i, les in enumerate(LESSONS, 1):
        body = (NL + NL).join(g["text"] for g in les["segments"])
        io.open(os.path.join(sdir, "lesson-%02d-script.txt" % i), "w",
                encoding="utf-8", newline=NL).write(body + NL)
        ok("wrote synthesia/lesson-%02d-script.txt (%d words)"
           % (i, len(body.split())))
    for f in sorted(os.listdir(sdir)):
        if (f.startswith("lesson-") and f.endswith("-script.txt")
                and int(f[7:9]) > len(LESSONS)):
            os.remove(os.path.join(sdir, f))
            ok("removed stale synthesia/%s" % f)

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
        "playback": True,
        # SEGMENTS, not a total: scaffold.py builds SECTIONS and TIMING
        # from these and TIMING is what pbFrame() steps through.
        "lessons": [{"name": les["name"],
                     "segments": [{"text": g["text"],
                                   "seconds": seconds_for(g["text"])}
                                  for g in les["segments"]]}
                    for les in LESSONS],
        # THE COVER CARRIES THE ORIENTATION. Splitting one lesson into
        # five dropped the line that framed the whole micro -- "sizing a
        # valve and sizing its actuator are different calculations" --
        # because it belonged to no letter. It is orientation rather
        # than content, so it belongs here, and a learner arriving from
        # Chapter 8 has "sizing" meaning Cv in their head.
        #
        # The second paragraph also lost "the part that catches people",
        # which is the knowing aside the register rules out.
        "welcome": {"body": [
            "Sizing a valve and sizing its actuator are different "
            "calculations. This one finds the thrust a sliding-stem valve "
            "demands of whatever is mounted on it.",
            "Four forces decide it: unbalance, seat load, packing "
            "friction, and whatever else the construction adds. Each is "
            "a lesson, and each names where its number is printed.",
            "Knowing the required force is not the same as selecting an "
            "actuator. The last lesson is that check.",
        ]},
        "outro": {"kicker": "Complete", "title": "Actuator Sizing Inputs",
                  "body": ["A + B + C + D gives you a number. The bench set "
                           "and the operating range tell you whether an "
                           "actuator can deliver it."]},
        "head": STYLE,
        "body": body,
        "script": "<!--SIZING-->",
        "choreo": [{"focus": g.get("focus"),
                    "set": g.get("set", []),
                    "preset": bool(g.get("preset"))}
                   for les in LESSONS for g in les["segments"]],
    })

    # inline the model after the scaffold has written the page, so the
    # scaffold stays ignorant of this lesson's physics
    html = io.open(OUT, encoding="utf-8").read()
    choreo = [{"focus": g.get("focus"),
               "set": g.get("set", []),
               "preset": bool(g.get("preset"))}
              for les in LESSONS for g in les["segments"]]
    html = html.replace(
        "<!--SIZING-->",
        "/* ---- inlined from pipeline/sizing.js. Edit THAT file: the build\n"
        "   re-inlines it and sizing.test.mjs holds it to the Handbook. ---- */\n"
        + sizing_js + chr(10) + PAGE_JS + chr(10)
        + "/* ---- the lesson. CHOREO is index-aligned with TIMING: both\n"
        "   come out of LESSONS in the same pass. ---- */\n"
        + "const CHOREO_BEATS = " + json.dumps(choreo, indent=1) + ";"
        + chr(10) + LESSON_JS)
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
/* The four forces, named before anything is calculated. */
.sz ol.forces{list-style:none;margin:0 0 16px;padding:0;
  display:grid;gap:7px}
.sz ol.forces li{display:grid;grid-template-columns:26px 1fr;
  gap:4px 10px;align-items:baseline;
  padding:8px 11px;background:var(--panel);
  border:1px solid var(--border);border-radius:6px}
.sz ol.forces b{font-family:var(--display);font-size:17px;
  color:var(--accent);line-height:1}
.sz ol.forces span{color:var(--ink);font-size:14.5px;line-height:1.4}
.sz ol.forces em{grid-column:2;font-style:normal;font-size:11.5px;
  color:var(--muted);letter-spacing:.02em}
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

/* ---- the lesson's focus ------------------------------------------
   A beat lights one part of the page. The accent is the only thing
   using it, so there is never a question about what the narration is
   naming. Nothing animates -- a change of beat is a cut. */
.term.is-on{ border-color:var(--accent);
  background:color-mix(in srgb, var(--accent) 12%, var(--panel)); }
#totalWrap.is-on, #actWrap.is-on{ box-shadow:0 0 0 2px var(--accent);
  border-radius:8px; }
#verdict.is-on{ box-shadow:0 0 0 2px var(--accent); }

/* The spoken line, bottom left, as Stem and Plug has it. No audio is
   rendered yet, so the caption is how the pacing gets reviewed. */
#cap{ position:fixed; z-index:7; pointer-events:none;
  left:var(--sheet-inset);
  bottom:calc(var(--tb-h) + var(--sheet-inset) + 14px);
  width:min(46ch, 34vw); box-sizing:border-box;
  padding:13px 17px; background:var(--panel);
  border:1px solid var(--border); border-left:3px solid var(--accent);
  border-radius:4px; color:var(--ink); font-size:15px; line-height:1.5; }
#cap:empty{ display:none; }
#pb-audio{ display:none; }
#pb-status{ position:fixed; z-index:8; right:calc(var(--sheet-inset)+60px);
  top:calc(var(--sheet-inset)+10px); color:var(--accent-alt); font-size:13px; }
#pb-status:empty{ display:none; }
#lessonTransition{ position:fixed; inset:0; z-index:40; display:flex;
  flex-direction:column; align-items:center; justify-content:center; gap:14px;
  background:var(--bg); opacity:0; visibility:hidden;
  transition:opacity .5s ease, visibility .5s; }
#lessonTransition.visible{ opacity:1; visibility:visible; }
#lessonTransition .lt-num{ font:600 13px/1 var(--display);
  letter-spacing:.22em; text-transform:uppercase; color:var(--accent); }
#lessonTransition .lt-title{ font:600 30px/1.2 var(--display);
  color:var(--ink); text-align:center; max-width:22ch; }
</style>"""


BODY = """
<div class="sz">

  <h2>A + B + C + D</h2>
  <p class="lede">The force required to operate a globe valve is the sum of
  four terms. Change an input and watch which term moves.</p>

  <!-- THE FOUR FORCES, NAMED, IN THE HANDBOOK'S OWN WORDS. The page used
       to say "the sum of four terms" and then go straight into the input
       grid, so A, B, C and D appeared first as abbreviated labels on the
       result cards with no statement of what they were. Franz,
       2026-12-10, reading it on a phone: "I'm just not sure where A, B,
       C, and D are listed."

       The letters are the HANDBOOK'S, not ours -- 5.11.1.1 Unbalance
       Force (A), 5.11.1.2 Force to Provide Seat Load (B), and so on --
       and the four lines below are its own list from 5.11.1, quoted
       rather than paraphrased. -->
  <ol class="forces">
    <li><b>A</b><span>Force to overcome static unbalance of the valve
      plug</span><em>&sect;5.11.1.1, Figure 5.2</em></li>
    <li><b>B</b><span>Force to provide a seat load</span>
      <em>&sect;5.11.1.2, Figures 5.3 &amp; 5.4</em></li>
    <li><b>C</b><span>Force to overcome packing friction</span>
      <em>&sect;5.11.1.3, Figure 5.5</em></li>
    <li><b>D</b><span>Additional forces required for certain applications
      or constructions</span><em>&sect;5.11.1.4, supplied by the
      manufacturer</em></li>
  </ol>

  <p class="lede"><b>The inputs below describe the valve</b> &mdash; read
  from its specification. The actuator&rsquo;s own numbers come later, and
  they are a different kind of number.</p>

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
  <div class="total" id="totalWrap"><div class="k" style="font-size:10.5px;letter-spacing:.09em;
    text-transform:uppercase;color:var(--muted)">Total force required</div>
    <div><span class="v" id="total">&mdash;</span><span class="u">lbf</span></div>
  </div>

  <div id="actWrap">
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
  </div>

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
