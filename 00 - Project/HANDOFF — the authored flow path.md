---
title: HANDOFF — the authored flow path
type: handoff
tags:
  - project
  - handoff
  - process-core
updated: 2026-10-15
status: Phase 1 accepted. Phase 2 reverted by Franz. Next step is the BRANCH on the centreline.
---

# HANDOFF — the authored flow path

**Written 2026-10-15 at Franz's request, at a login change.** Everything below
is uncommitted on `ed-archetype-swap-wip`.

Read `CLAUDE.md`, then `00 - Project/Working Agreements.md`, then this.

> The previous handoff in this folder —
> `BROKEN — Pro Cutaway panel 5 (the run through a valve).md` — **is now
> stale in two ways.** It says "nothing from this session is committed" when
> everything it describes is in `7ca98d7`, and the defect it could not itemise
> is fixed (see §1). Do not work from it; it is kept as history.

---

## 0. Where this stands in one paragraph

Pro Cutaway panel 5 was broken and nobody knew why. The cause was a single
sign. That is fixed, and so are four other real defects found on the way.
Franz then redirected the work: rather than the model deciding where a
streamline runs, **he draws the centreline by hand** against the real cavity,
and the model supplies the areas. An editor was built for that, he drew a
path, and **phase 1 — the fluid follows his drawn line — passed and was
accepted.** Phase 2 (pushing the band out to the casting wall) was attempted,
**rejected, and reverted.** He wants the BRANCH done on the centreline first,
and says he has a better method for the push-out.

---

## 1. What was wrong with panel 5, and what fixed it

**The casting was drawn the right way up and the water through it upside
down.** `procutaway.plan()` mapped geometry's y as if a canvas's y, while
`planValve()` converted it. Measured on an EWT at half travel: **94.5 px
apart at the worst station, a full line bore.**

It could not be seen while a panel drew only ONE plan — flip every y on a
drawing of an elbow and it is still a drawing of an elbow. It becomes visible
the moment a `plan()` and a `planValve()` share a canvas, which is what a line
with a valve on it is.

It passed 1086 checks because **nothing anywhere asserted an orientation.**
There are now three checks that do, and they were proved to bite by
reintroducing the fault.

---

## 2. Everything that changed, by layer

### `src/geometry.js`

- **`branchPathAt(travel)`** — the second way through the cage. The main
  route's trim stations reflected across the stem axis, which is legitimate
  for a cage and nowhere else because a cage is rotationally symmetric. The
  reflection is **checked, not assumed**: the reflected window must land
  inside a window `cage.windows` actually reports, and it throws if not. The
  span stops at the cage face and the port — the body dishes are NOT
  symmetric and are never reflected. The circumferential run is returned as a
  **length** (π·cageR), not a course, because a section cannot show it.
- **The body is bored to the line at its faces.** This was named in the source
  as "the fuller fix" and deliberately deferred; Franz chose it on 2026-10-15.
  Before: the body came from the trace scaled by face-to-face alone, so the
  same casting drew the same opening whatever line it was told, and the pipe
  met it **0.75 in too tall and 0.225 in off-axis at both flanges**. Now the
  passage wall is moved to the sourced line bore near the face, held at full
  for a short run in, then faded out **inside the metal** so the flange OD and
  the overall extent are exactly as traced. `faces.agrees` is now true in both
  flow directions.
- **Face reporting is flow-agnostic.** It asked the chamber traced as "left"
  for the left face; `place()` mirrors x for flow-up, so a flow-up valve
  reported `faces: null, null` — which read as "no opinion" when the truth was
  "asked the wrong chamber". Pre-existing; fixed because it was in the way.

### `skins/procutaway.js`

- **`plan()` converts y** (§1), and carries `hUp`/`hDn` per sample so a band
  can be wider on one side than the other.
- **`draw()` spans by that measurement** — wall, markers, streaks, envelope,
  feature leaders. With no measurement supplied the half-width IS the bore, so
  every existing consumer is unchanged.
- **Markers carry which side of the cage they are on**, and the stepper spends
  the circumferential distance as **time**, holding the marker hidden for as
  long as the real distance takes at the speed it was going. Hidden for no
  time, a marker vanishes at one cage wall and reappears at the other in the
  same frame, which reads as a dropped marker rather than a journey.
- **The fluid clip includes the branch.** This one is worth remembering: the
  branch worked in isolation — 350 markers, 3195 samples in the far window —
  while the panel showed **zero**, because `draw` clips the fluid to the main
  route's envelope and the branch sits outside it. Everything upstream
  correct, one drawing-stage assumption silently discarding it.

### `src/plant.js`

- **`route({cavity})`** — the drawn half-width measured against the real
  cavity, capped by the equivalent half-bore, smoothed narrow-only. Spanning
  by the bore put **14.7%** of markers in metal; measured against the cavity,
  **0.8%**.
- **`route({branch})`** — composes geometry's branch onto the same route
  between the two stations geometry named. One path, one field, one
  population; a branch marker shares the arc length and differs only in where
  it is drawn.
