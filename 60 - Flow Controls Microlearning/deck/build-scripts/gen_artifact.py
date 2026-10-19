# -*- coding: utf-8 -*-
"""Generate the FCV Model Ledger artifact."""
import io, os, re, html, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import course_models as CM

ROOT = os.path.join(os.environ["USERPROFILE"], "Documents-Local", "Projects", "EmersonWorkbench")
SRC = os.path.join(ROOT, "10 - Courses", "14101 Valve Trim and Body Maintenance",
                   "Curriculum — 14101.md")
OUT = os.path.join(HERE, "model-ledger.html")

MICRO = {"explain-actuator-action": "01 Principle of operation",
         "identify-sd-construction": "01 Principle of operation",
         "read-nameplate": "02 Spring adjuster setting",
         "set-spring-adjuster": "02 Spring adjuster setting",
         "bench-set": "03 Bench set verification",
         "verify-bench-set": "03 Bench set verification",
         "set-travel": "04 Travel setting",
         "mount-on-valve": "04 Travel setting",
         "install-stem-connector": "04 Travel setting",
         "explain-excluded-forces": "04 Travel setting"}

MODLABEL = {
 "ch1-m1": "Reading a Valve's Specifications",
 "ch2-m1": "Valve Bodies, Plugs & Seating",
 "ch2-m2": "Plug Guiding, Cages & Flow Characteristics",
 "ch2-m3": "easy-e Trim Seals & Packing",
 "ch2-m4": "Body Disassembly & Seal Replacement",
 "ch2-m5": "Valve Lapping",
 "ch2-m6": "Packing Replacement & Adjustment",
 "ch2-m7": "Reassembly & Gaskets",
 "ch3-m1": "Actuator Action, Fail Mode & Bench Set",
 "ch3-m4": "Fisher 667 — Identify & Bench Set",
 "ch3-m5": "Fisher 667 — Mount & Service",
 "ch3-m6": "Deadband",
 "ch4": "Piston actuator — stubs",
 "ch4-m1": "Piston actuator operation & fail action",
 "ch4-m2": "Fisher 585C / 685 double-acting actuators",
 "ch4-m3": "585C maintenance & travel setting",
 # DVC6200, mapped 2026-10-17 from the course's own nine modules.
 "ch11-m1": "Principle of operation & diagnostic tiering",
 "ch11-m2": "DVC6200 components",
 "ch11-m3": "Networking & configurators",
 "ch11-m4": "Mounting the DVC6200",
 "ch12-m1": "Connecting with ValveLink Mobile",
 "ch12-m2": "Instrument mode",
 "ch13-m1": "Setup Wizard & guided setup",
 "ch13-m2": "Auto travel calibration",
 "ch13-m3": "Manual travel & relay calibration",
}

# ---------- competencies from the registry ----------
s = io.open(SRC, encoding="utf-8").read()
blocks = re.findall(r"### `mnt\.(\w[\w-]*)\.\*`\s*\n+```yaml\n(.*?)```", s, re.S)
comps = []
for area, body in blocks:
    modkey, label = "", ""
    cid = bloom = None
    for line in body.split("\n"):
        m = re.match(r"\s*#\s*(ch\S*)(.*)$", line)
        if m:
            modkey = m.group(1).strip()
            rest = m.group(2)
            label = MODLABEL.get(modkey, "")
            if "retrofit" in rest:
                modkey, label = "ch3-m2 / m3", "657 — Identify & Bench Set; Mount & Service"
            continue
        m = re.match(r"\s*-\s*\{\s*id:\s*mnt\.[\w-]+\.([\w-]+),\s*bloom:\s*(\w+),", line)
        if m:
            cid, bloom = m.group(1), m.group(2)
            continue
        m2 = re.match(r'\s*statement:\s*"(.*)"\s*\}', line)
        if m2 and cid:
            if area == "valve-body":
                model = "easy-e sliding-stem body"
            elif area == "dvc6200":
                model = "DVC6200"
            elif area == "667":
                model = "667 spring & diaphragm, reverse"
            elif area == "585c":
                model = "585C / 685 piston"
            elif modkey.startswith("ch4"):
                model = "585C / 685 piston"
            else:
                model = "657 spring & diaphragm, direct"
            comps.append({"model": model, "mod": modkey,
                          "label": label or MODLABEL.get(modkey, modkey),
                          "id": cid, "bloom": bloom, "stmt": m2.group(1),
                          "micro": MICRO.get(cid, "")})
            cid = None

mods = CM.modules()
by_model_mods = {}
for m in mods:
    by_model_mods.setdefault(m["model"], []).append(m)
