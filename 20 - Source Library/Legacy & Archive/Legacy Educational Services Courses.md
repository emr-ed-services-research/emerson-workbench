---
title: Legacy Educational Services Courses
type: source
source_type: archive
tags:
  - source-library
  - historical
  - legacy
updated: 2026-10-16
---

# Legacy Educational Services Courses

> [!warning] Superseded Emerson course material — `legacy` precedence
> First-party Emerson Educational Services course manuals that are **no longer
> taught**. This is a **higher tier than**
> [[Historic Educational Services Training Content]] — these are real,
> internally-authored department course manuals with named authorship and a
> known date, not 1970s scans of uneven quality — but they are still
> **superseded**. Treat as `legacy`: good for how the department once taught a
> topic, and for material that has no current equivalent. Verify against a
> current source before anything reaches a learner.

Held in `20 - Source Library/Legacy & Archive/Legacy Educational Services Courses/`.
Catalogued at the document level. Contents are **not** git-tracked (the
`20 - Source Library/**/*.pdf` rule, and a named rule for the 17101 deck); the
catalogue note is.

## Holdings

| Document | Date | Size | Examined |
| --- | --- | --- | --- |
| **9000 Process Control I — Student Manual** | June 2008 | 8.4 MB, 314 pp | Yes — structure and the flow-measurement material, 2026-10-16 |
| 17101 Control Valve Instrumentation — Basic | Jan 2026 | 3.4 GB `.pptx` | **No** — present but never opened |

---

## 9000 — Process Control I

**Course 9000, Process Control I**, Emerson Process Management Educational
Services, Marshalltown, Iowa. June 2008. 314 pages, real text (not a scan),
produced from Word.

Supplied 2026-10-16 by Brent, who described it as "our old - old process control
course, that was very good and detailed," with the caveat that it "started to
dive a little too deep into selection of transmitters and things — stuff outside
our realm of expertise," while **the overview of the measurement devices is good
information**. That caveat is the right one to carry: take the *how a device
works* material, be wary of the *which device to buy* material.

### Contents

| § | Section | Page |
| --- | --- | --- |
| 1 | Process Control Terminology | 1-1 |
| 2 | **Process Measurement** | 2-1 |
| 3 | **Final Control Elements** | 3-1 |
| 4 | Controllers and Tuning | 4-1 |
| 5 | **Loop Dynamics and Tuning** | 5-1 |

§2 runs primary elements and transmitters, ISA definitions, then pressure, flow
(2-35), temperature (2-75) and level (2-92) measurement — with a flowmeter
technology by technology sweep: magnetic, vortex, turbine, ultrasonic, Coriolis,
positive displacement.

§3 is the department's home ground: sliding-stem valves, actuator basics, piston
actuators, **sliding-stem positioners (3-37)**, positioner guidelines,
split-ranging, rotary valves and actuators, I/P transducers, **smart positioner
and DVC functions, configuration and typical diagnostics (3-79 to 3-92)**.

§5 is loop dynamics — loop gain, loop tuning, and a **Lambda Tuning Procedure at
5-15**. This is the loop-troubleshooting material referred to in the same email
as the basis of the department's former control-loop classes.

### Why it is worth holding

Three things it has that the current library does not:

1. **Measurement-device coverage.** The Source Library is a control-valve
   library. Nothing else in it explains how an orifice plate, a vortex meter or
   a Coriolis meter works. Brent's caveat scopes this correctly — the *overview*
   is the value.
2. **Primary-element placement in the piping.** See below.
3. **Loop dynamics and tuning as taught by this department**, including Lambda
   tuning, with no current equivalent in the vault.

### Flow profile and straight-run requirements

The specific material that prompted this document being sent, on **orifice plate
placement relative to control piping**:

- **p 2-40, "Eliminating the Effects of Flow Profile Disturbances."** States the
  general rule — most flowmeters need a specified length of straight pipe
  between a disturbance and the meter, expressed in **pipe diameters** so it
  scales with line size, and set by `ISO 5167`, `ASME MFC-3M` or `AGA Report
  No. 3` depending on the application. The page's figure is labelled
  **10 upstream / 2 downstream**.
- The same page is explicit that the number is **not a constant**: swirl "may
  take 100 or more pipe diameters to dissipate," and a reducer needs
  significantly less than a double elbow. Flow conditioners (plate and tube
  bundle) exist to shorten the requirement.
- **p 2-44** — a **conditioning** orifice plate needs "only 2 pipe diameters
  upstream and downstream," at under 0.7% error.
- **p 2-62** — the vortex meter straight-run table, which is where this document
  gets specific about **valves**: bends 40 D before, expanders and **fully-open
  butterfly valves 35 D**, reducers 15 D, and 5 D after.

> [!caution] The 10D figure is an illustration, not a design value
> 10 D upstream / 2 D downstream is **this manual's generic teaching diagram**.
> It is not sourced to a clause, it is not beta-ratio dependent as the real
> requirement is, and the same page undercuts it with the 100-diameter swirl
> case. For a valve specifically, the only valve-specific number in the document
> is **35 D** — and that is for a *vortex* meter, not an orifice plate.
> Anything modelled on this must come from `ISO 5167`, not from here.

### Standards it names

p 2-43 names `AGA Report No. 3`, `ISO 5167` and `ASME MFC-3M` as what gives
orifice plates "industry-accepted measurement performance without the need for a
flow lab calibration." All three were added to the Standards Register on
2026-10-16 as a direct result — the register previously held **no**
flow-measurement standard. All three are `publisher-licensed` and **unread**;
none can currently be produced on request.

## Condition notes

- The 9000 SM is a clean text PDF. `pdftotext -layout` extracts well; figures
  are images and are not extracted by it.
- The 17101 `.pptx` is **3.4 GB** and has never been opened. The gitignore
  carries a named rule for it because no existing `.pptx` pattern matched this
  path and it was briefly unprotected.
- No Subject-Matter Index has been built for either document. Per the Source
  Library's standing rule, concept-grain indexing happens when a real request
  reaches it, never as a wholesale pre-index.

## Used by

Nothing yet. Catalogued 2026-10-16; no course, model or slide cites it.

Two things it is the obvious candidate for, neither started:

- **Measurement-device placement in the Process Core.** The netlist has no
  concept of straight-run distance between elements, so "the orifice sits 10 D
  downstream of the valve" is currently unrepresentable. That is a real modelling
  gap, not a content gap.
- **Positioner operation**, where §3's 3-37 to 3-92 run is the written backing
  for the same subject as the `657 Working Model` and the positioner slide sent
  alongside this manual.
