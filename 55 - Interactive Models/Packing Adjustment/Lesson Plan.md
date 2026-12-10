---
title: Packing Adjustment — lesson plan
type: plan
tags:
  - microlearning
  - 14101
updated: 2026-11-30
---

# Packing Adjustment — lesson plan

One topic, under five minutes, standalone. Supplemental to **14101 Valve
Trim and Body Maintenance**, module `ch2-m6` Packing Replacement &
Adjustment — a technician who has sat the class opens this afterwards, not
instead.

> **Status.** Built and conformed. **Nothing is scored**, and unlike its
> three siblings this page carries no `LESSON_TASKS_ENABLED` switch at all
> — there is no scored path on it to switch, and `assess.js` is not
> embedded. See "Assessment" for why that is a decision rather than a gap.

**Run time** 4:40 (280 s), one topic — the authored estimate the cover
shows.

---

## The competency

| | |
|---|---|
| id | `mnt.valve-body.adjust-packing` |
| Bloom | **apply** |
| Statement | *"Set each packing type to its own compression method — spring-loaded PTFE (follower bottoms), jam PTFE / graphite (torque, two-step for graphite), HIGH-SEAL (load scale), ENVIRO-SEAL (spring-flat method)."* |
| Read from | `10 - Courses/14101 Valve Trim and Body Maintenance/Curriculum — 14101.md`, ch2-m6 |
| Progression | `introduces` |

**The level was read, not chosen.** `apply` is why the learner performs a
compression rather than naming the parts of a packing box. Naming them is
`mnt.valve-body.identify-packing-box`, a different competency in the same
module and not this one.

Four ch2-m6 siblings are not served here and are not exercised:
`identify-packing-box`, `select-stem-packing`, `remove-packing`,
`build-packing-stack`.

---

## The lesson is *what tells you to stop*

The first design was a friction band — tighten until the friction is right,
somewhere between leaking and binding. The build rejects it in its own
docstring, and the curriculum is the reason: the competency statement names
**methods**, not a force target. The retention-critical decision is not how
hard to pull. It is what tells you to stop, and that differs by
arrangement.

| Arrangement | Compression is set by | What tells you to stop | Seen or looked up | Document behind it |
|---|---|---|---|---|
| PTFE, spring-loaded | tighten until the follower shoulder bottoms and the spring is compressed | the follower bottoms — the stop is built into the part | **seen** | — |
| Jam PTFE | torque the packing flange nuts to the manual value | nothing bottoms; torque is the only thing that tells you | looked up | Fisher ET IM D100398X012 Table 4 |
| Jam graphite | torque, in two steps | as jam PTFE, and a second pass after it relaxes | looked up | Fisher ET IM D100398X012 Table 4 |
| HIGH-SEAL | a load scale. Not torque | a load scale reading — torquing the pack does not set it | looked up | HIGH-SEAL bulletin D101453X012 |
| ENVIRO-SEAL | compress until the Bellevilles go flat | the Bellevilles go flat, and you can see it | **seen** | ENVIRO-SEAL bulletin D101642X012, Tightening Procedures |

**Two of the five are geometry; three of the five are a number in a
manual.** That split is the lesson, and treating the second kind like the
first is the field error it exists to prevent.

Five arrangements, four methods — jam graphite shares jam PTFE's method and
splits from it on the second pass, which is why the page offers five
buttons where the competency statement names four.

---

## What the learner does

Choose an arrangement, then drag the packing flange down and read the two
values beside it: **Compression** and **Follower**.

**The drawing's own ceiling is the method.** On a spring-loaded arrangement
the flange stops dead at the follower's bottoming distance and the BOTTOMED
mark appears, however hard it is pulled. On ENVIRO-SEAL it stops shorter,
at the point the Belleville profile goes flat and turns green — SPRINGS
FLAT. On jam PTFE, jam graphite and HIGH-SEAL the flange travels until the
drawing runs out, nothing is marked, and the verdict says so: *nothing on
this drawing will tell you when to stop, and nothing on the valve will
either.* It then names the document that will.

**It opens on spring-loaded PTFE**, which is sourced rather than arbitrary:
the 657 Working Model fixes its own packing as *"a fixed single PTFE V-ring
(the lowest-friction, most common baseline)"*. The learner meets a packing
box rather than a prompt.

