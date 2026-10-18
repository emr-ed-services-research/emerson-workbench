---
title: TRIAL — scoring segmentation against the painting
type: log
tags:
  - microlearning
  - fcv
  - automation-lab
  - pipeline
updated: 2026-10-17
status: Scorer built and verified. Four hypotheses falsified; the source turned out to be a 300 ppi bitmap, and acting on that moved 0.152 -> 0.232.
---

# TRIAL — scoring segmentation against the painting

`lab/trials/score.py` — the scorer. `lab/trials/segment.py` — candidates to
feed it.

Built because the leader-removal work was being judged by looking at
renders, and a version that removed the yoke walls and kept the leaders got
called working. Nothing gets adopted on the strength of a render again.

---

## The scorer, and why it can be trusted

The truth is already in the repo: `pipeline/parts2/*.png` in the 657
Working Model — the 15 part masks the pipeline's own `masks-from-paint.py`
recovered from `s0_crop_painted.png`. They are **read**, never re-derived
and never written to.

A candidate is a label image in the painted frame (1480×2250). It carries
**anonymous** regions — an automatic method does not know which blob is the
yoke — so the scorer solves the assignment rather than assuming it.

Two numbers, because one cannot say what to do next:

| | |
|---|---|
| **strict** | one candidate region per part, assigned optimally across the whole matrix at once (Hungarian) |
| **merged** | every region given to the part it most overlaps, union scored — *is the boundary right even if the part came out in pieces* |

Over-segmentation is cheap: a spring arriving as fifteen coil turns is
fixed by merging them. Under-segmentation is not: once two castings are
welded into one blob the boundary is gone for good. So strict 0.3 /
merged 0.9 is nearly useful and strict 0.3 / merged 0.35 is not, and the
single number everyone would quote cannot tell them apart. `splits` and
`leak` report each directly.

**`--self` verifies the scorer before it judges anything.** The Hungarian
runs against a 3×3 whose optimum is 5.0 by hand (scipy is not installed, so
it is implemented here; a greedy stand-in would be "about right", which is
the failure this file exists to stop), and the painting is scored against
itself — 1.000 on all 15 parts or it refuses.

**Scale.** `--trivial`, every part as one blob, scores **0.117**
area-weighted. That is the floor: what doing nothing looks like. The
painting itself is 1.000.

## Results

657 Figure 6, enclosed-white-region segmentation, scored against the
painting:

| variant | regions | strict | merged |
|---|---|---|---|
| close7-raw | 78 | **0.152** | **0.339** |
| close13-raw | 61 | 0.139 | 0.285 |
| close13-anchored | 42 | 0.127 | 0.245 |
| close13-raw-nogrow | 61 | 0.118 | 0.302 |
| close13-**deleader** | 36 | 0.110 | 0.212 |
| close21-raw | 55 | 0.080 | 0.216 |
| close31-raw | 16 | 0.020 | 0.022 |

*(one-blob floor 0.117 · painting 1.000)*

### 1. Leader removal does not help. It hurts.

0.139 raw against **0.110** with leaders removed, same segmentation either
side. The anchored variant is also below raw.

This was never tested as a prerequisite, only assumed to be one — and the
reason is written in `preprocess.py` itself: the crop box
`(1820,1050)-(3300,3300)` **deliberately excludes the callout columns**.
Inside the painted frame a leader is already a clipped stub. Removing
leaders on the full page before cropping takes real boundary with it and
buys nothing back.

**Days of work pointed the wrong way, and one number settled it.**

### 2. Closing the hatch harder is monotonically worse

7 → 0.152, 13 → 0.139, 21 → 0.080, 31 → 0.020. The pipeline's own
`CLOSE_R = 13` scores below a radius of 7. Every close big enough to bridge
the hatch pitch is also big enough to weld neighbouring castings.

### 3. Why the whole approach tops out near the floor

The overlay (`out/score-overlay.png`, green agreed / red missed / orange
over-reach) is unambiguous: **the red is the hatched areas.** Casing walls,
diaphragm plate, fasteners, spring seat, stem threads — all missed. The
green is the unhatched interiors: spring coils, yoke legs, the dome.

The parts that score worst are the sectioned ones — `fasteners` 0.009,
`spring-seat` 0.011, `valve-stem` 0.007, with **zero** regions assigned.
The yoke shatters into 33 pieces for a merged 0.365.

