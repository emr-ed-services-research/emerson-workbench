---
title: FCV Microlearning Deck — 14101 competency list
type: reference
tags:
  - microlearning
  - fcv
  - deck-notes
  - curriculum
updated: 2026-10-16
---

# 14101 competency list

A flat, readable extract of the competency map in
`10 - Courses/14101 Valve Trim and Body Maintenance/Curriculum — 14101.md`.

> **That registry is the source of truth.** This file is a derived snapshot
> taken 2026-10-16, kept here because the FCV microlearning work needs the
> statements readable without the placement edges and asset-variant records
> around them. If the two ever disagree, the registry wins — regenerate this
> rather than editing it.

**41 competencies across 11 fully-mapped modules.** Numbers 1-37 carry
placement edges. 38-41 are named only: `measure-deadband` sits under the
ch3-m6 full stop, and the three ch4 piston competencies are unbuilt stubs,
which is why their statements are noticeably thinner than the rest.

`BUILT` marks a competency covered by the shipped
`Fisher 657 Calibration and Setup` module — eight of them, across its four
micros. That ratio is where the two-competencies-per-micro rate comes from.

---


## mnt.valve-body.* — the easy-e body arc


### ch1-m1 · Reading a Valve's Specifications

| | id | bloom | statement | |
|---|---|---|---|---|
| 1 | `identify-assembly-stackup` | remember | Name the parts of an assembled control valve top to bottom — actuator, bonnet, body between the pipe flanges — and locate the flange-to-flange job scope on a P&ID. |  |
| 2 | `read-pressure-class` | apply | Read the ASME class and body material off the nameplate and look up the working pressure for the service temperature (ASME B16.34 pressure–temperature table). |  |
| 3 | `read-leakage-class` | understand | State the shutoff a valve's ANSI/FCI 70-2 seat-leakage class allows, and that Class I means no test was performed. |  |

### ch2-m1 · Valve Bodies, Plugs & Seating

| | id | bloom | statement | |
|---|---|---|---|---|
| 4 | `identify-trim-parts` | remember | Name the trim parts in the flow path (plug, seat ring, cage, stem, stem pin) and distinguish them from the pressure boundary (body, bonnet). |  |
| 5 | `contrast-pdtc-pdto` | understand | Distinguish push-down-to-close (direct-acting) from push-down-to-open (reverse-acting) body orientation and state how it sets the assembly's fail action once an actuator is fitted. |  |
| 6 | `contrast-balanced-unbalanced-plug` | understand | Explain how balanced and unbalanced plugs differ in stem force, number of leak paths, and temperature limits. |  |
| 7 | `identify-seat-and-tip-types` | remember | Distinguish standard (chamfered, re-lappable) from radius (rounded, re-machined) plug tips, and metal from soft (PTFE-insert) seat rings. |  |

### ch2-m2 · Plug Guiding, Cages & Flow Characteristics

| | id | bloom | statement | |
|---|---|---|---|---|
| 8 | `contrast-cage-post-guiding` | understand | Distinguish cage-guided from post-guided trim and the service each suits (clean vs viscous/dirty/non-lubricating). |  |
| 9 | `explain-cage-functions` | understand | State the cage's three jobs — guide the plug, clamp the seat ring, set the flow characteristic through its window shape. |  |
| 10 | `explain-flow-characteristic` | understand | Explain inherent flow characteristic (Cv vs travel at constant ΔP) and how quick-opening / linear / equal-percentage are set by cage-window or formed-plug geometry. |  |

### ch2-m3 · easy-e Trim Seals & Packing

| | id | bloom | statement | |
|---|---|---|---|---|
| 11 | `identify-easye-types` | remember | Match the easy-e valve types (ES / ED / ET / EZ) to their guiding, plug balance, seat, piston seal, and shutoff class. |  |
| 12 | `select-piston-seal` | apply | Select the piston seal — graphite rings vs two-piece or spring-loaded PTFE — by service temperature. |  |
| 13 | `identify-packing-box` | remember | State that stem packing seals along the stem inside the packing box (the bored recess, not the bonnet casting), compressed by the packing flange and nuts. |  |
| 14 | `select-stem-packing` | apply | Select stem packing — PTFE, graphite, HIGH-SEAL, ENVIRO-SEAL — by service temperature, friction tolerance, and fugitive-emissions requirement. |  |

