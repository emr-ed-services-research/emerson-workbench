---
title: Model build sequence — FCV curriculum
type: reference
tags:
  - microlearning
  - fcv
  - curriculum
updated: 2026-10-16
---

# Model build sequence — FCV curriculum

**20 models cover all 14 active Educational Services courses.** Thirteen of
them are 1400's. Nine of the fourteen courses need no new model at all.

Ordered by what each model unlocks, not by course. Micro counts for 1400 are
derived from its competency map at the measured rate of two competencies per
micro; all others are chapter-grain estimates from their course outlines and
are marked `est`.

| # | Model | Micros | Courses | Status | What it unlocks |
|---|---|---|---|---|---|
| 1 | **657** spring & diaphragm, direct | 13 | 7 | **4 built** | The proof. Serves 1400, 14102, 1450, 1427, 13101, 13102, 1350 |
| 2 | **easy-e** sliding-stem body | 25 | 6 | — | The stage every sliding-stem micro is performed on. Largest single model in the curriculum |
| 3 | **DVC6200** | 15 `est` | 9 | — | Highest reuse in the catalogue. 1751, 1752 and 1759 are built almost entirely on it |
| 4 | **667** spring & diaphragm, reverse | 8 `est` | 4 | — | Cheapest second actuator — shares the 657's architecture |
| 5 | **585C / 685** piston | 5 | 4 | — | Completes the sliding-stem set. **With 1-5 done, 14102 is complete** |
| 6 | **I/P transducer** 546 / 646 / 846 / i2P-100 | 5 `est` | 3 | new | Opens 17101 |
| 7 | **3582 / 3600** positioner | 6 `est` | 3 | — | Opens 17101 |
| 8 | **3610J / 3620J** positioner | 3 `est` | 2 | new | **With 6-8 done, 17101 is complete** |
| 9 | **V150** Vee-Ball | 7 `est` | 2 | — | Largest rotary body |
| 10 | **8580** high-performance butterfly | 4 `est` | 2 | — | |
| 11 | **9500** traditional butterfly | 4 `est` | 1 | — | 1400 only |
| 12 | **V500 / CV500** eccentric plug | 4 `est` | 1 | — | 1400 only |
| 13 | **2052** rotary spring & diaphragm | 4 `est` | 2 | — | |
| 14 | **1052** rotary spring & diaphragm | 4 `est` | 2 | — | |
| 15 | **1061** rotary piston | 4 `est` | 2 | — | **With 9-15 done, 1400 is complete** |
| 16 | **Trip valve / volume booster** 377, VBL | 3 `est` | 2 | new | **Completes 1450** |
| 17 | **DVC7K** | 6 `est` | 1 | new | **Completes 13103** |
| 18 | **249** displacer level sensor | 4 `est` | 1 | new | |
| 19 | **2500 / 2500T / 2502** level controller | 6 `est` | 1 | new | **Completes 1730**. The only family outside the valve-assembly set |

Rotary valve packing is counted with the rotary bodies — it has its own
chapter and micros but needs no model of its own.

---

## What each course needs

| Course | Models | New | Complete after |
|---|---|---|---|
| 1400 Valve Trim & Body Maintenance | 13 | 13 | step 15 |
| 14102 Sliding Stem Valve Maintenance | 5 | **0** | **step 5** |
| 17101 Control Valve Instrumentation | 5 | 2 | step 8 |
| 1450 Valve & Instrument Troubleshooting | 15 | 1 | step 16 |
| 1751 FIELDVUE + Mobile | 3 | **0** | step 5 |
| 1752 ValveLink Solo | 3 | **0** | step 5 |
| 1759 Advanced Diagnostics | 2 | **0** | step 5 |
| 1427 Nuclear Data Acquisition — Basic | 6 | **0** | step 16 |
| 1428 Nuclear Data Acquisition — Advanced | 3 | **0** | step 5 |
| 13101 Valve Engineering Basic (FF2) | 6 | **0** | step 15 |
| 13102 Basic Valve Engineering (FSM) | 6 | **0** | step 15 |
| 13103 Process Control Loop Introduction | 2 | 1 | step 17 |
| 1350 Control Valve Engineering III | 5 | **0** | step 15 |
| 1730 Pneumatic Level Controller | 2 | 2 | step 19 |

**Five models carry twelve of the fourteen courses** — 657, easy-e, DVC6200,
667, 585C. Only 1730 and 13103 sit outside them.

---

## Notes

**Two costs, not one.** Model build scales with devices and is paid once per
device; micro development scales with micros and never goes away. Reuse
removes the model cost from a second micro, not the development cost. A
budget built on either line alone will be wrong.

**The 657's own gap.** Four competencies the built model could already teach
and the shipped module does not: `determine-fail-mode`,
`select-action-for-failsafe`, `relieve-spring-before-casing`,
`torque-diaphragm-casing`. Lowest-effort micros available anywhere in the
programme.

**Where the rate came from.** The shipped `Fisher 657 Calibration and Setup`
module is four micros covering eight of the twelve active competencies in its
three modules — two competencies per micro, measured, not assumed. The
distribution is uneven (micro 04 carries four, micro 02 carries one), so it
is an average over one small sample.

**What is not yet countable.** Only 1400 has a competency map. Every other
course is sized at chapter grain from its course outline. Sizing one properly
means reading its instructor and student guides against its own chapter
structure — 14102 and 1450 would firm up the most load-bearing claims here.

**Sources.** Course list and outlines from the Educational Services course
share, checked 2026-10-16, archived courses excluded. Competency counts from
`10 - Courses/14101 Valve Trim and Body Maintenance/Curriculum — 14101.md`.
Module breakdown from that course's `course.json`.
