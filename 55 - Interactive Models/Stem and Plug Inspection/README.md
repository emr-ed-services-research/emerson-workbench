# Stem and Plug Inspection

A narrated microlearning on plug and stem inspection. Three lessons,
all of them running on one 3D model, with that model as an interactive
intro before any lesson starts. Two plugs: balanced and unbalanced. During a lesson **nothing in the
picture is clickable** and **nothing moves on its own** — the learner
picks a lesson from the rail, plays it, pauses it. Between lessons the
part is theirs to turn, and the buttons are live.

Class **14101**, Valve Trim and Body Maintenance. Standalone.

- **Open:** `stem-plug-inspection.html` — one self-contained file over
  `file://`. No server, no fetches.
- **Build:** `python pipeline/build.py` — runs every gate and writes the
  narration scripts. A build that fails a gate writes no page.
- **Check the whole folder:** `python ../check.py`

---

## What it is

Three lessons, 3:20, narrated over a model of an ED NPS 8 plug built
from the trim declarations in `../lib/partlib.py`.

| | | |
|---|---|---|
| 01 Identification | 9 segments | 1:20 |
| 02 The three surfaces | 12 segments | 1:12 |
| 03 Lapping and what interrupts it | 8 segments | 0:47 |

### One medium

It was built as two: photographs for lessons 1 and 2, the model for the
others. Franz, 2026-12-09, on that build — *"It is a complete mess. The
3d images we just made are stretched badly. The photo lessons could be
replaced by our new 3d, why not do that"* — then *"rebuild it as one
medium, all model."*

Every defect in that build came from the switching. The renderer sized
itself to `canvas.parentNode`, which on this page is the BODY, so it
drew at 1482x903 into a 607x792 box and dragged against the whole
document. The canvas was pinned to a rect that moved when the rail
opened. Plate placement applied to half the page.

So the photographs are **reference now, not content**: they are what the
geometry and the narration were checked against, and they stay in the
folder as inputs. The page no longer embeds them, which is most of why
it went from 1.4 MB to 0.8 MB.

### Interaction, and when there is any

Franz, 2026-12-09: *"I want lesson instruction 1st and foremost.
Interaction here can simply be a way to hold and see when the lesson is
not running."*

`playback.js` puts `lesson-playing` on the body whenever a lesson starts
and takes it off when one stops. `lesson.js` watches that one class and
nothing else: while it is set the model is driven by the choreography
and the pointer does nothing; when it is not, the part can be turned and
zoomed and the hint line says so.

### The chamfer, and two mistakes that hid each other

The seating chamfer was a hairline — 0.091 in of inward travel on a plug
8.09 in across, 1.1% of the diameter — so it did not read as a chamfer
at any zoom. Franz, 2026-12-09: *"The chamfer doesn't angle in as a
chamfer on any of the models."* Two separate errors, both mine:

**The angle did not come from the figure it cited.** `plugAngleDeg` was
20.0, annotated "measured off Figure 11 by fitting the drawn line,
dx/dy -0.361, 19.8 deg". That fit is not reproducible. Re-measured at
300 dpi, least squares down the solid lower seating line of drawing
A6781 in D100390X012: **dx/dy -0.6081, 31.3 degrees** from the axis over
113 points. The upper seating surface in the same figure is -0.5589,
29.2 degrees. Neither is near 20, so the old number did not come from
that document.

**The height was never mine to choose.** `chamferHIn` was an input,
0.25 in, written down as chosen because Figure 11 prints no dimension
for it. But the trace already gives the radius at each end of the cone,
and two radii plus an angle fix the height. The cone now runs between
the traced radii at the measured angle, and `chamferHIn` and
`contactYIn` are derived from it and written back for consumers:

Running it across the whole traced wall then made it 0.859 in tall,
which was too far the other way: *"The chamfer is too tall"*, and the
contact circle ended up 96% of the way out so the lap line sat at the
top of the seating face instead of across the middle of it. Both are
one error — the cone's SPAN is not sourced either.

What is sourced is the angle and the contact circle. Franz's
description fixes the rest: the contact lands on the MIDDLE of the
chamfer. So the cone straddles the contact, and only its height is a
drawing decision.

| | originally | too tall | now |
|---|---|---|---|
| angle from axis | 20.0° (unsourced) | 31.3° | **31.3°** (measured) |
| height | 0.25 in | 0.859 in | **0.40 in** (declared) |
| radial run | 0.091 in | 0.522 in | **0.243 in** |
| contact along the chamfer | middle | 96% out | **middle** |

The plug's outer radius follows from the cone, 4.122 against the
trace's 4.022. That is the only resolution available: a cone that
straddles a contact at r 4.000 cannot also stop at 4.022, because that
leaves 0.044 in of chamfer in total.

The general lesson is worth keeping: adding a chosen number on top of
sourced ones does not fill a gap, it overrides them.

### What the 2026-12-09 review changed

