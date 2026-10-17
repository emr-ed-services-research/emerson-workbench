---
title: FCV Microlearning Deck — model inventory
type: working
tags:
  - microlearning
  - fcv
  - deck-notes
updated: 2026-10-16
---

# FCV Microlearning Deck — model inventory

A cost basis for Tom's framework. The deck sizes the programme in **micros**
(14 classes x 10 = 140) with no unit cost behind it.

**There are two costs, and they scale differently.**

| Cost | Scales with | Behaviour |
|---|---|---|
| **Model build** — tracing a device from its IOM figures, masks, per-part geometry sign-off, measured physics | devices | Paid once per device, then amortised across every micro and every course that needs it |
| **Micro development** — script, narration, choreography, knowledge check | micros | Linear. Never goes away, however many models already exist |

Reuse removes the model cost from a second micro, not the development cost.
A budget built on either line alone will be wrong.

Sources are `W:\Courses` (the real catalogue) and the vault's own
`Curriculum — 14101` competency map. Nothing here is generated.

**Counting rule: two competencies = one micro.** This is measured, not
assumed. The built `Fisher 657 Calibration and Setup` artifact is four micros
covering eight of the twelve competencies in ch3-m1/m2/m3 — see the audit in
section 4. Competency lists below are given one-to-one so they stay auditable
against named ids; micro counts apply the 2:1 rate.

The model counts in section 1 size the **model-build** line. The micro counts
in sections 2 and 4 size the **development** line. They are not substitutes
for one another.

---

## 1. Model inventory — 20 models across 14 active courses

Archived courses (1300, 1700, 1731) excluded.

| Model | Courses | Served |
|---|---|---|
| DVC6200 | **9** | 14101, 14102, 17101, 1450, 1751, 1752, 1759, 1427, 1428 |
| 657 S&D direct-acting | **7** | 14101, 14102, 1450, 1427, 13101, 13102, 1350 |
| easy-e sliding-stem body | **6** | 14101, 14102, 1450, 13101, 13102, 1350 |
| 667 S&D reverse-acting | 4 | 14101, 14102, 1450, 1427 |
| 585C piston | 4 | 14101, 14102, 1450, 1427 |
| 3582 / 3600 positioner | 3 | 17101, 1450, 14101 |
| I/P transducer (546 / 646 / 846 / i2P-100) | 3 | 17101, 1450, 14101 |
| V150 Vee-Ball | 2 | 14101, 1450 |
| 8580 high-performance butterfly | 2 | 14101, 1450 |
| 1052 rotary S&D | 2 | 14101, 1450 |
| 2052 rotary S&D | 2 | 14101, 1450 |
| 1061 rotary piston | 2 | 14101, 1450 |
| 3610J / 3620J positioner | 2 | 17101, 1450 |
| Trip valve / volume booster (377, VBL) | 2 | 1450, 1427 |
| 685 piston | 1 | 14101 — may share the 585C model |
| 9500 butterfly | 1 | 14101 |
| V500 / CV500 eccentric plug | 1 | 14101 |
| 249 displacer level sensor | 1 | 1730 |
| 2500 / 2500T / 2502 level controller | 1 | 1730 |
| DVC7K | 1 | 13103 |

Top five by reuse — DVC6200, 657, easy-e, 667, 585C — touch **12 of the 14**
active courses. Only 1730 and 13103 sit outside them.

---

## 2. The 14101 micro register

Every row traces to a competency id in `Curriculum — 14101` (`MAP`) or to a
named chapter of `1400 Valve Trim & Body Maintenance Course Outline 2024`
(`OUT`). `MAP` rows are auditable one-to-one. `OUT` rows are estimates at
chapter grain and are marked as such — they have no competency map yet.

### easy-e sliding-stem body — 25 competencies, ~13 micros, all `MAP`

