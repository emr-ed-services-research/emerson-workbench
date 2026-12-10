# Cascade Loop — lesson plan

Three lessons on one page, built to the Fisher 657 standard. What each
teaches, what the learner is asked to *do*, and where every number came
from.

First deliverable user: **Brent**, Manager of ASP technicians. Longer
term: the first entry in a reusable loop series in the asset library.

> **Status of the build, 2026-11-06.** The lessons play through and
> **nothing is scored.** `LESSON_TASKS_ENABLED` in `pipeline/page.html`
> is `false`, exactly as the 657 shipped for its own review pass.
>
> That is not deferral, it is a gate. The 657's rule is that the
> curriculum's Bloom level decides the interaction and nothing may decide
> it locally — and there is no loop-control curriculum. The proposed
> block is in `Competencies.md`. **The assessments below are designed and
> cannot be correct until that block is adopted.**

---

## The three lessons

| # | Lesson | Competency | Bloom | Learner does |
|---|---|---|---|---|
| 01 | The Tank | `ctl.loop.explain-capacity` | understand | operates it; nothing scored |
| 02 | The Position Loop | `ctl.loop.operate-position-loop` | **apply** | **performs it** — assessed |
| 03 | The Cascade | `ctl.loop.evaluate-cascade-benefit` | **apply** | **performs it** — assessed |

Running underneath, surfaced but never scored on its own:

| Competency | Bloom | How it is exercised |
|---|---|---|
| `ctl.loop.read-level-span` | remember | every readout is against the 0–10 ft transmitter span, so retrieval happens continuously |
| `ctl.loop.explain-cascade-link` | understand | the orange run is drawn only when the link is made |
| `ctl.loop.state-cascade-precondition` | apply | exercised *inside* lesson 3's task rather than scored separately |

Two performances, one exploration. The same consequence the 657 reached:
the Bloom level decides it, the count falls out.

---

## What the learner does, and what is measured

### Lesson 1 — The Tank

**Task.** Bring the level to rest. Set the inflow against the outlet
until the rate readout sits at zero and stays there.

**Measured quantity.** `dLevel/dt`, in ft/min, which the page computes
from the mass balance rather than by differencing two displayed levels.

**Band: 0.005 ft/min.** The rate readout prints three decimals of a
ft/min, so that is the finest distinction the instrument offers. Same
derivation as the 657's three bands, re-derived for this instrument
rather than borrowed from them.

**No tolerance exists in any source.** There is no published figure for
"how steady is steady" on a level. Recorded here as the 657 records its
own gap — see `bs657-cmp-no-stated-tolerance` for the precedent.

**Sequencing is enforced.** The task refuses to judge while the drain is
open: a level balanced against a disturbance the learner is also holding
is not a balance, it is two hands on the scale.

### Lesson 2 — The Position Loop

**Task.** Put the stem at a commanded travel, with the positioner in
circuit, and then bypass it and see what happens to the same signal.

**Measured quantity.** `|travel − setpoint|`, percent.

**Band: 0.5 %.** The valve's own command deadband. Below that the valve
does not move at all, so a tighter band would be asking the learner to
hit something the hardware cannot resolve — the band is a property of the
final element, which is the honest place for it to come from.

**What the bypass teaches.** With the positioner out of circuit the valve
settles **6 % off** its signal, because spring and pressure balance
against the load rather than against a measurement. That number is
`loadOffset` and it is representative, not sourced — the exact-geometry
657 is where real packing friction lives. The lesson says so.

### Lesson 3 — The Cascade

**Task.** Introduce the same upset twice, once with the link made and
once with it broken, and report the peak level deviation each time.

**Measured quantity.** Peak `|level − setpoint|`, feet, across the upset
and the recovery.

**Band: 0.01 ft.** The level readout prints two decimals of a foot.

**Two upsets, and the difference between them is the lesson.**

| Upset | Where it lands | Cascade closed | Cascade open | Better by |
|---|---|---|---|---|
| Drain, 200 gpm | the **outer** loop — on the tank | 1.384 ft | 1.951 ft | **29 %** |
| Valve load, 6 % → 20 % | the **inner** loop — on the valve | 1.242 ft | 2.758 ft | **55 %** |

