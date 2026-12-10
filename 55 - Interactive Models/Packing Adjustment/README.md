# Packing Adjustment

A ≤5-minute microlearning on **what tells you to stop** when you compress
valve stem packing. Five arrangements, five stopping criteria.

Class **14101**, Valve Trim and Body Maintenance, module `ch2-m6`.
Standalone — not part of the 657's lesson rail.

- **Open:** `packing-adjustment.html` — one self-contained file, opens from
  a plain folder or a link. No server.
- **Build:** `python pipeline/build.py`
- **Check:** `python ../lib/sheet/sync.py packing-adjustment.html` — the
  build runs it and will not ship a page that fails it.

---

## What it is

The learner picks one of five packing arrangements and drags the packing
flange down. Two of the five stop themselves and the page shows the stop:
the follower bottoms, or the Bellevilles go flat. Three of them do not stop
at all, and the page says what it cannot tell them — then names the
document that can.

It is not a friction slider. The first design was *"tighten until the
friction is right"*, a band between leaking and binding, and the
competency rules it out: it names four compression **methods**, not a force
target. `pipeline/build.py`'s docstring carries that reasoning in full.

---

## What is real here

**The method is sourced; the geometry is not, and the page says so on
itself.** Each arrangement, its compression method and its stopping
criterion come from `ch2-cmp-packing-adjustment-by-type` in
`20 - Source Library/Subject-Matter Index — 14101 ch1-ch2.md` (status
`current`, serves `mnt.valve-body.adjust-packing`), with a held document
behind each method: Fisher ET IM `D100398X012` Table 4, ENVIRO-SEAL
bulletin `D101642X012`, HIGH-SEAL bulletin `D101453X012`.

**The packing box is DRAWN, not traced.** Schematic geometry, the same
honest category the cascade lab uses for its tank. That sentence is printed
on the page under the drawing, not only here. The 657's traced `g-pflange`
and `g-belleville` belong to its coupled actuator view; this lesson is
about the bonnet's packing box.

**No torque value and no scale reading appear anywhere on the page.** The
source record's own note is honoured: *"Torque/scale values live in the
manuals, not on the slide."* Printing them would teach a technician to set
packing off a screen.

**The default is sourced too.** The page opens on spring-loaded single PTFE
V-ring, which is the 657 Working Model's own fixed packing — *"the
lowest-friction, most common baseline"*.

---

## The gates

| | What it checks |
|---|---|
| `build.py` figures | every sourced PNG it embeds is actually on disk; a missing file exits the build |
| `lib/sheet/sync.py` | the page is conformed to the Drafting Sheet — six required regions for a microlearning, byte-identical |

Both run from `python pipeline/build.py`. A build that fails either writes
no page.

The sheet gate is wired in because it was **not** wired in for the 667, and
that is the whole reason the 667 drifted from the 657 and had to be
corrected by eye. See rule 3 in `../CLAUDE.md`.

There is **no arithmetic test** here, and nothing to write one against: the
page computes no sourced quantity. Its one number is a percentage of drawn
travel.

---

## Contents

| Path | What it is |
|---|---|
| `packing-adjustment.html` | the built page — the deliverable |
| `Lesson Plan.md` | the competency, the five stopping criteria, and why there is no band |
| `pipeline/build.py` | the five arrangements as data, the gates, the embeds; its docstring is the rationale |
| `pipeline/body.html` | the three columns and the schematic packing box |
| `pipeline/lesson.js` | the stack, the Bellevilles, the drag and the verdict |
| `pipeline/lesson.css` | this lesson's own furniture only — tokens, chrome and cards come from the library |

Never hand-edit `packing-adjustment.html`. Edit the pipeline files and
re-run the build; the gates exist to catch exactly that.

---

## Known gaps

1. **One embedded figure is never shown.**
   `cvh6-fig1-6-bonnet-packing-box.png` is read and embedded as a data URI
   by `build.py` under the key `box`, but the page only ever looks up a
   photo by arrangement key, so nothing displays it. That is a 244 KB PNG,
   about 330 KB once base64-encoded, inside a 797 KB page. It also belongs
   to `ch2-cmp-bonnet-packing-box`, which serves
   `mnt.valve-body.identify-packing-box` — a different competency from the
   one this page declares. Recorded rather than quietly dropped, because
   whoever next opens `build.py` needs to decide whether it should be shown
   or stop being embedded.

2. **Three of the five arrangements have no photograph.** The source
   record's visual aid covers spring-loaded and jam PTFE only (legacy deck
   slide 71), so graphite, HIGH-SEAL and ENVIRO-SEAL show the schematic
   alone. A photograph of those three is not held.

3. **No assessment, and no switch for one.** Not `LESSON_TASKS_ENABLED =
   false` as on the sibling pages — absent. `assess.js` is not embedded.
   The argument, including why the quantity the build plan proposed would
   have measured the wrong thing, is in `Lesson Plan.md`.

4. **The drag is this lesson's own, not the library's.** `lesson.js`
   implements `pkDrag()` with its own pointer handlers; `lib/sheet/slider.js`
   already provides `bindSvgVDrag(id, getFn, setFn, vMin, vMax, afterFn)`,
   which is what the build plan called for (*"same mechanism, not new
   machinery"*). The page carries no `slider.js` region. Worth reconciling
   against rule 2 in `../CLAUDE.md` before the next model repeats it.

5. **No narration or presenter video.** A separate pass with its own
   approval. The rail's one lesson has nothing to play.
