---
title: TRIAL — scored against Franz's own erase
type: log
tags:
  - microlearning
  - fcv
  - automation-lab
  - pipeline
updated: 2026-10-17
status: Real ground truth for leader removal at last. F1 0.708 -> 0.771 from one diagnosis it made possible.
---

# TRIAL — scored against Franz's own erase

Franz erased the 667 Figure 6 by hand in the Figure Painter: **797 actions,
21.3 minutes**, saved with the session log. That file is **ground truth for
leader removal** — not an approximation of the answer, the answer.

Every leader-removal attempt before this was judged by looking at renders,
which is how a version that removed the yoke walls got called working.

## What the log says about the method

| brush | actions | |
|---|---|---|
| 140 px | 39 | broad sweeps through open margin |
| 8 px | 88 | |
| 6 px | 374 | the working size |
| 4 px | 138 | |
| 3 px | 93 | |
| 1 px | 31 | up against structure |

460 clicks, 229 freehand drags, 106 shift-lines. **Largest brush first in
open space, then step down approaching the drawing** — exactly as
described, and now measurable.

**He erased 22.8% of the ink and added 0 pixels.** The "never add back"
rule holds exactly, which is worth knowing because it means any ink in his
result is ink from the source.

## Scores

Precision = of what the algorithm erased, how much he also erased (did it
cut structure?). Recall = of what he erased, how much it got.

| | precision | recall | F1 |
|---|---|---|---|
| `leaders.py` callout-anchored | 0.772 | 0.566 | 0.653 |
| `seek.py` directional crossing | 0.642 | 0.789 | 0.708 |
| union of the two | 0.609 | 0.837 | 0.705 |
| intersection | 0.882 | 0.518 | 0.653 |
| **`orient.py` = seek + orientation guard** | **0.778** | **0.764** | **0.771** |
| `leaders.py` + orientation guard | 0.840 | 0.564 | 0.668 |
| union of the two guarded methods | 0.723 | 0.813 | 0.766 |
| intersection of the two guarded | **0.944** | 0.515 | 0.666 |

**The guard helps both, but not in the same way.** On `seek.py` it fixes
the thing that was broken: precision 0.642 -> 0.778, recall unchanged. On
`leaders.py` it pushes precision to **0.840**, the highest of anything
tried -- but that method was never precision-limited. Its recall sits at
0.56 and will not move: lengthening the walk from 1.15x the detected
segment to 4x changes it by 0.007, so the ceiling is the callout anchoring
itself, which follows only the segments that attach to a callout and never
sees the rest.

The intersection of the two is worth keeping in mind at **precision
0.944** -- nearly nothing it removes is structure. That is the pass to
reach for when damage matters more than completeness.

## The diagnosis the ground truth made possible

The error map split the failures in two, and they were different problems:

- **Missed leaders** — the outer fan, thin and numerous.
- **Cut structure** — and it was *concentrated*: casing hatching, the
  spring outline, the stem threads.

That concentration named the fault. The crossing test asks "is there ink
perpendicular to the leader?", which is right for a crossing and wrong for
anything running ALONGSIDE. Section hatching is a field of thin parallel
lines, so where a leader lies along the hatch angle the test sees a lone
thin stroke and erases the hatching.

**The fix: erase only where the ink's own local orientation agrees with
the leader being followed** (structure tensor, per leader). Precision
0.642 -> 0.778 with recall essentially unchanged.

One thing that had to be measured to be believed: pooling the orientation
test over all detected lines **changes nothing at all**, because with a
hundred leaders at varied angles every orientation is within tolerance of
something. It has to be per leader.

## The gap in the upper casing — it was him, and it is the hard case

Franz noticed a missing portion of the upper diaphragm casing's outer
perimeter and asked whether he had done it. He had: he erased 22,211 px
and added none, so anything missing is something he removed.

**It happened where a leader runs nearly TANGENT to the contour.** His own
rule does not cover that one — a tangent leader never crosses the contour,
it lies along it, so "never delete at an intersection" has no intersection
to protect. The algorithm fails in the same place for the same reason, and
the orientation guard helps precisely because a tangent leader and the
contour it hugs have *almost* the same direction, which is why the
tolerance wants to be tight (18 degrees scored best).

Hence the **Restore ink** tool now in the painter: a black brush, with the
same shift-line behaviour, for putting a line back. There was no way to do
that before — the palette is parts, and none of them is linework.

## Housekeeping

The saved file is `55 - Interactive Models/Fisher 667 Working Model/ground-truth/s0_crop_painted.png` —
the painter's default save name, which collides with the 657's committed
ground truth at
`55 - Interactive Models/Fisher 657 Working Model/ground-truth/s0_crop_painted.png`.
Different figure, same filename. **Worth renaming to something like
`ground-truth/s0_crop_cleaned.png` before it gets copied somewhere it would
overwrite the 657's.**

## Next

- Score `leaders.py` with the orientation guard too; it has the better
  precision to start from.
- The missed-leader half is untouched — recall sits at 0.764 and the error
  map shows the misses are the thin outer fan.
- Franz's one paint action is not enough to test the painting half. The
  fills, when they come, are labelled points and go straight to SAM as
  prompts.
