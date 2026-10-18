---
title: TRIAL — SAM against the painted 667
type: log
tags:
  - microlearning
  - fcv
  - automation-lab
  - pipeline
updated: 2026-10-18
status: ViT-H run. 0.619 at 50 clicks against 1,033 by hand. The model was the lever, not the method.
---

# TRIAL — SAM against the painted 667

Franz painted the 667 Figure 6 in the Figure Painter: **1,524 actions,
43.8 minutes**, of which **1,033 were fills**. 241 fills went into the
upper diaphragm casing alone, because section hatching shatters a casting
into hundreds of slivers and each sliver needs its own click.

That painting is now ground truth for segmentation on this figure, and the
session log records how it was made.

## The result

| | weighted IoU | clicks |
|---|---|---|
| Franz, by hand | 1.000 | **1,033** |
| SAM `pps=32`, one click per region | 0.454 | **41** |
| SAM `pps=64`, one click per region | 0.468 | 56 |

**A twenty-five-fold reduction in clicks**, at an IoU that is close but
not finished. Per part, the good ones are genuinely good: spring 0.790,
nameplate 0.724, travel-indicator-scale 0.715, stem-connector 0.643, upper
diaphragm casing 0.523.

`out/sam667/compare.png` puts the two side by side, and the striking thing
is how similar they are — same parts, same colours, same places.

## The residual is a convention difference, not a failure

The weighted score is dominated by the yoke at 0.312, and the reason is
not that SAM missed it. Measured:

> SAM's yoke regions contain **99.9% of his yoke** (94,003 of 94,118 px)
> — and another 237,000 px where he painted nothing.

That surplus is the **open air inside the yoke legs**. He paints the
casting; SAM returns the region. Neither is wrong; they are different
conventions, and the gap is entirely one of them.

Two fixes were tried and are recorded because they did not work:

- **Restrict to hatched metal by local ink density.** The distributions
  overlap too much — painted p10 is 0.037 against unpainted-white p90 of
  0.064 — because he also fills the *insides of spring coils*, which are
  outlined rather than hatched. "Painted means dense" is false.
- **Leave air regions unnamed** (majority vote over everything, background
  included, instead of over parts only). This is right and it helps —
  0.438 to 0.454, and fewer clicks, 53 to 41 — but it cannot fix the yoke,
  because SAM returns the wall and the air it encloses as **one mask**.
  That is an under-segmentation of the inner wall, and it has to be
  fixed where the masks are made.

## What still gets nothing

Lower diaphragm casing, bushing seal, lower diaphragm plate, and the
smaller nuts and screws come back at 0.000. These are thin hatched bands
and small fasteners — the same class of part the hand-built segmentation
also missed, and the reason a finer grid helps a little (0.468 at pps=64)
but not enough.

## Prompting with his fill points — tested, and it loses

Asked directly, because the points are exactly SAM's prompt interface.

| | clicks | weighted IoU |
|---|---|---|
| automatic masks + naming | **41** | 0.455 |
| **hybrid: automatic, prompts only where it failed** | **82** | **0.478** |
| prompting with every point | 1,012 | 0.495 |
| prompting, 74 points | 74 | 0.197 |
| prompting, 19 points (one per part) | 19 | 0.126 |

**Prompting scales with clicks almost linearly and only overtakes naming
when it has spent nearly all 1,033 of them** — for 0.495 against 0.455.
That is not a saving, it is the same labour for four points of IoU.

### The composition detail that mattered more than anything else

SAM returns three nested variants per point. Taking the one SAM scores
highest gives **0.132**. Taking the **smallest** gives **0.495**. Same
points, same model, one line apart — because the smallest variant is the
local region containing the click, which is exactly what a flood fill is.
Unioning the highest-scoring variants floods, since each returns the whole
object the point sits in.

Worth recording as a near-miss: the first run took SAM's own choice and
concluded prompting was hopeless at 0.132. It was the composition, not the
idea.

### Grouped prompting is useless here

Every point for a part as one multi-point prompt, with other parts' points
as negatives: **0.089**. The negatives were meant to cut the yoke away
from the air it encloses and do not; a part scattered across fifteen
spring coils is not one object to SAM, and asking for it as one mask gets
nothing.

## ViT-H — the model was the lever

Everything above is ViT-B, chosen because it was a 375 MB download on a
CPU-only machine. ViT-H is 2.4 GB and runs on the same CPU in 92 s for a
full automatic pass.

| method | clicks | ViT-B | **ViT-H** |
|---|---|---|---|
| automatic masks + naming | ~50 | 0.455 | **0.619** |
| hybrid: automatic + rescue prompts | ~120 | 0.478 | **0.643** |
| prompting with every fill point | 1,012 | 0.495 | 0.560 |

**0.619 at 50 clicks, against 1,033 by hand.** Twenty times fewer clicks
for about sixty percent of the hand painting, where the small model
managed forty-five.

The yoke, which was the single biggest loss at 0.312 and the reason for
the whole enclosed-air diagnosis, comes back at **0.731** — ViT-H simply
does not merge the casting with the air it encloses. Spring adjuster
0.803, spring 0.774, stem connector 0.731, travel-indicator scale 0.711.
The seal bushing, empty under every ViT-B method, reaches 0.528.

Note what this reverses: with ViT-H the **automatic pass beats prompting
with all 1,033 points** (0.619 against 0.560). The automatic generator's
filtering and non-maximum suppression are doing real work that a naive
union of point masks does not reproduce. Under ViT-B it was the other way
round, which is a reminder that a conclusion about method can be a
conclusion about model.

### Still wrong

`vith-compare.png` shows two faults by eye. Part of the upper diaphragm
casing is named as the LOWER casing — a majority-vote error, not a
segmentation one, and worth fixing in the naming step. And one yoke wall
is missing where the other is found. Diaphragm (0.277), lower diaphragm
plate (0.166) and the small nuts remain weak.

## Where this leaves it

With ViT-H the practical offer is **50 clicks for 0.619**, or 123 clicks
for 0.643 — against 1,033 clicks for 1.000 by hand. That is a genuine
twenty-fold reduction in labour at roughly sixty percent fidelity.

Whether that is useful depends on what happens next: as a starting point
to correct by hand it is clearly worth having, because correcting 19
parts is not the same task as filling 1,033 slivers. As a finished mask
set for an exact-geometry model it is not there.

## Next, in order of value

1. **Load the result into the Painter and correct it there.** This is the
   obvious next move and it has not been built: write the named masks out
   in the 667 palette, open them as a painted layer, and let Franz fix
   what is wrong. 0.619 as a starting point plus correction is a different
   job from 1,033 fills.
2. **Fix the naming, not the segmentation.** Part of the upper casing is
   being called the lower casing by majority vote. That is a labelling bug
   with a cheap fix and it costs real IoU on two parts at once.
3. **ViT-H at a finer grid**, and `crop_n_layers`, for the thin hatched
   bands that remain weak. Only 92 s a pass, so this is cheap to try.

## Housekeeping

Files in the project root, renamed from the painter's old default:
`ground-truth/s0_crop_cleaned.png`, `ground-truth/s0_crop_painted.png`,
`ground-truth/erase-session.jsonl`, `ground-truth/paint-session.jsonl`.

The SAM checkpoint stays out of the repo. `lab/trials/sam667.py` reads the
667 palette straight out of the painter so the colours have one source.
