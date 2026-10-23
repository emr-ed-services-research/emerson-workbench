# 55 - Interactive Models — read this first

Exact-geometry models of real equipment that a learner operates, and the
microlearning built on them. The Fisher 657 Working Model is the **declared
baseline** for everything here; the Fisher 667 is the second build, and what
it proved is written down rather than left in a session.

This file is short on purpose. It tells you the shape of the thing and where
to go. It does not repeat what the route and the ledger already say.

---

## Four assemblies, and the gate on each

A model is not one pipeline. It is a **library** plus three assemblies built
from it, and each assembly has something that stops it being wrong:

| | What it is | Its gate |
|---|---|---|
| **Library** | `lib/` — the shared code, parts and page every model inherits | — |
| **Drawing** | the traced geometry: Franz's painted masks → declared facts → refined contours → castings | `castfinish.audit` **raises** |
| **Drafting Sheet** | the page the drawing is operated in: title block, lessons rail, instrument cards | the page check |
| **Lesson** | what it teaches: SMI derivation, competencies, script, narration, choreography | the ledger check, then Franz |

Build in that order. A model that has a Drawing and no Sheet is half a
product; a Sheet with no Lesson teaches nothing.

**The route is `Building a Model.md`.** Read it before starting a model.
Start from the library — never from a copy of the last model's folder.

---

## Reserved words

The vault reserves "Cartridge" for Workbench Layer 3. These are reserved
here, for the same reason — they already cost time by being ambiguous.

**Drafting Sheet** is the page furniture: the bar along the bottom (brand,
title, provenance), the lessons rail down the right, the theme toggle in the
corner, the drawing centred in a sheet, the two instrument cards placed in
the margins. It lives in `lib/sheet/`. The 657's own comments call it the
"drafting template"; this is that, named.

**Do not call it "the shell."** `castfinish.shell()` is a different thing in
this same codebase — it rebuilds a diaphragm casing as a constant-thickness
wall. One word for both is a trap, and it caught us.

**Drawing** means the traced geometry, not the whole page.

---

## Hard rules, on top of the vault's own

The vault's rules in `../CLAUDE.md` all apply — never invent, find the
authoritative file, fix the layer not the symptom, run the real stage, name
the view you inspected, a failing check is the answer. These are the ones
this folder added, each because it went wrong here first.

1. **The paint is ground truth.** Franz's hand-painted part masks are
   immutable. Three times the 667 build blamed a defect on the paint and
   three times it was the tracer. Suspect your own code first.

2. **Parts are assets. Look before you build.** The spring seat, spring
   adjuster, bonnet mount, hex nuts, seals and valve silhouette already
   exist as parametric generators in `lib/partlib.py`, with approved
   geometry in `lib/parts/`. Rebuilding one by hand is the single most
   repeated mistake in this folder's history.

3. **The Drafting Sheet is copied verbatim, never re-approximated.** The
   gauge, dial, sliders and panel placement in `lib/sheet/` are the 657's,
   and they are not reproducible by eye. `layout.js` in particular is a
   dozen rounds of work; a model that pins its instrument cards with static
   CSS offsets looks right at one window size and is wrong at every other.

   Verbatim is now **checkable**: a model marks each embedded region with
   `/* >>> lib/sheet/<file> */ ... /* <<< ... */`, and
   `python lib/sheet/sync.py <model.html>` fails on drift. `--write`
   conforms the model to the library, never the reverse.

4. **A rule that can be a check should be a check.** Wherever a convention
   is mechanically testable, it belongs in a gate that fails the build, and
   the documentation cites the gate rather than restating it. Docs drift; a
   failing build does not. This is also why there is no separate
   "optimisation" phase — each defect found becomes a gate the next model
   cannot walk past.

5. **A lesson declares where it came from.** Competency ids and the SMI
   entry it derives from are part of the lesson, not context around it. See
   `Building a Model.md` for the pathway.

---

## Where to read more

| Question | Read |
|---|---|
| How do I build a model, start to finish? | `Building a Model.md` |
| Why is this rule here? What was measured? | `Modelling Conventions.md` — the ledger of hard-won rules, with the numbers |
| What's in the library? | `lib/README.md` |
| What is the Drafting Sheet, exactly? | `lib/sheet/README.md` |
| How should a tool look? | `../00 - Project/Instrument Style.md` |
| How should it teach? | `../00 - Project/teaching-philosophy.md` |
| What competency does this lesson meet? | `../60 - Flow Controls Microlearning/deck/model-ledger.html` and `../60 - Flow Controls Microlearning/library/1400 — competency map by model.md` |
| What does the source actually say? | `../20 - Source Library/` — including `Subject-Matter Index — bench-set-657.md`, the model-topic precedent |

`Modelling Conventions.md` is a **ledger, not a route.** It is long and it
grows. Read the route first, and go to the ledger when it tells you to or
when you want to know why a rule exists before arguing with it.

---

## Running things

| | |
|---|---|
| Build a model | `cd "<Model> Working Model" && python pipeline/build.py` — runs the geometry audits and writes the page |
| Check a model against the library | `python lib/sheet/sync.py "<Model> Working Model/<model>.html"` — add `--write` to conform it |
| Rebuild the casings | `python pipeline/shell.py` (constant-thickness casting walls — the `castfinish.shell` sense of the word) |
| Masks from Franz's paint | `python pipeline/masks-from-paint.py` |
| Source PDFs | Poppler at `C:\Users\E1552882\poppler\poppler-26.02.0\Library\bin\` |

Pages are self-contained single files and open over `file://`.
