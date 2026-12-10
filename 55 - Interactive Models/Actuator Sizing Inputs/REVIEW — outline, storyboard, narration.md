---
title: Actuator Sizing Inputs — review document
type: review
status: awaiting Franz's mark-up — nothing rebuilt from this yet
updated: 2026-12-08
---

# Actuator Sizing Inputs — for review

**Nothing is rebuilt from this.** Mark it up and I build what survives.

This one is different from the other three and the difference is worth
naming up front: **it is a calculation, not a procedure.** The 657's
method is "watch the model do it, then do it yourself on the model."
That transfers cleanly to packing, to trim and to fail action. It does
not transfer to arithmetic without being forced.

So the question this document really asks is: **what does "demonstrate,
then do" mean for a sum?** My answer is in section 2. It is the part I
would most like you to disagree with if you do.

---

## 1 · Outline

| | |
|---|---|
| Competency | `eng.actuation.actuator-selection-and-force-torque-sizing.calculate-sliding-stem-thrust` |
| Bloom | **apply** |
| Read from | `Curriculum — CVE1.md` ~line 178 |
| Class | 13101 / 13102 |

### The decision this teaches

> *"Knowing the required force (A+B+C+D) is not the same as selecting an
> actuator."*

Two steps, and the second is the one people skip. You build a force from
four terms, and then you check whether a given actuator can deliver it
**at the bottom of its operating range**, where it has least to give.

### Lessons

**01 · The four terms** *(~1:15)*
A unbalance, B seat load, C packing friction, D additional. Where each
comes from and which table publishes it.

**02 · Build the force** *(~1:00)*
The learner assembles A+B+C+D for a real valve. The page shows each term
landing on the total as it is chosen.

**03 · An adequate selection** *(~1:00)*
The check that follows. Precompression at the bottom of the operating
range, against the Handbook's own worked example.

---

## 2 · Storyboard — and the method question

### What exists already, and it is a lot

- `sizing.js` — the full A+B+C+D model, every number transcribed from
  the Control Valve Handbook 6th ed. chapter 5.
- `sizing.test.mjs` — 32 checks, including that the model reproduces
  §5.11.2 and that `275` is hard-coded nowhere.
- Figures 5.2, 5.3, 5.4 and 5.5 embedded as data URIs.
- Published friction values for all 8 stem sizes (I completed the 1-1/4
  and 2 inch rows on 2026-12-01).

**None of that needs rebuilding.** The model is the most defensible
thing in the whole set.

### What "demonstrate, then do" means here

Three candidates. I prefer the third.

**(a) Worked example first, then a second one to do.**
The honest reading of the 657: watch a full A+B+C+D built on screen,
then build another. Simple, faithful, and a little dry.

**(b) The force as a stacked bar that grows.**
Each term lands on a column as it is chosen, and the actuator's
available force is a line across it. The moment the column crosses the
line is the lesson. Visual, and the drawing carries the teaching rather
than reporting it.

**(c) (b), plus the valve.**
The same stacked bar, **beside the traced trim** — because three of the
four terms are forces on parts we have traced. A is pressure on the
plug's unbalance area. B is seat load at the seat ring. C is friction at
the packing box. The bar grows while the part each term acts on
highlights in the section.

I prefer **(c)** because it answers "where does this force come from" in
the only way that sticks — by pointing at the part. And it costs little:
`plug`, `seatRing` and the packing box are all already traced in the
same archetype, and Packing already draws that bonnet.

**The risk in (c)** is that it becomes a second valve lesson rather than
a sizing lesson. If you think it will, say so and I will build (b).

### Screen, lesson by lesson

**01** — Figure 5.2 / 5.4 / 5.5 on screen as the real published tables,
with the term each one feeds named. No interaction; this is the watching
half.

**02** — the stacked bar. Choose port diameter, shutoff drop, leak class,
packing type. Each choice adds its term and highlights its part. Where a
table prints a dash, the term reports *not published* and the total is
withheld — that behaviour already exists and is tested.

