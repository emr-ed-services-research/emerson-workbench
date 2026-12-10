---
title: Modelling Conventions — the 657 as baseline
type: reference
tags:
  - models
  - design
  - convention
updated: 2026-10-18
status: First pass. Derived from the Fisher 657 Working Model; applied to the 667 and corrected against it.
---

# Modelling Conventions — the 657 as baseline

Franz, 2026-10-18: *"the 657 is our baseline for the entire modeling
library. We need to adopt or create as many conventions off of it as we
can."*

This is that list. Everything here was either lifted from the 657 or
learned by getting it wrong on the 667 and being corrected. It is written
down because building the 667 meant rediscovering the same answers one at
a time, and the next model should not have to.

**Rule zero: the 657 supplies GRAMMAR, not DIMENSIONS.** How a drawing
problem was solved transfers to any actuator. A measurement of the 657
says nothing about anything else. Where a 657 dimension is deliberately
reused — Franz asked for its spring adjuster on the 667 — say so
explicitly in the file that does it.

---

## 1 · Shell the uniform span, splice the trace over features

This is the 657's own method, and it is the one I got wrong twice on the
667. From its README: *"For casting shells, edge finish comes from
CONSTRUCTED geometry, not smoothing."* Four rounds of generic
smoothing/fairing preceded it and were all rejected.

The recipe, with the part that matters in bold:

1. **Symmetrise** the painted mask about the axis, then close it.
2. **Centreline** = the distance-transform ridge of the mask, **with
   feature zones excluded**.
3. **Fit one half and mirror it** — symmetry by construction, horizontal
   tangent at the axis.
4. **Offset ±t/2**, with t measured from the paint, not assumed.
5. **Stop the band at the declared feature boundaries and splice the
   original approved trace back in for the feature spans.** The 657's
   upper casing is shelled lip → shoulder only; the travel stops and the
   boss keep their trace. Its lower casing is shelled lip to lip because
   it genuinely has no features.
6. Blend the seams flat and tangent.
7. **Audit, bindingly.** The painted contour is compared against the
   result and deviation beyond allowance **rejects the build outright**.
   The 657's upper casing uses TOL = 6.0 px, because the paint carries
   about that much slop at inside-corner fillets and the declared
   geometry overrides it. Anything past that is a structural miss.

Steps 2 and 5 are what I skipped: I shelled the whole 667 casing,
features and all. The ridge of a casing *including* its bolt flange,
crown and nameplate recess describes a smooth tube, so that is what came
out — twice. The ridge was never the problem; shelling across features
was.

Step 7 is the guard I did not have. Scoring after the fact and only when
I remembered is not an audit. **A shell build must fail on its own.**

### The precondition: measure before you shell

Run on the 667's casings 2026-10-18 at Franz's instruction, with feature
exclusion and the binding audit in place this time. **The audit rejected
both, and it was right to.**

| casing | wall mean | sd | sd/mean | |
|---|---|---|---|---|
| 657 upper | 25.8 | 13.33 | **52%** | needed shelling, and got it |
| 657 lower | 18.9 | 1.71 | 9% | never needed it |
| 667 upper | 17.5 | 2.80 | 16% | |
| 667 lower | 19.3 | 1.97 | 10% | |

The method exists to fix a wall that wanders. The 657's upper casing
wandered by half its own thickness. **The 667's casings sit in the same
band as the 657's lower casing, which never needed the treatment** — so
there was nothing for the shell to win:

| | IoU | worst dev | wall sd |
|---|---|---|---|
| 667 upper | 0.969 | 6.41 px (tol 6.0) | 2.80 → 2.56 |
| 667 lower | 0.819 | 24.78 px | 1.97 → **2.06**, worse |

The upper gained 9% on uniformity and still missed the allowance; the
lower got *less* uniform while the shell bridged straight across its
central bosses. **Shell only a wall whose sd exceeds roughly a third of
its thickness.** Below that, the trace is already the better record and
the operation can only move it.

A note on the feature detector: thickness is the right instrument.
Counting ink runs per column is not — a casing mask is a single curved
band, so every column crosses it exactly once and the run count is
always 1. Measured, rather than assumed, after trying it.

Where no span is verified uniform, the traced outline stands, and finish
is applied to it by Chaikin corner-cutting — each corner becomes two
points a quarter in from it, so the outline stays inside its own hull and
cannot drift. That is a fallback, not the method.

## 2 · Symmetry is constructed, then aligned

A casing, plate, seat, stem or nut is turned on one axis; left-right
difference in the drawing is drafting tolerance.

**But do not symmetrise about a single global axis.** On the 667, fitting
each part its own best mirror axis showed the drawing is skewed about
10 px top to bottom — upper casing 520.0, bushing 522.5, yoke and stem
530.0. One axis for everything leaves one end wrong.

So: **mirror each part about its own best axis, then translate it onto one
global axis.** Clean first, then align. The global axis is the
self-IoU-weighted mean of the per-part estimates.

Getting this wrong is what put the 667's stem through the side of its
bushing.

## 2a · Mirror-OR widens, and it fills features

Two failures with one cause: `mask | mirror(mask)` adds material wherever
the two differ, so it **grows** anything off-axis and **fills** anything
one-sided.

**It widens a part whose centre is off the axis.** The 667's stem is nine
painted pieces whose centres drift 522.7 → 531.7 down the drawing. Each
piece is 65–72 px wide; the symmetrised union came out **89**, and the
socket's two walls forked at the top. Franz: *"it is too wide especially
at the top of the stem... like the offset segments were used as a total
width."*

