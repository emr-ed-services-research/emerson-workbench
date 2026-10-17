# -*- coding: utf-8 -*-
"""Build the FCV proposal deck — tables in Tom's style."""
import copy, os, re, sys
from pptx import Presentation
from pptx.util import Emu, Pt

S = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, S)
import content as C
import table_data as T
import exec_data as EX
import tables as TB

SRC = os.path.join(S, "source.pptx")
OUT = os.path.join(os.environ["USERPROFILE"], "Documents-Local", "Projects",
                   "EmersonWorkbench", "00 - Project", "FCV deck",
                   "FCV_Microlearning_Strategy_PROPOSAL.pptx")

prs = Presentation(SRC)
sldIdLst = prs.slides._sldIdLst
orig = list(prs.slides)


def shp(slide, name):
    for s in slide.shapes:
        if s.name == name:
            return s
    return None


def base_run(tf):
    for p in tf.paragraphs:
        if p.runs:
            return p.runs[0]
    return None


def set_lines(shape, lines, size=None):
    tf = shape.text_frame
    br = base_run(tf)
    nm = br.font.name if br is not None else "Arial"
    sz = br.font.size if br is not None else None
    try:
        col = br.font.color.rgb if br is not None else None
    except Exception:
        col = None
    bold0 = br.font.bold if br is not None else None
    for p in list(tf.paragraphs)[1:]:
        p._p.getparent().remove(p._p)
    p0 = tf.paragraphs[0]
    for r in list(p0.runs):
        r._r.getparent().remove(r._r)
    for i, item in enumerate(lines):
        style, text = item if isinstance(item, tuple) else ("", item)
        para = p0 if i == 0 else tf.add_paragraph()
        run = para.add_run()
        run.text = text
        run.font.name = nm or "Arial"
        run.font.size = Pt(size) if size else sz
        run.font.bold = True if style == "b" else bold0
        if col is not None:
            run.font.color.rgb = col
    return shape


def set_text(shape, text):
    return set_lines(shape, [("", text)])


def notes(slide, text):
    slide.notes_slide.notes_text_frame.text = text


def clone_into(dst, src, names):
    out = {}
    for nm in names:
        s = shp(src, nm)
        if s is None:
            continue
        el = copy.deepcopy(s._element)
        dst.shapes._spTree.append(el)
        for s2 in dst.shapes:
            if s2._element is el:
                out[nm] = s2
    return out


DONOR = orig[13]                      # slide 14 — text slots
TABLE_DONOR = None
for s in orig[6].shapes:              # slide 7 — Tom's table
    if s.has_table:
        TABLE_DONOR = s
LAYOUT = prs.slide_masters[0].slide_layouts[0]

FULL_BOX = (411480, 1240000, 12100000, 4450000)


def new_slide():
    sl = prs.slides.add_slide(LAYOUT)
    for ph in list(sl.placeholders):
        ph._element.getparent().remove(ph._element)
    return sl


def table_slide(title, sub, data, foot=None, size=9.0, col_fracs=None, box=None):
    sl = new_slide()
    got = clone_into(sl, DONOR, ["Text 0", "Text 1", "Text 3", "Text 4", "Text 32"])
    set_text(got["Text 0"], title)
    set_text(got["Text 1"], sub)
    set_text(got["Text 3"], "FCV EDUCATION SERVICES")
    set_text(got["Text 4"], " ")
    TB.build(TABLE_DONOR, sl, data, box or FULL_BOX, size=size, col_fracs=col_fracs)
    f = got["Text 32"]
    if foot:
        f.left, f.top = Emu(411480), Emu(5900000)
        f.width, f.height = Emu(12100000), Emu(520000)
        set_lines(f, [("b", foot)], size=9.0)
    else:
        f._element.getparent().remove(f._element)
    return sl


# ---- slide 4 ----
set_text(shp(orig[3], "Title 5"), C.SLIDE4_TITLE)
set_lines(shp(orig[3], "Content Placeholder 6"), C.SLIDE4_BODY)

# ---- exec summaries ----
def fill_exec(slide, spec, slots, size=None):
    set_text(shp(slide, "Shape 3"), spec["title"])
    set_text(shp(slide, "Shape 4"), spec["sub"])
    for i, (a, b, c) in enumerate(slots):
        if i < len(spec["classes"]):
            code, name, bullets, models = spec["classes"][i]
            set_text(shp(slide, a), code)
            set_text(shp(slide, b), name)
            lines = [("", "•  " + x) for x in bullets] + [("", "")] +                     [("b", m) for m in models]
            set_lines(shp(slide, c), lines, size=size)
        else:
            for nm in (a, b, c):
                s = shp(slide, nm)
                if s is not None:
                    set_text(s, "")


fill_exec(orig[11], EX.EXEC1,
          [("Shape 8", "Shape 9", "Shape 11"), ("Shape 14", "Shape 15", "Shape 17"),
           ("Shape 20", "Shape 21", "Shape 23"), ("Shape 26", "Shape 27", "Shape 29"),
           ("Shape 32", "Shape 33", "Shape 35")], size=8.0)

triples = []
for s in orig[12].shapes:
    if s.has_text_frame and s.text_frame.text.strip() in (
            "1751", "1752", "1700", "17101", "1759", "1427", "1428", "14104", "1731"):
        i = int(s.name.split()[-1])
        triples.append(("Shape %d" % i, "Shape %d" % (i + 1), "Shape %d" % (i + 3)))
