---
title: Air to Open or Close — lesson plan
type: lesson-plan
tags:
  - microlearning
  - fcv
  - actuation
updated: 2026-11-30
---

# Air to Open or Close — lesson plan

A ≤8-minute microlearning in two tasks. The learner is handed a
fail-safe requirement and has to build an assembly that meets it, then
decide where the assembly gets mounted.

---

## The lesson

| | |
|---|---|
| Competency | `eng.actuation.actuator-selection-and-force-torque-sizing.select-actuator-type-and-failsafe` |
| Bloom | **evaluate** |
| Statement | *"Select actuator type/fail-safe action for a given service and orientation."* |
| Read from | `10 - Courses/Control Valve Engineering 1/Curriculum — CVE1.md` ~line 175 |
| Class | **13101 / 13102**, Control Valve Engineering |

The Bloom level is **read from the curriculum, not chosen here**. That
matters for this topic more than most, because a lower-level version of
it already exists and picking the wrong one would have produced a
different — and much weaker — lesson. See the next section.

---

## Why this is not the PDTC/PDTO contrast

14101 carries `mnt.valve-body.contrast-pdtc-pdto` at bloom
**understand**, served by `ch2-cmp-pdtc-pdto-sectionals`. That is the
"here is air-to-open, here is air-to-close, learn which is which"
lesson. It is a real competency and it is **not** the one this page
serves.

This page serves the **evaluate** competency from CVE1 Chapter 6:
*select* for a given service and orientation. So the learner is not told
which is which — they are given a requirement and judged on what they
build.

The backlog sheet files air-to-open under the **13000 series**, which is
why this is a Control Valve Engineering lesson rather than a 14101 one.

---

## The misconception it targets

`ch3-cmp-fail-mode-matrix` states it in one line:

> *"Fail mode of the assembly = actuator action combined with body
> orientation (PDTC vs PDTO). The same actuator can fail a valve open or
> closed depending on how the body is built."*

So the reasoning *"this loop needs to fail closed, order a 667"* is
wrong, and it is wrong in a way that a learner who passed the
`understand`-level contrast will not notice. **The actuator alone does
not decide the fail state.** Neither does the body alone.

The page is built around making that discoverable rather than stated:
the requirement is fail-**closed**, and the actuator a learner is most
likely to reach for first — the 657, this folder's declared baseline —
does not deliver it on a PDTC body.

---

## What the learner does

### Task 1 — make it fail the right way

1. Reads the requirement, which arrives *from the process*: on loss of
   instrument air this loop must go **closed**.
2. Picks an actuator action and a valve body. Nothing is drawn until
   both are chosen — half an assembly is a drawing of something that
   does not exist.
3. Presses **Cut the air** and watches the spring drive the valve to
   wherever that combination actually puts it.
4. Is told whether it meets the requirement, and — when it does not —
   that there are *two* ways to fix it, not one.

The 2×2 summary table is **withheld until all four combinations have
been reached.** Printing it up front converts an evaluate task into a
lookup.

### Task 2 — mount it the right way

*"...and orientation"* is in the competency statement and is a separate
judgement from the fail action. The learner picks vertical/actuator-on-
top, horizontal, or actuator-underneath, and is told what each costs.
Gravity is drawn fixed to the page, never to the assembly — which is the
entire reason orientation matters at all.

---

## The matrix is read, not derived

All four outcomes are transcribed from
`build/assets/sourced/fail-mode-spring-schematics.png` — 14101 deck
slide 89, the four spring-and-body schematics, status
**archive-corroborated**:

| Actuator | Body | Spring | Fail |
|---|---|---|---|
| Direct-acting | PDTC | opens | **Fail-Open** |
| Direct-acting | PDTO | closes | **Fail-Closed** |
| Reverse-acting | PDTC | closes | **Fail-Closed** |
| Reverse-acting | PDTO | opens | **Fail-Open** |

The page computes its state from its own drawn geometry — which side of
the diaphragm the air loads, and which way the seat ring stops the plug.
`build.py` then **checks that computation against the table above and
refuses to write a page if they disagree.** The source is the authority;
the physics is the thing under test.

Measured 2026-11-30 from the built page with the supply at zero:
`direct+PDTC → OPEN`, `direct+PDTO → CLOSED`, `reverse+PDTC → CLOSED`,
`reverse+PDTO → OPEN`. Four for four.

---

## Why the 657 and the 667 are named

Because the source pairs them itself. The same side-by-side Figure 2-1
appears in two sourcebooks — `pss-cmp-spring-diaphragm-actuator-667-657`
(drawings W0364-1 and W0363-1) and
`ogas-cmp-657-667-diaphragm-actuator-cutaways`. The 657 is
direct-acting; the 667 is reverse-acting.

The DVC6200 Quick Start Guide corroborates the pairing from the mounting
side: Figure 9 is the air-to-close integral mount (657), Figures 7–8 the
air-to-open (667/GX).

Both actuators already exist as Working Models in this folder, so the
lesson's two halves have a traced article behind them even though this
page itself is schematic.

---

## Sources

| Source | What it carries | Status |
|---|---|---|
| `ch3-cmp-fail-mode-matrix` | the 2×2 — **the whole lesson** | archive-corroborated, asset extracted |
| `ch3-cmp-pdtc-pdto-bodies` | which way stem travel drives the plug; seat ring as upper vs lower travel stop | legacy |
| `ch2-cmp-pdtc-pdto-sectionals` | same figures, the `understand`-level treatment | legacy |
| `ogas-topic-fail-safe-action-mechanism` | the stored-energy mechanism: air compresses the spring, the spring releases it | current |
| `pss-topic-failsafe-mechanism` | fail-open / fail-closed / fail-lock as a design choice | current |
| `pss-topic-actuator-selection-parameters` | fail-safe requirement as a selection **input** | current |
| `pss-topic-actuator-body-orientation` | all of task 2 | current |

---

## What the page deliberately does not do

**No invented service scenarios.** The held sources teach the fail
mechanism and the matrix, and they name fail-safe requirement as a
selection parameter — but they do not publish worked
"this service should fail this way" examples. Inventing a set of them
would have been the easy way to dress this up as an engineering problem,
and it would have been invention. So the requirement is handed to the
learner as an input, which is also how it actually arrives.

**No claim that one orientation is forbidden.** The source is explicit
that Fisher sliding-stem assemblies are not strictly position-sensitive.
What non-ideal orientations cost is wear and service life, and the page
says exactly that.

---

## Limits this lesson states on the page

- The assembly is a **schematic**, drawn to the source figure's own
  convention, because the source figure is itself a schematic. Said in
  the art note, not buried here.
- The traced article is in the 657 and 667 Working Models.

---

## Known gaps

1. **Only one requirement.** The page ships with fail-closed. A
   fail-open variant is one constant (`REQUIRE_OPEN`) and would double
   the exercise, but two requirements on one page risks teaching "try
   both" rather than "reason about one".

2. **Fail-lock is named in the sources and not taught here.** Both
   fail-safe topics carry it — a pneumatic switching valve, Fisher 164A,
   piped as a lock valve. It is a third real option beyond the
   open/closed binary and it does not fit a 2×2.

3. **Assessment not built.** Task 1's verdict is formative only; nothing
   is scored or recorded.

4. **No narration or presenter video.** A separate pass with its own
   approval.