The stack redraws with the arrangement — one V-ring for spring-loaded, four
rings for jam PTFE, five ribbon rings for graphite each with the
sacrificial zinc washer the source names under it, and a Belleville pack
for the two live-loaded types: six washers for HIGH-SEAL's long travel,
four for ENVIRO-SEAL.

---

## No torque value, and no scale reading

The page prints neither, deliberately. Its source record's own note:

> *"Torque/scale values live in the manuals, not on the slide."*

A page that printed them would teach a technician to set packing off a
screen, which is the opposite of the lesson. What the page gives instead is
the document id, which is where the verdict can be acted on.

---

## Assessment — not built, and not scored

**Why there is no scored task.** This is a five-minute supplemental a
technician opens after a class; it is practice and reference, not an exam.
That is the same reason `LESSON_TASKS_ENABLED = false` on its siblings, and
here the switch is simply absent.

**And the quantity the original plan proposed would have measured the wrong
thing.** `60 - Flow Controls Microlearning/Microlearning Build Plan — four
standalone.md` proposed *"stem friction, or travel lost to it"*, with a band
of one increment of whatever instrument the learner reads it on. That band
cannot be derived here: the two values the page shows — Compression as a
percentage of drawn travel, and the follower's state — are read off
**schematic geometry**, not off a sourced instrument. A band on them would
be a tolerance on a drawing we made, which is exactly what the 657's three
bands are not.

**No source consulted here states a tolerance for packing compression
either.** The sources give a method per type and a torque table, and the
torque table is deliberately off the page. That is the honest statement of
the gap.

If it is ever scored, the thing worth scoring is **the call** — which of
the five stops this arrangement by — not how far the flange travelled. That
is the shape `Stem and Plug Inspection` already uses for a decision.

---

## What this lesson does not cover

Stated on the page, not only here.

**The packing box is drawn, not traced.** The page says so on itself:
schematic geometry, the same honest category the cascade lab uses for its
tank. What is real here is the **method**. The 657's traced `g-pflange` and
`g-belleville` belong to its coupled actuator view, and this lesson is
about the bonnet's packing box — reusing those parts would have put traced
geometry in the wrong place.

**No torque figures and no scale readings.** See above.

**Adjustment only.** Removing old packing and building the stack are
`mnt.valve-body.remove-packing` and `mnt.valve-body.build-packing-stack`,
two further `apply` competencies in the same module and candidates for
their own microlearning.

**Three of the five arrangements have no photograph.** Spring-loaded PTFE
and jam PTFE show the sourced crop beside the schematic; graphite,
HIGH-SEAL and ENVIRO-SEAL show the schematic alone, because the record's
visual aid covers two arrangements and a photograph of the other three is
not held.

**Anti-seize studs** are a concept tag on the source record and are not
taught here.

---

## Sources

| Record | What it gave | Figures |
|---|---|---|
| `ch2-cmp-packing-adjustment-by-type` | the five arrangements and each one's compression method, nearly verbatim | **`packing-set-spring-loaded.png`**, **`packing-set-jam-ptfe.png`** |

Status `current`, serves `mnt.valve-body.adjust-packing`, used by legacy
deck slides 71 and 72. Three held documents sit behind it:

| Document | Locator |
|---|---|
| Fisher ET IM | `D100398X012` Table 4 |
| ENVIRO-SEAL bulletin | `D101642X012`, Tightening Procedures |
| HIGH-SEAL bulletin | `D101453X012` |

Each of the three is indexed in its own right as well —
`Subject-Matter Index — Fisher ENVIRO-SEAL Packing System.md`,
`Subject-Matter Index — Fisher HIGH-SEAL Packing System.md` and
`Subject-Matter Index — Fisher ET-EAT easy-e Valves.md` all cross-reference
this record.

Figures are existing crops already extracted into
`10 - Courses/14101 .../Presentation/build/assets/sourced/`, embedded as
data URIs so the page is one file opened from disk.

---

## Build

```
python pipeline/build.py
```

Writes `packing-adjustment.html` and refuses to if a sourced figure is
missing or the page is not conformed to the Drafting Sheet. See `README.md`
for the gates and the known gaps.
