# Cascade Loop

Three lessons on a level loop: the tank that integrates, the positioner
that follows, and the one line that turns two loops into a cascade.

Built to the Fisher 657 standard — real physics, the learner operates it,
assessment by performing the task, portrait phone mode, limits stated in
the lesson, one self-contained file.

- **Open:** `cascade-loop.html` — self-contained, opens from a plain
  folder or a link. No server.
- **Build:** `python pipeline/build.py`
- **Check:** `node pipeline/vendor.test.mjs && node pipeline/lesson.test.mjs && python pipeline/smoke.py`

First deliverable user: **Brent**, Manager of ASP technicians.

---

## What is real here, and what is not

The distinction the cascade lab already draws, kept.

**Real, and computed.** Level, outflow, the settling point and the time
constant all come out of `@layer capacity` in the Process Core:
`dh/dt = (Qin − Qout)/A` with `Qout = Cv√(ΔP/SG)` and the head as the ΔP.
Tested against closed-form algebra from both directions. The controller
is LoopBench's — the one that has driven a real DVC6200 — ported and
pinned to the Python's own output to 1e-9.

**Real, and sourced.** Pipe bore 6.065 in from ASME B36.10M. 560 gpm from
NPS 6 Schedule 40 at 6.2 ft/s. Valve Cv 224 and the 50→35 psi supply, all
from the Process Core's cascade lab netlist.

**Art.** The tank outline. **No standard this vault holds dimensions a
vessel** — recorded in `20 - Source Library/Standards/vessel-dimensions.md`,
which also derives the one tank number that is not a free choice.

**Representative, and labelled.** Valve stroke time and load offset. The
exact-geometry 657 is where real packing friction lives.

---

## The four assemblies, and the gate on each

| | What it is | Its gate |
|---|---|---|
| **Physics** | `@layer capacity` in the core, `lib/control.js` here | the core's suite; `lib/test/control.test.mjs` vs the Python |
| **Vendoring** | `pipeline/physics.js`, a copy of both | `pipeline/vendor.test.mjs` — identical doubles, or the build refuses |
| **Page** | `pipeline/page.html` + the build | `build.py` — self-contained, pure ASCII; `smoke.py` — it runs |
| **Lesson** | what it teaches | `pipeline/lesson.test.mjs` — 15 claims, measured |

`lesson.test.mjs` is the one worth understanding. A page can render
perfectly and still teach a lie. It runs the same physics with the same
numbers and checks that what each lesson claims actually happens —
including that closing the cascade measurably reduces the peak deviation,
and that an inner disturbance is rejected more decisively than an outer
one. If a tuning change breaks either, the series stops shipping.

---

## Contents

| Path | What it is |
|---|---|
| `cascade-loop.html` | the built page — the deliverable |
| `Lesson Plan.md` | what each lesson teaches, every band and its derivation |
| `Competencies.md` | the proposed `ctl.loop.*` block — **not yet adopted** |
| `pipeline/page.html` | the page source, before physics is inlined |
| `pipeline/physics.js` | the vendored physics, reviewable as source |
| `pipeline/build.py` | inlines, gates, writes |
| `pipeline/vendor.test.mjs` | the drift gate against the Process Core and lib |
| `pipeline/lesson.test.mjs` | the claims, measured |
| `pipeline/smoke.py` | loads the built file in Chrome, fails on a script error |

Never hand-edit `cascade-loop.html` or `pipeline/physics.js`. Edit the
source layer and re-run the build; the gates exist to catch exactly that.

---

## Assessments are built and off

`LESSON_TASKS_ENABLED = false` in `pipeline/page.html`.

The bands are designed and derived in `Lesson Plan.md`, but the 657's
rule is that the curriculum's Bloom level decides the interaction and
nothing may decide it locally. There is no loop-control curriculum. The
proposed block is in `Competencies.md` and **the switch stays down until
it is adopted.**

---

## Known gaps

1. **The Drafting Sheet is not applied.** `lib/sheet/` is the 657's page
   furniture and rule 3 says it is copied verbatim, never re-approximated.
   This page has its own chrome because the Sheet is built around a
   cutaway of one device, and a loop with three elements may not be the
   same problem. **Franz's call** — if it should conform, `lib/sheet/sync.py`
   is the mechanism and this is a rebuild of the page layer only.

2. **Constants are declared twice** — in `pipeline/page.html` and again in
   `pipeline/lesson.test.mjs`, kept in step by eye. They should come from
   one place, and the build should gate it. Small, and worth doing before
   a second loop model copies the pattern.

3. **The tank is not yet a Process Core netlist component.** `@layer
   capacity` gives it physics; `topology.js` still has `vessel` ports
   coincident at one point, so there is no distinct top nozzle and bottom
   outlet, and `physvis` draws pipe and stops. Step 4's reusable component
   needs both. The physics — the hard half — is done and tested.

4. **No narration, no video.** The 657 has four Synthesia lessons. This
   has none, and that is a separate pass with its own approval.