| # | Micro | Competency id |
|---|---|---|
| 01 | Name the assembled valve top to bottom; locate job scope on a P&ID | identify-assembly-stackup |
| 02 | Read ASME class and working pressure from the nameplate | read-pressure-class |
| 03 | State what the FCI seat-leakage class allows | read-leakage-class |
| 04 | Name trim parts in the flow path versus the pressure boundary | identify-trim-parts |
| 05 | Push-down-to-close versus push-down-to-open body orientation | contrast-pdtc-pdto |
| 06 | Balanced versus unbalanced plugs: force, leak paths, temperature | contrast-balanced-unbalanced-plug |
| 07 | Standard versus radius plug tips; metal versus soft seat rings | identify-seat-and-tip-types |
| 08 | Cage-guided versus post-guided trim and the service each suits | contrast-cage-post-guiding |
| 09 | The cage's three jobs | explain-cage-functions |
| 10 | Inherent flow characteristic from cage-window geometry | explain-flow-characteristic |
| 11 | Match easy-e types ES / ED / ET / EZ to guiding, balance, seat | identify-easye-types |
| 12 | Select the piston seal by service temperature | select-piston-seal |
| 13 | The packing box: where stem packing actually sits | identify-packing-box |
| 14 | Select stem packing by temperature, friction, emissions | select-stem-packing |
| 15 | Disassemble an easy-e body in the safe fixed order | disassemble-body |
| 16 | Decide which trim parts can be reused | assess-trim-reuse |
| 17 | Replace the balanced-plug piston seal, three forms | replace-piston-seal |
| 18 | Lap a metal seat to an even continuous contact band | lap-metal-seat |
| 19 | Recognise when lapping is not the fix | recognise-no-lap-cases |
| 20 | Identify the trim damage poor lapping causes | avoid-lapping-damage |
| 21 | Remove old packing without damaging stem or bore | remove-packing |
| 22 | Build the packing stack one ring at a time | build-packing-stack |
| 23 | Set each packing type to its own compression method | adjust-packing |
| 24 | Replace every disturbed gasket with the correct kind | select-and-place-gaskets |
| 25 | Torque the bonnet by the correct method | torque-bonnet |

All 25 `mnt.valve-body.*` competencies are accounted for, none twice.

### 657 spring & diaphragm, direct-acting — 13 competencies, ~6 micros, all `MAP`

| # | Micro | Competency id | Status |
|---|---|---|---|
| 01 | Principle of operation: direct versus reverse acting | explain-actuator-action | `BUILT` |
| 02 | Name the S&D parts; what the spring adjuster sets | identify-sd-construction | `BUILT` |
| 03 | Bench set as friction-free initial spring compression | bench-set | `BUILT` |
| 04 | Set the stroke so travel equals nameplate rated travel | set-travel | `BUILT` |
| 05 | Read the nameplate for the values that define bench set | read-nameplate | |
| 06 | Determine fail mode from action plus body orientation | determine-fail-mode | |
| 07 | Select action and orientation for a required fail-safe | select-action-for-failsafe | |
| 08 | What bench set excludes: unbalance, seat load, friction, dynamic | explain-excluded-forces | |
| 09 | Relieve all spring compression before opening the casing | relieve-spring-before-casing | |
| 10 | Mount the actuator on the bonnet | mount-on-valve | |
| 11 | Install the stem connector; confirm full stroke | install-stem-connector | |
| 12 | Reassemble the diaphragm casing to pattern and torque | torque-diaphragm-casing | |
| 13 | Measure deadband span and percent | measure-deadband | named-only |

### 585C / 685 sliding-stem piston — 3 competencies, `MAP` (ch4 stubs, unbuilt)

| # | Micro | Competency id |
|---|---|---|
| 01 | How a double-acting piston actuator strokes; fail action | explain-piston-operation |
| 02 | Name the 585C / 685 parts | identify-piston-construction |
| 03 | Disassemble, inspect and reassemble a 585C | service-piston-actuator |

The outline adds "safely remove cylinder and spring forces" and a piston
variant of set-travel; both are `OUT` until ch4 is mapped.

### 667 reverse-acting — not mapped

