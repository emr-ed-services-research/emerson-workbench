---
title: TRIAL — 667 through the segmentation
type: log
tags:
  - microlearning
  - fcv
  - automation-lab
  - pipeline
updated: 2026-10-17
status: Ran end to end. NOT SCORED — no painting exists for the 667. Same structural failure as the 657.
---

# TRIAL — 667 through the segmentation

Fisher 667 IOM `D100310X012` p.27, Figure 6, drawing `50A8379-C`.
Artifacts in `lab/trials/out/f667/`.

## It ran end to end

| stage | result |
|---|---|
| native extraction | 1678×1884 at 300 ppi, **stored rotated 180°**, match 0.9104 |
| body crop | (295, 50)–(1310, 1875) → 1015×1825, ink 5.26% |
| segmentation | `close1-grow7`, the 657's best native settings → **65 regions** |

The 657's body is 740×1125 at 5.32% ink and gives 25 regions. The 667's
body is 2.2× the area and gives 2.6× the regions, so it is somewhat more
fragmented per unit area, not wildly so.

### The crop was read off the drawing, not computed

Three automatic attempts failed: callout-bubble columns (the detector also
finds bolt holes and other round voids, so the left and right columns
overlapped and produced a negative-width box), column ink density (caught
only the dense central stem — 304 px wide), and local density over an 81 px
window (no threshold separated the body from the leader fan).

What worked was rendering the figure with a labelled coordinate grid
(`out/f667/grid.png`), reading the box off it, and verifying by cropping
and looking: the callout columns sit at x≈235 and x≈1350, the casing dome
spans x≈270–1300, the figure spans y≈55–1870.

Worth being plain about: this is the one step still done by eye, and it is
a cheap one — four numbers per figure, not a painted mask. It should still
be automated, and the bubble-column approach is the right idea with a
better bubble filter (callouts are a tight size mode arranged in columns;
the current filter accepts any disc-like void).

## NOT SCORED, and that is the real limit

**There is no painted ground truth for the 667.** `score.py` can only judge
the 657. So everything below is what the segmentation *looks like*, which
is exactly the kind of judgement this lab built the scorer to stop
trusting.

The scorer measures the method on the 657 and the method then transfers;
it cannot tell you the 667 came out right. Nothing about the 667 should be
called verified until either the 667 is painted, or the method scores well
enough on the 657 that transfer is a reasonable bet. It does not yet —
0.236 against a 0.117 floor.

## What the regions actually are

`out/f667/segmentation.png`. The same structural failure as the 657,
visible more clearly:

**The dome is sliced into pie wedges** — regions 1, 2, 3, 4, 5, 9, 10 are
all one chamber, the upper casing's pressure space, cut apart by **leader
lines crossing it**. The yoke interior goes the same way (43, 46, 47, 50,
51, 52), and the spring arrives as individual coil bands (21, 25, 29, 30,
33).

So the regions are *chambers and voids*, not castings — the enclosed-white
primitive again. The upper and lower diaphragm casings, which are hatched
walls, are not regions at all.

### Leader removal: now falsified three ways

The wedges make leader removal look obviously right, and it is measurably
wrong. Tested against the painting on the 657:

| | strict |
|---|---|
| native, no leader removal | **0.236** |
| border-anchored, minfrac 0.25 | 0.157 |
| border-anchored, minfrac 0.18 | 0.127 |
| border-anchored, minfrac 0.12 | 0.108 |

Monotonically worse the more it removes. The border-anchor idea was the
best-motivated yet — inside a body crop a leader *enters from outside*
while a part boundary is interior — and it still loses, because the long
straight runs touching the border include the yoke walls and casing edges.

Earlier methods (plain Hough, callout-anchored) also lost. **Three
independent discriminators, all worse.** Removing leaders keeps costing
more boundary than it recovers, and at native resolution there is no
thickness left to tell the two apart — every line is one pixel.

## The parts key, sourced

From the 667 IOM's own key (pp. 25–26), so the names are not invented:

| key | part | key | part |
|---|---|---|---|
| 1 | Upper Diaphragm Casing | 39 | Nameplate |
| 2 | Travel Stop Spacer | 40 | Screw, Drive |
| 3 | Diaphragm | 64 | Lower Diaphragm Casing |
| 4 | Upper Diaphragm Plate | 69 | Nut, Hex, Jam |
| 7 | Bushing, Seal | 71 | Lower Diaphragm Plate |
| 8, 9 | O-Ring | 72 | Ring, Snap |
| 12, 13, 30 | Cap Screw | 73 | Yoke |
| 14, 75 | Hex Nut | 74 | Spring Adjuster |
| 17 | Vent Assembly | 77 | Stop, Travel |
| 18 | Spring | 144 | Actuator Stem |
| 19 | Seat, Lower Spring | 237, 239 | lubricants (not parts) |
| 31 | Stem Connector Assembly | | |
| 32 | Travel Indicator Scale | | |
| 34 | Disk, Travel Indicator | | |

Note what this list says about the target: the 667 names **31 numbered
keys** on this figure against the 657 model's 15 painted parts, and several
(O-rings, snap ring, seal bushing) are smaller than the current 1500 px
minimum region. A segmentation good enough for this figure has to resolve
more and finer parts than the 657 ever demanded.

## Next

Not more leader work. The enclosed-white primitive is the thing that is
wrong, on both figures, and it is measurable only on the 657. Either
find a primitive that captures hatched castings, or accept that the 667
needs painting and make painting cheaper instead of trying to remove it.
