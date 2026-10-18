---
title: STAGE — erase leaders (Franz's method)
type: reference
tags:
  - microlearning
  - fcv
  - automation-lab
  - pipeline
updated: 2026-10-17
status: Outside pass works and is non-destructive by construction. Inside pass implemented but scores worse; off by default.
---

# STAGE — erase leaders (Franz's method)

`lab/trials/erase.py`. Four automated leader removers had failed before
this; the one that works is a transcription of how Franz does it by hand.

## The method, in his words

> "I make the erase tool as large as I can and I delete all the callout
> bubbles and as much of the leader lines that I can quickly. Then I erase
> the leader lines up to the outer edge of the diagram. I never delete the
> line where it intersects other lines. I delete outside the
> intersections. That way, I'm never adding back lines, I'm only erasing
> leader lines that are surrounded by white space."

> "Once I've erased the leaders on the outside, I then target them on the
> inside with the same method."

## Why it works where four automated attempts did not

Every earlier attempt tried to answer **"is this line a leader or a part
boundary?"** globally — by thickness, by straightness, by callout
anchoring, by which lines touch the border. All four were wrong often
enough to destroy structure, and at native resolution thickness carries no
information at all: every line is one pixel.

**Franz never answers that question.** He only deletes ink that has white
on both sides, which cannot break anything, and stops at every
intersection. It is a *local safety* rule, not an identification rule, and
that is the whole insight.

## The four rules, and the bug each one exposed

| rule | what it fixed |
|---|---|
| Only erase ink surrounded by white | the global leader-vs-wall question disappears |
| Never cut an intersection | a leader crossing a wall had been taking the wall with it |
| Never add ink back | the attempts closed afterwards to "heal" nicks, which invents boundaries |
| Stop at the outer edge of the diagram | without it the erase ran from the border along an isolated path onto a contour and ate the 667's whole yoke wall |

## The outer edge is the hard part, and needs BOTH definitions

Three wrong silhouettes before one that holds, each failing on a real
figure:

- **Flood-filled from the corners** — the leaders chop the outer white into
  sectors and only sectors containing a corner get reached. Returned a
  silhouette covering 88.6% of the frame. *Seed from the whole border.*
- **Grown from the ink** — the ink includes the leaders, which are
  connected to the body, so the silhouette swallowed every leader and then
  protected it. Only 1.2% of ink came out "outside". *Grow from what the
  drawing encloses, not from its ink.*
- **Enclosed white alone** — fails on an OPEN structure. The 657's lower
  yoke connects out to the frame, so the bottom half of the actuator was
  "outside" and got erased: silhouette 26.4% of frame, 28% of ink outside,
  score down from 0.236 to 0.199 for that reason alone.
- **Dense ink alone** — fails on a thin lone contour. The 667's lower
  casing outline is not dense, and its bottom was cut off.

**The union of enclosed-white and dense-ink covers both**, because they
fail in opposite directions. 667: silhouette 39.6% of frame, 15.0% of ink
outside. 657: 31.5% and 17.0%.

Also: the silhouette must NOT be eroded. Its edge *is* the diagram's outer
contour, and eroding it hands that contour to the eraser — measured, 8.4%
of the interior ink.

## Result

667 Figure 6, outside pass, `out/f667/erase-sbs.png`:

| | |
|---|---|
| erased | 14,633 px, **15.0%** of the ink |
| interior ink lost | **0.00%** — by construction, not by luck |

Visually the entire exterior leader fan is gone and the actuator is whole:
dome, clamp bolts, casing, yoke walls, spring, stem, threads, nameplate,
travel indicator, bottom mounting. What remains are the leaders crossing
*inside* the diagram — exactly what the hand method leaves after its
outside pass.

## Scored — and the honest limit

On the 657, against the painting:

| | regions | strict | merged |
|---|---|---|---|
| no erase | 25 | 0.236 | 0.336 |
| **outside pass** | 24 | **0.238** | 0.327 |
| + inside pass (iso 13) | 17 | 0.189 | 0.256 |

The outside pass is the **first leader removal in this lab that does not
make segmentation worse**. It is also not better: 0.238 against 0.236 is
noise.

The inside pass (his second step, implemented by fitting each erased
exterior leader and following its line inward) still costs score, and is
off by default.

**Why clean input does not help here.** Erasing drops the region count
from 25 to 19-24 — less fragmentation, as intended — without moving the
score. Merging chamber wedges yields a bigger *chamber*, and the painted
parts are *castings*. The enclosed-white primitive is wrong, so improving
what it is fed does not help it.

## What this is actually worth

Not a segmentation fix. It automates the step Franz currently does by hand
*before* painting — the erase pass — and produces a clean figure with a
guarantee that nothing inside the diagram was touched. If painting stays
in the pipeline, this removes the part of it that is pure tedium.
