---
title: 1400 — competency map by model
type: reference
tags:
  - microlearning
  - fcv
  - curriculum
updated: 2026-10-16
---

# 1400 — competency map by model

Every competency in the 1400 course map, sorted by the model it is performed
on. **43 competencies across 3 models.** 10 are covered by the shipped
`Fisher 657 Calibration and Setup` module — the Micro column names which.

> **Stale beyond these three models (noted 2026-10-19).** The curriculum has
> since grown `mnt.667.*` (12) and `mnt.dvc6200.*` (35) blocks, which have
> their own models and are not represented in this map at all. Extending it
> to cover them is a separate editorial pass, not done here.
>
> This file has no generator — "regenerate" above means by hand against the
> curriculum. That is why it drifts.

Derived from `10 - Courses/14101 Valve Trim and Body Maintenance/Curriculum — 14101.md`,
which is the source of truth. Regenerate rather than edit.

| Model | Competencies |
|---|---|
| easy-e body | 25 |
| 657 spring & diaphragm | 15 |
| 585C / 685 piston | 3 |

**Coverage.** This map reaches 11 of the course's 46 teaching modules —
chapter 1, all of chapter 2, and chapters 3 and 4 of the Sliding Stem part.
The Rotary and Positioners parts (29 modules, ten further models) have a
module breakdown in `course.json` but no competency list yet.

---

