---
title: Stem and Plug Inspection — review document
type: review
status: SUPERSEDED 2026-12-09 by the all-model rebuild. Kept as the record of the two-media build and the review it got.
updated: 2026-12-08
---

# Stem and Plug Inspection — for review

> **Superseded, and kept deliberately.** This describes the two-media
> build — photographs for lessons 1 and 2, the model for the rest. That
> build was replaced on 2026-12-09 by four lessons all running on the
> model, on your instruction *"rebuild it as one medium, all model."*
> The image map and the narration review below are the record of what
> was decided and why; `README.md` describes what is actually built.

Built to your instruction of 2026-12-08: **narration spoken over your
images, no interaction but the navigation.** Lessons 1 and 2 are built.
Lesson 3 is a proposal, in its own file.

Open `stem-plug-inspection.html`, pick a lesson from the rail, press
play.

---

## What it is now

A narrated sequence on the 657's own playback engine. The learner
chooses a lesson, plays it, pauses it, and nothing in the picture is
clickable.

| | |
|---|---|
| Competency | `mnt.valve-body.assess-trim-reuse` |
| Bloom | **analyze** |
| Class | 14101 |
| Lesson 1 | Identification — 10 segments, **1:25** |
| Lesson 2 | Standard plug or radius plug — 7 segments, **0:58** |
| Run time | 2:24, every second derived from the words at 145 wpm |

### Your six photographs, and where each one lands

| image | lesson | when |
|---|---|---|
| `Unbalance Plug.png` | 1 | opens the lesson, holds through the "why" |
| `Unbalanced Plug Chamfer and Stem.png` | 1 | arrives 60% through "…between its chamfered tip and the seat", and again for the stem paragraph |
| `Balanced Plug.png` | 1 | on "A balanced plug has two leak paths" |
| `Balanced Plug Chamfer Seal and Stem.png` | 1 | arrives 70% through that line, as you say "seal ring and the cage" |
| `Standard Plug.png` | 2 | both plugs on screen together, this one lit |
| `Radius Plug.png` | 2 | same pair, this one lit |

**Lesson 2 holds both photographs side by side** and dims the one not
being spoken about. A learner asked to compare two things one at a time
is being asked to do it from memory, and the whole lesson is the
comparison.

**The picture follows the words, it does not jump ahead of them.** A
change normally lands at a sentence boundary. Twice it lands partway
through a line instead, because the line names the thing halfway
through — those are the two cues above. That is your rhythm rule, and
it is why this runs on `playback.js` rather than a timer.

---

## Three things to decide

### 1 · Lesson 2's narration is not the draft you left untouched

Your draft turned on two sentences I cannot source:

> It is re-machined, not field lapped.
> Lapping a radius tip destroys the geometry that made it Class five.

The source cited for both is ET IM D100398X012 Table 2 note 2. What
that note actually says, in full:

> Class V shutoff requires spring-loaded seal ring, radiused-seat plug,
> and wide-bevel seat ring (not available with 8-inch port,
> quick-opening cage). Not available with trims 4, 29, and 85.

It is a **configuration**, and says nothing about repair. No sentence in
either held manual says a radius tip must not be lapped. So the lesson
now turns on what the note does carry — **the three parts are specified
as a set** — which is a real reason to identify the seating form before
anything happens to it. The build fails if the cut claim returns.

**If you have a source for the repair rule, give it to me and it goes
straight back in.** It is a better line than what replaced it; it just
needs to be true.

### 2 · The two photographs are not at matched scale

`Standard Plug.png` renders about 4% larger and noticeably brighter than
`Radius Plug.png`. Side by side, "bigger" and "shinier" can read as
meaningful when they are only lighting and framing. Worth a matched pair
if you ever reshoot; not worth reshooting for.

### 3 · Two things in your lesson 1 I left alone and still flag

- *"meet its specified leakage classification"* — the chamfer is
  necessary but the class comes from the construction as a whole.
