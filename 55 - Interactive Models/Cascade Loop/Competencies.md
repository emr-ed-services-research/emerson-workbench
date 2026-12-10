# Cascade Loop — competencies

> **PROPOSED. Not yet adopted by any curriculum.**
>
> The 657's lesson plan carries a rule this file has to honour rather than
> dodge: *"Every competency already carries a Bloom level in the
> curriculum. The level decides the interaction. Read it from there, do not
> re-decide it here."*
>
> There is no loop-control curriculum. `Curriculum — 14101.md` is Valve
> Trim and Body Maintenance and these do not belong in it — jamming them
> there to get a Bloom level would corrupt the source of truth to satisfy a
> rule about reading from it.
>
> So this block is **proposed**, with the Bloom level argued rather than
> cited, and **the assessments stay off until it is adopted.** That is the
> gate, and it is deliberate.

---

## The block

Namespace `ctl.loop.*`, following the shape of the existing `mnt.657.*`
and `mnt.dvc6200.*` blocks.

| id | Competency | Bloom | Why that level |
|---|---|---|---|
| `ctl.loop.explain-capacity` | Explain why a vessel integrates an imbalance rather than resisting it | understand | The learner has to be able to say why level behaves unlike flow. Asking them to *perform* integration would test arithmetic, not process understanding |
| `ctl.loop.read-level-span` | Read a level against a transmitter's calibrated span | remember | Retrieval. Exercised everywhere, scored nowhere — the same weight the 657 gives `read-nameplate` |
| `ctl.loop.balance-inflow` | Bring a vessel to a steady level by balancing inflow against outflow | **apply** | The learner performs it. This is the manual version of what a controller does, and doing it by hand is what makes the controller legible afterwards |
| `ctl.loop.operate-position-loop` | Drive a positioner to a commanded travel in manual, and transfer to auto without a bump | **apply** | Performed. Bumpless transfer is a procedure, not a concept |
| `ctl.loop.explain-cascade-link` | Explain what makes two loops a cascade rather than two loops near each other | understand | The orange run — the outer's output being the inner's setpoint — is a thing to recognise on a drawing |
| `ctl.loop.evaluate-cascade-benefit` | Introduce a disturbance with the cascade closed and open, and judge the difference | **apply** | Performed, and measured. The learner produces two numbers and compares them |
| `ctl.loop.state-cascade-precondition` | State and demonstrate why the inner loop must be much faster than the outer | **apply** | Performed. The model can be made to show a cascade making things *worse*, which is the only honest way to teach a precondition |

**Three `apply`, two `understand`, one `remember`** — distributed across
three lessons. The same consequence the 657 reached: the Bloom level
decides the interaction, and the count falls out of it.

---

## Mapping to lessons

| Lesson | Competencies | Assessed |
|---|---|---|
| 1 — The Tank | `explain-capacity`, `read-level-span`, `balance-inflow` | `balance-inflow` |
| 2 — The Position Loop | `operate-position-loop` | yes |
| 3 — The Cascade | `explain-cascade-link`, `evaluate-cascade-benefit`, `state-cascade-precondition` | `evaluate-cascade-benefit` |

One scored performance per lesson. `state-cascade-precondition` is `apply`
but is exercised *inside* lesson 3's task rather than scored separately —
making the cascade worse is one of the two runs the learner does.

---

## What has to happen before the assessments go on

1. This block is adopted into a curriculum that owns loop control, and the
   Bloom levels above are confirmed or corrected there.
2. The bands are fixed against the instruments as drawn — see
   `Lesson Plan.md`, which derives each one from the readout the learner
   actually reads it on, and records where no tolerance exists.
3. `LESSON_TASKS_ENABLED` flips to `true`.

Until then the lessons play through and nothing is scored, which is
exactly what the 657 shipped for its own review pass.

Created 2026-11-06.
