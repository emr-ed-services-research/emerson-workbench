---
title: Stem and Plug Inspection — lesson 3 proposal
type: proposal
status: NOT BUILT. Awaiting Franz.
updated: 2026-12-08
---

# Lesson 3 — proposal

Lessons 1 and 2 are built. This is the third, proposed rather than
built, from **images the vault already holds**. Nothing here needs you
to photograph anything.

Mark it up and I build what survives.

---

## The images, and where they are

All three are in
`10 - Courses/14101 Valve Trim and Body Maintenance/Presentation/build/assets/sourced/`,
with their provenance recorded in that folder's `SOURCES.txt`.

| file | what it shows | provenance |
|---|---|---|
| `lap-setup-bonnet-on.png` | the valve reassembled for lapping, compound tub beside it | deck image109 |
| `lap-motion-handle.png` | a hand turning a handle locked to the stem | deck image104 |
| `lap-line-on-plug.png` | a plug with its seating band arrowed | deck image110 |

They are **Emerson first-party figures reused in Emerson training**, and
they happen to be a three-beat sequence: the setup, the motion, the
result. That is not a coincidence I am leaning on — it is what the
manual's own procedure is.

### One thing they do not cover

The machining coupling — plug plus seat ring must equal the cage — is
**Figure 11 of D100390X012**, a line drawing we have not extracted. It
is the strongest idea available for this lesson and it has no picture in
the library. Three options, your call:

1. **Extract Figure 11** from the manual PDF the way the other crops
   were. One command, and it is a first-party Emerson figure.
2. **Leave it to the narration** over the lap-line image. Honest, and
   weaker — it is a geometric relationship and it wants a picture.
3. **Drop it from this micro.** It is arguably a machinist's concern
   rather than a technician's, and the lesson still stands on
   lap / machine / replace without it.

I would take **option 1**. It is the point most likely to save somebody
a rebuild, and extracting it costs one command.

---

## The lesson

**03 · Lap, machine, or replace** — proposed 1:50 at 145 wpm.

Three beats on the three images, then two rules that need no picture.

| beat | image | what it carries |
|---|---|---|
| 1 | `lap-setup-bonnet-on` | lapping is done with the valve assembled, not on a bench |
| 2 | `lap-motion-handle` | the motion, and the grit |
| 3 | `lap-line-on-plug` | the continuous band is both the target and the test |
| 4 | hold on beat 3 | the two cautions: the bonnet never lapped, and the stem never reused |

---

## Narration — draft

### lesson 03 — Lap, machine, or replace

> When damage is identified, a decision must be made on how to address
> it.
>
> With metal seat constructions, the seating surfaces of the valve plug
> and seat ring can be lapped for improved shutoff. Not on a bench. The
> valve is assembled far enough that the cage and the bonnet are in
> place and bolted down, because the cage is what holds the plug on its
> centre while you work it.
>
> A good quality lapping compound of two hundred and eighty to six
> hundred grit, applied to the bottom of the valve plug. A simple handle
> made from a piece of strap iron, locked to the plug stem with nuts.
> Then rotate the handle alternately in each direction.
>
> What you are working toward is a continuous contact band all the way
> round the seating surface. That band is the target, and it is also the
> test: a solid even line says the two surfaces have found each other,
> and an interrupted one says they have not.
>
> Lapping has a limit. Deep nicks should be machined out rather than
> ground out. Working abrasive over a gouge spreads it and costs you the
> band.
>
> And one construction is never lapped at all. An ENVIRO-SEAL bellows
> seal bonnet will not allow the stem to rotate, and forcing it damages
> the bonnet rather than refurbishing the seat. That is a caution in the
> manual, not a preference.
>
> One last asymmetry, and it is the one to carry back to the shop. A
> plug that inspects sound goes back in. A stem that has been removed
> from a plug does not. Replacing a stem means drilling a new pin hole,
> and that drilling weakens it. A used valve plug may be reused with a
> new valve stem, never the other way round.

Roughly 265 words — **1:50** at 145 wpm. If Figure 11 goes in, add
about 35 seconds for the coupling and the CAUTION.

### If you take option 1, this goes in before the last paragraph

> A plug with a C-seal has two seating surfaces, so machining one of
> them moves the other. If you machine the seats on the seat ring and or
> plug, you must machine an equal dimension from the seating area in the
> cage. Figure eleven prints the example. Ten thousandths off the plug,
> plus ten thousandths off the seat ring, equals twenty thousandths off
> the cage.
>
> Take the metal off the seats and not off the cage, and the C-seal plug
> seal is crushed as the valve closes while the retainer strikes the
> seating area of the cage, preventing the valve from closing. The seats
> are perfect and the valve will not shut off.

---

## Sources

Every line above is from a document that was opened. **Verbatim** means
the words are the manual's and the build will hold them.

| Claim | Source | Verbatim |
|---|---|---|
| Lapping improves shutoff on metal-seat constructions | D100390X012, Lapping Metal Seats | |
| Assembled with cage and bonnet in place and bolted | same | |
| 280 to 600 grit, compound on the bottom of the plug | same | yes |
| Strap-iron handle locked to the stem; rotate alternately each way | same | yes |
| *"Deep nicks should be machined out rather than ground out."* | same | yes |
| *"…do not attempt to lap the metal seating surfaces"* — ENVIRO-SEAL bellows | D100390X012 + D100398X012, CAUTION | yes |
| *"Never reuse an old valve stem with a new plug…"* | D100390X012, Valve Plug Maintenance CAUTION | yes |
| Equal dimension off the cage; crushed C-seal; retainer strikes | D100390X012, Remachining Metal Seats + Figure 11 | yes |

**Not sourced, so not written:** how deep a nick has to be before it is
"deep". The manual says deep nicks and stops; so does this.

**One claim of mine to check.** "The cage is what holds the plug on its
centre while you work it" is my reading of why the procedure specifies
assembling that far, not something the manual states. Cut it if you do
not want it.