by_model_comps = {}
for c in comps:
    by_model_comps.setdefault(c["model"], []).append(c)


def esc(x):
    return html.escape(x, quote=False)


# ---------- tab 1 rows ----------
rows, n = [], 0
for bi, (model, note) in enumerate(CM.MODEL_ORDER):
    mlist = by_model_mods.get(model, [])
    clist = by_model_comps.get(model, [])
    covered = sum(1 for c in clist if c["micro"])
    nmicros = len(set(c["micro"] for c in clist if c["micro"]))
    bid = "b%d" % bi
    open_ = bi == 0
    bits = ['<span class="n">%d</span> module%s' % (len(mlist), "" if len(mlist) == 1 else "s")]
    if clist:
        bits.append('<span class="n">%d</span> competencies' % len(clist))
    if covered:
        bits.append('<span class="pill cov">%d of %d covered</span>' % (covered, len(clist)))
        bits.append('<span class="pill built">%d micros built</span>' % nmicros)
    if not clist:
        bits.append('<span class="pill none">not mapped</span>')
    if note:
        bits.append('<span class="gnote">%s</span>' % esc(note))
    rows.append(
        '<tr class="group%s" data-band="%s"><th colspan="6">'
        '<button class="bandbtn" aria-expanded="%s" data-band="%s">'
        '<span class="chev" aria-hidden="true"></span>'
        '<span class="gname">%s</span><span class="gmeta">%s</span></button>'
        '</th></tr>'
        % ("" if open_ else " closed", bid, "true" if open_ else "false", bid,
           esc(model), " · ".join(bits)))

    for c in clist:
        n += 1
        micro = ('<span class="pill built">%s</span>' % esc(c["micro"])) if c["micro"] \
                else '<span class="pill none">not yet</span>'
        rows.append(
            '<tr class="r" data-band="%s"%s><td class="num">%d</td>'
            '<td class="mono id">%s</td>'
            '<td class="mod"><span class="modkey mono">%s</span>'
            '<span class="modname">%s</span></td>'
            '<td><span class="bloom b-%s">%s</span></td>'
            '<td class="stmt">%s</td><td class="micro">%s</td></tr>'
            % (bid, "" if open_ else ' hidden', n, esc(c["id"]), esc(c["mod"]),
               esc(c["label"]), c["bloom"], c["bloom"], esc(c["stmt"]), micro))

    if not clist:
        for m in mlist:
            rows.append(
                '<tr class="r unmapped" data-band="%s"%s><td class="num">—</td>'
                '<td class="unm" colspan="2">%s</td>'
                '<td><span class="bloom b-none">module</span></td>'
                '<td class="stmt muted">No competency list yet — '
                'the map reaches chapter 3 only.</td>'
                '<td class="micro"><span class="pill none">not yet</span></td></tr>'
                % (bid, "" if open_ else ' hidden', esc(m["module"])))

