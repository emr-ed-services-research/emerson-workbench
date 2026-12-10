# Actuator Sizing Inputs

A ≤5-minute microlearning on the **A + B + C + D** thrust force balance
for a sliding-stem valve, and the check that follows it.

Class **13101 / 13102**, Control Valve Engineering. Standalone — not part
of the 657's lesson rail.

- **Open:** `actuator-sizing-inputs.html` — one self-contained file,
  opens from a plain folder or a link. No server.
- **Build:** `python pipeline/build.py`
- **Check:** `node pipeline/sizing.test.mjs`

---

## What it is

The learner builds a required force from four terms, then tests whether a
given actuator can supply it. Both halves are live: change the leak class
and the seat-load term moves; change the operating-range start and the
available precompression moves with it.

It is a **calculation**, not a cutaway to operate — which is what the
competency asks for (`apply`: *"Calculate required thrust for a
sliding-stem valve"*), and is why this lesson looks different from the
657's hands-on procedures while sharing its shell exactly.

---

## What is real here

**Every number is transcribed from the Control Valve Handbook, Sixth
Edition (D101881X012), chapter 5**, read from the PDF text rather than
from a paraphrase. Figures 5.2, 5.3, 5.4 and 5.5 are embedded as data
URIs so the learner can check the page against the printed table on the
same screen.

**Nothing is interpolated.** Where the printed tables show a dash, the
model raises rather than returning zero — a silent zero in an unbalance
area under-sizes an actuator. Where the source gives no seat load (Class
I and Class V), the page reports the term as *not knowable* and withholds
the total.

**The arithmetic is checked against a published result.** The build will
not write a page unless `sizing.test.mjs` still reproduces §5.11.2's
worked example: `6 − 3 = 3 psig`, `3 × 100 sq in = 300 lbf`, and
`300 > 275` is "an adequate selection".

---

## The four gates

| | What it checks |
|---|---|
| `sizing.test.mjs` | the model reproduces the Handbook, term by term and end to end — 32 checks |
| `build.py` figures | every figure it embeds is actually on disk, with its locator |
| `lib/sheet/sync.py` | the page is conformed to the Drafting Sheet — six regions, byte-identical |
| headless render | loads over `file://` with a clean console, and the readouts carry real numbers |

All four run from `python pipeline/build.py`. A build that fails any of
them writes no page.

The sheet gate is wired in because it was **not** wired in for the 667,
and that is the whole reason the 667 drifted from the 657 and had to be
corrected by eye. See rule 3 in `../CLAUDE.md`.

---

## Contents

| Path | What it is |
|---|---|
| `actuator-sizing-inputs.html` | the built page — the deliverable |
| `Lesson Plan.md` | what it teaches, every band and its derivation, and the one limit the Handbook creates |
| `pipeline/sizing.js` | the force model — the tables and the arithmetic, reviewable as source |
| `pipeline/sizing.test.mjs` | the model against the Handbook |
| `pipeline/build.py` | gates, embeds, writes |

Never hand-edit `actuator-sizing-inputs.html`. Edit `sizing.js` or
`build.py` and re-run the build; the gates exist to catch exactly that.

---

## Known gaps

1. **275 lbf is not derivable.** §5.11.2 supposes the required force
   rather than deriving it, so the force model cannot reproduce it — only
   the actuator check is reproducible. The test asserts `275` appears
   nowhere in the model so a later pass cannot back-fit a breakdown the
   source never gave.

2. **Figure 5.3 is shown, not read.** The seat-load *graph* (Class II–V
   against shutoff pressure drop) is embedded for reference, but the
   model reads the *table*, Figure 5.4. Reading values off a plotted line
   would mean digitising it, and a digitised curve is a number nobody
   printed. Class V consequently has no computed seat load — the engineer
   supplies it.

3. **Assessment ships off.** Designed in `Lesson Plan.md`, including the
   argument that the sum is the wrong thing to score — the mistakable
   step is the precompression differential, not the addition.

4. **No narration or presenter video.** A separate pass with its own
   approval.
