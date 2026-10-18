# Fisher 667 Working Model

An exact-geometry cutaway of the Fisher 667 (sizes 30–60) diaphragm
actuator, traced from Franz's hand-painted part masks over the 667 IOM's
Figure 6. The 657 Working Model's successor, and the second model built
to that pattern.

**Status: built.** `667-working-model.html` — self-contained, opens over
`file://`. Stages 1–8 are done; stage 7's SIGN-OFF is still yours, and
the scale is not calibrated.

---

## Where this differs from the 657, and why

The chain is the 657's (`55 - Interactive Models/Fisher 657 Working
Model/README.md`), with two changes that are improvements rather than
preferences.

**The figure is taken at its native resolution.** The 657 renders the PDF
page at 600 DPI. The figures in these IOMs are **embedded CCITT G4
stencils at 300 ppi**, so that render is a 2× upsample — every stroke in
it is one source pixel stretched to two, and the apparent spread of
stroke widths it produces is interpolation. Measured: native p25/p50/p75
are 2.0/2.0/2.0 px against the 600 DPI render's 2.0/4.0/5.6. A great deal
of automation effort was spent thresholding that spread before anyone
checked where it came from.

**The palette is declared, not discovered.** The 657 was painted in
whatever editor was to hand, so its script quantises the histogram to
find out which colours were used. The 667 was painted in the Figure
Painter (`60 - Flow Controls Microlearning/lab/painter/`), which writes
the palette it was given: thirty entries named and numbered from the
667 IOM's own key, separated by at least 65 in RGB. Assignment is a
lookup, and a pixel matching nothing is left unassigned rather than
guessed at.

## The chain so far

1. **Source** — 667 IOM `D100310X012`, page 27, Figure 6, drawing
   `50A8379-C`. Parts key on pp. 25–26.
2. **Extract at native resolution** — `60 - Flow Controls Microlearning/
   lab/trials/native.py`. The stencil is 1678×1884 at 300 ppi and is
   **stored rotated 180°**; the stage finds its placement by template
   match (score 0.9104) rather than parsing, because the match returns a
   confidence and a parse does not.
3. **Crop to the figure body** — `(295, 50)–(1310, 1875)`, read off a
   coordinate grid rather than computed; three automatic attempts are
   recorded as failures in the lab notes. Output `ground-truth/s0_crop.png`,
   **1015×1825**. THIS CROP IS THE MASTER COORDINATE FRAME. Never re-crop.
4a. **Erase the callout leaders** — by hand in the Figure Painter.
   797 actions, 21.3 minutes. 22.8% of the ink removed, **0 px added**.
   Output `ground-truth/s0_crop_cleaned.png`, log `erase-session.jsonl`.
4b. **Paint the part masks** — by hand, same tool. 1,524 actions, 43.8
   minutes, **1,033 fills**. Output `ground-truth/s0_crop_painted.png`
   (immutable ground truth), log `paint-session.jsonl`.
5. **Masks from paint** — `pipeline/masks-from-paint.py`. Output
   `pipeline/parts/` (24 PNG masks) and `pipeline/parts-index.json`.
6. **Trace and measure** — `pipeline/refine.py`. Output
   `pipeline/refined-parts.json` and `pipeline/refined-preview.svg`.
7. **Declared geometry** — `pipeline/declare.py`. Output
   `pipeline/declared.json`.
8. **Build** — `pipeline/build.py`. Output `667-working-model.html`.

### Stage 5 result

**24 parts, 342,877 px, 18.5% of the frame. Measured centreline x = 525.0.**
Verified by rendering every mask over the cleaned figure
(`pipeline/_composite.png`) and looking: every part coloured, nothing
unassigned that should be assigned, centreline through the stem.

Two misclicks were dropped — 15 px and 9 px of stem-connector colour at
the top of the figure, where that part cannot be. The floor is 25 px,
absolute and deliberately tiny: several parts are legitimately in many
pieces (the spring is fourteen coils, the cap screws nine heads), so a
relative threshold would eat real geometry.

Six of the thirty palette entries were not used: travel stop spacer and
travel-indicator disk survive only as slivers, and the screws keyed 12,
30, 33 and 40 were not painted separately.

### Stage 6 result

**24 parts, 764 points.** Verified by rasterising `refined-preview.svg`
and putting it beside the mask composite: every part present, shapes
intact, nothing lost in simplification.

`refine.py` deliberately does **not** reuse the 657's `refine2.py`. That
file symmetrises castings, strips a front-view panel out of the yoke,
forces the housing top flush and suppresses corner rounding — every one a
decision you made about *that* model at *its* sign-off gate. Carrying
them over would be inventing geometry and calling it tracing. So stage 6
measures and reports; the corrections belong to you at stage 7.

In particular **symmetry is measured, not imposed**. Each part carries an
asymmetry figure about the measured centreline, because a casting that
should be symmetric and is not is information the gate needs — and
symmetrising first destroys it.

Measured mechanism references, in `refined-parts.json`:

| | |
|---|---|
| centreline (from large-part bounding boxes) | x = 525.0 |
| **stem axis** (measured row by row from the stem mask) | **x = 529.0** |
| stem | y 407–1497 |
| spring at rest | y 508–1147, 639 px |
| spring seat | y 1120–1209 |
| spring adjuster | y 1197–1357 |
| travel indicator scale | y 1437–1589 |
| diaphragm rest centreline | 283 points, median thickness 8 px |

## Two things for the gate

**The centreline and the stem axis disagree by 4 px.** 525.0 from the
bounding boxes of the large parts, 529.0 from the stem itself. For a
model whose stem travels, the stem's own axis is the better of the two
and probably the one to adopt — but it is a decision, so it is yours.

**The drawing scale is not calibrated.** Everything above is in master
frame pixels. 300 ppi is the resolution of the STENCIL, not of the
actuator: the spring measures 639 px, which is 2.13 in on the page and
says nothing yet about the real free length. The model needs one sourced
dimension — a travel, a casing diameter, a stem diameter from the 667
IOM — to fix px-per-inch. Until then no pixel measurement here should be
quoted as a physical one.

### Stage 7 — what the 657 lends, and what it must not

> **The 657's grammar transfers. Its dimensions do not.**

A grammar is how a drawing problem was solved and holds for any actuator.
A dimension is a measurement of the 657 and says nothing about the 667.
Four grammars were carried over, every number measured from the 667:

| grammar | from the 657 | the 667's own numbers |
|---|---|---|
| nameplate over a sectioned wall | strip the front-view recess, straighten the wall, put the plate back as a button | gap y 653–834, 182 rows; wall x 368.0 above → 370.0 below, 16.0 thick |
| spring as parametric half-turns | alternating front/back strokes about an axis, never a traced outline | axis 529.0, half-span 101.0, wire 34.0, 14 half-turns (~7 turns) |
| diaphragm as hard geometry | measured centreline rendered verbatim, warped piecewise, never re-approximated | 283 points, 8 px thick |
| hardware keeps its painted outline | seat, adjuster, connector, scale, disk traced not parameterised | as painted |

Not carried over: every per-part correction in the 657's `refine2.py`
with your name against it. Those were decisions about that model at its
own gate.

**The nameplate recess is real on the 667 too.** You described it from the
657 — a partial cutout of the yoke spring housing, worked around by
straightening the wall and adding a small nameplate button. The 667 has
the same thing, and it is measured, not assumed: the yoke's left wall runs
straight at x≈369, vanishes for 182 rows where a rounded recess is drawn
in front view, and resumes. The mask even splits into three pieces because
of it.

### Stage 8 — the build

24 parts, 10 riding with the stem, drawn in the **657's material palette**
rather than the painter's part-identification colours — castings in one
blue-grey family, steel hardware, the brass seal bushing, so it reads as
iron and steel the way the 657 does.

Two physics errors were caught by rendering it and looking:

- **The spring extended under travel instead of compressing.** The lower
  spring seat had been put on the moving list. Read off the figure, the
  seat sits on the adjuster and both are fixed to the casting; what the
  stem carries is the spring's *top*. That is also what makes an adjuster
  an adjuster.
- **The diaphragm detached from the casing.** It was drawn as a rigid
  traced outline. It is now rendered from its measured centreline and
  warped — rim clamped, the span over the plate carried by the plate, a
  smoothstep between — which is the grammar that was declared for it in
  stage 7 and simply had not been implemented in the build.

### The action, corrected at the gate

Franz, 2026-10-18: the loading connection is **below** the diaphragm, so
air drives the plate **up** and the spring compresses **upward**. The IOM
says the same on this very drawing (`50A8379-C`, the bench-set figure):
*"the upper psig loading pressure retracts actuator stem."* The drawing's
own travel-scale arrow points up, which agrees.

Two builds had this wrong in opposite directions before it was read in the
manual rather than inferred from the picture. The stem and everything on
it now travel up; the lower spring seat and the spring adjuster ride with
the stem, because turning the adjuster runs the seat along it, which is
what sets preload.

### The stem is one rod

It was never segments. The painted stem is nine pieces separated by eight
regular ~25 px gaps between y 639 and 1077 — exactly where the **coil
crosses in front of it**. The 657 solves the same thing by DOM order, the
rod drawn between the back and front coil layers. Gaps bridged; occlusion
preserved.

### The travel scale is a ruler — and it calibrates the model

The 657's build states the convention: *ten graduations, zero at the
header edge, the tenth at rated travel.* Measured on the 667's plate:
**10 graduations, 11.0 px pitch, zero at y 1449.5, rated at y 1563.5 —
114.0 px of rated travel**, the 5th and 10th marked long, and the
indicator disk sitting at the bottom graduation at rest, as a retracting
stem should.

So px-per-inch follows from the IOM table: **152.0 px/in at size 30**,
101.3 at 34, 76.0 at 40, 57.0 at 45 and 60. The model reads travel in
inches.

### Symmetric by construction

What makes the 657 read as machined rather than traced is that its turned
parts are symmetrised about the centreline. Measured here, the painted
centres drift steadily right going down — stem 529.0, adjuster 530.5,
disk 532.5, nuts 534.5 — which is drafting and painting tolerance, not
geometry. Seat, adjuster, connector, disk and both nuts are mirrored about
the stem axis and unioned, so each centres on 529.0 exactly.

### Constructed, not traced

- **Travel scale plate** — rounded body, dark header (y 1437–1448), ten
  graduations, OPEN rotated, the up arrow, two slots at x 638–645 each
  split by a fixing screw. Every number measured off the 667's plate.
- **Adjuster threads** — generated at the measured 4.0 px pitch, on the
  **stem** passing through the adjuster, not across the adjuster casting.
  The first pass had them across the casting.

### Caught by rendering it and looking

- the spring extended instead of compressing (seat on the wrong list)
- the diaphragm detached from the casing (drawn rigid instead of warped)
- the threads ran across the adjuster body instead of the stem
- the hex **jam** nut stayed behind while everything else retracted — a
  lock nut that does not travel with what it locks is not locking anything

## Still open, and both are yours

**The sign-off.** Nothing here has been through your gate. The asymmetry
figure per part is in `refined-parts.json`; the centreline (525.0) and the
stem axis (529.0) still differ by 4 px and the build uses the stem's.

**Which size.** The scale fixes px-per-inch *given* a rated travel, and
Figure 6 serves sizes 30–60. The model defaults to size 30 and shows the
resulting px-per-inch; which size this model represents is your call.

## Why the logs are kept

`erase-session.jsonl` and `paint-session.jsonl` record every stroke and
every fill in order, with coordinates. They are ground truth in their own
right: the erase strokes are the correct answer for leader removal, and
each fill is a labelled point. Both were used to measure the automation
attempts in `60 - Flow Controls Microlearning/lab/`, and the honest
summary of that work is that the best automatic pass reaches about 62% of
this painting at a twentieth of the clicks — useful as a starting point,
not as a substitute.