> **A shaft is one width on one axis — construct it.** Width from the
> median painted piece (66), socket and bore measured from the section
> (34×124, 27×98). Never symmetrise a multi-piece part.

Only two parts were materially affected — stem +7 px and lower casing
+7 px. Everything else moved 0–2 px, so **check before assuming**: the
adjuster (+1) and seat (+2) were fine, and their dimensions never came
from the stem.

**It fills one-sided features.** Symmetrising the yoke destroyed the
loading-connection void — a real feature is exactly a one-sided
concavity, so the mirror brings material from the other side over it.

The first fix preserved every large one-sided region by area threshold.
**That was wrong**, and Franz said why: *"The shoulder should still be
symmetric, the wall should still be symmetric, you just need to carry the
void into the symmetry."* Preserving by size treats a FEATURE and a
TOLERANCE as the same thing because both are one-sided, and it leaves the
shoulder crooked.

> **Symmetrise in full, then cut the declared feature back in.** Same
> shape as the nameplate repair (§7): fill the mask, then draw the
> feature on it. The void (x 630–741, y 445–1014, 5722 px) is jogged
> right to meet the outer wall so the passage opens — Franz: *"that is
> an okay tolerance for me."*

## 2b · Measure a lip's thickness, and stop at the section jump

Walking inboard from a lip tip to measure its thickness runs into
whatever joins it. On the 667's lower casing the flange is 12–13 rows and
at x 66 the bolt boss makes it 22. Taking the median across that gave
t = 22, a cap radius of 11 against a 12 px lip, and the tip **bulged** —
Franz: *"a bulge in the tip of the casing lip or lips."*

Stop the walk where the run jumps more than ~35% above what the first
columns show.

## 2c · A `continue` before a later branch silently drops the part

The cap-screw branch returned `continue` for the whole part before the
generated-hardware branch could run, so the **eight fixed hex heads
rendered nowhere** — which is what uncovered the casing lips behind them.
A later patch that replaced an overlapping span also removed the seal and
nut branches without any error.

> **After changing branch order, count what renders.** One grep over the
> built file —`<title>KEY ·`— would have caught both: key 13 showed 1
> element where 7 were expected, key 14 showed 1 of 2, the seals 0 of 6.

## 3 · Two palettes, and the line inverts between them

**Correcting what this file said a few hours ago.** It claimed the 657's
cast line is pale in both themes. It is not:

| token | light | dark |
|---|---|---|
| `--c-cast-line` | `#1c3350` | `#b8c6d8` |
| `--c-hw-line` | `#39434e` | `#a8b2bc` |

It **inverts** — dark navy on a light ground, pale on a dark one — so it
always reads against what is behind it. Hardcoding it pale in both, which
is what the first pass at this did, leaves the light theme drawing pale
lines on a pale ground.

The 657 carries a **complete material palette in both themes** — every
token in the table below — and switches on theme. The 667's first table
took *some* values from the light set and some from the dark set and used
that mixture in both. That is why its diaphragm rendered as a near-black
slab dominating the clamp while the 657's reads as a thin subordinate
line: `--c-dia` is `#1d4f8c` light, `#4a7db0` dark, and the 667 was using
the light value on a dark ground.

| token | light | dark | | token | light | dark |
|---|---|---|---|---|---|---|
| `upper` | `#9fb8d8` | `#5878a8` | | `vstem` | `#6b7683` | `#8892a0` |
| `lower` | `#b7cbe4` | `#6c8ebc` | | `vnut` | `#7d8894` | `#9aa3ae` |
| `yoke` | `#7e9cc4` | `#48628a` | | `anno` | `#c25016` | `#ff8a4a` |
| `plate` | `#2f6fb2` | `#5b9bdb` | | `coil` | `#58a6d8` | `#6bb8e8` |
| `stem` | `#2a5f9e` | `#4a7db0` | | `coil-back` | `#3d7fae` | `#3e6d94` |
| `seat` | `#3c74ab` | `#5688bc` | | `thread` | `#12283f` | `#0a1929` |
| `adj` | `#cdd9ea` | `#93abc9` | | `dia` | `#1d4f8c` | `#4a7db0` |

**Declare materials as TOKENS, resolve them in CSS.** A build that passes
hex values around will eventually hand one theme's colour to the other's
ground, and nothing will fail. Three places in the 667 still passed a raw
lookup after the table became tokens — the scale plate, the stem, and the
diaphragm — and the diaphragm simply stopped rendering, because `"dia"`
is not a colour.

**The outline IS the rim.** Do not draw a dark outline and add a pale rim
over it. And never set the casting line as a presentation attribute:
`stroke="..."` loses to **any** CSS rule, so `.part{stroke:#1c3350}` beat
it on every casing in every build, and the rim was never once drawn.

Verified result — the 667's clamp against the 657's, sampled down a
column, after adopting the paired palette:

| | 657 | 667 |
|---|---|---|
| rim | `#b8c6d8` | `#b8c6d8` |
| upper flange | `#5878a8` 15 px | `#5878a8` 9 px |
| rim | `#b8c6d8` | `#b8c6d8` |
| diaphragm | `#4a7db0` 7 px | `#4a7db0` 8 px |
| lower flange | `#6c8ebc` 14 px | `#6c8ebc` 10 px |
| rim | `#b8c6d8` | `#b8c6d8` |

Same members, same materials; different thicknesses, because the 667's
flanges really are thinner in its drawing. That is rule zero working.