### ch2-m4 · Body Disassembly & Seal Replacement

| | id | bloom | statement | |
|---|---|---|---|---|
| 15 | `disassemble-body` | apply | Disassemble an easy-e valve body to the safe fixed order: isolate, depressurise both sides, drain, lock out, pull the actuator, back off the packing-flange nuts, loosen the body-to-bonnet nuts. |  |
| 16 | `assess-trim-reuse` | analyze | Decide which trim parts can be reused — verify seating surfaces, stems, and plug grooves; a sound unbalanced plug is reusable, a gouged one is machined or replaced. |  |
| 17 | `replace-piston-seal` | apply | Replace the balanced-plug piston seal in its three easy-e forms — ED graphite ring (fitted in two or three pieces), ET two-piece PTFE, ET spring-loaded PTFE (cold-flow slowly, no jerks) — and reinstall the plug square to the cage entrance chamfer. |  |

### ch2-m5 · Valve Lapping

| | id | bloom | statement | |
|---|---|---|---|---|
| 18 | `lap-metal-seat` | apply | Lap a metal-seated easy-e valve to a solid, even continuous contact band — plug under its own weight, back-and-forth part-turns, lift and rotate 90° periodically — in a partial assembly that holds the plug true. |  |
| 19 | `recognise-no-lap-cases` | understand | Recognise when lapping is not the fix: radius (spherical) seats (re-machine), deep gouges, bellows-seal bonnets. |  |
| 20 | `avoid-lapping-damage` | understand | Identify the trim damage poor lapping practice causes — retained grit galls the plug and cage in service; a crooked or out-of-sequence bonnet cocks the cage. |  |

### ch2-m6 · Packing Replacement & Adjustment

| | id | bloom | statement | |
|---|---|---|---|---|
| 21 | `remove-packing` | apply | Remove old packing by pulling the bonnet and pushing the rings out the top with a non-marring rod — never from below — then inspect the stem threads and the packing bore. |  |
| 22 | `build-packing-stack` | apply | Build the packing stack one ring at a time, each seated with the follower, with the end adaptors and lantern ring in the correct orientation. |  |
| 23 | `adjust-packing` | apply | Set each packing type to its own compression method — spring-loaded PTFE (follower bottoms), jam PTFE / graphite (torque, two-step for graphite), HIGH-SEAL (load scale), ENVIRO-SEAL (spring-flat method). |  |

### ch2-m7 · Reassembly & Gaskets

| | id | bloom | statement | |
|---|---|---|---|---|
| 24 | `select-and-place-gaskets` | apply | Replace every disturbed gasket with the correct kind in the correct place — graphite flat sheet, spiral-wound (a live element that stays loaded through thermal cycling), seat-ring gasket — stacked bottom-up. |  |
| 25 | `torque-bonnet` | apply | Torque the bonnet down by the correct method — clean and lubricate the bolting, align the match marks, tighten crosswise in progressive steps, use only the serial-card bolt grade. |  |

## mnt.actuator.* — the actuator arc


### ch3-m1 · Actuator Action, Fail Mode & Bench Set

| | id | bloom | statement | |
|---|---|---|---|---|
| 26 | `explain-actuator-action` | understand | Explain actuator action — direct-acting (657: air on top of the diaphragm pushes the stem down, spring lifts it) vs reverse-acting (667) — and why the stem fails up or down on loss of air. | `BUILT` |
| 27 | `determine-fail-mode` | analyze | Determine an assembly's fail mode (plug position on loss of air) from actuator action combined with body orientation (PDTC / PDTO). |  |
| 28 | `select-action-for-failsafe` | evaluate | Given a required fail-safe result, select actuator action and body orientation together to achieve it. |  |
| 29 | `explain-excluded-forces` | understand | State the in-service valve forces bench set deliberately excludes — static plug unbalance (A), seat load (B), packing friction (C), dynamic (D). | `BUILT` |

### ch3-m1 / ch3-m2 / ch3-m3 · from the Phase 2 retrofit (statements unchanged)