- **`authored({stations, areasFrom})`** — *the new direction*. A centreline
  somebody drew, carrying the model's areas. §3.

### `lab/`

| file | what |
|---|---|
| `render-pathedit.js` → `lab/pathedit/` | **the flow path editor.** Draws `plant.wetted` as one domain with an inch grid, and lets the path be dragged on top of it. Two layers (in-section / behind-the-casting). Autosaves to `localStorage`; loads JSON **or the station table pasted straight from its own side panel** |
| `render-authored.js` → `lab/authored/` | **phase 1 view.** One thread of markers on the drawn line, with the gates printed live |
| `paths/ewt-nps10x8-authored.json` | **Franz's hand-drawn path.** 30 main stations, 17 branch. This is the expensive artefact here — the geometry can be rebuilt, this cannot |
| `render-cutaway.js` | panel 5 wired to the cavity measurement and the branch |

---

## 3. The model Franz is working to — read this before building anything

His words, 2026-10-15, and they changed the design:

> "These are centerlines for flow. Around the lines are secondary, tertiary,
> flow paths that parallelize, while tightening or narrowing to the inner
> geometry of the piping and valve... So when it comes to the branching the
> flows aren't really different, they are still 1 flow, those centerlines are
> just starting points to push out from."

What that means, and why it is better than what was built:

- **The centreline is a skeleton, not the flow.** At every station you push
  out from it to the cavity wall; that fill is the water. The profile rides on
  the fill.
- **The branch was never a second flow.** It is one flow whose cross-section,
  over part of its length, is in two disconnected pieces — near slot and far
  slot either side of the cage. The second centreline is a second *seed*.
- **Therefore the divergence point does not need special handling.** His
  branch leaves the main line 10.9 in upstream of the inlet flange, out in the
  pipe. That looked like it needed `plant`'s branch model widened. It does
  not: out there the pipe is one connected bore, so both centrelines are in
  the same water and describe the same thing. Less machinery, not more.
- **The share stops being an input.** `route({branch})` is currently *told*
  `share: 0.5`. Under this model it falls out of the relative area of the
  lobes. Nobody declares it.
- **A lobe out of the section keeps its push-out** (his decision), is not
  drawn, and its length is spent as time.

The hard part, stated so it is not rediscovered: a station currently carries
**one** bore. This model needs a station to carry a **set of lobes**, each
with its own extent and share of the area. Everything that reads a scalar bore
— the field, the stepper, the draw — has to learn about lobes, and markers
have to hand over where lobes merge at the port and divide at the cage. That
is the flow-path contract, not a tweak above it.

---

## 4. The phased plan, and where it stopped

Franz asked for this phased with visible milestones and will not let a phase
start before the one before it is accepted.

| phase | what | state |
|---|---|---|
| 0 | the drawn path carries the model's areas | **done** |
| 1 | the fluid follows the drawn centreline | **ACCEPTED** |
| 1b | **the BRANCH on the centreline** | **NEXT — not started** |
| 2 | push out to the casting wall | **attempted, rejected, reverted** |
| 3 | lobes — a station carries a set, share from area | not started |
| 4 | occlusion — out of section, undrawn, length spent as time | not started |
| 5 | profile, then the final gate **at panel-5 scale** (9.3 px/in) | not started |

### Phase 1, as accepted

`plant.authored()` takes the drawn stations and hangs the model's areas on
them. The 13 stations that kept a model label map 1:1, **in order**, to the
model's 13; the 17 inserted ones interpolate between. The label order is
checked and refused by name if wrong — hand the areas out one station adrift
and the picture is wrong everywhere and symptomless.

The path is smoothed with a **centripetal Catmull-Rom** spline. Interpolating
on purpose: it passes through every station Franz placed, measured 0.0000 in.
Centripetal rather than uniform because the spacing is wildly uneven — ten
inches between stations in the pipe, under an inch across the trim — and
uniform overshoots and can loop on spacing like that, at exactly the corner
that matters.

Gates, all measured live on the page:

- marker sits on the drawn line — **0.000 px**
- centreline is in the water — **99.5 – 99.9%**, at travel 0/10/25/50/75/100
- curve passes through the drawn stations — **0.0000 in**

**The finding that mattered:** his path was drawn at 50% travel and the cavity
moves with travel, so a line that wandered out of the casting at another
opening would have poisoned everything built on it. It does not. The authored
path does **not** need to be travel-aware.

### Phase 2, and why it was reverted

Two of three gates passed — markers in metal 0.03–0.48% (against 4.2% spanned
by bore), band reaching the wall 90%. **The band folded at the port**: where
the curve bends tightly and the push-out is wide, the offset curve crosses
itself and markers inside it draw on the wrong side of the line. Capping by
the radius of curvature did not clear it, and the cause was not separated
between a too-coarse curvature estimate and a fold detector counting
normal-direction steps.

Franz: *"this attempt was very bad... I have a better method when we get
there."* **Do not rebuild phase 2 from this; wait for his method.**

---

## 5. One real defect was reverted with it — know it is there

Phase 2 found a genuine bug in `plant.wetted` and the revert put it back.