| | |
|---|---|
| the radius plug | **gone**, and lesson 2 with it — it existed only to compare the two seating forms |
| highlight colour | #48628a to **#5b9cff** — the old blue sat at about the brightness of the steel around it |
| the seal highlight | was two points of the groove floor, now the **whole C**: top face, floor, bottom face |
| groove resolution | 8 points to **44** — the scratches were blocky |
| the scratch paint | followed a bounding box per scratch, now **one band per segment**, so it bends with the channel |
| the gouge | was pulled into the skirt above the cone, now **confined to the chamfer** |
| the jets | fourteen red spheres, **removed** |
| the finish toggle | **removed** — always stainless |
| the pin | ran through the plug and stood proud on both faces; now **one side, ending in the metal** |
| the seat ring | had **no bottom face** — see below |
| the view | was the middle third of the page; now spans inset to rail |
| the camera | **one view, fixed** — see below |
| overlay offsets | highlight, marks and lap band were pushed 0.03 in OUTWARD; now `polygonOffset` only |
| the pin | ended 0.004 in inside the waist, so it came back as a clipped arc; now stands proud by its own sagitta |
| the C-seal | **new** — a part in the groove, so it can be faded to show the surface under it |

### The seat ring had no bottom

`revolve` builds strips between CONSECUTIVE profile points and never
joins the last back to the first. The seat's section ran bore, cone,
top, outer wall and stopped at the bottom outer corner — so the whole
bottom annulus was missing and you could see up inside it. Franz,
2026-12-09: *"The last one I saw had no bottom and I could see through
into it from the bottom."* The section now closes. The plug never
showed this because both its ends sit on the axis, where the closing
strip is degenerate anyway.

The seat is still hidden (`SHOW_SEAT`), but it is correct when it
comes back.

### Nothing moves on its own

Franz, 2026-12-09: *"I think I want you to not handle the animation and
zoom levels out of the gates. I want just the image changing during the
narrative, then I will give the animation direction when the bones are
solid everywhere else."*

So every self-starting motion is gone, not slowed. The camera used to
ease toward each beat on a lerp, the view drifted on a spin, the lap
band grew over 2.5 s and the jets flowed. A beat is now a **still
image** and changing beat is a **cut**. Dragging still moves the camera,
because that is the learner moving it, not the page.

### The seat is out

Franz, 2026-12-09: *"The seat is really not helpful until I say so."*
`D.seat` is still built and the geometry is untouched; `SHOW_SEAT` in
`../lib/plugview.js` is the one flag that brings it back.

### The intro is the proof's own buttons

*"Can you make the 3d model we had before moving it to the micro
template the interactive intro, just not include all the extraneous text
that was below the model."* So the two button rows from
`plug-3d.html` — plug type, then surface — wired to the same
`plugview.js` the lessons drive, **not** a second copy of it. Its
`.decl` block, "What is sourced, and what is not", is the text that was
below the model; the declaration itself lives on in
`partlib.seat_declaration()`. Spin is gone because nothing spins; the
radius tip is new because the proof predates it. The buttons are live
only when no lesson is running.

### One camera

Each beat used to carry its own yaw, pitch, distance and look-at, so
stepping between them jumped the view. Franz, 2026-12-09: *"The zoom
view should not change for each button, it is abrupt and dizzying.
Just keep the same view and we can zoom in if needed."*

The camera is now set once, at `HOME` in `../lib/plugview.js`, and
after that only the learner moves it. Dragging and scrolling survive a
change of beat, which is the point: pick a view, then step through the
surfaces without losing it. `HOME`'s yaw faces the +X axis, where the
gouge and the screwdriver scratches are cut, so the beats that used to
swing the camera to the defect no longer need to.

### An overlay is lifted with depth bias, not by moving it

The highlight, the damage paint and the lap band are all drawn on top
of a surface they share, and all three materials already carry
`polygonOffset` — which biases DEPTH and leaves the geometry alone.
They were ALSO being pushed 0.030 in outward in radius, which is the
one direction that changes the part's silhouette. The seal groove's
top and bottom faces run right out to the plug's outer diameter, so
the highlight stood proud of it: *"The seal ring's top and bottom
surfaces extrude past the edge of the plug."* The radial offsets are
gone.

### Framing is solved, not authored

A beat states a camera and a distance. The distance it needs depends on
the viewport, because a perspective camera's field of view is VERTICAL:
vertical coverage does not change with the aspect ratio but horizontal
coverage is that times the aspect. The beats were authored against the
landscape proof; the Drafting Sheet's figure is portrait, 607x792, and
the plug is 8.09 in across against 9.17 in tall — so width runs out
first.

That used to be one blanket factor, `dist * 1.45 / aspect`, which
multiplied **every** beat by 1.89 on the sheet and pushed the close-ups
so far back they framed the whole part. One factor cannot be right for a
whole-part beat and a close-up at once, because they do not have the
same subject. `extentOf()` in `../lib/plugview.js` gives each beat its
own half-extents, read off the profile it is about, and the distance is
solved from those; the authored distance stays as the floor.

### It runs on the 657's engine, not beside it