| | id | bloom | statement | |
|---|---|---|---|---|
| 30 | `bench-set` | understand | Explain bench set as the friction-free initial spring compression that fixes the diaphragm-pressure range for rated travel, and read the lower and upper bench-set pressures on a travel-vs-pressure plot. | `BUILT` |
| 31 | `identify-sd-construction` | remember | Name the parts of a spring-and-diaphragm actuator top to bottom — the two diaphragm casings, diaphragm and plate, spring and spring seat, spring adjuster in the yoke — and state what the spring adjuster sets. | `BUILT` |
| 32 | `read-nameplate` | remember | Read an actuator nameplate for the values that define a correct bench set — type and size, bench-set range, rated travel, maximum valve stem diameter. | `BUILT` |
| 33 | `relieve-spring-before-casing` | apply | Relieve all actuator-spring compression with the spring adjuster before removing any diaphragm-casing cap screw. |  |
| 34 | `set-travel` | apply | Set an actuator's stroke so the travel between the end-of-travel marks equals the nameplate rated travel. | `BUILT` |
| 35 | `mount-on-valve` | apply | Mount a spring-and-diaphragm actuator on the bonnet — valve plug and stem pushed down, actuator hoisted on, yoke locknut run down, actuator and valve stems not yet connected. | `BUILT` |
| 36 | `install-stem-connector` | apply | Install the two-piece stem connector with at least one stem diameter of thread engagement on each stem, then confirm full stroke against rated travel. | `BUILT` |
| 37 | `torque-diaphragm-casing` | apply | Reassemble the diaphragm casing clean and dry to the manual's crossing pattern and two-round final torque. |  |

### ch3-m6 · Deadband (named, no edges · full stop)

| | id | bloom | statement | |
|---|---|---|---|---|
| 38 | `measure-deadband` | apply | Measure the span and percent of deadband from the pressure difference at a common travel-reference point on the rising and falling strokes. |  |

### ch4 · Double-acting / piston (stub competencies · not built)

| | id | bloom | statement | |
|---|---|---|---|---|
| 39 | `explain-piston-operation` | understand | Explain how a double-acting piston actuator strokes (loading pressure on both sides of the piston) and how its fail action is determined. |  |
| 40 | `identify-piston-construction` | remember | Name the parts of a Fisher 585C / 685 piston actuator. |  |
| 41 | `service-piston-actuator` | apply | Disassemble, inspect, and reassemble a 585C piston actuator. |  |


---

## What the built module covers

The shipped `Fisher 657 Calibration and Setup` module is four micros. Checked
line by line against the twelve active ch3 competencies, it covers eight:

| Micro | Competencies covered |
|---|---|
| 01 Principle of operation | `explain-actuator-action`, `identify-sd-construction` |
| 02 Set the spring adjuster | `read-nameplate` |
| 03 Verify bench set to rated travel | `bench-set` |
| 04 Set travel | `set-travel`, `mount-on-valve`, `install-stem-connector`, `explain-excluded-forces` |

**8 competencies in 4 micros = 2 per micro.** The distribution is uneven —
micro 04 carries four, micro 02 carries one — so treat 2.0 as an average over
a single small sample, not a rule.

**Four competencies the same model could teach and this module does not:**
`determine-fail-mode`, `select-action-for-failsafe`,
`relieve-spring-before-casing`, `torque-diaphragm-casing`. These are the
lowest-effort micros available anywhere in the programme, because the model
is already built.

---

## Notes

**Bloom distribution** runs heavily `apply` and `understand`. There is exactly
one `evaluate`: `select-action-for-failsafe` — choosing actuator action and
body orientation together to meet a required fail-safe. It is the hardest
thing in the map and currently has no micro.

**Coverage.** These 41 competencies map 11 of the course's 46 teaching
modules — chapter 1, all of chapter 2, and chapters 3 and 4 of the Sliding
Stem part. The Rotary and Positioners parts (29 modules) have a module
breakdown in `course.json` but no competency list yet. Extending the map
there is what would let 14101's ~75-micro estimate be stated as a count.

**Regenerating.** This extract is produced from the YAML blocks in
`Curriculum — 14101.md` by matching `id:` / `bloom:` / `statement:` fields
under each `# ch…` module comment.