The pipe stub is butted to the body with a **0.001 in** overlap — enough for
two grid cells to share a corner, **not** enough for the shapes to merge. The
traced chamber does not present its full opening until about a third of an
inch inside the face, so the union has a real **gap at the flange**: a point
on the centreline a tenth of an inch inside the face is in neither shape.

Invisible to a grid solver, which blurs a gap that small into its own cell.
Fatal to anything that measures the cavity geometrically: the push-out
collapsed from 5 in to 0.75 in, pinching the band at the exact join
`plant.wetted` exists to remove.

**The fix is one line** — `const EPS` in `plant.wetted`, a real distance
rather than a thousandth, e.g. `Math.max(0.001, 0.012 * (E.x1 - E.x0))`. It is
honest rather than convenient: the body is bored to the line at its face now,
so the first third of an inch inside genuinely IS pipe bore. Reapply it when
the push-out work resumes. Flange measured 4.84 / 5.19 with it, 3.70 / 0.75
without.

---

## 6. How to work with Franz on this

Beyond `Working Agreements.md`, from this session specifically:

- **He reviews at the gate.** Do not start a phase before he has accepted the
  one before it. He will say so if he wants the phasing revised.
- **Numbers do not speak for the picture.** Phase 2's numeric gates passed and
  the picture was wrong. Look at it, and say plainly when it is bad rather
  than letting a green number stand in.
- **His path is the expensive artefact.** It was lost once, by a page reload
  during a rebuild — see §7. Capture it to `lab/paths/` before anything else.
- **He will tell you his model rather than his requirement.** §3 came out of
  asking "does that make any sense?" — the answer changed the architecture and
  removed work. Ask.

---

## 7. Mistakes made this session, so they are not repeated

- **A page reload destroyed hand-authored work.** The editor held the path in
  memory only. Autosave + load exist now; they did not then. Never reload a
  page somebody is authoring in without checking.
- **String-assembled page scripts ate escapes, three times.** The lab pages
  build their JS from arrays of string literals, so `\r\n`, `\"` and `\s`
  each lost a backslash. Two failure modes: the script fails to parse and the
  page comes up blank **with an empty error panel** (the try/catch that would
  report it is inside the block that did not parse); or — worse — the regex is
  still valid JavaScript and silently matches nothing. `render-pathedit.js`
  now has a **build-time gate** that parses the assembled script and checks
  critical literals survived; copy it into any new lab page.
- **A check was comparing unlike quantities.** `flowfield.test.js` compared
  Q/A — a **mean** — against `speedAt(x, 0)`, a **centreline** sample, and had
  been passing on 0.36% of headroom. The centreline sits 6.2% above Q/A on
  this valve while the mean sits at 1.9%. It now averages across the bore,
  which made it **stricter** (3% instead of 5%).
- **A fault was introduced and the suite caught it.** The body-bore fix first
  paired `chamberL` with the inlet face by name; `place()` mirrors x for
  flow-up, so that made the two flow directions different castings. The
  flow-up symmetry tests failed immediately.

### Pre-existing, found — CHASED AND FIXED 2026-10-16

> **This entry was wrong in its particulars and right in its instinct.**
> Superseded by `LOG — flow-field continuity across grid pitch.md`.

It said `flowfield.solveField2D` returns **zero flux** at cell sizes 0.40,
0.26, 0.20 and 0.14. **It does not.** Swept at 72 combinations — 12 pitches
× 6 travels × both flow directions, with `minGap` fixed, scaled and defaulted
— there is no zero-flux case and nothing throws. `minGap` turns out not to
affect the result at all.

**But a real defect was sitting next to it, and worse than the one described.**
Flow-**up** lost about half its flow at certain pitches — 94% departure from
continuity at 0.220, 0.180, 0.165, 0.140, 0.120 and 0.115 in, while
flow-down was right at every pitch tried. Cause: the outlet's boundary
condition probed half a cell inside the face while the reachability check
probed one and a half, so the valve passed "can the fluid get across?" and
then had no outlet to leave by. Fixed in `src/flowfield.js`; eleven new
checks in `test/flowfield.test.js` sweep pitch AND direction, proved to bite.

The instinct that mattered — "the suite happens to run at a cell size that
works" — was exactly right, and is why this was worth chasing.

---

## 8. Commands

```
cd "45 - Process Core"
node test.js                                      1144 checks, 18 layers
node lab/render-authored.js                       -> lab/authored/index.html   (phase 1 view)
node lab/render-pathedit.js                       -> lab/pathedit/index.html   (the editor)
node lab/render-cutaway.js                        -> lab/cutaway/index.html    (Pro Cutaway)
node vendor.js "../50 - Lunar Process Engineer"   after ANY src/ change

cd "50 - Lunar Process Engineer"
node build.js                                     90 checks, verifies the vendor lock
```

Serve `45 - Process Core/lab/` over HTTP — `file://` will not load these.
Any static server on the lab directory will do; the pages were checked on
`http://127.0.0.1:8099/`.

State at handoff: **1144 checks green**, LPE builds **90 green**, nothing
committed, branch `ed-archetype-swap-wip`.
