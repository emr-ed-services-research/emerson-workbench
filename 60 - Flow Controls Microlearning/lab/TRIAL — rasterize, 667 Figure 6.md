---
title: TRIAL — rasterize, 667 Figure 6
type: log
tags:
  - microlearning
  - fcv
  - automation-lab
  - pipeline
updated: 2026-10-17
status: Recommendation ready. Not yet adopted into any pipeline.
---

# TRIAL — rasterize, 667 Figure 6

> **RECOMMENDATION WITHDRAWN, 2026-10-17.** The figure is not vector. It is
> an embedded CCITT G4 **stencil bitmap at 300 ppi** (667 p.27: 1678x1884;
> 657 p.24: 926x1098) — `pdfimages -list` says so. Rendering the page at
> 900 DPI therefore UPSAMPLES a 300 ppi bitmap 3x, and the "more enclosed
> regions at higher DPI" result below (379 -> 547 -> 666) is counting
> interpolation artifacts, not recovered detail. **Extract the stencil at
> native resolution with `pdfimages -png` instead of rendering the page.**
> Everything below is left as recorded; read it as a measurement of
> upsampling behaviour.

**Superseded recommendation: `pdftoppm -mono -r 900`.** Zero antialiasing halo, 547
enclosed fillable regions against the 657 baseline's 379, and 702 ms
against the baseline's 1810 — better input, 2.6× faster.

Source: Fisher 667 IOM `D100310X012`, **PDF page 27 = printed page 27**
(confirmed by extraction, not assumed), Figure 6 "Fisher 667 Actuator
Sizes 30 through 60", drawing `50A8379-C`. The 667's analogue of the
657's Figure 6.

Harness: `lab/trials/rasterize.py`, grid in `rasterize-spec.json`,
outputs and `results.json` in `lab/trials/out/`.

---

## What was actually being optimised

Not speed. Rasterize takes about two seconds and nothing downstream waits
on it. What this stage decides is the **quality of the input** to the two
steps that cost real time — painting the masks by hand, and recovering
them by colour in `masks-from-paint.py`. Both depend on one property:
whether the linework closes well enough that a flood fill stays inside
the part it was seeded in.

So the metrics are **halo** (pixels that are neither ink nor paper — the
antialiasing fringe the painting is done over) and **enclosed regions**
(white areas the linework fully surrounds — each one a region a fill
could own).

## Results