| # | Model | Module | Competency | Bloom | Statement | Micro |
|---|---|---|---|---|---|---|
| 1 | easy-e body | ch1 | `identify-assembly-stackup` | remember | Name the parts of an assembled control valve top to bottom — actuator, bonnet, body between the pipe flanges — and locate the flange-to-flange job scope on a P&ID. |  |
| 2 | easy-e body | ch1 | `read-pressure-class` | apply | Read the ASME class and body material off the nameplate and look up the working pressure for the service temperature (ASME B16.34 pressure–temperature table). |  |
| 3 | easy-e body | ch1 | `read-leakage-class` | understand | State the shutoff a valve's ANSI/FCI 70-2 seat-leakage class allows, and that Class I means no test was performed. |  |
| 4 | easy-e body | ch2 | `identify-trim-parts` | remember | Name the trim parts in the flow path (plug, seat ring, cage, stem, stem pin) and distinguish them from the pressure boundary (body, bonnet). |  |
| 5 | easy-e body | ch2 | `contrast-pdtc-pdto` | understand | Distinguish push-down-to-close (direct-acting) from push-down-to-open (reverse-acting) body orientation and state how it sets the assembly's fail action once an actuator is fitted. |  |
| 6 | easy-e body | ch2 | `contrast-balanced-unbalanced-plug` | understand | Explain how balanced and unbalanced plugs differ in stem force, number of leak paths, and temperature limits. |  |
| 7 | easy-e body | ch2 | `identify-seat-and-tip-types` | remember | Distinguish standard (chamfered, re-lappable) from radius (rounded, re-machined) plug tips, and metal from soft (PTFE-insert) seat rings. |  |
| 8 | easy-e body | ch2 | `contrast-cage-post-guiding` | understand | Distinguish cage-guided from post-guided trim and the service each suits (clean vs viscous/dirty/non-lubricating). |  |
| 9 | easy-e body | ch2 | `explain-cage-functions` | understand | State the cage's three jobs — guide the plug, clamp the seat ring, set the flow characteristic through its window shape. |  |
| 10 | easy-e body | ch2 | `explain-flow-characteristic` | understand | Explain inherent flow characteristic (Cv vs travel at constant ΔP) and how quick-opening / linear / equal-percentage are set by cage-window or formed-plug geometry. |  |
| 11 | easy-e body | ch2 | `identify-easye-types` | remember | Match the easy-e valve types (ES / ED / ET / EZ) to their guiding, plug balance, seat, piston seal, and shutoff class. |  |
| 12 | easy-e body | ch2 | `select-piston-seal` | apply | Select the piston seal — graphite rings vs two-piece or spring-loaded PTFE — by service temperature. |  |
| 13 | easy-e body | ch2 | `identify-packing-box` | remember | State that stem packing seals along the stem inside the packing box (the bored recess, not the bonnet casting), compressed by the packing flange and nuts. |  |
| 14 | easy-e body | ch2 | `select-stem-packing` | apply | Select stem packing — PTFE, graphite, HIGH-SEAL, ENVIRO-SEAL — by service temperature, friction tolerance, and fugitive-emissions requirement. |  |
| 15 | easy-e body | ch2 | `disassemble-body` | apply | Disassemble an easy-e valve body to the safe fixed order: isolate, depressurise both sides, drain, lock out, pull the actuator, back off the packing-flange nuts, loosen the body-to-bonnet nuts. |  |
| 16 | easy-e body | ch2 | `assess-trim-reuse` | analyze | Decide which trim parts can be reused — verify seating surfaces, stems, and plug grooves; a sound unbalanced plug is reusable, a gouged one is machined or replaced. |  |
| 17 | easy-e body | ch2 | `replace-piston-seal` | apply | Replace the balanced-plug piston seal in its three easy-e forms — ED graphite ring (fitted in two or three pieces), ET two-piece PTFE, ET spring-loaded PTFE (cold-flow slowly, no jerks) — and reinstall the plug square to the cage entrance chamfer. |  |
| 18 | easy-e body | ch2 | `lap-metal-seat` | apply | Lap a metal-seated easy-e valve to a solid, even continuous contact band — plug under its own weight, back-and-forth part-turns, lift and rotate 90° periodically — in a partial assembly that holds the plug true. |  |
| 19 | easy-e body | ch2 | `recognise-no-lap-cases` | understand | Recognise when lapping is not the fix: radius (spherical) seats (re-machine), deep gouges, bellows-seal bonnets. |  |
| 20 | easy-e body | ch2 | `avoid-lapping-damage` | understand | Identify the trim damage poor lapping practice causes — retained grit galls the plug and cage in service; a crooked or out-of-sequence bonnet cocks the cage. |  |
| 21 | easy-e body | ch2 | `remove-packing` | apply | Remove old packing by pulling the bonnet and pushing the rings out the top with a non-marring rod — never from below — then inspect the stem threads and the packing bore. |  |
| 22 | easy-e body | ch2 | `build-packing-stack` | apply | Build the packing stack one ring at a time, each seated with the follower, with the end adaptors and lantern ring in the correct orientation. |  |
| 23 | easy-e body | ch2 | `adjust-packing` | apply | Set each packing type to its own compression method — spring-loaded PTFE (follower bottoms), jam PTFE / graphite (torque, two-step for graphite), HIGH-SEAL (load scale), ENVIRO-SEAL (spring-flat method). |  |
| 24 | easy-e body | ch2 | `select-and-place-gaskets` | apply | Replace every disturbed gasket with the correct kind in the correct place — graphite flat sheet, spiral-wound (a live element that stays loaded through thermal cycling), seat-ring gasket — stacked bottom-up. |  |
| 25 | easy-e body | ch2 | `torque-bonnet` | apply | Torque the bonnet down by the correct method — clean and lubricate the bolting, align the match marks, tighten crosswise in progressive steps, use only the serial-card bolt grade. |  |
| 26 | 657 spring & diaphragm | ch3 | `explain-actuator-action` | understand | Explain actuator action — direct-acting (657: air on top of the diaphragm pushes the stem down, spring lifts it) vs reverse-acting (667) — and why the stem fails up or down on loss of air. | 01 Principle of operation |
| 27 | 657 spring & diaphragm | ch3 | `determine-fail-mode` | analyze | Determine an assembly's fail mode (plug position on loss of air) from actuator action combined with body orientation (PDTC / PDTO). |  |
| 28 | 657 spring & diaphragm | ch3 | `select-action-for-failsafe` | evaluate | Given a required fail-safe result, select actuator action and body orientation together to achieve it. |  |
| 29 | 657 spring & diaphragm | ch3 | `explain-excluded-forces` | understand | State the in-service valve forces bench set deliberately excludes — static plug unbalance (A), seat load (B), packing friction (C), dynamic (D). | 04 Travel setting |
| 30 | 657 spring & diaphragm | ch3 | `bench-set` | understand | Explain bench set as the friction-free initial spring compression that fixes the diaphragm-pressure range for rated travel, and read the lower and upper bench-set pressures on a travel-vs-pressure plot. | 03 Bench set verification |
| 31 | 657 spring & diaphragm | ch3 | `identify-sd-construction` | remember | Name the parts of a spring-and-diaphragm actuator top to bottom — the two diaphragm casings, diaphragm and plate, spring and spring seat, spring adjuster in the yoke — and state what the spring adjuster sets. | 01 Principle of operation |
| 32 | 657 spring & diaphragm | ch3 | `read-nameplate` | remember | Read an actuator nameplate for the values that define a correct bench set — type and size, bench-set range, rated travel, maximum valve stem diameter. | 02 Spring adjuster setting |
| 33 | 657 spring & diaphragm | ch3 | `set-spring-adjuster` | apply | Set the spring adjuster into or out of the yoke until the actuator stem's first movement occurs at the nameplate's lower bench-set pressure, with the actuator off the valve and loading pressure raised slowly from zero. | 02 Spring adjuster setting |
| 34 | 657 spring & diaphragm | ch3 | `verify-bench-set` | apply | Verify the bench set by applying the nameplate's upper bench-set pressure, marking the stem, returning to the lower bench-set pressure, and measuring that the travel between the marks equals rated travel. | 03 Bench set verification |
| 35 | 657 spring & diaphragm | ch3 | `relieve-spring-before-casing` | apply | Relieve all actuator-spring compression with the spring adjuster before removing any diaphragm-casing cap screw. |  |
| 36 | 657 spring & diaphragm | ch3 | `set-travel` | apply | Set an actuator's stroke so the travel between the end-of-travel marks equals the nameplate rated travel. | 04 Travel setting |
| 37 | 657 spring & diaphragm | ch3 | `mount-on-valve` | apply | Mount a spring-and-diaphragm actuator on the bonnet — valve plug and stem pushed down, actuator hoisted on, yoke locknut run down, actuator and valve stems not yet connected. | 04 Travel setting |
| 38 | 657 spring & diaphragm | ch3 | `install-stem-connector` | apply | Install the two-piece stem connector with at least one stem diameter of thread engagement on each stem, then confirm full stroke against rated travel. | 04 Travel setting |
| 39 | 657 spring & diaphragm | ch3 | `torque-diaphragm-casing` | apply | Reassemble the diaphragm casing clean and dry to the manual's crossing pattern and two-round final torque. |  |
| 40 | 657 spring & diaphragm | ch3 | `measure-deadband` | apply | Measure the span and percent of deadband from the pressure difference at a common travel-reference point on the rising and falling strokes. |  |
| 41 | 585C / 685 piston | ch4 | `explain-piston-operation` | understand | Explain how a double-acting piston actuator strokes (loading pressure on both sides of the piston) and how its fail action is determined. |  |
| 42 | 585C / 685 piston | ch4 | `identify-piston-construction` | remember | Name the parts of a Fisher 585C / 685 piston actuator. |  |
| 43 | 585C / 685 piston | ch4 | `service-piston-actuator` | apply | Disassemble, inspect, and reassemble a 585C piston actuator. |  |
