---
title: Building a Model
type: process
tags:
  - interactive-models
  - process
updated: 2026-10-19
---

# Building a Model

The route, start to finish. Ordered, with the gate at each step.

This is **not** the place rules are explained. Every stage below points at
`Modelling Conventions.md` for why a rule exists and what was measured.
Read the route; go to the ledger when it sends you or when you want to
argue with a rule.

> [!done] The page check landed 2026-12-01
> It is `lib/sheet/rendercheck.py`, and it holds a built page to the
> contract in `lib/sheet/contract.py` — every piece of Drafting Sheet
> furniture, the seam symbols `chrome.js` needs, and the rail having
> actually been built from `SECTIONS`. `python check.py` runs it together
> with `sync.py` over every page in this folder.
>
> Read why it was needed before trusting the older gate: `sync.py` alone
> reported four microlearnings "in sync" while they shared **two**
> structural elements with the 657 and had no lessons rail at all. Code
> conformance is not page conformance.
>
> The geometry audit (stage 4) and the **ledger check** (stage 7) are both
> real and both fail the build. Run the ledger check with
> `python lib/check-competencies.py`.

> **Start from the library, never from a copy of the last model's folder.**
> Copying a model folder carries its declared facts, its grammar choices and
> its mistakes into a part they do not describe. The library is
> `lib/` — that is the inheritance. The model folder is just this model.
>
> **For a microlearning this is now one command**, so the rule is no longer
> something you have to remember:
>
> ```
> python lib/sheet/new-micro.py "Seat Ring Replacement" >     --competency mnt.valve-body.replace-seat-ring --bloom apply
> ```
>
> It writes the folder, the pipeline and both gates, then builds and
> verifies before handing back. What comes out already has the sheet, the
> rail, the title block, the theme toggle and the cover. You write the
> drawing and the teaching — **not the page**. If you find yourself laying
> out columns, stop: that instinct is what produced the three-column
> lessons of 2026-11-30, which had none of the furniture above.

## The shape

```
Library  >  Drawing  >  Drafting Sheet  >  Lesson
             audit        page check        ledger check, then Franz
```