| variant | ms | halo % | enclosed regions |
|---|---|---|---|
| **baseline-600** (the 657's settings) | 1810 | 0.048% | 379 |
| dpi-300 | 774 | 0.098% | 171 |
| dpi-450 | 1198 | 0.064% | 277 |
| dpi-900 | 3233 | 0.034% | 546 |
| dpi-1200 | 5013 | 0.024% | 666 |
| noaa-600 | 1722 | **0.000%** | 379 |
| novec-600 (vector AA off only) | 1767 | 0.047% | 379 |
| fontaa-off-600 (**font** AA off only) | 1771 | **0.000%** | 379 |
| thin-solid-600 / thin-shape-600 | ~1750 | 0.047% | 379 |
| gray-600 | 544 | 0.048% | 379 |
| mono-600 | 365 | **0.000%** | 379 |
| noaa-900 | 3136 | **0.000%** | 547 |
| noaa-1200 | 4840 | **0.000%** | 666 |
| **mono-900** | **702** | **0.000%** | **547** |
| mono-1200 | 1232 | **0.000%** | 666 |

## Three findings, two of which contradicted the hypothesis

**1. The halo is FONT antialiasing, not vector.** The harness was built on
the guess that thin vector lines were the problem. They are not.
`-aaVector no` alone leaves the halo at 0.047%, essentially unchanged;
`-aa no` alone takes it to **0.000%**. The fringe comes from the callout
numbers and text, not the linework.

**2. `-thinlinemode` does nothing here.** `solid` and `shape` return
numbers identical to plain `-aaVector no`, to five decimal places. It was
the most promising-looking lever in the manual page and it is inert on
this document. Recorded so nobody tries it again.

**3. DPI and antialiasing are independent, and nothing had tested them
together.** DPI buys enclosed regions — 171 at 300, 379 at 600, 547 at
900, 666 at 1200 — and antialiasing-off buys crispness. Round 1 found
each separately and the grid contained no variant with both. Round 2 added
them and that is where the recommendation came from.

## Why mono rather than `-aa no`

At matching DPI, `-mono` and all-antialiasing-off produce **identical**
enclosed-region counts (547 at 900, 666 at 1200) and both have zero halo.
Mono gets there 4.5× faster because it never builds the greyscale it would
then have to threshold away.

**The caveat, checked rather than assumed:** 1-bit output destroys any
halftone in the source. The greyscale histogram of this figure is 97.6%
pure paper, 2.33% pure ink, and **0.036% midtone** — and that midtone is
the antialiasing fringe itself, not shading. There is no halftone content
to lose. **This check must be repeated for any figure before adopting
mono**; a figure with real grey fills would come out dithered or flat.

## What this does not yet show

- **Whether more enclosed regions actually makes painting easier.** 547
  against 379 is a better-partitioned drawing on this measure, but the
  measure is a proxy. The honest test is painting the same figure from
  two rasterisations and comparing the time, which needs Franz.
- **Whether it holds on other figures.** One figure, one document. The
  657's own Figure 6 should be run through the same grid — if the
  recommendation is the same on both, it is a pipeline default; if not, it
  is a per-figure decision and the harness is how you make it.
- **Nothing is adopted.** `preprocess.py` and the 657's documented
  `pdftoppm -png -r 600` are untouched. Changing the 657's rasterise
  settings would change every mask downstream of it, and the model is
  built from the committed ones.

## The step that isolates the schematic does not exist

Franz asked which step removes the callouts and leader lines and isolates
the schematic. The answer is that **no step does**, and finding that out
is worth more than the rasterize recommendation above.

`preprocess.py` documents six stages. Only the first is used:

| | | |
|---|---|---|
| s0 | crop to the figure body | **the only one anything reads** |
| s1 | grayscale → inverted binary | dead |
| s2 | **thin-structure removal (leader lines / callout strokes)** | **dead, and a pass-through even when run** |
| s3 | hatch close | dead |
| s4 | whisker shave | dead |
| s5 | connected components → per-part masks | dead |

Stage 2 is the one Franz was asking after, and its body is:

```python
s2 = s1
cv2.imwrite(f"{OUT}/s2_noleaders.png", s2)
```

It writes a file called `s2_noleaders.png` with the leaders still in it.
The comment above it says why it was given up:

> leaders are only ~1px thinner than part boundaries at this scale, so
> thickness-based removal kills boundaries too. Leave them: after closing,
> a leader either vanishes into a part blob (harmless) or bridges two
> parts, and bridges are handled by the measured CUTS below.

And `cuts.json` — the hand-measured fallback — **is not on disk**. Nothing
reads s1 through s5, nothing reads cuts.json, and `ground-truth/` holds
exactly three files: the page render, the crop, and the painted crop.

**So the automatic segmentation was attempted, abandoned, and replaced by
painting by hand.** The painting is not a step that happens to be manual.
It is the thing that was put there when this stopped working.

That makes it the automation target, and it reframes the whole question:
the job is not "can painting be sped up" but "can stage 2 be revived".

## Why the reason it was abandoned may no longer hold

The stated obstacle is a thickness one — at 600 DPI leaders and boundaries
are too close to separate with a morphological opening. That is a claim
about pixels, so it can be measured. Stroke widths from the trial renders,
via distance transform on the ink:

| | p10 | p25 | p50 | p75 | p90 |
|---|---|---|---|---|---|
| mono-600 | 2.0 | 2.0 | 2.8 | 6.0 | 8.4 |
| mono-900 | 2.0 | 2.0 | 4.0 | 8.0 | 12.4 |
| mono-1200 | 2.0 | 2.8 | 5.6 | 10.0 | **16.0** |

The thin population is **pinned at 2.0 px at every resolution** — read in
2026-10-17 as the renderer's minimum stroke. It is not. It is ONE PIXEL OF
A 300 ppi SOURCE BITMAP, surviving every upsample. At native resolution the
whole distribution is p25 2.0 / p50 2.0 / p75 2.0 / p90 4.0: every line in
the drawing is one pixel wide and the thickest are two. The spread below is
manufactured by interpolation, which is why no threshold built on it ever
separated a leader from a part boundary — in the source they are the same
width.

The original (wrong) reading follows. The renderer's minimum stroke, a floor. The thick population scales with DPI:
p75 goes 6.0 → 10.0, p90 goes 8.4 → 16.0.

So the gap between them roughly doubles from 600 to 1200. An opening sized
to remove ≤6 px strokes eats p75 boundaries at 600 — exactly the failure
the comment describes — and is comfortably clear of 10–16 px boundaries at
1200.

The code's own numbers corroborate the reading: it says leaders ~2-3 px and
boundaries 4-6 px at 600 DPI, which is p25 = 2.0 and p75 = 6.0 almost
exactly. The measurement and the abandoned comment agree about 600; they
disagree about what happens above it, and nobody has tried above it.

**Not yet demonstrated:** that the thin population IS the leaders and the
thick one IS the boundaries. The correspondence is strong and the code says
so, but the honest test is to run an opening at 1200 and look at what
survives. That is the next trial, and it is a small one.

## Next

Two, in order of value:

> **Answered, 2026-10-17, and the answer is no.** Item 1 below was tried
> four ways and all four fail. The thin population is NOT cleanly the
> leaders: on a Fisher actuator cutaway a yoke wall is also long, straight
> and thin, and no threshold separates them. See
> `PATH — segmentation without painting.md`. The stroke-width table below
> is still correct and is what explained the failure — but it does not
> support the hopeful reading given it here.

1. **Try reviving stage 2 at 1200 DPI.** Morphological opening on the mono
   render, then look at what survives. If leaders go and boundaries stay,
   the most expensive step in the pipeline has a path to automation. If
   they do not, the measurement above is wrong about which population is
   which and that is worth knowing too.
2. Run the 657's Figure 6 through the same rasterize grid — one edit to
   the source block in `rasterize-spec.json` — to see whether the mono
   recommendation is a pipeline default or a per-document call.
