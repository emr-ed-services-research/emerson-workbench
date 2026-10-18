---
title: STAGE — native extraction
type: reference
tags:
  - microlearning
  - fcv
  - automation-lab
  - pipeline
updated: 2026-10-17
status: Built and verified on two documents. Not yet adopted by the 657 pipeline — see the warning.
---

# STAGE — native extraction

`lab/trials/native.py`. The first stage of the figure pipeline, replacing
"render the PDF page at 600 DPI".

```
python lab/trials/native.py <pdf> <page>     # extract + register
python lab/trials/native.py --verify         # reproduce the 657 frame
```

## What it fixes

The figures in these IOMs are **not vector and not 600 DPI**. Each is an
embedded CCITT G4 stencil bitmap at **300 ppi**. The 657 pipeline's first
step renders the *page* at 600 DPI, so everything downstream has been
working on a 2× upsample.

| stroke width | p25 | p50 | p75 | p90 |
|---|---|---|---|---|
| native stencil | 2.0 | 2.0 | **2.0** | 4.0 |
| the 600 DPI render | 2.0 | 4.0 | **5.6** | 8.0 |

At native resolution **every line is one pixel wide**. The spread in the
second row is interpolation, and it is the thing four separate attempts
spent their effort thresholding: `preprocess.py`'s abandoned stage 2, two
deleader variants, and a frontier-thickness merge. None of them could have
worked. There is no thickness difference between a leader and a part
boundary in the source.

## What it does

1. `pdfimages -list` finds the stencil and its native ppi; `pdfimages -png`
   extracts it.
2. Polarity is normalised by taking ink as the minority class — the raw
   stencil arrives inverted, since a stencil marks where paint goes.
3. The stencil is **located on the page** by template matching against a
   mono page render at its own ppi, over the four right-angle rotations.
4. A second pass refines the offset to half-native precision.
5. Writes the upright stencil plus a sidecar JSON: ppi, size, rotation,
   page offset, and the match score.

### Why matching rather than parsing the PDF

Both were tried. Parsing `pdftocairo -svg` works on the 657 — clip rect
(199,127)–(421,390.559) pt, exactly 926×1098 px at 300 ppi — and fails on
the 667, which has no clip path and no transform attribute at all.

Matching is also the better instrument, because it returns a **confidence**.
A parse either silently succeeds or silently misplaces. Below `MIN_MATCH`
this stage refuses rather than returning a wrong offset.

That earned itself immediately: **the 667's stencil is stored rotated 180°**
(0.910 at 180°, 0.128 at 0°). A parse would have got it wrong without
complaint.

## Verified

| | | |
|---|---|---|
| 657 p.24 | 926×1098, 300 ppi, rot 0 | match **0.9992** |
| 667 p.27 | 1678×1884, 300 ppi, rot 180 | match **0.9104** |

For the 657 the match agrees with the PDF clip rect to 2 px — two
independent methods, same answer.

`--verify` reproduces the 657's own crop frame from the native stencil:
740×1125, **exactly half** of the committed `s0_crop.png` at 1480×2250, ink
5.32% against 5.32%. Compared at native resolution the best alignment is at
**(0,0) shift**, so the registration is exact; the residual IoU of 0.63 is
the downscale-and-threshold fattening lines, not misalignment.

## Scored

657 Figure 6 against the painting (floor 0.117, painting 1.000):

| input | regions | strict | merged |
|---|---|---|---|
| 600 DPI render, best settings | 78 | 0.152 | 0.339 |
| **native stencil** | **25** | **0.236** | 0.336 |

Over the floor, the gain more than doubles, with a third of the
fragmentation. Still short of usable — the large castings remain the
failure — but it is the first change all session that moved the number for
a reason that was understood first.

## ⚠ Not adopted by the 657 pipeline, deliberately

`preprocess.py` is untouched. **Changing the 657's input would change every
mask downstream of it, and the model is built from the committed masks.**
This stage is for new work — the 667 and everything after — and for
measuring against the 657 rather than rebuilding it.

If the 657 is ever re-cut, the frame correspondence is exactly 2× and
`--verify` is the check.
