---
title: Actuator Sizing Inputs — narrow scope, and what remains
type: proposal
status: PROPOSED. For review. Narrowed 2026-12-10 on Franz's direction.
updated: 2026-12-10
---

# Actuator Sizing Inputs — what this micro is, and what is left

## The request, verbatim

`60 - Flow Controls Microlearning/Microlearning Build Plan — four
standalone.md`, item 4:

> *"Calculate required thrust for a sliding-stem valve (unbalance area,
> seat load)."* The **A + B + C + D** force build.
>
> Then the Handbook's own check: *"Knowing the required force
> (A+B+C+D) is not the same as selecting an actuator"* — precompression
> at the bottom of the operating range.

Competency `eng.actuation.actuator-selection-and-force-torque-sizing
.calculate-sliding-stem-thrust`. Class 13101 / 13102.

**That is the whole topic.** Four forces, where each number comes from,
and one closing check.

> **The competency serves the request, not the other way round.**
> Franz, 2026-12-10: *"Our competency for this micro literally needs to
> be what meets the request that we've been asked to fulfill... I don't
> want to expand out."* An earlier draft of this document used the
> `apply` Bloom level to argue for a lookup exercise, a failure case
> and an acting-direction split. All three were scope creep wearing a
> curriculum label, and they are struck.

### Nothing here sizes a valve

Worth one line in the micro itself. Valve sizing is Cv — a different
competency, a different chapter and now a different micro. This is the
**thrust the valve demands of its actuator**. A learner arriving from
Chapter 8 has "sizing" meaning Cv in their head.

---

## What is already built

The page does the topic. The four terms are live, each carries its own
source line, and a section underneath shows the printed tables:
*"Nothing on this page is interpolated."*

| | force | printed source | what moves it |
|---|---|---|---|
| **A** | static plug unbalance | Figure 5.2, p.123 × shutoff ΔP | port diameter, valve style, ΔP |
| **B** | seat load | Figures 5.3 / 5.4, p.124 | **leak class** |
| **C** | packing friction | Figure 5.5, p.125 | packing type, stem size, class |
| **D** | additional | §5.11.1.4 — supplied by the manufacturer | construction |

Then the closing check: precompression against the required force, held
by a build gate to the Handbook's published **275 / 300 lbf**.

**The table IS the lesson.** Each row answers what the force is, where
its number comes from, and what changes it. The learner is not told
that B depends on leak class; they change the class and watch B move.

---

## What is left

**One lesson of narration, walking the four rows and the closing
check.** Nothing else.

`build.py` declares one 4:45 lesson and nothing plays — `playback` is
not declared, `playSection()` is the scaffold's no-op stub, there is no
CHOREO and no `synthesia/`. The rail entry is a declared intention.

`REVIEW — outline, storyboard, narration.md` drafts **three** lessons —
"The four terms", "Build the force", "An adequate selection". Those
split one idea into an exposition, a repeat, and a different subject.
**One lesson.** The draft also predates the register corrections and
uses second person throughout; it needs the pass the Cv scripts got.

### One line worth adding, and only one

**D is not in a table.** A, B and C each resolve to a printed figure;
D is *"supplied by the manufacturer"*. The same is true of the closing
check's inputs — effective area and bench set are specified for an
assembly, not calculated from the service. One sentence covers both,
and it is the sentence that makes the closing check make sense.

D750020, the 1988 Educational Services student guide, puts it well
enough to borrow the framing — instructional reference, not a cited
source:

> *"Knowing the bench set helps the user define what net actuator force
> is available to apply to the control valve."*

---

## Explicitly out of scope

Each of these is a real lesson. None is this one.

| | why not |
|---|---|
| choosing an actuator from a table of effective areas | teaches selection, not the force build |
| a selection that FAILS | same |
| direct-acting vs reverse-acting | D750020 gives it sixteen pages and two procedures; its own micro |
| "bigger is not safer" / stem buckling | damage, not thrust |
| piston actuators | different construction, different sizing |
| negative gradient, dynamic instability | its own lesson |

---

## The one open question

**Confirm one lesson.** Then the narration gets written and revised into
the register, and the micro is done.
