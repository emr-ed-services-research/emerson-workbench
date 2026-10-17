---
title: FCV Microlearning Deck
type: project
tags:
  - microlearning
  - fcv
  - deck-notes
updated: 2026-10-16
---

# FCV Microlearning Deck

Index for the work on **`FCV_Microlearning_Strategy.pptx`**, Tom Dillavou's FY
planning deck for executive budget approval of an FCV microlearning programme.
Shared 2026-10-15 with Steve Douglas and Peter; a page-by-page review was
requested for 2026-10-16.

**Tom's deck lives in SharePoint** — `FCVLCSCentralStaff-LeadershipTeam` →
Shared Documents → FY Planning → FY26 Priorities and Goals → Education Model.
Nothing here edits it. Everything in this folder is a proposal to hand him.

---

## Deliverables

| | What it is |
|---|---|
| [[FCV Microlearning Deck - proposed Details by Class]] | Slot-for-slot revision of his slides 11-27, plus four new slides. The written source for the proposal deck |
| `FCV deck/FCV_Microlearning_Strategy_PROPOSAL.pptx` | 22 slides, built from a copy of Tom's deck so it inherits his master, layouts, fonts and colours. Hand to Tom; he copies across what he wants |
| **Model Ledger** (artifact) | https://claude.ai/code/artifact/76ce85a1-7c07-4319-b4d9-a1e80038aa2d |
| `FCV deck/model-ledger.html` | Local copy of that artifact's source |

The **Model Ledger** is the interactive reference: every one of 1400's 46
teaching modules grouped by the model it is performed on, collapsible by
model, with the competency map shown where it exists. Four micros built
against roughly 75 in the course; 41 competencies mapped of roughly 155.

---

## Working files

| | |
|---|---|
| [[FCV Microlearning Deck - notes]] | The original per-slide notes against his deck |
| [[FCV Microlearning Deck - lean notes]] | Paste-ready cut of the above |
| [[FCV Microlearning Deck - model inventory]] | 20 models across 14 courses, the derivation of the rates, and the catalogue findings |
| [[FCV Microlearning Deck - 14101 competency list]] | Flat extract of all 41 competencies |
| [[1400 — competency map by model]] | The same 41, sorted by model, one table |
| [[Model build sequence — FCV curriculum]] | 19-step build order and what each model unlocks |

---

## The argument, in one paragraph

The deck sizes the programme in **micros** — 14 classes x 10 = 140 — with no
unit cost behind the number. There are two costs and they scale differently:
**model build** scales with devices and is paid once per device, then
amortises across every micro and every course needing it; **micro
development** scales with micros and never goes away. Reuse removes the model
cost from a second micro, not the development cost, so a budget built on
either line alone will be wrong. Sized properly, **20 models cover all 14
active courses, 13 of them are 1400's, and nine of the fourteen courses need
no new model at all.** Ten per class is not an over-estimate — for 1400 it is
about an eighth of the real surface. The deck's problem was never that 140 is
too many.

---

## Open items

- **1400 or 14101.** The course share still says 1400 and Tom's deck says
  1400; this vault says 14101, and 14102 Sliding Stem sits in the 141xx family
  alongside it. Deck-facing work uses **1400** until decided. Note that the
  CVE family completed the same renumbering — 1300 and 1325 are archived,
  13101 and 13102 are live — which is evidence the share is lagging.
- **Four corrections sit outside the proposal deck**, in slides we did not
  rebuild: the 17101 code appears where 1400 is meant on his slides 6, 7 (P1
  row), 8 title and 10 decision ask.
- **Three note placeholders are still empty** on his slides 5, 6 and 9.
- **Only 1400 is sized from its own material.** The other thirteen courses are
  at chapter grain from their course outlines. 14102 and 1450 would firm up
  the most load-bearing claims — and the 14102 instructor guides are already
  in the user's Downloads folder.

---

## Rebuilding

Both artefacts are generated, not hand-maintained. Scripts are in
`FCV deck/build-scripts/`.

**The proposal deck** — `build_deck2.py`, with content in `content.py`,
`exec_data.py`, `table_data.py` and table cloning in `tables.py`. It expects a
copy of Tom's deck saved as `source.pptx` beside it, clones his slide-7 table
for every table it builds, and needs `python-pptx`. Note that Tom's original
will be **locked while open in PowerPoint** — copy it first.

**The Model Ledger** — `gen_artifact.py` with `course_models.py` and
`ledger-template.html`. It reads the competency registry at
`10 - Courses/14101 Valve Trim and Body Maintenance/Curriculum — 14101.md` and
the module structure from that course's `course.json`, so the figures track
the vault rather than being typed in. Republish by passing
`FCV deck/model-ledger.html` to the Artifact tool with the URL above.
