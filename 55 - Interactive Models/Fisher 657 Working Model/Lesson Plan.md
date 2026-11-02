# Fisher 657 Calibration and Setup — lesson plan

What each of the four lessons teaches, which competency it serves, and what
the learner is asked to *do* about it.

Recorded 2026-10-21 because this had been decided in conversation twice and
written down neither time. The first loss cost a re-derivation; the second
would have cost Franz's confidence that anything here is durable.

> **This table is not a judgment call.** Every competency below already
> carries a Bloom level in
> `10 - Courses/14101 Valve Trim and Body Maintenance/Curriculum — 14101.md`.
> The level decides the interaction. Read it from there, do not re-decide it
> here, and if a level changes in the curriculum this file is wrong until it
> is updated to match.

> **Status of the published build, 2026-10-28.** The three assessments below
> are **built and working, and switched off.** The lessons play straight
> through; nothing stops for practice or scoring. One constant does it,
> `LESSON_TASKS_ENABLED` in `657-working-model.html`, and setting it back to
> `true` restores all three — the task card, the scoring, the attempt codes
> and the transcript are all still there and still tested.
>
> This was Peter's call for the review pass going to Alicia, not a change of
> design. **Everything below describes the designed course**, which is what a
> lesson plan is for; it is not a description of what the current build does
> on screen. If the two are ever meant to agree again, flip the constant
> rather than editing this file.

---

## The four lessons

| # | Lesson | Competency | Bloom | Learner does |
|---|---|---|---|---|
| 01 | Principle of Operation | `mnt.actuator.explain-actuator-action` | understand | watches; nothing scored |
| 02 | Set Spring Adjuster | `mnt.actuator.set-spring-adjuster` | **apply** | **performs it** — assessed |
| 03 | Verify Bench Set to Rated Travel | `mnt.actuator.verify-bench-set` | **apply** | **performs it** — assessed |
| 04 | Set Travel | `mnt.actuator.set-travel` | **apply** | **performs it** — assessed |

Running underneath 02–04, surfaced but never scored on its own:

| Competency | Bloom | How it is exercised |
|---|---|---|
| `mnt.actuator.read-nameplate` | remember | the plate is the only place the target values appear, so every task requires reading it |
| `mnt.actuator.bench-set` | understand | the concept lesson 02 rests on; taught, not tested |

## Why three assessments is not over-assessing

Franz's instinct was "we don't want to over assess." That and the curriculum
agree, because **the Bloom level already decides this**:

- `understand` means the learner can explain it. A lesson at this level is
  explanation; asking them to perform something would be testing a
  competency the curriculum does not claim.
- `remember` means they can retrieve it. The nameplate is on screen and must
  be read to know the target — retrieval is exercised without being scored
  separately, which is the right weight for a `remember`.
- `apply` means **the learner performs it**. Three of the four lessons are
  `apply`. A lesson that claims `apply` and never asks the learner to do the
  thing is the failure this whole product exists to fix.

So: three performances, one explanation. Not a quota, a consequence.

---

## Practice and assessment are different modes

**A task opens in practice.** The learner has watched the lesson once;
handing them straight to a scored attempt with every aid suppressed is a
cold start. They press **Start assessment** themselves when they are ready,
and that is what clears the slate — the attempt count is of the assessment,
never of the practice.

Both are the learner working the real model. The difference is what the model
tells them while they do it.

| | Practice | Assessment |
|---|---|---|
| Magnetic snap on the adjuster | on | **off** |
| Crack-pressure line, bench-set arc, turns readout | shown | **suppressed** |
| Attempts | not counted | **counted** |
| Completion code | none | **issued** |
| Ends when | the learner leaves, or starts the assessment | the target is hit within band |
| Judged with | `judge()` — deliberately does not record | `attempt()` |

**Watch again** replays the lesson without losing the task: the mode and any
attempts already made are carried back across the video, so re-watching is
never a way to wipe a score, and never a reason not to.

The suppression list is per task and lives with the task, not in a global
mode — see `Assessment` in `lib/sheet/assess.js`. The governing rule is
**real hardware stays, computed overlays go**: the nameplate, the gauge and
the travel scale are all things a real 657 on a bench has, so they remain.
The crack-pressure line and the bench-set arc are conveniences we drew, and
both print the answer.

## What each assessment measures

