---
title: Liquid Cv Sizing — lesson plan
type: plan
tags:
  - microlearning
  - cve1
updated: 2026-12-09
---

# Liquid Cv Sizing — lesson plan

Two lessons, standalone. Supplemental to **CVE1 Chapter 8**, module 1
*Liquid Sizing & Critical Pressure Ratio* — a learner who has sat that
module opens this afterwards, not instead.

> **Status.** Built, 2026-12-09. Two lessons, 4:25, both gates green.
> No audio rendered — that spends Synthesia credits and needs written
> approval; the spoken line shows as a caption so the pacing is
> reviewable now.

---

## The competency

| | |
|---|---|
| id | `eng.sizing.fundamentals-liquid-and-compressible.calculate-liquid-cv` |
| Bloom | **apply** |
| Statement | *"Calculate required Cv for a liquid service using the standard equation, including piping-geometry (Fp) correction."* |
| Read from | `10 - Courses/Control Valve Engineering 1/Curriculum — CVE1.md` §`eng.sizing.fundamentals-liquid-and-compressible` (Chapter 8) |

The chapter carries four `apply` competencies. **This micro serves the
first one only.** Choked liquid flow, compressible Cv and the expansion
factor are the other three and are each their own micro.

---

## Where it sits against the course

Chapter 8 module 1 is nine pages and a check, and it is `status: ready`:

| | | |
|---|---|---|
| 142 | Before You Calculate a Cv | prime |
| 143 | The Six-Step ISA/IEC Liquid Sizing Procedure | mechanism |
| **144** | **Solving for Required Cv** | nomenclature |
| **145** | **The Piping Geometry Factor (Fp)** | nomenclature |
| **146** | **Working the Propane Case — Sizing Cv Term by Term** | nomenclature |
| **147** | **Working the Propane Case — Converging on NPS 4** | nomenclature |
| 148 | Choked Liquid Flow — Vaporization, Not Friction | mechanism |
| 149 | Reading FF — Water vs. Other Liquids | contrast |
| 150 | Checking the Propane Case for Choked Flow | nomenclature |

**The micro covers 144–147 and stops.** 148–150 are choked flow and are
out of scope by the same rule that keeps this to one competency.

### What the micro adds that the deck cannot

The deck shows the equation and then shows it worked. It cannot let a
learner *do* the substitution, and at `apply` the competency asks for
exactly that. The micro's job is the doing, not a second telling.

---

## The two lessons, and why there are two

| | Lesson | Segments | What is live |
|---|---|---|---|
| 01 | **What Cv is, and the terms it needs** | 13 | the floor, then the equation built one term at a time; Fp = 1.0 |
| 02 | **The propane case** | 8 | real service values go in; Fp stops being 1.0 |

**4:25 total** — 2:36 and 1:48.

### Lesson 1 opens on a baseline, not on the equation

Franz, 2026-12-09: *"What is Cv is one question, but what is Cv to the
sizing and selection process is another one that builds base
understanding and a strong floor for the lesson to stand on."*

So six segments come before any term is named, and they establish the
thing the arithmetic is *for*:

1. sizing is the calculation that decides which valve
2. it carries in both directions — undersized cannot pass rated flow at
   any opening; oversized rides near closed with no resolution left
3. **rated Cv** is a property of the valve, published in the flow
   coefficient table before any service is known
4. **required Cv** belongs to the process, and is published nowhere
5. **selection is those two numbers compared** — a valve is adequate
   when its rated Cv covers the required Cv
6. the equation is how the required Cv is found

The second of those is slide 142's own text, which is the chapter's
prime and the module's stated `stakes`. The third through fifth are the
six-step procedure's step 6 read forward rather than backward.

This is also what makes lesson 2's NPS 3 failure land: required against
rated is the comparison the floor has already set up.

### Lesson 1 does not produce a number, on purpose

Slide 144 is symbolic — it names terms, it does not solve. If lesson 1
solved, it would need numbers, and the only sourced numbers available
are the propane case's. That would either duplicate lesson 2 or mean
inventing a service, which this vault does not do.

So lesson 1 names each term and says where it is found. Lesson 2 is
where the equation produces a result, and it earns its place instead of
repeating lesson 1 with digits.

### Fp is the hinge between them

This is the reason the split is real rather than arbitrary.

- **Lesson 1 is line-sized.** Slide 144 states it in its own margin:
  *"line-sized — no reducers/elbows/tees"*. `Fp` sits in the
  denominator doing nothing, because it is 1.0.
- **Lesson 2 has reducers.** The Sourcebook's own problem puts an
  NPS 3 valve in an NPS 8 line with *"standard concentric reducers"*.
  Fp becomes 0.90, and the term that was inert starts to matter.

So lesson 2 is not the same lesson with numbers in it. It is the term
that was inert becoming live.

---

## The register

Objective statements, no second person, no asides, no sign-off — the
rule carried from Stem and Plug. Two corrections on top of it, from
Franz, 2026-12-09, after the first draft of these scripts:

> *"Be sure to not be too short or claim imperative."*

**Do not write a sentence that asserts authority where it could
describe a mechanism.** The draft opened *"Sizing is the calculation
that decides which valve."* That claims sizing decides. His revision:

> *"Sizing is a calculation that matches a valve body's functional
> range to its process demands."*

Note what changes — **a** calculation rather than **the**, and
*matches X to Y* rather than *decides*. It says what the thing relates
to what, which is more use to a learner than a pronouncement.

