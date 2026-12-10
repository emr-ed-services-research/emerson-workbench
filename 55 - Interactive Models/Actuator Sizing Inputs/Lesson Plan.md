# Actuator Sizing Inputs — lesson plan

What this teaches, what the learner does, and where every number came
from. Built to the Fisher 657 standard.

Class **13101 / 13102**, Control Valve Engineering. Audience is engineers.

> **Status of the build.** The assessment is designed below and is
> **switched off** — `LESSON_TASKS_ENABLED = false`. The lesson runs
> through and nothing is scored. See "Assessment" for why that is a
> decision rather than a gap.

---

## The lesson

| | |
|---|---|
| Competency | `eng.actuation.actuator-selection-and-force-torque-sizing.calculate-sliding-stem-thrust` |
| Bloom | **apply** |
| Statement | *"Calculate required thrust for a sliding-stem valve (unbalance area, seat load)."* |
| Read from | `10 - Courses/Control Valve Engineering 1/Curriculum — CVE1.md` ~line 178 |

The level is the curriculum's, not this file's. `apply` means the learner
performs the calculation, which is what the page asks them to do.

**Run time** 4:45, one topic.

Also exercised, not scored separately: the sibling competency
`…select-actuator-type-and-failsafe` (**evaluate**) — the actuator-check
half of this page is the force side of that judgement, and the
air-to-open/close microlearning is its other half. Both come from CVE1
Chapter 6's same competency group, which is why they share source
material.

---

## What the learner does

**Build the force.** Choose a port diameter, valve style, shutoff
differential, leak class, stem size and packing type. The page shows each
of the four terms separately and sums them.

**Then check an actuator against it.** Enter diaphragm area, bench set and
operating-range start. The page computes the precompression and says
whether the selection clears the requirement — and by how much.

The default state is deliberately a valve a 100 sq in actuator **cannot**
hold: a 4-3/8 in port at 100 psi shutoff needs 2,128 lbf and the actuator
offers 300. An engineer should meet that immediately, because the common
error is assuming a familiar actuator will do.

---

## The four terms, and their sources

All from the Control Valve Handbook, Sixth Edition (D101881X012),
chapter 5. Every value transcribed from the PDF text, none interpolated.

| | Term | How it is found | Source |
|---|---|---|---|
| **A** | static plug unbalance | net pressure differential × net unbalance area | §5.11.1.1 p.123; **Figure 5.2** p.123 |
| **B** | seat load | lb per lineal inch of port circumference × π × port diameter | §5.11.1.2 p.124; **Figure 5.4** p.124, **Figure 5.3** p.124 |
| **C** | packing friction | by stem size, packing type and pressure class | §5.11.1.3 p.125; **Figure 5.5** p.125 |
| **D** | additional | bellows stiffness, seal friction, soft-metal seating | §5.11.1.4 p.124 |

`Total force required = A + B + C + D` — §5.11.1, p.123, the source's own
expression.

### Three places the model refuses rather than guesses

**A dash in Figure 5.2 is not a zero.** The printed table lists no
balanced unbalance area for ports below 1-5/16 in. Asking for one raises,
because a silent zero would under-size an actuator.

**Class I and Class V carry no number.** Figure 5.4 gives Class I as *"as
required by user specification, no factory leak test required"* and Class
V as *"metal seat — determine… from Figure 5.2"*. The page reports the
term as **not knowable** and withholds the total, rather than inventing a
figure. An engineer may supply one, and then it computes.

> **Reproduced as printed.** That Class V cross-reference says *Figure
> 5.2*, which is the unbalance-area table; the seat-load graph is Figure
> 5.3. The index entry for Figure 5.4 flags the same oddity. It is shown
> as the book prints it — if a reader is being sent somewhere, they
> should be sent where the book sends them, not where we think it meant.

**Figure 5.5 has dashes too.** No graphite friction is listed for a 5/16
in stem at any class, nor for a 1 in stem at class 150. Those raise.

### Class IV splits on port diameter

40 lb per lineal inch **up through** a 4-3/8 in port, 80 lb per lineal
inch larger than that. The boundary is inclusive, as printed, and the
test pins it at 3-7/16, 4-3/8 and 7 in.

---

## The sting, and the published check

§5.11.2, p.126 — the point the lesson exists for:

> *"Knowing the required force is not the same as selecting an actuator."*

For a spring-and-diaphragm air-to-open actuator, what is available at the
start of travel is the **precompression**, and the Handbook defines the
differential exactly:

