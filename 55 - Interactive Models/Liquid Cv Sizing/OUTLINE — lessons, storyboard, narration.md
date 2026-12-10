---
title: Liquid Cv Sizing — outline, storyboard, narration
type: review
status: BUILT 2026-12-09. Both gates green. Narration awaiting revision.
updated: 2026-12-09
---

# Liquid Cv Sizing — for review

Two lessons on one equation, on the micro template. The competency, the
scope and the sourcing are in `Lesson Plan.md`; this is the shape and
the words.

Every duration below is **derived**, not authored: word count at 145
words per minute, the rate the other micros use. Rewrite a line and it
re-times itself.

---

## The drawing — lifted from the slides, not redrawn

**The slide graphics are reusable as they stand.** Checked: the figures
on 144, 146 and 147 are **inline SVG**, `viewBox="0 0 1600 480"`, 5.2 KB
and 7.6 KB. No raster, no external image. They are built from the
course's own symbol library by reference:

| | |
|---|---|
| `#sym-valve-actuator` | the valve body with its actuator |
| `#sym-pipe-reducer` | the concentric reducers, on 147 |
| library | `Presentation/build/assets/symbol-library.svg` |

So the micro takes the SVG verbatim into `pipeline/body.html` and
carries the two symbol definitions with it. Nothing is re-approximated
and a learner arriving from the deck sees the same figure.

- **Lesson 1** uses **144's** figure — line-sized valve, q in the left
  margin, P1/P2 tapped either side, ΔP bracket beneath, the Kv/Av card.
- **Lesson 2** uses **147's** — the same arrangement with concentric
  reducers either side, D (NPS 8 bore) called out, and the real
  pressures on the taps.

That the two figures already differ by exactly the reducers is lucky
and useful: the hinge between the lessons is visible without drawing
anything new.

> **The one graphic NOT proposed** is the `_ch8-prototype/` globe-valve
> **cutaway** — a different file from the slides, a 241 KB raster of a
> sectioned valve. It is handsome, and the objection is specific: a
> cutaway invites the learner to look *inside* the valve, which is a
> different chapter's lesson. The slides themselves made that call
> already, replacing the prototype's cutaway with the ISA symbol.
> If you want the cutaway, say so — it is your call and the prototype
> shows it reads well; this is a recommendation, not a rule.

---

## The equation panel

The equation sits below the drawing and is the thing that changes:

```
         q
Cv = ───────────────────
      N1 · Fp · √(ΔP/Gf)
```

In **lesson 1** it starts greyed and each term lights as it is named.
In **lesson 2** each term is replaced by its value as it is spoken, and
the result resolves at the end.

---

## Lesson 1 — What Cv is, and the terms it needs

| # | Beat | Narration | s |
|---|---|---|---|
| 1 | the valve on its line, nothing lit | Sizing is a calculation that matches a valve body's functional range to the demands of its process. It runs before a valve is specified, on the conditions the service is expected to see. | 13.7 |
| 2 | two failure modes called out | A valve sized outside that range performs poorly in both directions. An undersized valve cannot pass rated flow at any opening. An oversized valve operates near its seat for most of its service life, leaving little control resolution to work with. | 17.0 |
| 3 | rated Cv — the catalogue side | A valve's capacity is expressed as its flow coefficient, Cv. Rated Cv is determined by test and published by valve size and construction in the flow coefficient table, independent of any particular service. | 13.7 |
| 4 | required Cv — the process side | Required Cv draws from process variables — the flow rate, the pressure differential across the valve, and the specific gravity of the fluid — and must be calculated for each service. | 12.8 |
| 5 | the two held side by side | Selection compares the two values. A valve is suitable for a service when its rated Cv covers the Cv that service requires, and the sizing procedure works that comparison before a specification is issued. | 14.1 |
| 6 | the equation appears, greyed | The equation below calculates required Cv from the service conditions. | 4.1 |
| 7 | Cv term lit | Cv is a valve's flow capacity — the number of U.S. gallons per minute of sixty degree Fahrenheit water it passes at a one psi drop. | 10.8 |
| 8 | q lands in the numerator | The flow rate, q, is the volume the service requires the valve to pass. It is read from the service conditions, in gallons per minute. | 10.3 |
| 9 | ΔP lands under the radical | The pressure differential is the inlet pressure minus the outlet pressure, measured across the valve itself rather than across the system. | 8.7 |
| 10 | Gf lands under ΔP | Specific gravity is taken at flowing conditions rather than at standard conditions. For water it is one, and for a lighter liquid such as propane it is lower. | 11.6 |
| 11 | N1 lit in the denominator | N numerical one is an equation constant that carries the units of the calculation. It is read from the equation constants table according to the units in use, rather than calculated. | 12.8 |
| 12 | Fp lit, held at 1.0 | The piping geometry factor corrects for fittings attached directly to the valve. On a line-sized valve, with no reducers, elbows or tees, it carries a value of one and has no effect on the result. | 14.5 |
| 13 | whole equation lit | Each term now has a source in the service conditions, the fluid, or a published table. The same equation applied to a real service is worked in the next lesson. | 12.4 |