fill_exec(orig[12], EX.EXEC2, triples, size=7.0)

# ---- per-class slides: list becomes a table ----
PC_BOX = (6144768, 1780000, 4800600, 3700000)
for i, spec in enumerate(C.PER_CLASS):
    sl = orig[13 + i]
    code, title, rationale, header, body, scope, note = spec
    set_text(shp(sl, "Text 0"), title)
    set_text(shp(sl, "Text 1"), rationale)
    set_text(shp(sl, "Text 30"), header)
    data = [["#", "Micro", "Model"]]
    for _, line in body:
        m = re.match(r"(\d\d)\s\s(.*?)\s\s+(\S.*)$", line)
        if m:
            data.append([m.group(1), m.group(2).strip(), m.group(3).strip()])
    TB.build(TABLE_DONOR, sl, data, PC_BOX, size=8.0, col_fracs=[0.075, 0.62, 0.305])
    t31 = shp(sl, "Text 31")
    t31._element.getparent().remove(t31._element)
    set_lines(shp(sl, "Text 32"), [("b", s) for s in scope], size=8.5)
    notes(sl, note)

# ---- new slides ----
val = table_slide(C.VALIDATION["title"], C.VALIDATION["sub"], T.VALIDATION_TBL,
                  foot=T.VALIDATION_FOOT, size=10.0, col_fracs=[0.14, 0.86])
notes(val, C.VALIDATION["notes"])

brg = new_slide()
g = clone_into(brg, DONOR, ["Text 0", "Text 1", "Text 3", "Text 4", "Text 32"])
set_text(g["Text 0"], C.BRIDGE["title"])
set_text(g["Text 1"], C.BRIDGE["sub"])
set_text(g["Text 3"], "FCV EDUCATION SERVICES")
set_text(g["Text 4"], " ")
TB.build(TABLE_DONOR, brg, T.BRIDGE_TBL, (411480, 1400000, 6000000, 2600000),
         size=11.0, col_fracs=[0.3, 0.7])
f = g["Text 32"]
f.left, f.top = Emu(6800000), Emu(1500000)
f.width, f.height = Emu(5700000), Emu(3000000)
set_lines(f, [
    ("b", "1400 is the only course with a competency map —"),
    ("b", "the course broken down to the skill each module teaches."),
    ("", ""),
    ("", "The ten topics listed for this class cover one body type"),
    ("", "and no actuators. They are a sound starting scope."),
    ("", "They are not the course."),
    ("", ""),
    ("", "The other thirteen have course outlines only, so their"),
    ("", "numbers are estimates until the same map is built."),
    ("", "That pass can be run on any of them."),
    ("", ""),
    ("b", "Every per-class slide that follows shows both: the models"),
    ("b", "a course needs, and a starting ten chosen from them."),
], size=11.0)
notes(brg, C.BRIDGE["notes"])

grid = table_slide(C.GRID["title"], C.GRID["sub"], T.GRID_TBL, foot=T.GRID_FOOT,
                   size=9.0, col_fracs=[0.26, 0.66, 0.08])
notes(grid, C.GRID["notes"])

bak = table_slide(C.BACKUP["title"], C.BACKUP["sub"], T.BACKUP_TBL, foot=T.BACKUP_FOOT,
                  size=9.5, col_fracs=[0.26, 0.10, 0.64])
notes(bak, C.BACKUP["notes"])

# ---- prune + reorder ----
keep = {id(orig[3]._element), id(orig[10]._element), id(orig[11]._element), id(orig[12]._element)}
for i in range(13, 27):
    keep.add(id(orig[i]._element))
keep |= {id(x._element) for x in (val, brg, grid, bak)}

for sld in list(prs.slides):
    if id(sld._element) not in keep:
        for sid in list(sldIdLst):
            if prs.slides.part.related_part(sid.rId) is sld.part:
                rid = sid.rId
                sldIdLst.remove(sid)
                prs.slides.part.drop_rel(rid)
                break


def sid_for(slide):
    for sid in list(sldIdLst):
        if prs.slides.part.related_part(sid.rId) is slide.part:
            return sid


order = [orig[3], val, orig[10], brg, orig[11], orig[12], grid] + \
        [orig[13 + i] for i in range(14)] + [bak]
sids = [sid_for(s) for s in order]
for sid in list(sldIdLst):
    sldIdLst.remove(sid)
for sid in sids:
    if sid is not None:
        sldIdLst.append(sid)

os.makedirs(os.path.dirname(OUT), exist_ok=True)
prs.save(OUT)
print("saved:", OUT)

chk = Presentation(OUT)
print("slides:", len(chk.slides._sldIdLst))
for i, sl in enumerate(chk.slides, 1):
    t, tbl = "", ""
    for nm in ("Text 0", "Title 5", "Title 1", "Shape 3"):
        s = shp(sl, nm)
        if s is not None and s.has_text_frame and s.text_frame.text.strip():
            t = s.text_frame.text.strip().split("\n")[0]
            break
    for s in sl.shapes:
        if s.has_table:
            tbl = "  [table %dx%d]" % (len(s.table.rows), len(s.table.columns))
    print("  %2d  %-58s%s" % (i, t[:58], tbl))