> *"The precompression can be calculated as the difference between the
> lower end of the bench set (6 psig) and the beginning of the operating
> range (3 psig). This 3 psig is used to overcome the precompression so
> the net precompression force must be: 3 psig X 100 sq. in. = 300 lbf.
> This exceeds the force required and is an adequate selection."*

So the differential is `benchSetLow − operatingRangeStart`. **Not** the
bench-set lower end alone, and **not** the bench-set span. That is the
single most mistakable step in the method and it is what the test pins.

**And the opposite risk, from the same section:** *"an actuator could
supply too much force and cause the stem to buckle, to bend sufficiently
to cause a leak, or to damage valve internals."* Bigger is not safer. The
page says so where the learner will read it.

---

## The test

`pipeline/sizing.test.mjs`, 32 checks, wired into `pipeline/build.py` as a
gate — the build refuses to write if the model stops agreeing with the
Handbook.

**One honest limit, stated rather than papered over.** §5.11.2 *supposes*
the required force: *"Suppose 275 lbf. is required to close the valve
calculated following the process described earlier."* It never gives the
A/B/C/D breakdown that produces 275, so **275 cannot be re-derived** — it
is an input to the example, not an output.

What the Handbook *does* publish, and what the test reproduces exactly:

```
6 psig − 3 psig        = 3 psig
3 psig × 100 sq in     = 300 lbf
300 lbf > 275 lbf      → "an adequate selection", margin 25 lbf
```

A further check asserts the string `275` appears nowhere in the model, so
a later pass cannot quietly back-fit a breakdown the source omits.

The A/B/C/D terms are checked a different way, term by term, against the
printed values in Figures 5.2, 5.4 and 5.5 — all twelve unbalanced areas,
all seven balanced, every PTFE friction value, and the Class IV boundary
from both sides.

---

## Assessment — designed, and switched off

**Measured quantity.** Total required force, lbf — the thing `apply`
asks the learner to produce.

**Band: 1 lbf.** The page prints the total to the nearest pound, so that
is the finest distinction the instrument offers. Same derivation rule the
657's three bands follow, re-derived for this readout rather than
borrowed.

**No tolerance exists in the source, and the source says why.** The
Handbook states no sizing margin and explicitly defers it: *"The
manufacturer normally takes responsibility for actuator sizing and should
have methods documented to check for maximum stem loads."* So a band on
*adequacy* would be ours, not the book's. Recorded here as a gap, the way
`bs657-cmp-no-stated-tolerance` records the 657's.

**Why it ships off.** Two reasons, and the first is the weaker one. A
≤5-minute supplemental is reinforcement after a class, not a
qualification — scoring it changes what it is. The stronger reason is
that the interesting failure here is **not** arithmetic. A learner who
mis-reads Figure 5.4 gets a wrong number; a learner who takes the
bench-set lower end as the precompression differential gets a *plausible*
wrong number and would pass a band check on the total while holding the
misconception the lesson exists to prevent. Scoring the sum would measure
the wrong thing.

If it is switched on, the thing worth scoring is the **precompression
differential**, not the total.

---

## Limits this lesson states on the page

- Packing friction is not repeatable. The Handbook: *"Packing friction is
  not 100% repeatable in its friction characteristics. Live-loaded
  packing designs can have significant friction forces especially if
  graphite packing is used."*
- Leak classes describe a **factory acceptance test**, not field
  performance — §5.11.1.2 is explicit, and the page carries it.
- **D is the manufacturer's.** The page takes it as an input and never
  estimates it.

---

## Source

Control Valve Handbook, Sixth Edition (D101881X012), §§5.11.1–5.11.2,
pp.123–126. Figures 5.2, 5.3, 5.4 and 5.5 embedded as data URIs from
`20 - Source Library/Handbooks & Sourcebooks/Control Valve Handbook — extracted-figures/`.

Index records: `cvh-cmp-unbalance-area-table`, `cvh-cmp-seat-load-graph`,
`cvh-cmp-recommended-seat-load-table`, `cvh-topic-seat-load`,
`cvh-topic-actuator-force-selection`, `ch3-cmp-valve-forces-cutaway`.

Page text read directly from the PDF, not from the index paraphrase — the
index's wording of the precompression step (*"starts 3 psig above the
6 psig bench-set floor"*) is garbled, and the book's own sentence is the
one quoted here.