## 3a · A clamped member ends BUTT, never round

`stroke-linecap:round` puts half the stroke width past the path's last
point. The 667's 8 px diaphragm was declared to stop at the flange tip,
x 60, and rendered to x 56.2 — sticking 4 px out of the clamp that is
supposed to be gripping it. Butt caps, and it lands on 60.0 exactly.

Round caps are right for a free end, such as a lip. They are wrong for
anything that terminates *into* a joint.

## 4 · Materials describe metal, not identity

The painter's palette identifies a part; the model's palette describes a
material. Map by role, so the same role gets the same material across
models: castings in one blue-grey family, steel hardware darker, brass
where the IOM says brass.

## 5 · Hard geometry vs parametric

| drawn as | which parts | why |
|---|---|---|
| **parametric** | spring | it has to compress; alternating front/back half-turns about an axis, never a traced outline |
| **hard geometry** | diaphragm | the measured centreline rendered verbatim and warped piecewise, never re-approximated |
| **constructed** | stem, scale plate, threads | a shaft is one width on one axis; an engraving reads as noise if traced |
| **traced** | everything else | seat, adjuster, connector, disk, nuts — exact painted geometry |

## 5a · The diaphragm warp has zones, and rubber cannot pass metal

Franz, 2026-10-18: *"the diaphragm is not following the warp logic as
the 657 and is colliding over the casing rather than bending around
it."*

The 667 had a single smoothstep from the rim to the plate. That has no
clamp leg and no fold, so every point between them moved by some
fraction of travel — including points already touching the casing.
Measured at rest, x 924 sat ON the upper casing's inner face (headroom
**0 px**) and the smoothstep still gave it 33% of travel, straight
through the metal.

**The 657's grammar, zone for zone:**

| span | behaviour |
|---|---|
| `x <= LEG` | clamp leg, **fixed** |
| `LEG..PEAK` | outer wall feeding the roll, 0 → ½ |
| `PEAK..MID` | the molded fold, rolling at **half** the plate rate |
| `MID..PLATE` | inner wall, ½ → 1 |
| `x >= PLATE` | plate section, full travel |

Boundaries come from the target's own centreline: 667 leg ≤ 132, peak
171, plate ≥ 219.

**Define the leg physically, not from the curve's shape.** Reading it off
where the centreline departs gave x 66 — inside the clamp, which would
let the fold start under the flange. The leg is the last column where
*both* flanges still grip: measured, 132.

**The drape: `y` is limited by the casing's measured inner surface.** The
657 clamps against a floor. **The 667 RETRACTS**, so its diaphragm lifts
and the limiting surface is the upper casing's inner face — a *ceiling*.
Same rule, opposite sign; get the action right first (§9).

### A diaphragm is a disc — symmetrise it

The casings were symmetrised and the diaphragm was not, so its two
clamped ends ended up **9 px apart**: left y 333, right 324. Against the
symmetrised flanges the left end sat in the joint and the right end sat
*inside the upper flange*. Franz: *"the diaphragm doesn't seem to be
under the upper plate on the right side."*

Mean asymmetry 7.8 px → 0. Verified after: clamp stacks identical at 0%
and 100% travel (the legs really are fixed), and the right joint reads
upper 13 / diaphragm 8 / lower 15.

**Anything turned on the axis belongs in the symmetry set.** The stem was
missed the same way; so was this.

## 5b · A lip cap is a semicircle, not a chamfer

Franz: *"the bottom one especially at the tip is not rounded."*

**Both source figures cut the lip square** — checked, the 657's and the
667's alike. The rounding is the 657's own *rendering* convention: its
casings are a stroked centreline with round caps, so every lip comes out
a true semicircle. Carrying that across is convention, not invention.

Two things to get right:

- **Chaikin is not a cap.** On a 12 px lip one round of corner-cutting
  gives a visible chamfer — neither the source's square nor the 657's
  round.
