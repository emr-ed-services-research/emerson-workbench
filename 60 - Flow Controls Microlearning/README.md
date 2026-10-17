---
title: Flow Controls Microlearning
type: project
tags:
  - microlearning
  - fcv
  - asset-library
updated: 2026-10-17
---

# Flow Controls Microlearning

**The goal is a reusable asset library. Micro-learning is the medium, and
the name with momentum and buy-in.**

Every model built — the Fisher 657 first — is not a one-off asset for one
course. It is a component in a growing inventory, and the inventory is what
unlocks everything after it: instructor-led content, web course content,
standalone micros, hardware simulation, and eventually content an agent can
assemble rather than a person hand-build. Revise the asset once and the
change propagates everywhere it is used.

That is why the work compounds instead of being spent once, and it is why
1400 is the starting point: it already covers nearly all the core actuators
and valve bodies the rest of the curriculum relies on, so models built there
have the broadest downstream reuse.

> The thesis in full is in the **Microlearning Scope Question — Tom
> Meeting** doc (2026-10-16),
> https://claude.ai/code/artifact/3bb2effc-6045-4f4e-aaa9-aa6fe829506a

---

## What this space is for

Three audiences, which want different things:

| Audience | Needs |
|---|---|
| **Franz** | A working surface. Organised, with the Automation Lab in it |
| **Tom and Steve** | Clear project updates |
| **Tom's leadership** | A standalone asset Tom can forward without us in the room |

The first is local and private. The other two publish. **One page will not
serve all three** — the lab holds absolute paths, process control and
work in progress that should not be published at all.

## What is here

| | |
|---|---|
| `library/` | The asset library — the 19-step [[Model build sequence — FCV curriculum\|build sequence]], what each model unlocks, and the 1400 competency map |
| `deck/` | Tom Dillavou's FY planning deck work: the 22-slide proposal, the **Model Ledger** and its generator |
| `notes/` | Working notes against his deck — per-slide, lean/paste-ready, model inventory, proposed details by class |
| `lab/` | **The Automation Lab** — a local working surface, not a note. `python lab/serve.py` opens it on `127.0.0.1:8657`. Findings live beside it in [[BASELINE — 657 model pipeline]] and [[fair3 — reconstructed]] |

Moved here from `00 - Project` on 2026-10-17. Nothing in this project had
ever been committed to git — the deck, the Ledger, the build scripts and
every note were untracked. Formalising a location was the precondition for
committing any of it.

## The scope, and why it is asymmetric

Two numbers were in play and they are two different plans, not two
estimates of one: the deck's own text calls for the top five courses at 30
micros for FY27; Tom's added slides list 10 per course across 14 courses,
totalling 140.

The answer is neither, and it is a methodology rather than a number:
**comprehensive on 1400**, because that is the course that *builds* the
shared library, and **targeted/reinforcement-focused on the other four**,
because they *apply* it. Two axes make the selection defensible —
reinforcement hours (how much existing instructor-led content a micro set
reinforces, never replaces) and the component-coverage inventory.

Once the library exists, 140 stops being a stretch number and becomes
reachable: not 140 hand-built pieces, but 140 assembled from a library
already there.

## Status

| | |
|---|---|
| Models built | **1 of 19** — Fisher 657, four micros |
| Micros built | 4 of ~75 estimated for 1400 |
| Competencies mapped | **97 of ~175** — DVC6200's nine modules mapped 2026-10-17 (35 competencies). The **667** and **585C / 685** carry twelve each of their own (2026-10-17); the 585C's twelve supersede three thin placeholders. Six models still unmapped: 9500, 8580, V150, V500, rotary packing, 3582/3600 |
| Pipeline | **Runs end to end again** as of 2026-10-17 — two path defects fixed and step 7 reconstructed. Rebuilds the 657 byte-identical |

### A model's competencies are its own

The 667 was briefly modelled here as *reusing* the 657's competencies.
Franz rejected that, and the rejection is the important part: **a
competency named like another is not the same competency.** Bench-setting
a reverse-acting 667 is not bench-setting a direct-acting 657 — a
technician who can do one will move the stem the wrong way on the other.

The error was conflating two different things. **A model is reused across
courses** — the 657 serves seven — and that is the thesis. It does not
follow that a second model's competencies are the first's. The 667 has
procedures the 657 has no equivalent for: the screwdriver travel-measure
method, and a seal bushing the 657 does not have, serviced while pressure
is held in the lower casing.

So the 667 carries twelve competencies of its own, in `mnt.667.*`.

## The Automation Lab