**Do not reach for the closed phrase when the operational one is
available.** The draft had *"required Cv ... is not published anywhere,
because it belongs to the process rather than to the valve."* True, and
epigrammatic. His revision:

> *"Required Cv draws from process variables, and must be calculated."*

It names what it draws on and what has to be done about it.

The failure mode both corrections point at is the same: short, closed,
slightly aphoristic sentences read as pronouncements. Length is not the
virtue here — **description is**. A line that explains the relationship
is allowed to be longer than a line that asserts a fact.

Applied across both scripts, this moved the running time from 3:48 to
4:25. That is the cost of the register and it is worth it.

---

## The equation, and every term's source

Opened, not cited from an index: **Control Valve Sourcebook — Oil & Gas**,
Chapter 3 *Liquid Valve Sizing*, printed pp. 3-1–3-8 (PDF pp. 40–48).

```
         q
Cv = ───────────────────
      N1 · Fp · √(ΔP/Gf)
```

| Term | What it is | Where it is found |
|---|---|---|
| q | flow rate, gpm | the service conditions |
| N1 | equation constant | Equation Constants table — **1.0** for this case |
| Fp | piping geometry factor | computed, or 1.0 when line-sized |
| ΔP | P1 − P2 | the service conditions |
| Gf | specific gravity at flowing conditions | the fluid |

**Cv itself** is defined from the Control Valve Handbook, 6th ed., not
paraphrased — the prototype already quotes the glossary entry and the
micro should carry the same words.

### The propane case, as printed

> *"Assume an installation that, at initial plant start-up, will not be
> operating at maximum design capability. The lines are sized for the
> ultimate system capacity, but there is a desire to install a control
> valve now which is sized only for currently anticipated requirements."*

| | |
|---|---|
| line | NPS 8, ASME CL300 globe, equal percentage cage |
| fittings | standard concentric reducers |
| fluid | liquid propane |
| q | 800 gpm |
| P1 | 300 psig = 314.7 psia |
| P2 | 275 psig = 289.7 psia |
| ΔP | 25 psi |
| Gf | 0.50 |
| N1 | 1.0 |

---

## The published answer, which is the test

This is the same discipline the Actuator Sizing micro uses: **the lesson
is correct when it reproduces a printed result**, not when it looks
right. The Sourcebook prints every intermediate value.

| Step | Printed |
|---|---|
| ΣK, NPS 3 in NPS 8 | 1.11 |
| Fp, NPS 3 | **0.90** |
| required Cv at NPS 3 | ≈ 125.7 — **exceeds the NPS 3 rated Cv of 121** |
| ΣK, NPS 4 in NPS 8 | 0.84 |
| Fp, NPS 4 (assumed Cv 203) | **0.93** |
| required Cv at NPS 4 | **121.7** |
| Fp refined (Cv 121.7) | **0.97** |
| required Cv, refined | **116.2** |

A build gate should assert these. If the lesson's arithmetic cannot
reproduce 121.7 and 116.2 from the stated inputs, the build fails.

---

## What is deliberately left out

1. **The iteration loop.** The NPS 3 trial failing and NPS 4 being
   reassumed is the chapter's best idea and it is **not** in this micro.
   Lesson 2 works the converged NPS 4 case. The loop is a third lesson
   and the only one that would genuinely need interaction beyond
   substitution — it is noted here so it is a decision, not an omission.
2. **Choked flow** — 148–150, a different competency.
3. **Compressible sizing** — module 2, a different competency.
4. **ΣK and the K1/K2 derivation.** Fp is *given* per trial size rather
   than derived from reducer geometry. Deriving it is a sizing lesson of
   its own and would double the micro.

---

## What the build found

Three things the gates caught that review would not have:

**The Sourcebook prints Fp to two decimals and computes with more.**
The arithmetic gate failed on its first run: Fp 0.97 taken literally
gives Cv 116.64, and the book prints 116.2, which needs Fp 0.9736.
Both are right — 0.9736 prints as 0.97. The gate now checks consistency
*at the precision printed* rather than against a fixed tolerance,
because the tolerance would have had to be widened to 0.5 to pass, and
that would also have passed a genuine transcription error.

**The lifted artwork carries the deck's own palette and reveal
mechanism.** `--emerson-charcoal`, `--emerson-white` and
`--emerson-blue` are defined in the course's `gallery.css` and do not
exist on the sheet; an undefined custom property makes `fill` invalid
and the fallback is black, which is how the concentric reducers arrived
as solid black triangles. The three names are mapped once onto the
sheet's tokens, which fixes every lifted element at once and keeps the
artwork theme-aware. `.tpl-schem-part` is likewise `opacity:0` until
the deck's step sequence reveals it; the micro makes that layer visible
once and stages with its own groups, rather than running two staging
systems over the same elements.

**`lessons` takes segments, not a total.** Passing
`{"name", "seconds"}` built a TIMING of length 2 — one per lesson — so
the engine had nothing to step through and the caption never
populated. Found by reading `TIMING.length` in the page.

---

## Open questions for Franz

1. **Does lesson 2 show the Fp refinement?** The Sourcebook computes Cv
   twice at NPS 4 — 121.7, then 116.2 after refining Fp. Showing both
   is honest and is the source's own emphasis (*"a more accurate
   prediction"*); showing only 121.7 is simpler. Recommend showing both.
2. **Is interaction wanted at all?** The standing rule from Stem and
   Plug is instruction first, interaction only when nothing is playing.
   The same pattern fits here: the terms are a panel the learner can
   work between lessons.
3. **Where does this sit against Tom, 14 December?** The four committed
   micros are built. This is a fifth.