- **Measure thickness INBOARD of the tip.** The painted lip already thins
  toward its end (10, 11, 12, 12, 13 rows on the 667's lower casing), so
  measuring at the tip places the cap inside existing material and
  changes nothing — 11 px of 21,693 on the first attempt. Measure a few
  columns in, hold full thickness to the cap's centre, and let the
  circle alone form the cap; a rectangle across the cap region squares
  it off again.

Audit after: **0.916 / 0.909**, worst 4.00 / 3.20 px — both *better*
than before rounding.

## 5c · The clamp must have a gap, and the diaphragm must be in it

Franz, 2026-10-18: *"You're not providing an adequate layer for the
diaphragm in the clamp."*

**Measured, there was no gap at all.** The 667's upper lip bottom sat at
y 329–330 and the lower lip top at 330–331 — touching. An 8 px diaphragm
had **0 px** to occupy, so it was drawn straddling the joint and through
the lower lip. The 657 leaves **13–14 px for a 9 px diaphragm**.

**Raise the LIP, not the casing** — Franz's own instruction, *"while
being very careful to maintain the geometry of the 90 degree curve."*

> The lip, its 90° curve and the bottom of the wall lift as **one rigid
> block**, so that geometry is translated and never reshaped. The cut
> must fall inside the **vertical run of the wall** (on the 667,
> y 270–300, a constant 15 px width): a vertical wall is unchanged by a
> shift along its own axis, so the block rejoins with no step. Cutting
> through the curve would shear it. Bound the block in x short of
> anything else at that height, so nothing unrelated travels with it.

11 px opened a 9 px gap for an 8 px diaphragm; the stack now reads
rim 2 / upper 18 / rim 2 / **diaphragm 7** / lower 13 / rim 2 against the
657's 2 / 15 / 1 / **7** / 14 / 2.

### Move everything derived from what you moved

This cost two passes, in the same shape both times:

- the gap centre was measured from the **painted** casings, before the
  lift, so the legs were re-seated onto the old touching-lips position;
- the drape **ceiling** was likewise measured pre-lift, so it pinned the
  diaphragm at y 335 and it stayed on the lower lip no matter where the
  legs went.

> **When a stage changes geometry, every measurement taken off that
> geometry is stale.** Re-derive them after the change, not before — and
> if the pipeline's order makes that impossible, move the stage.

## 5d · A void has a shape, and the source has it

Franz, 2026-10-18: *"your void connection is no good. It must have the
same shape as the void that was provided with the original paint. I
understand it wasn't painted, but the void shape is there. You must use
it."*

The first version derived the loading-connection void from what the
mirror-OR would have added — 112 px wide at x 630–741. **That is not a
passage**; it is the difference between the two sides of a casting, and
it has no reason to resemble anything.

The real shape is drawn in the figure even though it was never painted
as a part: a port at y 427–533 feeding a **channel 15 px wide** down the
right wall to y 1034.

> **Recover an unpainted feature from the figure's own cored regions:**
> flood the white from the border, and what stays white is enclosed.
> Select by the sizes the feature actually has, then close along its
> axis to bridge the section hatching that cuts it into segments —
> 18 regions here.

## 6 · Occlusion is not a break

Where the coil crosses in front of the stem, the painted stem arrives in
pieces — nine on the 667, split by eight regular gaps. **The rod is one
rod.** Bridge the gaps and draw it between the back and front coil
layers, as the 657 does by DOM order.

Same rule for anything a part passes through: the **bushing and its seals
draw after the stem**, so the stem slides inside rather than over.

## 7 · Front-view detail over a sectioned wall

A nameplate recess drawn in front view interrupts a sectioned wall. Fill
the gap **in the mask, at the wall's own x**, then re-trace, and put the
plate back as a button on it.

Two wrong ways, both tried on the 667: a rectangle laid over the top (the
traced outline still carries the recess, so it reads as a patch), and
mirroring the opposite wall (the two sides are not that symmetric — it
landed 9 px out and detached the plate).

## 8 · The travel scale is a ruler

Fisher draws these plates with **ten graduations, zero at the header edge,
the tenth at rated travel**. That turns the drawing into a measuring
stick: measure the graduation pitch, and px-per-inch follows from the
size's rated travel in the IOM table. On the 667: 11.0 px pitch, 114.0 px
rated travel, 152.0 px/in at size 30.

**Until that is done, never quote a pixel measurement as a physical one.**

## 9 · Read the manual before inferring the mechanism

The 667's action was built wrong twice, in opposite directions, from
looking at the picture. The IOM said it plainly on the same drawing:
*"the upper psig loading pressure retracts actuator stem."*

Which parts travel is mechanism, not appearance: the bushing is fixed
because the stem slides through it; the lower spring seat rides because
the adjuster that carries it is threaded on the stem; a lock nut travels
with what it locks.

## 10 · Render it and look

Every one of these was caught by rendering the model and looking at it,
not by reasoning about the code: the spring extending instead of
compressing, the diaphragm detaching, threads across the wrong part, a
jam nut left behind, two nameplates drawn on top of each other.

A headless browser screenshot is the cheapest check in the pipeline.

---

## Parts are assets — but find the FINAL form first

Franz, 2026-10-18: *"These are parts and can be reused, don't you see."*
Then, after I reused the wrong ones: *"Look at the Fisher 657 Calibration
and Setup parts there. Yours are bad shapes, that one is the final form.
You are not even close to it right now."*

**I took `pipeline/refined2-parts.js` because it looked right.** It holds
the raw TRACED contours, and for the hardware they are superseded. The
657's own README says so in two places:

> *"parametric hardware (spring, seat, adjuster, scale...) is **generated
> in the build** from mask-measured dimensions, adopted with Franz's
> sign-off."*

> *"Parametric parts (spring, seat, adjuster, scale) use dimensions
> **measured from the masks**, adopted with Franz's explicit sign-off."*

This is the vault's **second hard rule** — *find the authoritative file
before reusing artwork; read the folder's own README or pipeline doc
first; the nearest-looking export is routinely a stale pre-refinement
pass* — and I walked straight into it. **Read the source model's README
before taking geometry out of it.**

### The final form is a CONSTRUCTION, not an outline

Which is better for reuse, because a construction takes dimensions:

```python
partlib.spring_seat(cx, top, boss, flange, hub)   # 3 tiers, rx 3
partlib.spring_adjuster(cx, top, rod, flats)      # uniform rod + flats
```

The 657's reference dimensions live in `partlib.REF_657`, and each
generator carries the corrections Franz made to earn them:

- **the seat** is a locating boss inside the coil, the flange the spring
  rests on, and the hub that sits on the adjuster — 156/314/166 wide on
  the 657. When it needed to sit lower, the real geometry MOVED; a fixed
  shelf underneath was tried and rejected outright: *"You can't add
  geometry!"*
- **the adjuster rod is ONE uniform width the whole length.** Boss and
  threaded section are the same solid material with no step in the rod's
  own outline. A first pass widened the threaded section's material:
  *"you actually widened the adjuster width, I just wanted the threads
  extended because I didn't want a smooth outer edge."*

### Thread texture is part of the part

The 667's threads were pitch 4.0 at stroke-width 1 and opacity 0.4 —
about three times too dense and far too faint, so they read as fine
hatching rather than a thread. The 657's: **pitch 13, stroke-width 2.4**,
slanted ±3 across the rod, ending **4.5 px past each edge**. That
overhang is deliberate and is the texture, not a wider part — it gives a
toothed silhouette while the rod stays one width.

### Generate at the target's own measured dimensions

| | 657 | 667, measured |
|---|---|---|
| seat boss | 156 x 40 | 121 x 23 |
| seat flange | 314 x 29 | 245 x 18 |
| seat hub | 166 x 49 | 135 x 38 |
| adjuster rod | 118 x 270 | 117 x 160 |
| wrench flats | 140 x 48 | from the 657's ratio — the 667's painting does not show them |

Tiers are read off the target's own mask by width clustering
(`tiers()` in `declare.py`), so this is the real pipeline stage, not a
transcribed table. Take a proportion from the 657 only where the target's
own drawing is silent, and say which numbers those are.

**Scale a part UNIFORMLY. Stretching it to fill a box is not sizing
it.** Franz, 2026-10-18: *"I want those parts to be the same, just sized
appropriately too."*

Fitting the 657's spring adjuster (144 x 320) into the 667's painted box
(118 x 160) gave 82% of its width and **half** its height -- 1.64x
distortion. That is not the 657's adjuster at a different size, it is a
squatter part wearing its outline, and the proportions it destroys are
real geometry: thread lead, hex across the flats, sleeve wall.

So both axes take the ratio of **one** dimension -- the width, because
the stem sets that -- and the length goes where it goes:

```python
partlib.place("spring-adjustor", box, fit="width", anchor="top")
```

The adjuster becomes 118 x 263, ending at y 1460. The stem connector
below it starts at **1458**. Landing flush on the part beneath it is the
check that the size is right -- and it is a check the squashed version
could never have passed, because it stopped 100 px short.

Verified: placed-vs-original shape IoU **0.992** (adjuster) and **0.998**
(seat), the residual being rasterisation. Same parts, different size.

**Diff before substituting.** Franz: *"The 657 and 667 have important
differences in these parts, but you can diff/compare/contrast them."*
`compare()` normalises both into one box and overlays them — blue for
library, red for target, white for both:

| 657 part | 667 target | IoU | read |
|---|---|---|---|
| `spring-seat` | key 19 | 0.825 | same part, transfers |
| `spring-adjustor` | key 74 | 0.627 | same structure, 667's is thicker |
| `upper-diaphragm-casing` | key 64 **flipped** | 0.116 | same profile, not registered |
| `lower-diaphragm-casing` | key 1 **flipped** | 0.185 | same profile, not registered |
| `diaphragm-plate` | key 4 | 0.147 | genuinely different |

**IoU is the wrong instrument for a thin shell.** The casing numbers look
like a rejection and are not: the overlay shows the same dish and dome
profile, merely offset, and two thin walls that miss by a few px share
almost no area. Franz's reading — the 667's casings are the 657's chamber
assembly flipped end for end, with variation near the centre — is right,
and the metric contradicted it only because it was measuring registration
rather than shape. **Look at the overlay before believing the number.**

A vertical flip here is legitimate and is not the mirroring mistake: the
657 is direct-acting with pressure above the diaphragm, the 667 reverse-
acting with pressure below, so the deep chamber and the shallow dish
genuinely swap ends. Compare `mirroring-a-shape-is-not-a-functional-
difference`, which is about mirroring a shape and *claiming* two
configurations.

**Still to do:** rebuild the 667's casings from the 657's flipped part
with the central variation kept local. Not attempted yet.

## Ask what each part IS before tracing it

Franz, 2026-10-18: *"I'm concerned you haven't been creating
parametrically. Wouldn't that have been obvious to do?"*

Yes. And the reason it was not done is worth writing down, because it
predicts the next mistake: **the 667 was treated as a tracing problem
end to end** — masks to contours to render — because that is what the
pipeline already did, and each new requirement was added as another
stage on that pipeline. Nobody asked, part by part, *what is this
thing?* The question only surfaced when Franz pushed on the adjuster.

So ask it per part, before tracing:

| if the part is | then |
|---|---|
| a casting with a form unique to this drawing | **trace** — casings, yoke, plates, connector |
| hardware with a standard construction | **generate** — nuts, seat, adjuster, spring, scale |
| something that must deform | **parametric** — spring half-turns |
| exact measured line-work | **hard geometry** — the diaphragm centreline |

### The hex nut is the clearest case

Traced, it is a featureless rounded box. The painter fills the nut as
one region and its internal division lines go with the leader lines, so
the trace cannot recover them — **the structure is lost in the mask
while sitting in plain view in the source.**

What the 667's own figure shows at the lower nut: outer edges x 506 and
563, divisions at 520/521 and 547/548. That is

| | measured | hexagon across corners |
|---|---|---|
| left face | 14 px (24%) | 25% |
| centre face | 26 px (45%) | 50% |
| right face | 15 px (26%) | 25% |

The ratio is in the drawing **and** follows from the geometry, which is
the only reason it may be generated: `partlib.hex_nut()` restores what
the trace lost rather than inventing a convention. Chamfered ends,
measured per nut; faces drawn as LINES on the part, never as holes —
under evenodd a hole cuts the nut's own fill.

**One mask can hold several nuts.** Key 14 is the row of casing nuts
and measured as a single part came out 898 px wide. Split on connected
components, and give each its own centre: only the stem nuts sit on the
axis.

### The seals: check, don't assume

Franz, 2026-10-18: *"Check the source for the o-rings and gasket too."*
Checked — and the obvious answer was wrong, which is the point of
checking.

An O-ring has a round cross-section, so the obvious generator is a
circle. **The drawing does not draw it that way.** All six seals (two
upper O-rings, two gasket, two lower O-rings) measure ~10 x 13.5 px with
a fill ratio of **0.90-0.96** of their bounding box:

| | |
|---|---|
| measured fill | 0.90 - 0.96 |
| a circle or ellipse fills | pi/4 = 0.785 |

They are solid rounded **rectangles**, taller than wide. Generating the
obvious circle would have put an invention into the model — the exact
failure that "generate it parametrically" makes easy, and the reason the
source has to be measured before a generator is written.

**They are also SOLID BLACK in the figure** — the section convention for
a non-metallic seal. Rendered in the hardware grey they read as metal
chips set into the brass bushing. They now take their own `seal`
material, the darkest in the palette, as the ink is.

**A section cuts a ring twice, so a seal is a PAIR** — identical size,
mirrored about the axis. One median size for all six is what the drawing
means; six slightly different traced blobs is only what the painting
happened to produce.

**The general rule: measure the source before writing the generator.**
Parametric is right, but a generator encodes an assumption about what
the part IS, and a wrong one is invented geometry with a tidy outline.


## Use the shared module

`55 - Interactive Models/lib/castfinish.py` — import it, do not
re-derive it:

```python
sys.path.insert(0, ".../55 - Interactive Models/lib")
import castfinish
d = castfinish.round_outline(traced_d, 1)
castfinish.audit(d, mask, label=name)      # RAISES on drift
castfinish.stack(masks, x, y0, y1, names)  # read a layered joint
```

`audit()` is binding by construction — it raises, so a build that changes
a casting's shape cannot succeed quietly. That is the whole point: two
shell rebuilds destroyed the 667's casings and shipped, because nothing
failed.

**Audit against the mask the geometry came from.** Where a part was
symmetrised, the declared geometry deliberately overrides the paint, so
the reference is `sym-NNN.png`, not the raw painting. Checking the raw
mask reports an 11 px "drift" that is really the symmetry doing its job —
which is exactly what it did on the first run, and the right reading of a
failure is to ask which reference is correct before loosening anything.

**Pick the smoothing by measurement, not by eye.** For the 667's casings:

| rounds | upper IoU / worst | lower IoU / worst | flange tips |
|---|---|---|---|
| 0 | 0.907 / 1.40 | 0.891 / 2.00 | flush |
| **1** | **0.889 / 3.08** | **0.847 / 4.17** | **flush** |
| 2 | 0.882 / 4.20 | 0.838 / 4.20 | 1 px out |
| 3 | 0.881 / 4.28 | 0.830 / 4.20 | 1 px out |

One round, on every count. In the build, against the symmetrised
reference: **IoU 0.908 / 0.894, worst 4.00 / 3.20 px, tolerance 6.0.**

## Done: the diaphragm clamp

Franz, 2026-10-18: the 667's casing lips should be *basically identically
structured* to the 657's. They now are, and nothing about the casting
shape was touched to get there — the three fixes were all finish:

1. the cast line made pale, through the token (§3)
2. hardware given its own line, so bolt blocks stop merging into castings
3. the diaphragm butt-capped, so it ends in the joint (§3a)

The flange tips were never actually misaligned: measured on the geometry
they are flush at x 60.0 at every smoothing level. What looked like a
5 px mismatch in the render is a tapered nose being covered by its own
2.5 px rim — which is how the 657's tips read too.

## The shell is copied, and a copy loses what it does not match

`lib/sheet/` holds the 657's page as files a second model can be built
from: `chrome.css`, `instruments.css`, `chrome.js`, `playback.js`,
`slider.js`, `instruments.js`. They were pulled out of the 657 by matching
selectors and function names. Three things went wrong doing that, and all
three look the same from the outside: the page builds, nothing errors, and
it just isn't the 657.

**A selector filter cannot see an `@media` wrapper.** The first pass
flattened every media block, so `#ctrlbar .ctl{display:none}` — a
*mobile* kill switch — and `.ctl{position:fixed}` — a *desktop* placement —
ended up adjacent in one unguarded stream. Both then applied at every
width. The guards are restored in both files now, and each restored block
carries a comment saying so. When extracting from a page again, carry each
rule's enclosing media condition with it or the rules will contradict each
other silently.

**Rules hang off ancestors the new page may not have.** Every readout and
label size in the 657 is written `#ctrlbar .digitalreadout{...}`, because
the 657's panels are DOM children of `#ctrlbar` and escape to the viewport
via `position:fixed`. The 667 put its two `.ctl` panels at top level, so
every one of those rules missed and the readouts fell back to 13 px. The
fix is to match the 657's DOM, not to rewrite the rule.

**A rule not matched is a rule not taken.** `#theme-toggle`'s own base and
desktop rules were never extracted — only the two `body.rail-open`
variants that *vary* them — so the corner button rendered as an inline box
in page flow at the top of the sheet. Same for `#valveRow{display:none}`:
the 657 hides the stem-connector row on desktop (Franz: "the stem
connector stuff is in the way"), and without that rule the 667 grew a
floating control bar the template never had.

**Instruments need tokens, not just rules.** `.htrack` paints
`background:var(--track)`; `--track`, `--track-shadow`, `--ring` and
`--display` were not in the 667's palette, so the slider track rendered
transparent — a thumb floating on nothing. An undefined custom property
fails silently to the initial value. After copying instrument CSS, check
`var(--x)` against the defined set before looking anywhere else.

### What the instruments are

The gauge, the dial and both sliders are the 657's builders verbatim
(`instruments.js`) — `GSWEEP`/`polarPt`/`describeArc`/`valueToAngle` and
the two IIFEs. Do not rebuild them. An earlier pass hand-rolled
approximations that looked close at a glance and had 20 ticks where the
657 has 19 plus a needle.

The green band is the **nameplate bench set**, drawn twice: as an arc on
the gauge and as a strip on the pressure track, both from the same two
numbers. On the 667 those are printed — BENCH SET 7-15 — so the band is
fixed. On the 657 it moves, because the 657 has a sourced force-balance
curve behind its adjuster and the 667 does not yet. `#deadZoneAdj` exists
on the 667's adjuster track with zero width for exactly that reason: the
structure matches, the physics is absent and is not invented to fill it.

`dialTargetDeg` is the only thing an update sets. `animateDial()`'s rAF
loop owns what is actually drawn, easing 30% of the remaining angle each
frame. Setting the nut's transform directly from an update handler skips
the easing and the dial snaps.

## Where the instrument panels go is not a styling choice

`lib/sheet/layout.js` is the 657's `layoutDesktopControls()` and its two
helpers, verbatim. The 667 did not use it at first — it pinned both cards
with static CSS offsets (`#adjCtl{left:calc(var(--sheet-inset) + 26px)}`
and a mirrored `right:` for pressure). That produces a picture that looks
plausible in one window and is wrong in every other one, and it throws
away a dozen rounds of work. Use the module.

What it actually does, and why none of it is reproducible by eye:

**The real estate is outside the SVG, not inside it.** Rounds 2-10 of the
657 tried to fit the instruments into verified-empty rectangles *within*
the drawing's coordinate box, re-verifying against part geometry every
time the drawing changed. The drawing is tall and narrow and
height-constrained, so on any wide window the actual open space is page
margin the SVG never occupies. Placing there structurally cannot overlap
the actuator — the cards are not inside its box at all — and ends the
wall-coordinate bookkeeping completely.

**The canvas has to be defined symmetrically.** `canvasLeft` is the sheet
inset; `canvasRight` is `innerWidth - railW`. An earlier version used the
raw viewport edge on the left and the rail-excluded edge on the right, and
that single inconsistency is why Franz read the actuator as off-centre and
the gauges as closer to the edges than to the drawing. The sheet centres
the actuator against one definition of the canvas; the instruments must
use the same one.

**`inset*2` is not a typo.** `cx` works out to the exact midpoint of the
margin only if the breathing room is subtracted twice in `leftW`/`rightW`
— it is styling, and it has to cancel, not bias the result to one side.

**Read the rail's end-state width, never its live width.** `layoutAll()`
runs synchronously from the rail toggle, before the 0.3s transition has
moved anything, so `offsetWidth` still reports roughly the old value. The
card would settle where the rail *was* and get covered as it finished
opening. The end state is knowable up front: read `--railw-open` /
`--railw-collapsed` off the root.

**One shared scale, floored.** Both cards take
`max(0.6, min(adjScale, pressScale))` so they stay the same size as each
other, and so a narrowed window crowds them rather than shrinking them to
nothing. A readable control slightly overlapping its neighbour beats an
invisible one.

**Level the labels, not the boxes.** The two cards are different heights
(pressure has a readout line the adjuster has no counterpart for), so
centring both boxes on one `cy` lands their label text at different
heights. The fix measures both rendered labels and splits the difference.
It is a second pass on real geometry, not a height-matching hack, and it
survives any future content difference between the cards.

**One call is not enough.** Three first-paint nets, each for a real bug:
a synchronous call; `requestAnimationFrame(layoutAll)` because the label
pass can read stale layout on the first run; and `document.fonts.ready`
because a webfont swap reflows the labels long after that frame and
nothing else re-triggers it. Plus a `ResizeObserver` — on the 657 it
watches `.fig`; a model with no wrapper watches the SVG itself.

Only two numbers belong to the model: `ADJ_CENTER_Y`, the spring
adjuster part's own centre in SVG space, which both cards hang off
vertically — measure it from the part's bbox, do not copy the 657's 1227
— and `NP_ANCHOR`, optional, for the nameplate card.

## A travel stop is whichever part arrives first

The 667's over-stroke was declared by measuring the **upper diaphragm
plate** against the upper casing: 160 px of clearance, 140% of rated
travel. It drew the stem running 41 px past where it can physically go,
with the cap screw passing straight through the casing.

The cap screw head stands 44 px proud of that plate. Measured over the
head's own span it has **119 px** of clearance — 104% of rated travel —
so it reaches the casing first and it is the stop.

The rule: a stop is the **minimum over every part that rides into the
obstruction**, never the one that looks like the obvious candidate. The
declaration now records all of them (`allClearances`) and names the winner
(`stoppedBy`), so the next reader can see what was considered rather than
having to trust that something was.

The same shape of error is available anywhere two parts move together and
only one is measured.

## Do not reserve space for something that is placed by measurement

The 667's drawing area reserved 300 px on each side for the instrument
cards. But `layoutDesktopControls()` computes each card's margin from
wherever the SVG actually lands — so the reservation paid for the same
space twice, and the drawing was shrunk to create room that was then
measured as available and left empty.

The sheet reserves only what is genuinely fixed: the sheet inset, the
lessons rail, and the title block's own height off the bottom. Everything
placed by measurement must be given nothing in advance.

Two related things, both caught at the same time:

- **Centre against the top of the title block, not the bottom of the
  viewport.** The bar is `position:fixed` and `--tb-h` tall; the drawing's
  box has to end where the bar begins or the composition sits low.
- **Delete offsets when you delete what they were for.** The drawing area
  carried `+ 46px` of top offset for a top bar that had already been
  removed, costing that much height every render.

Measured effect of fixing these together with the viewBox: the drawing went
from 354 x 767 to **452 x 813** in the same window — 28% wider — without
anything being scaled up.


## Filling the viewport is not filling the screen

The intro presenter was composed against the viewport the page is handed,
and verified the same way, at 844x390. That is a phone held sideways
**with no browser chrome** -- a state the viewer only reaches by asking
for it. On a real iPhone Safari keeps its own bars, so the page gets
about 330px of an 844x390 device and a 16:9 frame fitted to it covers
**69%** of what the viewer is looking at. Every CSS rule in the file was
correct and the result still read as "not full screen", because the
missing 31% was never the page's to lay out.

| | frame | share of screen |
|---|---|---|
| viewport-filled, browser chrome showing | 586x330 | 69% |
| Fullscreen API, chrome gone | 693x390 | 82% |
| the rest | -- | the aspect ratio |

Two things follow, and the second is the one that bit twice.

**Only the Fullscreen API reclaims browser chrome.** No width, height or
vh unit reaches it. A rotation is not a user gesture, so it cannot be
requested on `orientationchange`; it has to ride a press the viewer
already made, or a control.

**Fullscreen is a permission, and an artifact is served inside an iframe
that may not have it.** `requestFullscreen()` there rejects with
`TypeError - Disallowed by permissions policy`. Reproduced both ways
with `allow="fullscreen *"` against `allow="fullscreen 'none'"`:

```
granted :  fullscreenEnabled true   -> RESOLVED, fullscreenElement #cardLayer
denied  :  fullscreenEnabled false  -> REJECTED: Disallowed by permissions policy
```

So a fullscreen control must prove it can act before it appears.
`document.fullscreenEnabled` is the exact test -- it reports the frame's
permission, not the browser's capability -- with iOS asked separately,
since iPhone Safari supports no element fullscreen at all and answers
only to `video.webkitEnterFullscreen()`. The control is gated on a
`fs-ready` class set from that test, and a request that is refused at
the moment of use retires the control rather than leaving it on screen.
A button that does nothing is worse than no button.

**The general rule.** An emulated viewport is a claim about the page, not
about the device. Before reporting that something fills a phone screen,
state which chrome was assumed present -- or test the arithmetic, which
is four lines and would have caught this before it shipped.


## A page can pass every gate and still show the learner nothing

Found 2026-12-10, when Franz opened the Actuator Sizing Inputs link and
reported it had no content. It did not. It also passed `check.py`.

`.row` is `height:100vh` on desktop, because the drawing owns the
viewport. `furniture.figure()` already omitted `.fig` when a page has no
`asm` — a calculator, say — but the **row still reserved the whole
screen**, and the page's own content, emitted bare after it, started
below the fold. The same media query sets `body{overflow:hidden}`, so
it could not even be scrolled to.

Measured on the built page:

| | |
|---|---|
| `.row` | `[top 0, h 884]` — empty |
| `.sz` | `[top 884, h 1929]` — the entire calculator |
| `body` | `overflow:hidden` |

Making the window taller made it worse: the row grows with the
viewport, so the content is pushed down by exactly as much as the
screen gains.

**Both gates passed it.** `sync.py` proves the page carries the library
byte-identical, and it did. `rendercheck.py` proves the contract
elements are present and the console is clean, and they were. Neither
had any opinion about whether the LESSON was on screen — so a page
showing a sheet border, a rail, a title block and nothing else read as
healthy.

Three changes, all in the library:

| | |
|---|---|
| `furniture.py` | marks the no-drawing case as `.row--nofig` and wraps the page's own content in `.work` |
| `sheet.css` | collapses `.row--nofig`, and gives `.work--sheet` the sheet's own box with `overflow:auto` so it scrolls INSIDE the sheet rather than off the end of the document |
| `rendercheck.py` | **fails** a page where neither `#asm` nor `.work` is on screen after the cover is dismissed |

The new check was verified against the defect it exists for, by
restoring the old layout on a copy:

> `the lesson content (.work work--sheet) is not on screen -- 1482x1965
> at 0,884 in a 1482x884 viewport`

**And collapsing the row exposed a second bug that had been hiding
behind the first.** `mobile_lessons()` emits a Play All row and a
`<ul>`; only the `<ul>` had `display:none`. The row had no display rule
at all and was showing at every width — invisible purely because the
viewport-height `.row` pushed it off the bottom. It now has an id,
`#mPlayAllRow`, and the same default-hidden rule. It is an id rather
than the `.row-wrap` class because the desktop rail's own rows use that
class.

The general lesson is the one this folder keeps relearning: a check
that cannot fail is a comment. Here there were two checks, both real,
and between them a whole category — *is the lesson visible* — that
neither owned.