| Lesson | Measured quantity | Target | Band |
|---|---|---|---|
| 02 | crack pressure — where the stem first moves | the plate's lower bench set | 0.1 psig, one gauge increment |
| 03 | travel between the marks, upper bench set to lower | the plate's rated travel, 0.75 in | **0.01 in** — one increment of the dimension readout |
| 04 | the travel indicator's zero error, `50 + nutsDy − scaleDy` | 0 — the indicator reads true | **0.075 in** — one graduation of the scale |

**Note on 03's band.** It is a *length*, not a pressure, so 02's "one gauge
increment" reasoning does not transfer — it is re-derived from the instrument
the learner reads a length on. The model prints the travel dimension to two
decimals of an inch, so 0.01 in is the finest distinction available. As with
the pressure band, no numeric tolerance exists in either source: see
`bs657-cmp-no-stated-tolerance` in
`20 - Source Library/Subject-Matter Index — bench-set-657.md`.

## The limit lesson 03 teaches

The travel check **cannot** catch an adjuster set too loose, and that is the
procedure rather than a defect in the task. Measured in this model:

| crack pressure | travel between the marks |
|---|---|
| 2.0 psig (too loose) | 0.751 in — **passes** |
| 3.0 psig (correct) | 0.751 in |
| 3.5 psig (too tight) | 0.704 in |
| 4.0 psig (too tight) | 0.657 in |

At 2 psig the stem is already moving at the lower bench set, so the distance
between the marks still measures full. This is exactly why D100306X012 puts
step 2 — watch for first movement — *before* the travel measurement. The
task therefore refuses to judge a measurement taken from a stem that was
never at rest, and says why. A learner who meets that refusal has been taught
the thing the step order exists to teach.

## How lesson 04 is assessed

Coupled to the valve, rated travel **is** the physical down-stop in this
model — `update()` sets `LIM = TRAVEL` when connected, because the plug
seats there. The stroke cannot be set wrong, so a stroke-length assessment
would have nothing to measure.

What the lesson actually teaches, and what a technician actually does, is
set up the **travel indicator**: thread the lock nuts up to secure the
indicator disc, then slide the scale plate until it reads true. Both are
real parts the drawing already contained; `bindSvgVDrag` in
`lib/sheet/slider.js` now binds them, so the learner moves the hardware
itself rather than a control that stands for it.

**The measured quantity is the indicator's zero error.** The disc's bottom
edge sits at local `y = 1575 + nutsDy`; the scale's own zero — the two-tone
boundary where its header ends — sits at `y = 1525 + scaleDy`. So

```
zero error = (1575 + nutsDy) − (1525 + scaleDy) = 50 + nutsDy − scaleDy
```

One number, true in the geometry, zero exactly when the indicator is right.
`SCALE_ALIGNED_SCALEDY = 50` is simply the value that zeroes it.

**Band: one graduation, 0.075 in.** The scale plate carries ten graduations
across rated travel, drawn from the real plate — so one graduation is
`TRAVEL/10`, and that is the finest division the instrument itself offers.
Same reasoning as the other two bands, re-derived for this instrument
rather than borrowed from them.

**Sequencing is enforced**, as in lesson 03: a scale aligned to a disc that
is not yet secured is aligned to nothing, so the task refuses to judge
until the lock nuts are up.

---

## The ending, and how a result leaves the page

Passing all three lands the learner back on the cover they started from,
now listing each lesson against its completion code. The page cannot write
to the Model Ledger — it is a single file opened from disk with nowhere to
post — so the result leaves the way a result leaves a bench: the learner
carries it. **Copy results** puts a plain-text transcript on the clipboard:
lesson, competency id, pass and attempt count, and the code.

Each code already encodes its task, attempts, target and band (`code()` in
`lib/sheet/assess.js`), and `lib/read-code.py` reads them back. A block of
codes **is** the record, not a summary of one.

Progress is **derived, never stored** — each `Assessment` already knows
whether it has been passed, so the rail asks them rather than keeping a
second flag to get out of step.

---

## Source

Every statement above traces to the 657 Instruction Manual
(D100306X012) "Spring Verification", pp6–7, and to the Control Valve
Handbook 6th ed. (D101881X012) §8.5.5, p186. The competency ids and Bloom
levels are the curriculum's, not this file's.