First, because the production process is heavy and the heaviest parts are
human. The baseline says it plainly: **the entire automated portion of the
model pipeline runs in about eleven seconds.** Every hour this costs is a
human hour, so automating the scripts is worth nothing and automating the
gates is worth everything.

Its standing questions:

1. **Can the painting step go away?** The IOM's own parts key is already
   structured — `1 Upper Diaphragm Casing`, `4 Diaphragm Plate`,
   `6 Actuator Spring` — and Figure 6 carries those numerals as callouts
   with leader lines. OCR the numerals, follow the leader, and you have a
   seed point plus an authoritative name per part, from the document
   itself. Painting becomes correcting a proposed segmentation.
2. ~~**`fair3` must be reconstructed.**~~ **Done 2026-10-17** — all three
   stages run again and both binding audits pass clean against the painted
   masks, so **model #2 now has a step 7**. It is *not* bit-exact against
   the 657's committed geometry, which stays authoritative. See
   [[fair3 — reconstructed]].
3. **The micro chain, not just the model chain.** Model build amortises;
   micro development never does. Script, narration, timing, choreography
   and publish are a separate pipeline with its own venv, and for 140
   micros that is where the leverage is.
4. **Transferability.** The production approach currently runs through one
   person. That is named as a risk in the pitch; the lab is the answer to
   it.

**Built 2026-10-17.** `python lab/serve.py` opens the lab on
`127.0.0.1:8657`: the ten pipeline stages with the real artefact at each,
a Run button on the eight that are runnable, live output, and an **Ask**
box that spawns `claude -p` in this folder — so the work happens in the
project space rather than a general terminal.

Standard library only, the same bargain LoopBench's faceplate strikes.
It has to be **local**: a published artifact is sandboxed and cannot reach
a process on this machine. The Ledger publishes; the lab does not, and
should not — it holds absolute paths and process control.

Two things it is deliberately strict about. **Runs are allowlisted** — the
page sends a stage *id* and the server looks the argv up, so a web page
can never hand it a command. And a stage that **overwrites something
committed** returns `428` until the page says `confirm`, with the reason
shown: `assemble-upper3.py` rewrites `upper-shell-path.json`, which the
657 is built from and which the reconstructed `fair3` does not reproduce
bit for bit.

## Rebuilding

Both artefacts are generated. Scripts in `deck/build-scripts/`.

```
python deck/build-scripts/gen_artifact.py     -> build-scripts/model-ledger.html
python deck/build-scripts/build_deck2.py      -> needs Tom's deck as source.pptx
```

The Ledger reads the competency registry at
`10 - Courses/14101 Valve Trim and Body Maintenance/Curriculum — 14101.md`
and module structure from that course's `course.json`, so **completing the
missing competency information means extending the curriculum file and
regenerating** — never editing the artifact by hand.

Verified 2026-10-17 after the move: regenerated byte-identical at 15 bands /
46 modules / 41 competencies / 87 rows. After the DVC6200 pass the same
command gives **15 bands / 46 modules / 76 competencies / 113 rows**, and
the estimate rests on 20 mapped modules rather than 11 — so ~155 became
**~165**, grounded in nearly half the course instead of a quarter.

**Published 2026-10-17** with the DVC6200 pass — the live Ledger and
`deck/model-ledger.html` are in step. Republish by passing that file to the
Artifact tool with the URL below; it keeps the same link, so anything
already shared stays valid.

> **Note an undocumented step.** `gen_artifact.py` writes
> `build-scripts/model-ledger.html`; the kept copy is `deck/model-ledger.html`.
> The promotion between them is manual and is not written down anywhere
> else. The 657 build has the same shape — it writes `657-refined.html`
> while the shipped file is `657-working-model.html`.

## Published

| | |
|---|---|
| Model Ledger | https://claude.ai/code/artifact/76ce85a1-7c07-4319-b4d9-a1e80038aa2d |
| Fisher 657 Calibration and Setup | https://claude.ai/code/artifact/f7448bd3-3953-49a2-8231-42948b689037 |

**The 657 artifact is shared and sits in Tom's documents. Do not republish
it without Franz saying so.**

There is also an older `Fisher 657 Working Model` artifact (`5e5b3fea`,
2026-09-27) that is superseded and will confuse anyone who finds it.
Retiring it is an open item.

## Open items

- **1400 vs 14101.** The course share and Tom's deck say 1400; this vault
  says 14101. Deck-facing work uses 1400 until decided.
- **Nothing is committed yet.** First commit of this folder is pending.
- The strategy lives in Claude Docs and the execution lives in the vault,
  and nothing points between them. The links above are the start of
  closing that.