`lib/sheet/playback.js` is the 657's narration core, already extracted:
SECTIONS, TIMING, CHOREO, and a five-function seam —
`reset` / `focus` / `hl` / `setInput` / `update`. This page supplies that
seam in `pipeline/lesson.js` and nothing else. It does not reimplement
playback.

That needed one library change, and it is opt-in. `scaffold.py` used to
emit no-op stubs for `playSection`, `stopPlayback`, `pbPauseToggle` and
`playAllToggle`, which collide with the real engine — `let playAllMode`
twice is a SyntaxError, not a shadow. A page now declares
`"playback": True` and gets the engine, its four extra elements
(`#pb-audio`, `#cap`, `#pb-status`, `#lessonTransition`) and its six
extra bindings instead of the stubs. `contract.py` lists all of them and
`rendercheck.py` fails without them.

`#lessonTransition` is the one worth naming: the 657 later replaced its
own, but the extracted engine still reads it and calls `.querySelector`
on the result, so Play All throws on a page that leaves it out.

### Timing is derived, never authored

Every segment's duration is its own word count at **145 words per
minute**, the rate Packing's rail times were derived at. Rewrite a line
and it re-times itself, and so do the rail and the cover. The narration
scripts in `synthesia/` are *written by the build* from the same lists
the page is built from, so there is no second copy to drift — editing
one by hand does nothing.

### No audio yet

Rendering spends Synthesia credits and needs Franz's written approval.
Until then the page drives the real engine from a silent clock of the
same duration and shows the spoken line as a caption, so the pacing is
reviewable now. `makeSilentClock` in `lesson.js` says exactly what to
delete when the tracks land.

---

## What was cut from lesson 2, and why

The draft turned on *"a radius tip is re-machined, not field lapped."*
ET IM D100398X012 Table 2 note 2 — the cited source — gives the Class V
**configuration** (spring-loaded seal ring, radiused-seat plug,
wide-bevel seat ring) and says nothing about repair. Neither held manual
says a radius plug must not be lapped. Quote or cut. A gate in
`build.py` refuses the claim if it returns.

What replaced it is what the note does carry: those three parts are
specified as a set, which is the real reason to identify the seating
form first.

---

## The gates

| | What it checks |
|---|---|
| the cut claim | the radius-plug repair claim cannot come back |
| CHOREO vs TIMING | one choreography entry per narration segment, generated in the same pass |
| `lib/sheet/sync.py` | the page carries the Drafting Sheet byte-identical, `playback.js` included |
| `lib/sheet/rendercheck.py` | it renders — contract elements present, console clean, no unstyled SVG class |

---

## Contents

| Path | What it is |
|---|---|
| `stem-plug-inspection.html` | the built page — the deliverable |
| `plug-3d.html` | the standalone 3D proof. Off the sheet by declaration. **Carries its own copy of the model code** — see Known gaps |
| `*.png` | Franz's six photographs. Reference the work was checked against; the page no longer embeds them |
| `REVIEW — outline, storyboard, narration.md` | what was built, the image map, the open decisions |
| `PROPOSAL — lesson 3.md` | lesson 3, from sourced images the vault already holds |
| `Lesson Plan.md` | the competency and the teaching argument |
| `pipeline/` | build, the playback seam, this lesson's CSS |
| `synthesia/` | narration scripts, **generated by the build** |

Never hand-edit `stem-plug-inspection.html` or the scripts. Edit
`pipeline/build.py` and rebuild.

---

## Known gaps

1. **No audio and no presenter.** His custom avatar is not reachable
   through the Synthesia v2 API; see `../lib/synthesia-avatars.json`.
2. **`plug-3d.html` carries a second copy of the model code.** The proof
   was written before `../lib/plugview.js` was extracted and still has
   its own `revolve`, `scratchSet` and camera. The micro uses the
   library; the proof has drifted from it and will keep drifting. It
   should be migrated onto `plugview.js` or retired.
3. **The radius tip is a 0.019 in crown** on a 4 in radius — subtle at
   any framing that shows the whole part, and lesson 2 asks the learner
   to tell the two apart. Worth re-checking now the chamfer is six times
   larger: the crown is defined against the chamfer's endpoints, so it
   has moved with it and has not been re-measured.
4. **The contact circle sits near the top of the chamfer, not its
   middle.** Franz's description was *"the middle of the chamfer on the
   plug ends up making contact with the inner diameter of the seat"*.
   With the cone now running r 3.50 to 4.022 and the port radius at
   4.000, contact lands at 96% of the way out. Either the port radius
   is not the contact circle for this plug, or the cone does not run
   the full span the trace implies. Not resolved; flagged.
4. **Figure 11 has no crop.** The machining coupling is the strongest
   idea available for lesson 3 and the library has no picture of it. The
   proposal names the three options.
5. **The traced-geometry work is kept, not lost.** The previous build's
   trim trace lives on in `../lib/parts/ed-nps8-trim.json` and
   `partlib.archetype_section()`, which Packing uses.