That is not a tuning failure. **"A part is an enclosed white region" is the
wrong model of the drawing.** In a sectioned view the cut parts are
*hatched*, not white, so the primitive misses exactly the main castings —
the things the model is actually made of.

## 4. Hatch orientation — tested, precondition fails

Section lining is notation: adjacent cut parts are conventionally drawn at
differing angles. Measured per painted part on the interiors (eroded 25 px,
coherence > 0.6), that convention **does not hold on this drawing**. Yoke,
diaphragm-plate and spring-seat all peak at 48°; actuator-stem, fasteners,
valve-stem and travel-indicator-scale all at 92°. Peak fractions run
18-70%. And the yoke interior is **5% ink** — it is not hatched at all.

Measured before building on it, which is the point of measuring.

## 5. Merging fragments by frontier thickness — tested, hurts

merged 0.339 against strict 0.152 said the boundaries were being found and
then fragmented, so fragments were merged where the ink along their shared
frontier is thin. It scores **worse** (0.141, then saturating at 0.129 for
every threshold from 4.0 up).

And the ceiling was already visible: **`merged` IS the oracle bound for any
merging strategy**, because it already gives every region to its
best-matching part. 0.339 is the most that any merge policy could reach on
these regions. The regions are wrong, so improving the merge is pointless.

## 6. THE ROOT CAUSE — the source is a 300 ppi bitmap

The IOM figures are not vector. Each is an embedded CCITT G4 stencil at
**300 ppi** (657 p.24: 926x1098; 667 p.27: 1678x1884), confirmed with
`pdfimages -list` and extracted with `pdfimages -png`.

The pipeline renders the PDF *page* at 600 DPI, so everything downstream
has been working on a **2x upsample** of that bitmap. Stroke widths:

| | p25 | p50 | p75 | p90 |
|---|---|---|---|---|
| native 300 ppi stencil | 2.0 | 2.0 | **2.0** | 4.0 |
| the 600 DPI page render | 2.0 | 4.0 | **5.6** | 8.0 |

**At native resolution every line is one pixel wide and the thickest are
two.** The 600 DPI spread is interpolation. So there is no thickness
information distinguishing a leader from a part boundary, and never was —
which retrospectively explains `preprocess.py`'s abandoned s2, the deleader
attempts, and the frontier merge above. All three were thresholding noise.

This is hard rule 2 — find the authoritative file — applied to the
pipeline's own input: it starts from a derived upsample, not the source.

### Acting on it moves the number

Segmenting the native stencil, registered to the painted frame by template
match (score 0.84; the crop maps to 740x1125 native, exactly half of
1480x2250) and resampled back with nearest-neighbour:

| | regions | strict | merged |
|---|---|---|---|
| 600 DPI best (close7-raw) | 78 | 0.152 | 0.339 |
| **native close1-grow5** | **25** | **0.232** | 0.349 |

Over a floor of 0.117 the gain nearly triples, with a third of the
fragmentation. Six parts reach a usable range — travel-indicator-scale
0.646, nameplate 0.616, stem-connector 0.502, actuator-stem 0.444,
diaphragm-plate 0.727 merged, spring 0.301. The large castings still fail:
yoke 0.109, upper casing 0.088, lower casing 0.063, and fasteners,
spring-seat and valve-stem get no region at all.

So: real, measured progress and a correct diagnosis, still well short of
usable.

## What the drawing convention says to do instead

Section lining is not texture, it is **notation**: adjacent cut parts are
drawn at different hatch angles or spacings precisely so a reader can tell
where one part ends and the next begins. That is the signal a human uses on
this figure, and no attempt so far has used it.

So the next candidate segments by **hatch orientation** — local line
direction from a structure tensor, regions of consistent angle and pitch
being one part, unhatched enclosed regions handled as now. It plugs into
the same harness and gets a number against the same painting.

**Built, 2026-10-17: `lab/trials/native.py`, see
`STAGE — native extraction.md`.** Registration verified on both documents
(657 match 0.9992 agreeing with the PDF clip rect to 2 px; 667 match 0.9104
and stored rotated 180 degrees). Through the real stage the native input
scores **0.236** against the 600 DPI render's 0.152.

Sourcing note before the hatch work is built: the angle-differs-between-adjacent-parts
convention needs a citation in `20 - Source Library/Standards/` before it is
relied on, not just an assertion here.

## Unchanged

Nothing is adopted. `preprocess.py`, the painting and the committed masks
are untouched; the scorer only reads them.