**13 segments, 2:36** at 145 wpm.

---

## Lesson 2 — The propane case

| # | Beat | Narration | s |
|---|---|---|---|
| 1 | the NPS 8 line, reducers, NPS 3 trial | An NPS eight line carries liquid propane. A smaller valve is wanted now, sized for current demand rather than ultimate capacity, and it will be installed between standard concentric reducers. | 12.4 |
| 2 | service values populate | The service conditions are eight hundred gallons per minute, three hundred psig at the inlet and two hundred seventy five psig at the outlet. That gives a differential of twenty five psi, and the specific gravity of the propane is zero point five. | 17.8 |
| 3 | N1 = 1.0 from the table | For volumetric flow in these units, N numerical one is one point zero, read from the equation constants table. | 7.9 |
| 4 | Fp highlighted, 0.90 | Because an NPS three valve is proposed in an NPS eight line, the piping geometry factor no longer carries a value of one. For this trial size it is zero point nine zero. | 13.7 |
| 5 | Cv resolves to 125.7; NPS 3 rated Cv 121 shown beside it | Substituting those values gives a required Cv of about one hundred twenty six. The rated capacity of an NPS three valve in this construction is one hundred twenty one. The required Cv exceeds the rated Cv, so the trial size does not cover the service and the procedure repeats at a larger size. | 21.9 |
| 6 | NPS 4 reassumed, Fp 0.93 | Reassuming an NPS four valve changes the piping geometry factor, which becomes zero point nine three. | 6.6 |
| 7 | Cv resolves to 121.7 | The required Cv is one hundred twenty one point seven, against a rated capacity of two hundred three. The rated Cv covers the requirement, so the NPS four valve is suitable for this service. | 14.1 |
| 8 | Fp refined to 0.97, Cv 116.2 | Where a closer prediction is wanted, the piping geometry factor can be recomputed from the Cv just obtained. It becomes zero point nine seven, and the required Cv settles at one hundred sixteen point two. | 14.5 |

**8 segments, 1:48** at 145 wpm.

---

## Interaction

The standing rule from Stem and Plug applies: **instruction first.**
Nothing in the drawing is a target while a lesson plays.

Between lessons, the term panel is live — click a term and it lights in
the equation with its source line. That is the whole of it. It is a way
to hold and look, not a calculator.

> **Not proposed:** an input form the learner types service values into.
> It is the obvious next idea and it is a different lesson — that is
> *selecting* a valve, and it needs the iteration loop this micro
> deliberately leaves out.

---

## What the build must prove

| Gate | What it checks |
|---|---|
| the printed answer | the lesson's arithmetic reproduces **Fp 0.90 / 0.93 / 0.97** and **Cv 121.7 / 116.2** from the stated inputs |
| CHOREO vs TIMING | one choreography entry per narration segment |
| `lib/sheet/sync.py` | the page carries the Drafting Sheet byte-identical |
| `lib/sheet/rendercheck.py` | it renders — contract elements present, console clean |

The first is the one that matters. The Sourcebook prints every
intermediate value, so the micro can be wrong in a way a gate can catch.

---

## Open questions

1. **Show the Fp refinement, or stop at 121.7?** Lesson 2 segment 8 is
   the refinement. It is the source's own emphasis and it is one extra
   segment. Recommend keeping it.

   > **Settled 2026-12-09: the NPS 3 failure stays in.** Lesson 2
   > segment 5 states the required Cv against the NPS 3 rated Cv and
   > says the trial size is too small. It is the one moment where the
   > floor built in lesson 1 — required against rated — does work.
2. ~~Cutaway or schematic?~~ **Settled 2026-12-09: use the slide
   graphics.** The SVGs from 144 and 147 are lifted verbatim. The
   prototype's cutaway is not used.
3. **Lesson 1 ends without a number.** Deliberate, and argued in the
   Lesson Plan. Worth confirming it reads as a lesson rather than as a
   preamble.
