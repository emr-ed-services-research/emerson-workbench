# Air to Open or Close

A ≤8-minute microlearning on **fail-safe action**: the learner is given
a fail-safe requirement and has to build an assembly that meets it, then
decide where it gets mounted.

Class **13101 / 13102**, Control Valve Engineering. Standalone — not
part of the 657's lesson rail.

- **Open:** `air-to-open-or-close.html` — one self-contained file, opens
  from a plain folder or a link. No server.
- **Build:** `python pipeline/build.py`

---

## What it is

Two tasks, both judged.

**Task 1** hands down a requirement — on loss of instrument air this
loop must go closed — and asks for an assembly that delivers it. The
learner picks an actuator action and a body orientation, cuts the air,
and watches the spring drive the valve wherever that combination
actually puts it.

**Task 2** is the other half of the competency statement: where the
assembly gets mounted, and what each orientation costs.

It is a **selection** exercise, not a cutaway to operate. That is what
the competency asks for (`evaluate`: *"Select actuator type/fail-safe
action for a given service and orientation"*), and it is why this lesson
looks different from the 657's hands-on procedures while sharing its
shell exactly.

---

## What is real here

**The 2×2 is transcribed, not derived.** All four outcomes come off
`fail-mode-spring-schematics.png` — 14101 deck slide 89, status
archive-corroborated. The page computes its state from its own drawn
geometry, and `build.py` **refuses to write a page if that computation
disagrees with the source table**. The source is the authority; the
physics is what is being tested.

**The orientation consequences are the source's, sentence by sentence.**
`pss-topic-actuator-body-orientation`, Chapter 13 p. 13-3 — including
that bracing an actuator supports the structure but does *not*
counteract gravity on internal parts, and that ENVIRO-SEAL packing is
specifically recommended for any non-vertical install because its
bushings carry side load directly.

**The geometry is schematic, and the page says so.** It is drawn to the
source figure's own convention, because the source figure is itself a
schematic. The traced article lives in the 657 and 667 Working Models.

**No invented service scenarios.** The sources do not publish worked
"this service should fail this way" examples, so the page does not
invent any — the required fail state arrives as an input, which is how
it arrives in practice.

---

## The three gates

| | What it checks |
|---|---|
| `build.py` matrix | the page's own physics reproduces all four outcomes in `ch3-cmp-fail-mode-matrix` |
| `lib/sheet/sync.py` | the page is conformed to the Drafting Sheet — six regions, byte-identical |
| `lib/sheet/rendercheck.py` | the built page loads in headless Chrome with a clean console and an intact page contract |

All three run from `python pipeline/build.py`. A build that fails any of
them writes no page.

The sheet gate is wired in because it was **not** wired in for the 667,
and that is the whole reason the 667 drifted from the 657 and had to be
corrected by eye. See rule 3 in `../CLAUDE.md`.

---

## Contents

| Path | What it is |
|---|---|
| `air-to-open-or-close.html` | the built page — the deliverable |
| `Lesson Plan.md` | what it teaches, the matrix and its sourcing, and why this is not the PDTC/PDTO contrast |
| `pipeline/build.py` | the data, the gates, the write |
| `pipeline/body.html` | the two task panels and the schematic |
| `pipeline/lesson.js` | the physics and the interaction |
| `pipeline/lesson.css` | this lesson's own layer — tokens, chrome and cards come from the library |

Never hand-edit `air-to-open-or-close.html`. Edit the pipeline files and
re-run the build; the gates exist to catch exactly that.

---

## Two bugs this page found in the library

Both were fixed in `lib/sheet/`, not here, and both are recorded because
they will otherwise be rediscovered.

1. **`hidden` does nothing on an SVG element.** The attribute works
   through a UA stylesheet rule scoped to the HTML namespace. A `<g>`
   with `hidden` set stays on screen. This page showed a reverse-acting
   actuator's top ground hatching on a direct-acting assembly; the
   Packing Adjustment page showed its BOTTOMED stop mark permanently.
   Use `display="none"`. `rendercheck.py` now fails on any SVG element
   that carries `hidden` and is still displayed.

2. **A class selector outranks `[hidden]`.** `.ao-wrap{display:grid}`
   beat the UA rule, so the second task's panel rendered underneath the
   first one at all times. Any page that sets `display` on a class it
   also hides needs an explicit `[hidden]` guard.

---

## Known gaps

1. **Only one requirement.** The page ships with fail-closed;
   `REQUIRE_OPEN` in `build.py` is the switch.

2. **Fail-lock is not taught.** Both fail-safe topics name it — a
   pneumatic switching valve (Fisher 164A) piped as a lock valve — and
   it does not fit a 2×2.

3. **Assessment not built.** The verdict is formative only.

4. **No narration or presenter video.** A separate pass with its own
   approval.