# ---------- tab 2 ----------
SEQ = [
 (1,"657 spring &amp; diaphragm, direct","13","7","built","The proof. Serves 1400, 14102, 1450, 1427, 13101, 13102, 1350"),
 (2,"easy-e sliding-stem body","25","6","","The stage every sliding-stem micro is performed on. Largest single model"),
 (3,"DVC6200","18","9","","Highest reuse in the catalogue. 1751, 1752 and 1759 ride almost entirely on it. 35 competencies mapped 2026-10-17, so this is derived rather than estimated"),
 (4,"667 spring &amp; diaphragm, reverse","6","4","","Cheapest second actuator — it shares the 657's architecture but NOT its competencies: reverse-acting means loading pressure lifts the stem, and it has a seal bushing the 657 has not. 12 competencies mapped 2026-10-17, so this is derived rather than estimated"),
 (5,"585C / 685 piston","5","4","","Completes the sliding-stem set. <b>14102 complete</b>"),
 (6,"I/P transducer 546 / 646 / 846 / i2P-100","5*","3","new","Opens 17101"),
 (7,"3582 / 3600 positioner","6*","3","","Opens 17101"),
 (8,"3610J / 3620J positioner","3*","2","new","<b>17101 complete</b>"),
 (9,"V150 Vee-Ball","7*","2","","Largest rotary body"),
 (10,"8580 high-performance butterfly","4*","2","",""),
 (11,"9500 traditional butterfly","4*","1","","1400 only"),
 (12,"V500 / CV500 eccentric plug","4*","1","","1400 only"),
 (13,"2052 rotary spring &amp; diaphragm","4*","2","",""),
 (14,"1052 rotary spring &amp; diaphragm","4*","2","",""),
 (15,"1061 rotary piston","4*","2","","<b>1400 complete</b>"),
 (16,"Trip valve / volume booster 377, VBL","3*","2","new","<b>1450 complete</b>"),
 (17,"DVC7K","6*","1","new","<b>13103 complete</b>"),
 (18,"249 displacer level sensor","4*","1","new",""),
 (19,"2500 / 2500T / 2502 level controller","6*","1","new","<b>1730 complete</b>. The only family outside the valve-assembly set"),
]
COURSES = [
 ("1400","Valve Trim &amp; Body Maintenance","13","13","15"),
 ("14102","Sliding Stem Valve Maintenance","5","0","5"),
 ("17101","Control Valve Instrumentation","5","2","8"),
 ("1450","Valve &amp; Instrument Troubleshooting","15","1","16"),
 ("1751","FIELDVUE + Mobile","3","0","5"),
 ("1752","ValveLink Solo","3","0","5"),
 ("1759","Advanced Diagnostics","2","0","5"),
 ("1427","Nuclear Data Acquisition — Basic","6","0","16"),
 ("1428","Nuclear Data Acquisition — Advanced","3","0","5"),
 ("13101","Valve Engineering Basic (FF2)","6","0","15"),
 ("13102","Basic Valve Engineering (FSM)","6","0","15"),
 ("13103","Process Control Loop Introduction","2","1","17"),
 ("1350","Control Valve Engineering III","5","0","15"),
 ("1730","Pneumatic Level Controller","2","2","19"),
]
srows = []
for num, model, micros, courses, flag, note in SEQ:
    cls = "built" if flag == "built" else ("new" if flag == "new" else "")
    tag = ('<span class="pill built">4 built</span>' if flag == "built"
           else '<span class="pill new">new model</span>' if flag == "new" else "")
    srows.append('<tr class="%s"><td class="seq mono">%02d</td><td class="model">%s %s</td>'
                 '<td class="num mono">%s</td><td class="num mono">%s</td>'
                 '<td class="note">%s</td></tr>' % (cls, num, model, tag, micros, courses, note))
krows = []
for code, name, m, new, step in COURSES:
    z = ' class="zero"' if new == "0" else ""
    krows.append('<tr><td class="mono code">%s</td><td>%s</td><td class="num mono">%s</td>'
                 '<td class="num mono"%s>%s</td><td class="num mono">%s</td></tr>'
                 % (code, name, m, z, new, step))

nmodels = len([x for x in CM.MODEL_ORDER if x[0] != "Rotary valve packing"])
nbuilt = len(set(c["micro"] for c in comps if c["micro"]))
ncovered = sum(1 for c in comps if c["micro"])

# Estimate of total competencies: rate from the FULLY mapped modules only.
# ch3-m6 and the ch4 stubs are named-only and under-specified, so they are
# excluded from the rate rather than diluting it.
NAMED_ONLY = {"ch3-m6"}   # ch4 dropped 2026-10-17: its three modules carry a
                          # real mnt.585c.* map now, so they count toward the rate
full = [c for c in comps if c["mod"] not in NAMED_ONLY]
FULL_MODULES = 25          # ch1-m1, ch2-m1..m7, ch3-m1, ch3-m2, ch3-m3 = 11,
                           # plus ch4-m1..m3, the 585C, mapped 2026-10-17,
                           # plus ch3-m4 and ch3-m5, the 667, mapped 2026-10-17,
                           # plus the nine DVC6200 modules mapped 2026-10-17.
                           # The rate now rests on 20 of 46 modules rather
                           # than 11, so the estimate is grounded in nearly
                           # half the course instead of a quarter.
rate = len(full) / FULL_MODULES
nest = int(round(len(mods) * rate / 5.0) * 5)
print("rate %.2f comp/module from %d comps over %d modules -> est %d"
      % (rate, len(full), FULL_MODULES, nest))

TPL = io.open(os.path.join(HERE, "ledger-template.html"), encoding="utf-8").read()
TPL = (TPL.replace("__ROWS__", "\n".join(rows))
          .replace("__SROWS__", "\n".join(srows))
          .replace("__KROWS__", "\n".join(krows))
          .replace("__NMODULES__", str(len(mods)))
          .replace("__NCOMPS__", str(len(comps)))
          .replace("__NBUILT__", str(nbuilt))
          .replace("__NMODELS__", str(nmodels))
          .replace("__NEST__", str(nest))
          .replace("__RATE__", "%.1f" % rate))
io.open(OUT, "w", encoding="utf-8", newline="\n").write(TPL)
print("wrote", OUT)
print("bands:", len(CM.MODEL_ORDER), "modules:", len(mods),
      "competencies:", len(comps), "rows:", len(rows))