- I withdraw my earlier note about *"seal ring"*. I argued it was the
  ET's term and the ED calls it a C-seal. Your photograph shows a seal
  ring. Your word is right for your picture.

---

## Narration, as built

Also written out by the build into `synthesia/`, one file per lesson.
**Nothing rendered** — that spends credits. Those files are generated,
so editing them does nothing; the text lives in `pipeline/build.py`.

### welcome

> Welcome to Stem and Plug Inspection.
>
> In two short lessons you will see what comes out of a valve body when
> the trim is pulled, and how to tell one seating form from another.
>
> When you are ready, please click continue to the trim.

### lesson 01 — Identification

*Yours. Three corrections: "gauges" → **gouges** (3×), "An damaged" →
"A damaged", and one clause naming what the manual calls the two
surfaces.*

> During installation or while conducting routine maintenance, valve
> plug and stem inspection is required to ensure proper functioning of a
> sliding stem control valve.
>
> A damaged stem can cause damage to packing, and a damaged plug can
> cause damage to the seat and the interior of the valve body.
>
> An unbalanced plug has a single leak path, between its chamfered tip
> and the seat.
>
> A properly operating plug depends on its precisely machined chamfer to
> make contact with the seat and meet its specified leakage
> classification.
>
> Small gouges or damage can allow small jets of process to pass
> through, causing damage to the plug, the seat, and the interior of the
> valve body.
>
> A balanced plug has two leak paths: between the chamfered tip and the
> seat, and between its seal ring and the cage.
>
> The instruction manual names them the lower and the upper seating
> surface.
>
> In addition to the chamfered mating surface, the seal ring area
> requires additional inspection for gouges and damage.
>
> The valve stem must also be inspected for damage, especially the areas
> that pass through the packing.
>
> Even small gouges can tear PTFE or graphite packing, reducing the
> packing's seal and allowing process to escape from the interior of the
> valve body.

### lesson 02 — Standard plug or radius plug

> There are two seating forms on a metal seated plug, and you tell them
> apart by looking at the seat.
>
> A standard plug has a chamfered band. A flat machined face, which
> meets a matching seat ring.
>
> A radius plug has a rounded seating surface, and it meets a wide bevel
> seat ring on a narrow line.
>
> Those parts are specified as a set. Class five shutoff requires a
> spring loaded seal ring, a radiused seat plug, and a wide bevel seat
> ring, together.
>
> With metal seating and without that combination, the valve is Class
> four.
>
> So the seating form in front of you is not a detail of the plug. It
> tells you what the valve was built to shut off to, and which parts
> have to match it.
>
> Identify which one you are holding before anything else happens to it.

### outro

> That is Stem and Plug Inspection.
>
> You have seen the leak paths on both plug types, and the two seating
> forms a metal seated plug comes in.
>
> One thing to carry back to the shop. The plug, the seat ring and the
> seal ring are specified as a set. Identify what you are holding before
> anything else happens to it.
>
> Well done.

---

## No audio yet, and what the page does instead

Rendering narration spends Synthesia credits, which needs your written
approval. Until then the page drives the real engine from a **silent
clock** of the same duration and shows the line being spoken as a
caption in the corner. So the pacing is reviewable now — play a lesson
and the pictures change where they will change.

When the tracks land: set each lesson's `audioSrc`, delete the clock,
and the caption goes quiet. Nothing else changes.

---

## Sources

| Claim | Source | Read |
|---|---|---|
| The two leak paths are the lower and upper seating surfaces | ED IM D100390X012 Figure 10 + note 1 | yes |
| Class V requires spring-loaded seal ring, radiused-seat plug, wide-bevel seat ring | ET IM D100398X012 Table 2 note 2 | yes |
| Metal seating is Class IV standard, V optional | same, Table 2 | yes |
| Gouged stems tear packing; a nicked stem cannot seal | D100390X012, Replacing Packing | yes |
| The six photographs | supplied by Franz, 2026-12-08 | — |

**Cut, and a gate keeps it out:** any statement that a radius plug must
not be field-lapped.