A model folder holds `ground-truth/` (the painted source), `pipeline/`
(this model's own declarations and build), the built page, and the lesson's
script and narration.

---

# Drawing

## 0 · Find the authoritative figure

**Do.** Locate the real source figure in `20 - Source Library`. Read the
folder's own README or pipeline note first — the nearest-looking export is
routinely a stale pre-refinement pass, and this has already shipped
rasterised artwork over a locked-in vector model.

**Record it,** in `declared.json` under `source`, exactly as the 667 does:

```json
"source": {
  "pdf": "20 - Source Library/Equipment Manuals/Actuators/d100310x012-....pdf",
  "page": 27,
  "figure": "Figure 6, drawing 50A8379-C",
  "nativePpi": 300,
  "bodyCrop": [295, 50, 1310, 1875]
}
```

Page, figure *and drawing number*. "Figure 6" alone does not survive a
revised manual.

**Also declare how the thing moves,** under `action`, with the sentence from
the source that says so. The 667's reads *"the upper psig loading pressure
retracts actuator stem"* — and that one line is why the 667's diaphragm
drapes against a **ceiling** where the 657's rests on a floor. Get this
wrong and every animation is inverted.

**Gate.** The source resolves to a real file at a real page. A citation is
an id and a locator and nothing more; the reasoning lives in
`20 - Source Library/Standards/`.

## 1 · Franz paints the parts

**Do.** Franz paints each part over the cropped figure. This is the one
stage that is not yours.

**The paint is ground truth and is immutable.** Three times during the 667
build a defect was blamed on the paint, and three times it was the tracer —
a wall repair that averaged a tapering wall, an ortho-snap that flattened a
600-row run, and a contour epsilon that collapsed a fillet to a single
chord. **Suspect your own code first.** See the ledger, "The paint is
exact."

**Output.** `ground-truth/s0_crop_painted.png`, alongside the cleaned crop.

## 2 · Masks

**Run.** `python pipeline/masks-from-paint.py`

**Output.** One mask per part in `pipeline/parts/` (`001-upper-diaphragm-casing.png`,
… — 43 of them for the 667) plus `parts-index.json` mapping key → name → file.

**Gate.** Every part you intend to draw has a mask. A part with no mask is a
part you are about to invent.

## 3 · Declare what is true

**Run.** `python pipeline/declare.py` → `declared.json`

This is the heart of the method and the thing that made the 667 six files
where the 657 was seventeen. **A grammar is a named drawing problem and its
solution** — written once, applied to every part it describes, rather than a
script per part. The 667 declares seventeen of them, e.g.:

| grammar | the problem it names |
|---|---|
| *the nameplate cutout in the yoke wall* | a plate drawn in front view interrupts a sectioned wall |
| *the stem is ONE rod* | a drawing's stem arrives as nine disjoint subpaths |
| *symmetric by construction, then aligned* | a turned part's left/right difference is drafting tolerance, not shape |
| *657 parts, placed* | this part already exists in the library — place it, do not trace it |
| *the hex nuts, generated* | fasteners are standard parts, built parametrically from measured sizes |

**Write the grammar, not the instance.** If you find yourself solving the
same drawing problem twice, it is a grammar and it belongs here — and if it
is not specific to this model, it belongs in `lib/` instead.

**`openForSignOff` is a real gate, not a comment.** Anything you could not
source, calibrate or resolve goes in that list, in plain language, and Franz
clears it. The 667 currently carries three, including *"px-per-inch is not
calibrated: every number here is master-frame pixels."* An honest open item
beats a confident guess.

**Gate.** Franz signs off the declarations. Nothing downstream is more
reliable than this file.

## 4 · Refine, and build the castings

**Run.** `python pipeline/refine.py`, then `python pipeline/shell.py`

`refine.py` simplifies contours and ortho-snaps runs. Two constants carry
hard-won values — `EPS = 0.8` and `SNAP_MAX = 150` — and both were wrong
once in ways that passed every area check while visibly deforming the
drawing. Do not raise them to make something look tidier.

`shell.py` rebuilds the castings as constant-thickness walls via
`castfinish.shell` — ridge of the distance transform, feature-zone
exclusion, ±t/2 offset, trace splice. **Edge finish comes from constructed
geometry, not smoothing.**

> There is a precondition: the method needs a band whose thickness varies by
> less than about a third. It destroyed the 667's casings twice before the
> audit was binding. See the ledger's precondition table.

**Gate.** `castfinish.audit` — which **raises**. Audit against the mask the
geometry came from (`sym-NNN.png` where the part was symmetrised, since
declared symmetry deliberately overrides the paint). If it fails, work out
which reference is right before touching the tolerance.

## 5 · Assemble the page

**Run.** `python pipeline/build.py` → the single self-contained HTML.

It resolves the material palette for both themes, orders the draw groups for
correct occlusion, places library parts, generates the parametric hardware,
inlines the Drafting Sheet, attaches the lesson data, and audits every
casting on the way through.

**Before you write a single part by hand, look in the library.** The spring
seat, spring adjuster, bonnet mount, hex nuts, seals, neck threads and valve
silhouette are already parametric generators in `lib/partlib.py` with
approved geometry in `lib/parts/`. Rebuilding one is the most repeated
mistake in this folder's history, and the hand-rolled version is always
worse — it was a traced contour superseded months ago, or it was squashed by
a bounding-box fit, or it took the stem's width from offset segments.

**Gate.** Every audit passes. The build is the gate; it is not a report.

---

# Drafting Sheet

## 6 · Wire the page

The Drafting Sheet is `lib/sheet/`, copied verbatim. **It is not
re-approximated, ever.** The gauge and dial are the 657's builders; a pass
that hand-rolled "equivalent" ones produced something that looked close and
had the wrong tick count.

What a model must provide:

| | |
|---|---|
| `id="asm"` on the SVG | `svgToScreen` reads it by id |
| `#ctrlbar` wrapping both `.ctl` cards | every readout and label size rule hangs off `#ctrlbar .…` |
| `#adjCtl` and `#pressrow` | `layoutDesktopControls` reads those two ids |
| `ADJ_CENTER_Y` | the spring adjuster part's own centre in SVG space — **measure it from the part's bbox**, do not copy the 657's 1227 |
| the layout kickoff | synchronous + `requestAnimationFrame` + `document.fonts.ready` + a `ResizeObserver`. One call is not enough; each of those catches a real bug |
| the webfonts | `--display` is Barlow Condensed and silently falls back to Arial Narrow if the font link is missing |

**Three ways a copied sheet silently misses**, all of which happened:

1. a rule's `@media` guard is lost, so a mobile kill-switch applies at
   1600px;
2. a rule hangs off an ancestor the new page does not have;
3. a `var(--x)` the CSS reads is not a defined token, and an undefined
   custom property fails to the initial value with no error.

**Gate.** The page check. Then look at it, in both themes, and say which
view you inspected and what you looked for.

---

# Lesson

## 7 · Derive it, do not invent it

A lesson does not choose its own scope. The pathway, in order:

```
Curriculum — 14101.md                      source of truth for competencies
   ├─► 1400 — competency map by model      which competencies this model carries
   └─► model-ledger.html                   # | Competency | Module | Bloom | Statement | Micro
                                                                                   ▲
Subject-Matter Index — <topic>.md          the subject matter, from the Source Library
                                                                                   │
this lesson ───────────────────────────────────────────────────────────────────────┘
```

**Do.**

1. **Find or build the SMI entry** for the topic in `20 - Source Library`.
   `Subject-Matter Index — bench-set-657.md` is the precedent — built cold
   from a named topic and the Source Library, with no deck to read.
2. **Name the competency ids** this lesson meets, from the by-model map.
   They are derived from `Curriculum — 14101.md`, which is the source of
   truth — **regenerate, never hand-edit** the maps.
3. **Declare both in the lesson**, alongside its title and duration. The
   derivation is part of the lesson, not context around it.
4. **Write the script**, then record narration — one audio file per lesson.
   Narration is the clock; everything else follows it.
5. **Choreograph** against that clock: `SECTIONS`, `CHOREO` steps with
   `cues`, `TIMING`.

**On rhythm.** Let the spoken thought complete before the visual reacts to
it, and let held states breathe. Packing transitions tightly through a
segment reads as nervous.

**Gates, both of them.**

- *Provenance* is checkable, and is checked. `python lib/check-competencies.py`
  fails the build if a task claims a competency the curriculum does not
  declare, if the Model Ledger ties that competency to no microlearning, or
  if it ties it to a lesson this model does not have. That last one is the
  quiet drift: a task can name the right competency and still sit in the
  wrong lesson.
- *The result leaves the page as a completion code.* A model is a single
  file with no backend and the ledger is a coverage map, not a results
  store, so the learner carries it: the model issues a short opaque code on
  a pass, and the video's knowledge check asks for it. Synthesia already
  knows who is watching, so it supplies identity and the code supplies what
  Synthesia cannot see — what they did on the equipment. Read one back with
  `python lib/read-code.py <code>`. Training evidence, not certification:
  the code says a task was completed to a standard, never by whom.
- *Pedagogy* is Franz. No script can tell you a lesson teaches the wrong
  thing at the wrong Bloom level. Script sign-off comes before anything is
  choreographed — re-cutting choreography against a revised script is the
  expensive mistake.

---

# Before you call it done

- [ ] `source` resolves to a real PDF, page, figure **and drawing number**
- [ ] `action` quotes the sentence that says which way it moves
- [ ] `openForSignOff` is honest, and cleared
- [ ] every audit passes, against the right mask
- [ ] no part was hand-built that `lib/partlib.py` already generates
- [ ] `lib/sheet/` is inlined unmodified
- [ ] the page check passes
- [ ] inspected in **both** themes, and you named the view and what you looked for
- [ ] the lesson declares its SMI entry and competency ids
- [ ] the ledger's `Micro` column regenerated
- [ ] the model is listed in `README.md`

## What to do when something breaks

Ask whether it is a one-time fix or a gap in the rules. If it is the latter
it belongs in the library or the route **before** it is applied to this
model. And if the rule is mechanically testable, make it a check — docs
drift, a failing build does not. That is why there is no separate
"optimisation" phase here: each defect becomes a gate the next model cannot
walk past.