`Curriculum — 14101` carries ch3-m4 and ch3-m5 as **named, no edges — full
stop**. No competency list exists. By analogy with the 657 it would be of
similar size, but that is an estimate and is excluded from the totals below.

### Remaining 14101 chapters — module-level, not yet mapped

`course.json` carries the full course structure: **46 teaching modules** in
four chapters. The competency map covers eleven of them. The rest are broken
out module by module but have no competency list yet.

| Chapter | Modules | Mapped |
|---|---|---|
| Sliding Stem | 17 | 11 fully, 4 named-only |
| Rotary | 17 | 0 |
| Positioners | 12 | 0 |
| **Total** | **46** | **11** |

Modules by primary model:

| Model | Modules | Course modules |
|---|---|---|
| easy-e body | 8 | Specs; Bodies/Plugs/Seating; Plug Guiding & Cages; Trim Seals & Packing; Body Disassembly; Lapping; Packing Replacement; Reassembly & Gaskets |
| DVC6200 | 9 | Principle & tiering; Components; Networking; Mounting; ValveLink Mobile; Instrument mode; Setup Wizard; Auto travel cal; Manual travel & relay cal |
| 657 | 4 | Actuator Action/Fail Mode/Bench Set; 657 Identify & Bench Set; 657 Mount & Service; Deadband |
| V150 Vee-Ball | 4 | Segmented ball operation; Vee-Ball seals; Disassembly & assembly; Mounting & travel |
| 585C / 685 | 3 | Piston operation & fail action; 585C/685 double-acting; 585C maintenance & travel |
| V500 / CV500 | 3 | Eccentric plug operation; Disassembly; Assembly, mounting & travel |
| 3582 / positioner basics | 3 | Control action & friction; Summing beam; Zero, span & saturation |
| 667 | 2 | 667 Identify & Bench Set; 667 Mount & Service |
| 9500 butterfly | 2 | Butterfly types & operation; 9500 maintenance |
| 8580 butterfly | 2 | High-performance butterfly; 8580 / Control-Disk maintenance |
| Rotary packing | 2 | Standard rotary packing; ENVIRO-SEAL rotary packing |
| 2052 rotary S&D | 2 | 2052 actuator; Mounting orientation & fail state |
| 1052 rotary S&D | 1 | 1052 actuator |
| 1061 rotary piston | 1 | 1061 actuator |


---

## 3. Primary versus required-by

A micro can need two models at once — mounting an actuator happens on a body.
**Primary** counts micros chiefly about the model and sums without
double-counting. **Required by** counts every micro needing the model present.

Enumerated, not asserted. The easy-e is required by its own 25 plus:

- 657 micros 04, 06, 07, 10, 11 — set travel, fail mode, fail-safe selection,
  mount on bonnet, stem connector. All five need a body present. `MAP`
- 585C micros 01, 03 — fail action and reassembly on an assembly. `MAP`
- DVC6200 "mount to a sliding-stem actuator". `OUT`

**easy-e: ~13 micros primary, ~17 required-by** (25 and 33 competencies).

The rotary bodies carry the same shape at smaller scale — each is the stage
its rotary-actuator and rotary-packing micros are performed on.

---

## 4. Totals — the measured derivation

### The rate, audited

`Fisher 657 Calibration and Setup` is the only built artifact, so it is the
only calibration point. Its four micros were checked line by line against the
twelve active competencies in ch3-m1/m2/m3:

| Competency | Covered | Where |
|---|---|---|
| explain-actuator-action | yes | Micro 1 — direct-acting, air on top, spring lifts |
| identify-sd-construction | yes | Micro 1 — casings, diaphragm, plate, spring, seat, yoke, adjuster |
| read-nameplate | yes | Micro 2 — bench set 3-11 psig, rated travel 3/4 in |
| bench-set | yes | Micro 3 — 8 psig range across full rated travel |
| explain-excluded-forces | yes | Micro 4 close — packing friction, process pressure |
| set-travel | yes | Micro 4 — measure down, mark, confirm |
| mount-on-valve | yes | Micro 4 — secure to body, plug seated, chamber vented |
| install-stem-connector | yes | Micro 4 — thread engagement matches stem diameter |
| determine-fail-mode | no | |
| select-action-for-failsafe | no | |
| relieve-spring-before-casing | no | |
| torque-diaphragm-casing | no | |