Measured by `pipeline/lesson.test.mjs`, which fails the build if either
stops being true.

**This is a correction to the original design, and it matters.** The
series was specified with one disturbance, the drain. A drain acts on the
tank — the outer loop — and against an outer disturbance a cascade buys
little beyond what the outer controller's integral action buys anyway.
**A cascade's benefit is rejecting what enters the inner loop before it
ever reaches the outer measurement.** A lesson that only showed the drain
would be demonstrating the weaker half of the claim and calling it the
claim. So there are two upsets, and the contrast is the teaching.

---

## The limit each lesson states

The 657 established that a lesson names what it cannot do. Each of these
is on the page, not only in this file.

**Lesson 1.** The outlet here is a fixed restriction, so the tank
self-regulates — any inflow eventually finds a level. A real tank
discharging through a **pump** does not: outflow is then independent of
head, and the tank is a pure integrator that never settles anywhere. The
learner is watching the gentler of the two cases.

**Lesson 2.** Stiction is deliberately absent. A sticking valve
limit-cycles and no retuning fixes it because the fault is mechanical.
Leaving it out means what the learner sees is unambiguously a healthy
loop. LoopBench can switch it on against real hardware.

**Lesson 3.** The precondition is breakable, on purpose. A cascade only
helps when the inner loop is much faster than the outer. Here the valve
strokes in **4 s** against a tank time constant of **404 s** — about a
hundredfold separation. That separation is computed by the capacity
layer, not asserted.

---

## Where every number comes from

| Quantity | Value | Source |
|---|---|---|
| Pipe bore | 6.065 in | ASME B36.10M, through the Process Core catalogue |
| Nominal flow | 560 gpm | NPS 6 sch 40 at 6.2 ft/s — the cascade lab's own declared figure |
| Valve Cv | 224 | FV-101 in the cascade lab netlist |
| Supply ΔP | 15 psi | 50 psi source to 35 psi sink, same netlist |
| Static head | 0.4333 psi/ft | 62.4 lb/ft³ ÷ 144 in²/ft². Arithmetic |
| Tank 8 ft × 12 ft | **declared** | **no standard this vault holds dimensions a vessel** — `Standards/vessel-dimensions.md` |
| Outlet Cv 380 | **derived** | sized so 560 gpm balances at mid-span; lands at 5.01 ft |
| Tank tau 404 s | **computed** | capacity layer, checked against a measured 63.2 % rise |
| Stroke time 4 s | representative | LoopBench's SimulatedValve default |
| Load offset 6 % | representative | not sourced, and the lesson says so |
| PID behaviour | ported | LoopBench `control/pid.py`, pinned to 1e-9 |

---

## The mistake this build made, recorded

The first version modelled the positioner as a **PID whose output was a
position command**, feeding a valve that is itself a position follower.
That is an integrator inside an integrator. It oscillated at any useful
gain, and at a gentle one took **114 seconds** to settle a 25 % step —
which would have destroyed lesson 3, because the whole precondition is
that the inner loop is fast.

LoopBench already had the finding written down from its own bench: *"a
position loop closes on a 5-second stroke with no process in between, so
it goes unstable on gains that would be modest anywhere else."* It was
not read before building.

The fix was to stop modelling the thing twice. A positioner is not a
controller in a 0.25 s scan; it is an instrument whose own loop closes
far faster than this page samples, and whose limit is pneumatic. Travel
follows command; the stroke is the lag. A 25 % step now settles in
**1.00 s** with no overshoot.

`Cascade` and the second `PID` remain in `lib/control.js`, tested, for
the genuine two-controller case — a level controller cascading to a
**flow** controller, which is what the Process Core's cascade lab draws.
This page cascades level to a **position** loop, which is also a cascade
and is what the series was specified as.

---

## Source

Physics: `45 - Process Core/src/capacity.js` (@layer capacity, 32 checks)
and `55 - Interactive Models/lib/control.js` (ported from LoopBench's
`control/pid.py`, 19 checks). Both vendored into `pipeline/physics.js`
and held identical by `pipeline/vendor.test.mjs`.

Claims: `pipeline/lesson.test.mjs` — 15 checks that each lesson teaches
what it says, including both cascade comparisons.
