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

**Recommendation: `pdftoppm -mono -r 900`.** Zero antialiasing halo, 547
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

## Next

Run the 657's Figure 6 through the same grid. That is one edit to
`rasterize-spec.json` — the source block — and it answers whether this is
a default or a per-document call.