**Four micros, eight competencies: 2 competencies per micro.**

### Applied across the course

| | |
|---|---|
| Teaching modules in `course.json` | 46 |
| Fully mapped | 11 modules, 37 competencies |
| Competencies per module | 3.36 |
| Micros per module, at 2:1 | 1.68 |
| **14101 estimate** | **~75 micros from 13 models** |
| Built today | 4 |

Per model, at the same rate: DVC6200 ~15, easy-e ~13, V150 ~7, 657 ~6, 585C/685
~5, V500 ~5, positioner basics ~5, 667 ~3, 9500 ~3, 8580 ~3, rotary packing ~3,
2052 ~3, 1052 ~2, 1061 ~2. These sum to 75; the module rate gives 77. Use
**about 75** in deck-facing work — it is the figure a reader can add up from
the rows in front of them.

The 37 mapped competencies remain auditable one-to-one against named ids. The
rest is an estimate at a measured rate over a real module list.

### The 657's own gaps

Four competencies the 657 model could teach and the built module does not:
fail mode, fail-safe selection, relieving spring compression before opening
the casing, and torquing the casing. These are the cheapest micros available
anywhere in the programme — the asset is already paid for.

### Not countable yet

The other thirteen courses. Only 14101 has both a module breakdown and a
partial competency map. Deriving their counts means working from the course
decks and student guides on the share — `14102 ... Instructor Guide
Rev1.pptx`, `17101 ... Instructor Guide 2026_Rev 1.pptx`, and the rest. No
curriculum total should be published before that.


---

## 5. What this changes

- **Tom's ten-per-class is not an over-estimate.** For 14101 it is about an
  eighth of the real surface — ten listed against roughly 75 real. The deck's
  problem is not that 140 is too many; it is that 140 has no asset behind it
  and no reuse in it.
- **The argument changes shape.** Not "140 is a lot," but: the real number is
  larger than 140, and what makes it affordable is that thirteen models carry
  every micro in this course — and carry the next course with almost no new
  model spend. 14102 is direct-acting, reverse-acting and piston sliding-stem
  plus DVC commissioning: the same 657, 667, 585C, easy-e and 6200. Its micros
  still need developing; its models do not need building.
- **The easy-e is the asset to build first after the 657.** It owns about 13
  micros and underwrites every sliding-stem micro in the curriculum — it is
  the stage the others are performed on.

---

## 6. What the share says that the deck does not

Checked against `W:\Courses` on 2026-10-16.

- **1300, 1700 and 1731 are archived.** All three appear in the deck as live
  classes. This partly answers Tom's open item on slide 5 — 1731 returned no
  completion records because it is retired.
- **14104 is not on the share.** 14101 and 14102 are both live in the 141xx
  maintenance family, so 14104 may be a real code the share does not carry, or
  a typo. A question for Tom, not a finding.
- **1428 is Nuclear Data Acquisition & Interpretation — Advanced**, not
  FlowScanner as the deck has it.
- **1730 is Pneumatic Level Controller.** The deck lists 1731, the archived
  FIELDVUE Digital Level Controller.
- **Three active courses are absent from the deck**: 13103, 1450, 14102.
- **17101 is Control Valve Instrumentation — Basic**, a different live course.
  The deck uses the code in two places for two different courses: its titles
  and decision ask say 17101 where its bodies say **1400** (slides 6 Wave 1,
  8, 12, 14). Affected titles: slides 6, 7 (P1 row), 8, 10 decision ask, 14.
- **1400 versus 14101 is unresolved and is a question for the meeting.** The
  share folder is still `1400 Fisher Valve Trim & Body Maintenance` and the
  deck says 1400; this vault says 14101, and 14102 Sliding Stem Valve
  Maintenance sits in the 141xx family. Deck-facing work uses **1400** until
  decided.
