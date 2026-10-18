---
title: PATH — segmentation without painting
type: plan
tags:
  - microlearning
  - fcv
  - automation-lab
  - pipeline
updated: 2026-10-17
status: Scorer built and verified. Leader removal MEASURED as unhelpful. Next candidate is hatch-orientation.
---

# PATH — segmentation without painting

**Franz's requirement, 2026-10-17:** *"I do not want to have to paint… You
need to find a path, because I can do it easily by eye. That means you need
to be able to do that too."*

**Where this actually stands: the leader-removal step still does not work,
and an earlier version of this note said it did.** That claim was made from
one rendering of one figure, looked at once. Checking it properly on a
second document inverted the result. The correction is the content of this
note, because the reason it went wrong is the reason the whole approach has
been stuck since September.

---

## What was tried, and how each one failed

All three attempts are the same shape: find the leader lines, delete them,
keep everything else. `lab/trials/deleader.py` and
`lab/trials/deleader-anchored.py`.

**1. Thickness.** What `preprocess.py` tried in 2025 and abandoned. Its own
comment says why: *"leaders are only ~1px thinner than part boundaries at
this scale, so thickness-based removal kills boundaries too."* True.

**2. Straightness.** The idea that replaced it: a leader is not a thin
boundary, it is a *different shape* — dead straight, running a large
fraction of the page. Find straight runs with Hough, use thickness only to
**protect** thick boundaries the corridor crosses.

On the 667 Figure 6 at `mono-900` this looked right: 89 segments, 14.3% of
ink removed, the leader fan gone. **On the 657's page 24 it did the exact
opposite — it removed the yoke walls and left the leaders.** Same code,
similar headline numbers (14.6%, 60 segments), completely inverted
behaviour. The percentage hid it.

The cause is precise and was already sitting in the measured stroke table
in the rasterize trial. `THIN_MAX` was a constant 6 px:

| | p25 | p50 | p75 | p90 |
|---|---|---|---|---|
| 667 page, 900 DPI (7650×9900) | 2.0 | 4.0 | **8.0** | 12.4 |
| 657 page, 600 DPI (5100×6600) | 2.0 | 4.0 | **5.6** | 8.0 |

At 900 DPI, 6 px sits between p50 and p75 and selects leaders. At 600 DPI
p75 **is** 5.6 — so the same constant selects part boundaries. Every
threshold in that script is in absolute pixels and none of them scale.

**3. Straightness, with thresholds derived from the image.** Setting
`thin_max` to the midpoint of p50 and p75 per image, and scaling the
corridor and heal radii with it. This fixed the inversion — the 657's
leaders now go — but it then removes the yoke walls **and** the lower
casing outline as well. 19.2% of ink gone.

**4. Straightness anchored to callout bubbles.** A leader has a property
neither length nor thickness captures: it ends in a numbered circle. Bubbles
are findable as enclosed, round, disc-filled holes in the ink — 78 on the
657 page, 82 on the 667. Keeping only segments with an endpoint near one cut
over-removal from 19.2% to 8.9%. **The yoke walls and lower casing still
go.** Better, not fixed.

## The finding

**On a Fisher actuator cutaway, a leader line and a yoke wall are the same
object to every feature tried: both are long, both are straight, both are
thin, and anchoring to callouts does not separate them either.** That is why
this has been stuck. It is not a tuning problem.

What a human uses instead is that the yoke wall *bounds a part* — it has
hatching on one side, it closes a contour, it belongs to a shape — while a
leader bounds nothing and touches the drawing at exactly one end. That is a
statement about region topology, not about strokes, and none of the four
attempts used it.

## Why this failed to be caught sooner, and the fix for that

It was eyeballed. A single render, looked at once, called clean. The second
document inverted it and the headline metric did not move. **There is a
verified correct answer available and it was not being used:** Franz's
painted `s0_crop_painted.png` is a hand-made segmentation of exactly this
kind of figure.

So the next attempt should be **scored against the painting before anything
is claimed about it** — per-part IoU on the 657, one number per part and one
overall. That turns this from eyeballing into a measurement, and it would
have failed attempt 2 in seconds instead of after a writeup.

## Scored, 2026-10-17 — and it changes the plan

The scorer is built and verified (`lab/trials/score.py`, see
`TRIAL — scoring segmentation against the painting.md`). The first thing it
was pointed at was the assumption this whole note rests on, and **leader
removal does not help: 0.139 without it, 0.110 with it.** The crop box
already excludes the callout columns, so inside the painted frame a leader
is a clipped stub; removing leaders page-wide costs real boundary and buys
nothing. Items 1-4 above were the wrong problem.

The measured ceiling of the enclosed-white-region approach is 0.152 against
a do-nothing floor of 0.117, and the overlay shows why: the misses are the
**hatched** areas. A part in a sectioned view is not an enclosed white
region, it is a hatched one, so the primitive misses the main castings.

Next candidate is hatch orientation — section lining is notation, with
adjacent parts drawn at differing angles exactly so a reader can separate
them. Same harness, same painting, a number either way.

## Superseded — the original next steps

## Next, concretely

1. **Build the scorer first, not the method.** Load the painted masks, run a
   candidate segmentation on the same page, report per-part IoU. No
   parameter is adopted on the strength of a render again.
2. Then attack it as a region problem rather than a stroke problem — close
   the drawing into regions, keep regions with hatching or enclosure, and
   treat anything that bounds nothing as a leader.
3. Only once the 657 scores well, run the 667 and put a tinted overlay in
   front of Franz for "appears to have worked".

## Unchanged

`preprocess.py` and the 657's committed masks are untouched, and nothing
here is adopted into any pipeline. The calibration reads the painting; it
never replaces it.
