---
title: LOG — flow-field continuity across grid pitch
type: log
tags:
  - project
  - process-core
  - flow-field
updated: 2026-10-17
status: Fixed and checked. Uncommitted on ed-archetype-swap-wip.
---

# LOG — flow-field continuity across grid pitch

**2026-10-16, overnight.** Picked up from the "Pre-existing, found, NOT
fixed" entry in `HANDOFF — the authored flow path.md`, which is now
corrected in place and points here.

Chosen over phase 1b deliberately: phase 1b is gated on Franz's acceptance,
and the handoff's own §6 says *"numbers do not speak for the picture — look
at it."* This session had no browser automation and could not look at
anything. A purely numeric defect was the honest thing to work on
unattended.

---

## 1. The reported defect does not exist

The handoff said `solveField2D` returns **zero flux** at cell sizes 0.40,
0.26, 0.20 and 0.14, working at 0.34 and 0.10.

Swept 72 combinations — 12 pitches × 6 travels × both flow directions, with
`minGap` fixed at 0.612, scaled as `cell × 1.8`, and omitted entirely.
**No zero-flux case. Nothing threw.** `minGap` does not affect the result
at all: all three variants returned identical numbers to four decimals.

Worth recording plainly, because the claim was written confidently enough
that the next person would have spent the evening hunting it.

## 2. What is actually wrong — flow-up loses half its flow

The same sweep showed flow-**up** at 0.14 returning **0.488** of the flow
it was given, where every neighbouring pitch returned ~0.99.

Narrowed at 0.005 in steps. Worst departure from continuity across seven
stations, 50% travel:

| cell | down | up |
|---|---|---|
| 0.220 | 1.8% | **94.3%** |
| 0.180 | 3.3% | **94.1%** |
| 0.165 | 1.7% | **93.7%** |
| 0.140 | 1.3% | **93.6%** |
| 0.120 | 1.3% | **93.7%** |
| 0.115 | 1.1% | **93.5%** |
| 0.200 | 4.1% | 2.8% |
| 0.100 | 0.9% | 0.9% |

**Flow-down was right at all twenty pitches tried. Flow-up failed at five
of them**, with the fifteen in between fine — intermittent against grid
pitch, which is why one-pitch testing could never see it.

The signature was flux **decaying monotonically along the valve**: 0.935 of
Q at x = −13 falling to 0.059 at x = +13. Not noise. Flow leaking away.

## 3. Root cause

Two wrong hypotheses were eliminated first, both cheaply:

- **`areaAtX` station ordering.** Its comment says *"they run left to
  right, so this is a plain walk"*, and `place()` mirrors x for flow-up, so
  this looked certain. Measured: stations ascend in **both** directions.
  Not it.
- **Throat cells missed by containment.** `maxSpeedIps` reads 1030–1500 in
  the bad cases against 3786–6613 in the good ones, so the solver plainly
  was not seeing the constriction. But counting cell centres inside the
  throat rings gave **191 for both directions** at the worst-failing pitch.
  Not it either.

The residual converged to ~9.5e-9 in every case, good and bad, which ruled
out non-convergence and pointed at the boundary condition.

**The cause: the same opening is probed at two different depths.**

```
reachability check   idxOf(op.x + op.nx * cell * 1.5, ...)
boundary condition   idxOf(op.x + op.nx * cell * 0.5, ...)
```

`idxOf` rounds to a cell centre. The traced cavity does not end exactly on
its opening — on this EWT they differ by **0.041 in** — and which end
overhangs **flips with flow direction**, because `place()` mirrors x. At
certain pitches the rounding carried the shallow probe past the last marked
column, so the outlet found **zero** cells.

Measured directly, replicating the solver's grid and flood fill:

| cell | inlet @0.5 | outlet @0.5 | outlet @1.5 | flux/Q |
|---|---|---|---|---|
| 0.185 | 54 | 54 | 54 | 0.991 |
| 0.180 | 56 | **0** | 56 | 0.459 |
| 0.165 | 60 | **0** | 60 | 0.490 |
| 0.140 | 72 | **0** | 72 | 0.490 |
| 0.135 | 74 | 74 | 74 | 0.991 |
| 0.115 | 87 | **0** | 86 | 0.491 |

Perfect correlation across all ten pitches tested.

**And it was silent by construction.** With no outlet cells, `fout` stayed
0, and the volume balance was guarded by `if (fin > 0 && fout > 0)` — so it
was simply skipped. The solver was handed inflow with no outflow: a Neumann
problem with no solution. The relaxation returned its least-squares
near-miss at a residual that looks converged.

## 4. The fix

`src/flowfield.js`, two changes:

1. **The opening is found at whatever depth holds it.** Step outward
   through 0.5, 1.5, 2.5 cells until the probe lands in the solved domain.
   If none do, **refuse** — with a message naming the opening, its x, and
   the pitch.
2. **The balance no longer skips silently.** `if (fin > 0 && fout > 0)`
   became a refusal when either side carries no volume. Reaching it now
   means the openings found cells but their *depth* came to zero, which is
   a modelling fault and cannot be solved past.

**Verified surgical.** Against the pre-change file at 25 pitches, every
number is bit-identical except the broken ones:

| cell | before | after |
|---|---|---|
| 0.320 | 94.1% | 5.3% |
| 0.310 | 94.1% | 4.4% |
| all others | — | unchanged |

