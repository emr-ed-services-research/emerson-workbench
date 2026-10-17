---
title: fair3 — reconstructed
type: log
tags:
  - microlearning
  - fcv
  - automation-lab
  - pipeline
updated: 2026-10-17
status: Three dead stages run again. Both audits clean. NOT bit-exact — see the boundary.
---

# fair3 — reconstructed

**The result in one line: the three blocked pipeline stages run again, and
both of their audits against the painted masks pass with zero violations —
but this does not reproduce the 657's committed geometry, so those files
stay authoritative.**

## What was lost

`centerline-upper2.py` and `assemble-lower.py` both open with

```python
sys.path.insert(0, "_fairing-experiments")
from fair3 import fit_cubic, _bez
```

and the module was gone: not installed, not on disk, **never tracked in
git**, not gitignored. `assemble-upper3.py` then failed for want of
`centerline-upper2.py`'s output. That is README **step 7, the
declared-geometry finish** — three stages, dead.

The 657 kept building only because step 7's *outputs* are committed as
JSON. Nothing could be re-derived, and **model #2 had no step 7 at all.**

## What was rebuilt

`pipeline/_fairing-experiments/fair3.py` — Philip J. Schneider, "An
Algorithm for Automatically Fitting Digitized Curves", Graphics Gems I
(1990). The imported names, the argument order
`(points, start tangent, end tangent, error)` and the four-control-point
segments the callers index as `ctrl[3]` are that algorithm's, so this is a
reconstruction of a published method rather than something invented here.

Chord-length parameterise, fit one cubic by least squares with both end
tangents constrained, measure the worst deviation, then either accept,
improve the parameterisation by Newton-Raphson and refit, or split at the
worst point and recurse.

## Verified against the painted masks, which is the right bar

Both stages carry their own binding audit — they check the fitted band
against Franz's paint, which is the actual ground truth. Both pass clean:

| Stage | Audit | Result |
|---|---|---|
| `assemble-lower.py` | `0 beyond 6px (worst 4.2)` | **clean** |
| `assemble-upper3.py` | `0 points beyond 6.0px` | **clean** |
| `centerline-upper2.py` | no audit | runs, rc=0 |

That is the check the pipeline itself was built to apply, and the
reconstruction satisfies it.

## The boundary — read this before using it on the 657

It is **not** bit-exact against the committed outputs.

| | Committed | Reconstructed |
|---|---|---|
| `lower-shell-path.json` | 2,258 numbers | 2,258 — **90% bit-identical**, max deviation **0.50 px**, mean 0.027 px |
| `upper-shell-path.json` | 1,236 numbers | 1,188 — **different segmentation** |

The lower path's divergence is beautifully contained: exactly **four
clusters of ~40 points**, and 40 is `np.linspace(0, 1, 40)` — one Bézier
segment's samples, appearing four times (outer and inner, each mirrored).
So **a single segment in the whole chain fits differently**; everything
else matches to the digit.

**Therefore:** the committed JSONs remain authoritative for the 657.
Do not regenerate them. The shipped model was re-verified after this work
and still builds **byte-identical**.

## What the gap tells us about the lost module

The difference is not a parameter I failed to guess. Swept and ruled out:

| Tried | Effect |
|---|---|
| `MAX_ITERATIONS` 1, 2, 3, 4, 8 | identical — converges after one |
| `MAX_ITERATIONS` 0 | different shape, so reparameterisation IS used |
| degenerate-guard epsilon ×10⁻⁶, absolute, ×10⁻¹² | no change |
| guard on `<= 0` only, or removed entirely | no change — **the guard never fires** |
| split tie-break `>` vs `>=` | no change |

Nothing in the stock algorithm's parameter space moves it, and the upper
curve segments differently rather than merely shifting. The folder name is
the tell: **`_fairing-experiments`**, and the module is **`fair3`** —
*fairing* a curve, third attempt. The lost file was an experimental variant
that did something beyond fitting, and it had at least two predecessors.

Reproducing an unknown experiment bit-for-bit from one output sample is not
a reachable goal, and chasing it further would be chasing 0.5 px at 600 DPI
— about 0.0008 in on a part measured in inches.

## What this unblocks, and what it does not

**Unblocked:** model #2 has a step 7. A new model can be taken through the
declared-geometry finish, and its own binding audit will say whether the
result holds against its paint.

**Still open:** if the 657's shell paths ever need re-deriving — a shape
questioned, a mask corrected — this will produce a *slightly different*
answer than the file on disk. That difference is sub-pixel and audits
clean, but it is a real discontinuity and should be a deliberate decision,
not a side effect.

**Worth doing later:** a fairing pass on top of the fit (curvature
continuity across segment joins) is the obvious candidate for what `fair3`
actually did. If the upper curve's segmentation matters, that is where to
look.

## One remaining fragility, not fixed

Both callers do `sys.path.insert(0, "_fairing-experiments")` — **relative
to the current directory**, so they only work when run from `pipeline/`.
That is the same class of defect as the two absolute paths fixed on
2026-10-17. Left alone for now because changing it means editing the
callers rather than adding a file, and the module is new enough that the
convention should be settled deliberately.
