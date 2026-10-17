---
title: BASELINE — 657 model pipeline
type: reference
tags:
  - microlearning
  - fcv
  - automation-lab
  - baseline
updated: 2026-10-17
status: Machine time measured. Human time NOT measured — only Franz can supply it.
---

# BASELINE — 657 model pipeline

Measured 2026-10-17, before any automation work, so "much better" has a
before to be better than. Run on a full copy of the model folder in a
scratch directory; the real folder and the published artifact were not
touched.

**Provisional location.** This belongs in the Flow Controls Microlearning
project space once that is formalised. It sits in `00 - Project` meanwhile
because that is where the rest of the FCV material is.

---

## The headline — corrected 2026-10-17

An earlier version of this note said "the entire automated portion runs in
about eleven seconds." Franz rejected that, and he was right: **eleven
seconds is the GEOMETRY SCRIPTS, and they are not the automated portion.**

Narration generation is automated too, and it is two orders of magnitude
larger. From `narration/NOTES.md`, measured on this same 657 run:

> the full module (~2:45 of speech) took **~6.5 minutes** of generation.
> Single-segment re-rolls are 10–40 s each.

So the real shape:

| | |
|---|---|
| Geometry scripts, one pass | **~11 seconds** — effectively free |
| Narration generation, per module | **~6.5 minutes**, plus 10–40 s per re-roll |
| Painting the masks | **hours**, human |
| Choreography and timing | human |
| Iteration | the multiplier on all of it |

The argument survives and gets sharper. Making the geometry scripts faster
is still worth nothing. But the automated cost that *does* matter is the
narration chain — which is also the one that never amortises, since it is
paid per micro rather than per device.

## Machine time, measured

| # | Stage | Tool | Machine time | Reproduces? |
|---|---|---|---|---|
| 1 | Rasterize | `pdftoppm -png -r 600 -f 24 -l 24` | 2,283 ms | yes |
| 2 | Crop to the master frame | `preprocess.py` | 1,328 ms | **yes — `s0_crop.png` byte-identical** |
| 3 | **Paint the part masks** | **Franz, by hand** | **NOT MEASURED** | human gate |
| 4 | Masks from paint | `masks-from-paint.py` | 4,239 ms | yes |
| 5 | Trace / measure | `refine2.py` | 866 ms | yes |
| 6 | Yoke measure | `yoke-measure.py` | 626 ms | yes |
| 7 | Yoke assemble | `assemble-yoke.py` | 785 ms | yes |
| 8 | Centreline, upper | `centerline-upper2.py` | **BLOCKED** | see below |
| 9 | Assemble upper | `assemble-upper3.py` | **BLOCKED** | depends on 8 |
| 10 | Assemble lower | `assemble-lower.py` | **BLOCKED** | see below |
| 11 | Build the model | `build_refined2.py` | 388–452 ms | **yes — byte-identical to the shipped model** |
| 12 | Narration | `narration/` (own venv) | not measured | separate pipeline |

**Total measurable: ~10.6 seconds**, rasterize through built model.

## What reproduces, and that it does at all

Starting from the painted ground truth and deleting every generated mask,
the chain regenerates and **rebuilds `657-working-model.html` byte for
byte**. The pipeline is deterministic. That is worth knowing before anyone
tries to automate it — and it means the 657 can serve as a regression test
for any change to the tooling.

## Three stages cannot run — `fair3` is gone

`centerline-upper2.py` and `assemble-lower.py` both do

```python
from fair3 import fit_cubic, _bez
```

and **there is no `fair3` anywhere.** Not installed, not on disk, never
tracked in git, not gitignored — a loose local file that no longer exists.
`assemble-upper3.py` then fails for want of stage 8's output.

This is README **step 7, the declared-geometry finish** — the stage that
turns traced contours into faired, declared geometry, and the one carrying
Franz's grammar declaration and per-part sign-off.

**The 657 is unaffected today** because the stage's outputs are committed
(`upper-shell-path.json`, `lower-shell-path.json`, `yoke-shell-path.json`),
which is why the build still reproduces. But:

- those files cannot be regenerated, so nothing downstream of them can be
  re-derived if a shape is ever questioned;
- **model #2 has no step 7 at all.**

`fit_cubic` and `_bez` are a cubic-Bézier least-squares fit with
reparameterisation — a standard, reconstructable algorithm, not lost
knowledge. But a reimplementation has to be held to reproducing the
committed shell paths, or the 657 stops being verifiable. **That is a real
task and it belongs at the front of the Automation Lab**, because it blocks
the next model.

## Two path defects, fixed 2026-10-17

Both were silent and both would have surfaced in a demo.

1. **`build_refined2.py` — four absolute paths** into
   `20 - Source Library/Interactive Models/…`, a folder that moved to
   `55 - Interactive Models` on 2026-10-12. All four narration files
   resolved to MISSING. **The model build could not run at all.** Now
   derived from `__file__`.
2. **`masks-from-paint.py` — read the painted ground truth from
   `C:/Users/E1552882/Documents-Local/s0_crop_painted.png`**, outside the
   repository and unversioned. The expensive, irreplaceable human artefact
   was being read from a loose file one tidy-up away from deletion.
   Verified byte-identical to `ground-truth/s0_crop_painted.png`
   (md5 `3da9b795…`) and repointed at the vault copy.

Both verified by rebuilding to byte-identity afterwards.

## An undocumented step

`build_refined2.py` writes `../657-refined.html`. The shipped file is
`657-working-model.html`. **The promotion from one to the other is not in
the README's nine stages** and is presumably a manual copy. Small, but it
is exactly the kind of step that is forgotten on model #2.

## What is NOT measured, and matters more

**Human time.** Only Franz can supply these, and they are the real
baseline:

| Stage | Hours |
|---|---|
| Painting the part masks (stage 3) | |
| Grammar declaration + per-part sign-off (step 7) | |
| Script writing, per micro | |
| Narration recording / correction, per micro | |
| Choreography timing, per micro | |
| Review and publish, per micro | |

**The per-micro chain is the one that never amortises.** The 657 has four
micros and 25 narration files totalling 32 MB. Model build is paid once per
device; micro development is paid every time. A baseline that only measures
model building measures the cheaper half.

## For the record

- 657 size 30, built 2026-09-24/25, from 657 IOM `D100306X012` figure 6.
- 46 generated masks in `pipeline/parts2/` at rest; 16 come from
  `refine2.py`, the remainder from the assemble stages.
- Published artifact `f7448bd3` was **not** touched. It is shared and sits
  in Tom's documents.