Flow-up worst departure across the working band: **94.3% → 5.6%**, which
now matches flow-down's 5.7%.

## 5. What was NOT fixed, and is real

A **5–12% continuity error at coarse pitches** (0.28–0.40 in), in **both**
flow directions, identical before and after this change. It is ordinary
discretisation error on a valve with a thin throat, it is not
direction-specific, and it is outside this defect. The existing
single-pitch check tolerates it at 8%.

Recorded rather than quietly absorbed: the suite's 0.34 default sits at
5.7%, which is **most of that 8% budget already spent**. Anything that
makes the coarse-grid error slightly worse will read as a mysterious
failure of an unrelated change.

## 6. The checks

Eleven new ones in `test/flowfield.test.js`, at five pitches:

- **Absolute** — continuity within 8% at every pitch, both directions. Same
  bar as the existing single-pitch check.
- **Symmetry** — the two directions must depart by the *same* amount,
  within 2.5 points. This is the sharp one: the same casting flowed the
  other way is the same conservation problem, so a direction-specific
  answer means a direction-specific bug. Before the fix these read 1.8%
  against 94.3%.
- **Refusal** — an opening that touches no cavity is refused, not solved
  past.

**Proved to bite.** Reinstating the pre-change file fails 8 of them, with
the 0.200 control correctly staying green because that pitch was never
broken.

## 7. Why this seam keeps producing bugs

This is the **third** defect in the flow-up / `place()`-mirrors-x seam that
the handoff records:

1. Face reporting asked the chamber traced as "left" for the left face, so
   a flow-up valve reported `faces: null, null`.
2. The body-bore fix paired `chamberL` with the inlet face by name, making
   the two directions different castings.
3. This one.

All three are the same shape: **something keyed to a side rather than to a
role, in a model where mirroring changes which side is which.** Worth a
sweep for other instances rather than waiting for the fourth — run in §7b.

*An earlier draft of this section claimed the symmetry checks "would have
caught all three." Injection says otherwise: defects 1 and 2 are caught by
the pre-existing point-for-point casting check, not by anything added here.
Corrected in §7b rather than left standing.*

## 7b. The sweep for other instances — run, and what it found

Ran the sweep §7 called for, as a generic **direction-symmetry probe**
rather than by reading code: build the same valve both ways and compare
everything that cannot legitimately depend on direction.

**The model came out clean on every quantity that matters.** Exact to
machine precision, at 0/10/25/50/75/100% travel:

- open area — identical
- flow-path stations — the up sequence is the down sequence reversed,
  with x negated, to 1e-6
- throat (window) area — identical
- faces — both directions report both faces and agree
- every wetted ring but one — bit-identical or within 1e-15

**One residual asymmetry, and it is benign.** The cavity over the plug head
is 0.0237 in² (0.056%) larger flowing up. Localised to a single ring; every
other ring matched exactly.

Cause, measured rather than guessed: that cavity is not a polygon anybody
wrote down. It is found by **scanning x across the plug in 240 steps** and
recording where the metal stops. The scan starts at the plug's own `x0`,
the plug is asymmetric about the port, so turning the valve round moves
where the samples land. One step is 8.068/240 = **0.0336 in**; the two
directions differ by **0.0338 and 0.0334 in** on the two sides. Exactly one
step, which is what a rasterised edge is allowed to be wrong by.

**Left alone deliberately.** That region is excluded from the flow solve by
construction — it is wetted and carries no flow — so the error reaches
nothing but how a fill is drawn, by a thirtieth of an inch on a thirty-inch
valve. Rewriting the scan to chase it would be a real change to a working
model for no gain.

### Six checks added to `geometry.test.js`, and an honest note on them

Four exact (open area, station reversal, throat area) and three bounded
(wetted cavity within 0.5%, ten times looser than the scan can produce —
a leash against a region that stops being mirrored at all, not a
rasterisation tolerance).

**Two fault injections did NOT fire them**, and that is worth recording:
reverting `place()`'s mirror (`mx = 1`), and reproducing historical defect
2 by pairing the chambers by NAME instead of by geometry. Both were caught
instead by the **pre-existing** "flow-up is the same casting turned round,
point for point" check, which compares the whole casting and is strictly
stronger on casting polygons than anything added here.

**A third injection settled it.** Perturbing the flow-up throat rings by 1%
fires `the windows it flows through are the same size` — and the
point-for-point casting check **stays green**, because the throat comes out
of `wettedAt`, not out of the casting. So the two are complementary rather
than redundant: the existing check guards the casting, these guard the
derived outputs the flow field actually consumes.

The other checks here remain **unproven by injection**. They guard
quantities no constructed fault has yet moved. Recorded as a leash, not
claimed as a demonstrated net.

## 8. State

- `node test.js` — see below
- `node vendor.js "../50 - Lunar Process Engineer"` — re-vendored
- `cd "50 - Lunar Process Engineer" && node build.js` — see below
- **Nothing committed.** Branch `ed-archetype-swap-wip`.
- Franz's authored path (`lab/paths/*.json`) untouched.
- Phase 1b not started — it is gated.
- The §5 `EPS` fix in `plant.wetted` not reapplied — it is parked until the
  push-out work resumes, per the handoff.