**03** — the actuator check. Diaphragm area and bench set in, available
force as a line across the bar. The Handbook's own case —
`6 − 3 = 3 psig × 100 sq in = 300 lbf > 275 lbf` — available as a preset.

### What is NOT proposed

No new transcription. No interpolation where a table prints a dash. No
re-deriving 275: §5.11.2 **supposes** that figure rather than deriving
it, and the test asserts it appears nowhere in the model.

---

## 3 · Narration — draft, revise freely

### welcome

> Welcome to Actuator Sizing Inputs.
>
> In three short lessons you will see where the force required to stroke
> a sliding stem valve comes from, how the four terms add up, and why
> knowing that total is not the same as having selected an actuator.
>
> You will not only watch. You will build a force from its four terms
> and then test an actuator against it.
>
> When you are ready, continue to the valve.

### lesson 01 — The four terms

> The force required to stroke a sliding stem valve is the sum of four
> terms.
>
> A is static plug unbalance: the pressure differential at shutoff
> acting on the net unbalance area of the plug. Figure five point two
> publishes those areas by port diameter and construction.
>
> B is seat load, the force that holds the plug into the seat. It is
> quoted in pounds per lineal inch of port circumference, and the
> quantity you need depends on the shutoff class you are asked for.
> Figure five point four publishes it.
>
> C is packing friction, and it is the one that varies most. Figure five
> point five publishes it by stem size, pressure class and packing
> material. On the same half inch stem, single PTFE packing is fifty
> pounds force and graphite ribbon at Class six hundred is three hundred
> and twenty.
>
> D covers what the construction adds: bellows stiffness, piston ring
> friction, soft metal seating. It is given, not looked up.
>
> The Handbook notes that C, unlike the others, is not one hundred per
> cent repeatable.

### lesson 02 — Build the force

> Take a valve and build the force.
>
> The port diameter and the shutoff pressure drop give you A. The same
> port, with the leak class you are asked to meet, gives you B. The stem
> size, the pressure class and the packing material give you C. D is
> whatever the construction adds.
>
> Watch where each term acts. A is pressure on the plug. B is at the
> seat ring. C is at the packing box, on the stem. They are forces on
> three different parts of the same valve, and they are all pushing
> against the actuator.
>
> Where a table prints a dash, that combination is not published. No
> number is reported and no total is given, because a term nobody
> printed is not a term you can add.

### lesson 03 — An adequate selection

> Knowing the required force is not the same as selecting an actuator.
>
> An actuator delivers least where it has least left to give: at the
> bottom of its operating range. So the check is made there.
>
> Take the Handbook's own case. A one hundred square inch diaphragm, a
> six to fifteen psig bench set, and an operating range that begins at
> three psig. The precompression available is six minus three, three
> psig, across one hundred square inches: three hundred pounds force.
>
> Suppose two hundred and seventy five pounds force is required to close
> the valve. Three hundred is greater than two hundred and seventy five,
> so this is an adequate selection.
>
> Change the bottom of the operating range and that margin moves. The
> required force has not changed at all.

### outro

> That is Actuator Sizing Inputs.
>
> You have built a required force from four terms, seen where each one
> acts on the valve, and tested an actuator against it at the bottom of
> its range.
>
> One thing to carry back to the shop. The force and the actuator are
> two separate questions, and the second one is answered where the
> actuator is weakest, not where it is strongest.
>
> Well done.

---

## Sources

| Claim | Source |
|---|---|
| Total force = A + B + C + D | CVH 6th ed. §5.11 |
| A: unbalance area by port and construction | Figure 5.2, p.123 |
| B: seat load, lb per lineal inch, by leak class | Figure 5.4, p.124 |
| C: packing friction by stem, class, material | Figure 5.5, p.125 |
| C not 100% repeatable | §5.11.1.3, p.125 |
| D: bellows, piston ring, soft-metal seating | §5.11.1.4, p.124 |
| Precompression check, 6−3 psig × 100 sq in = 300 > 275 | §5.11.2, p.126 |

**Already in the build and not to be re-derived:** 275 lbf is *supposed*
by the Handbook, not derived. `sizing.test.mjs` asserts it appears
nowhere in the model, and that test should stay.
