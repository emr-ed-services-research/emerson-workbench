---
title: Subject-Matter Index — Fisher FIELDVUE DVC6200 Quick Start Guide
type: reference
tags:
  - source-library
  - pipeline
  - subject-matter-index
source: Fisher FIELDVUE DVC6200 Series Digital Valve Controllers Quick Start Guide (D103556X012, August 2025)
chapter: Section 1 (Installation) only — see scope below
updated: 2026-10-16
---

# Subject-Matter Index — Fisher FIELDVUE DVC6200 Quick Start Guide

**Scoped pass, not a full-document one.** Catalogues the mounting and feedback
figures of Section 1 and nothing else. **Widened 2026-10-17** from
sliding-stem only to Figures 1-13, taking in rotary and quarter-turn
mounting, because the DVC6200 competency map had two mounting competencies
with no record to serve them. This follows the Source Library's
standing rule that concept-grain indexing happens when a real request reaches
it — the request here is the **DVC6200-on-657 virtual model** (Franz,
2026-10-16: "a dvc 6200 virtual model that we can mount on a 657 with the
correct mounting bracket, magnetic array, and dvc"). Sections 2 onward —
wiring, commissioning, SIS, THUM, hazardous-area — are **not indexed**.
Figures 14 through 37 exist and are real; they are out of this pass's scope.

**Why this document was fetched at all.** The DVC6200 instruction manual
(`D103605X012`, catalogued in full in
[[Subject-Matter Index — Fisher FIELDVUE DVC6200]]) **has no mounting
figures**. Its only bracket in the entire parts list is key 74, "Mounting
Bracket (DVC6205 only)", which is the remote-mount product. The manual defers
outright in its own §1.1: "Refer to the DVC6200 Series Quick Start Guide
(D103556X012) for DVC6200 installation, connection and initial configuration
information." Everything needed to mount the instrument on a 657 is in *this*
document and in no other the vault holds.

**Obtained from emerson.com, 2026-10-16** — first-party, public, free. No
Fishweb or sales-office route was needed. Filed to
`Equipment Manuals/Positioners/`.

**Page-numbering offset, measured not assumed:** PDF page = printed page + 2
throughout (PDF p.6 = printed p.4; PDF p.14 = printed p.12). Locators below
cite the **printed** page, per standing convention.

> [!warning] This pass verified captions, not images
> Unlike the `D103605X012` pass, which visually verified every figure against
> its rendered page, this one read the **text layer only** — captions, section
> headings and body text. The figure images themselves have **not** been
> inspected. Every record below is therefore `mediaStatus: unreviewed` and
> should be confirmed against the rendered page before any of it is traced
> into a model.

## The two mounting routes, which this document distinguishes and the IM does not

A 657 can take a DVC6200 **two different ways**, and they are not the same
geometry:

| Route | Section | Governing figures | Housing |
| --- | --- | --- | --- |
| **Bracket mounted** | §1.3 "Sliding-Stem Linear Actuators / Bracket Mounted — Fisher 667 and 657" | Figure 2, then 3 (air-to-open) or **4 (air-to-close)** | standard |
| **Integral mounted** | "Integral Mounted Fisher Actuators" | **Figure 9** for air-to-close (657); Figures 7–8 for air-to-open (667/GX) | **different** — see Figure 1 |

**Which one the model shows is a real decision, not a detail.** Figure 1
"Housing Variations" exists precisely because the housing differs between
"ACTUATORS, FISHER 657 SIZE 30I TO 70I" and "GX ACTUATORS".

**Unresolved, and worth settling before building:** the Working Model is a
**657 size 30**; this document states the integral-mount range as **"657 size
30i to 70i"**. Whether plain size 30 and 30i take the same mounting is not
established here and should not be assumed from the similar name.

## Section 1: Installation

```yaml
id: fdvc6200qsg-cmp-housing-variations
teaches: >
  The DVC6200 housing variations, distinguishing the housing used on Fisher
  657 size 30i-70i actuators from the one used on GX actuators — the figure
  that establishes integral mounting is not one single geometry.
concept-tags: [DVC6200, housing variations, integral mounting, 657, GX, feedback slot]
status: current
serves: [mnt.dvc6200.distinguish-i-series-mounting, mnt.dvc6200.identify-components]
source:
  - doc: Fisher FIELDVUE DVC6200 Series Quick Start Guide (D103556X012, August 2025)
    locator: "Figure 1 'Housing Variations,' p. 4"
delivery: existing figure (crop) — per Style Guide §5.8 default
used-by: []
notes: >
  Load-bearing for any mounted model: the housing is not constant across
  actuator families, so a model built from one variant is wrong for the
  other. Not visually verified.
mediaStatus: unreviewed
```

```yaml
id: fdvc6200qsg-cmp-sstem-mounting-parts
teaches: >
  The complete bracket-mount parts stack for a sliding-stem actuator up to
  210 mm / 8.25 in travel, callout by callout — ACTUATOR, MOUNTING BRACKET,
  FEEDBACK BRACKET AND MAGNET ASSEMBLY, DIGITAL VALVE CONTROLLER.
concept-tags: [mounting bracket, feedback bracket, magnet assembly, magnetic array, sliding-stem, 657, 667, stem connector]
status: current
serves: [mnt.dvc6200.mount-on-sliding-stem, mnt.dvc6200.state-mounting-safety]
source:
  - doc: Fisher FIELDVUE DVC6200 Series Quick Start Guide (D103556X012, August 2025)
    locator: "Figure 2 'Mounting Parts for Sliding-Stem Actuator with up to 210 mm / 8.25 in. Travel,' p. 6 (drawing X0381-1)"
delivery: existing figure (crop) — per Style Guide §5.8 default
used-by: []
notes: >
  THE figure for the DVC6200-on-657 model. Its four callouts are exactly the
  three parts requested plus the actuator. The 657 size 30's 0.75 in travel is
  far inside this figure's 8.25 in ceiling, so Figure 5 (the over-210 mm
  variant) does not apply. Procedure order matters for an assembly model:
  bracket to actuator first, then feedback pieces and magnet assembly loosely
  to the valve stem connector — "do not tighten the fasteners because fine
  adjustment is required." Not visually verified.
mediaStatus: unreviewed
```

```yaml
id: fdvc6200qsg-cmp-magnet-alignment-air-to-open
teaches: >
  Magnet assembly alignment for an air-to-open bracket-mounted actuator: the
  alignment template's centre line set to the UPPER extreme of the magnet's
  valid travel range.
concept-tags: [magnet assembly, alignment template, air-to-open, 667, valid travel range, hall sensor]
status: current
serves: [mnt.dvc6200.align-magnet-assembly, mnt.dvc6200.orient-magnet-to-sensor]
source:
  - doc: Fisher FIELDVUE DVC6200 Series Quick Start Guide (D103556X012, August 2025)
    locator: "Figure 3 'Air-to-Open Magnet Assembly Alignment,' p. 7"
delivery: existing figure (crop) — per Style Guide §5.8 default
used-by: []
notes: >
  The document's own worked example for this case is the Fisher 667. Pairs
  with Figure 4; the two differ only in which extreme of the valid range the
  template lines up on. Not visually verified.
mediaStatus: unreviewed
```

```yaml
id: fdvc6200qsg-cmp-magnet-alignment-air-to-close
teaches: >
  Magnet assembly alignment for an air-to-close bracket-mounted actuator: the
  alignment template's centre line set to the LOWER extreme of the magnet's
  valid travel range.
concept-tags: [magnet assembly, alignment template, air-to-close, 657, valid travel range, hall sensor]
status: current
serves: [mnt.dvc6200.align-magnet-assembly, mnt.dvc6200.orient-magnet-to-sensor]
source:
  - doc: Fisher FIELDVUE DVC6200 Series Quick Start Guide (D103556X012, August 2025)
    locator: "Figure 4 'Air-to-Close Magnet Assembly Alignment,' p. 7"
delivery: existing figure (crop) — per Style Guide §5.8 default
used-by: []
notes: >
  **The governing alignment figure for a bracket-mounted 657** — the document
  names the 657 as its own example of an air-to-close actuator. Not visually
  verified.
mediaStatus: unreviewed
```

```yaml
id: fdvc6200qsg-cmp-sstem-mounting-over-210mm
teaches: >
  Bracket mounting for sliding-stem actuators over 210 mm / 8.25 in travel,
  which uses a different parts stack from Figure 2.
concept-tags: [mounting bracket, long stroke, sliding-stem, travel range]
status: current
serves: [mnt.dvc6200.select-magnet-assembly]
source:
  - doc: Fisher FIELDVUE DVC6200 Series Quick Start Guide (D103556X012, August 2025)
    locator: "Figure 5 'Mounting on Sliding-Stem (Linear) Actuators over 210 mm / 8.25 in. Travel,' p. 8"
delivery: existing figure (crop) — per Style Guide §5.8 default
used-by: []
notes: >
  Catalogued to mark the boundary, not because it applies — a 657 size 30 at
  0.75 in travel is Figure 2's case. Recorded so the next person does not have
  to re-derive which of the two figures governs. Not visually verified.
mediaStatus: unreviewed
```

```yaml
id: fdvc6200qsg-cmp-roller-arm-variation
teaches: >
  The roller arm feedback variation used on some sliding-stem linear
  actuators, an alternative to the plain feedback bracket of Figure 2.
concept-tags: [roller arm, feedback, sliding-stem, variation]
status: current
source:
  - doc: Fisher FIELDVUE DVC6200 Series Quick Start Guide (D103556X012, August 2025)
    locator: "Figure 6 'Roller Arm Variation used for Sliding-Stem (Linear) Actuators,' p. 9"
delivery: existing figure (crop) — per Style Guide §5.8 default
used-by: []
notes: >
  Not visually verified; whether it applies to a 657 size 30 is unestablished.
mediaStatus: unreviewed
```

```yaml
id: fdvc6200qsg-cmp-integral-mount-air-to-open
teaches: >
  Integral mounting of a DVC6200 to an air-to-open Fisher actuator (667 size
  30i-76i and GX) — magnet alignment plus the pneumatic modifications that
  construction requires.
concept-tags: [integral mounting, air-to-open, 667, GX, magnet assembly, pneumatic modification]
status: current
serves: [mnt.dvc6200.distinguish-i-series-mounting]
source:
  - doc: Fisher FIELDVUE DVC6200 Series Quick Start Guide (D103556X012, August 2025)
    locator: "Figure 7 'Air-to-Open Magnet Assembly Alignment,' p. 10; Figure 8 'Modifications for Integral Mounted Actuator; Air-to-Open Construction Only,' p. 11"
delivery: existing figure (crop, 2 figures) — per Style Guide §5.8 default
used-by: []
notes: >
  Two figures in one record because they serve a single procedure and neither
  stands alone. Figure 8's own caption restricts it to air-to-open
  construction and its illustration is a GX rear housing view, so it is NOT
  the 657 case. Not visually verified.
mediaStatus: unreviewed
```

```yaml
id: fdvc6200qsg-cmp-integral-mount-air-to-close
teaches: >
  Magnet assembly alignment for integral mounting to an air-to-close Fisher
  actuator — the section explicitly headed "657 size 30i to 70i and GX".
concept-tags: [integral mounting, air-to-close, 657, GX, magnet assembly]
status: current
serves: [mnt.dvc6200.distinguish-i-series-mounting]
source:
  - doc: Fisher FIELDVUE DVC6200 Series Quick Start Guide (D103556X012, August 2025)
    locator: "Figure 9 'Air-to-Close Magnet Assembly Alignment,' p. 12"
delivery: existing figure (crop) — per Style Guide §5.8 default
used-by: []
notes: >
  **The 657 integral-mount case**, and the alternative to Figure 4's bracket
  mount. Pick one deliberately before modelling; they are different geometry,
  and Figure 1 shows the housings differ too. Not visually verified.
mediaStatus: unreviewed
```

## Section 1 (continued): rotary and quarter-turn mounting

Added 2026-10-17, after the competency map showed `mount-rotary-window` and
`mount-rotary-bracket` had no record to serve them — a gap created by the
first pass's own sliding-stem scope, not by the source.

```yaml
id: fdvc6200qsg-cmp-rotary-mounting-kit
teaches: >
  The rotary mounting kit as a kit — what arrives and what it attaches to,
  with the digital valve controller deliberately not drawn so the bracket
  and feedback hardware can be seen on their own.
concept-tags: [rotary mounting, mounting kit, feedback arm, roller, cam, DVC6200]
status: current
serves: [mnt.dvc6200.mount-rotary-window]
source:
  - doc: Fisher FIELDVUE DVC6200 Series Quick Start Guide (D103556X012, August 2025)
    locator: "Figure 10 'Mounting on Rotary Actuators,' p. 14 (drawing W9708)"
delivery: existing figure (crop) — per Style Guide §5.8 default
used-by: []
notes: >
  The procedure beside it is the part a model has to get right: a mounting
  adaptor is fitted first where the kit includes one, and the roller on the
  feedback arm contacts the actuator cam AS the assembly is attached — the
  contact is made by the act of mounting, not adjusted afterwards.
  Not visually verified.
mediaStatus: unreviewed
```

```yaml
id: fdvc6200qsg-cmp-roller-arm-variations
teaches: >
  Three roller-arm variants against the Fisher actuator families that take
  them — 2052 size 2 and 3 with 1051/1052 size 40-70 and 1061 size 30-100;
  2052 size 1; and 1051 size 33 with 1052 size 20-33 — the figure existing
  to make the differences in arm shape and length visible side by side.
concept-tags: [roller arm, rotary mounting, 2052, 1051, 1052, 1061, actuator size, feedback arm]
status: current
serves: [mnt.dvc6200.mount-rotary-window]
source:
  - doc: Fisher FIELDVUE DVC6200 Series Quick Start Guide (D103556X012, August 2025)
    locator: "Figure 11 'Rotary Actuator Mounting Variations,' p. 14 (drawing E1229)"
delivery: existing figure (crop) — per Style Guide §5.8 default
used-by: []
notes: >
  The figure carries its own instruction in capitals — "NOTE THE DIFFERENCE
  IN THE SHAPE AND LENGTH OF THE ROLLER ARM" — which is the whole reason it
  is a figure rather than a table: the distinction is geometric and does not
  survive being written down as sizes. Load-bearing for any rotary model.
  Not visually verified.
mediaStatus: unreviewed
```

```yaml
id: fdvc6200qsg-cmp-quarter-turn-bracket-mount
teaches: >
  Bracket mounting to a quarter-turn rotary actuator on four M6 bolts — the
  route for any quarter-turn actuator, including those built to the NAMUR
  guidelines.
concept-tags: [quarter-turn, bracket mounting, NAMUR, M6 bolts, rotary, DVC6200]
status: current
serves: [mnt.dvc6200.mount-rotary-bracket, mnt.dvc6200.state-mounting-safety]
source:
  - doc: Fisher FIELDVUE DVC6200 Series Quick Start Guide (D103556X012, August 2025)
    locator: "Figure 12 'Mounting on Quarter-Turn Actuators,' p. 15 (drawing W9715)"
delivery: existing figure (crop) — per Style Guide §5.8 default
used-by: []
notes: >
  The section opens with the same isolate-and-lock-out step the sliding-stem
  one does, which is why it also serves the mounting-safety competency.
  NAMUR compliance widens this beyond Fisher actuators. Not visually verified.
mediaStatus: unreviewed
```

```yaml
id: fdvc6200qsg-cmp-quarter-turn-magnet-orientation
teaches: >
  Magnet assembly orientation on a quarter-turn actuator, set at MID-TRAVEL:
  the flats on the magnet assembly approximately parallel to the channel on
  the back of the DVC6200 housing, with the figure showing where that leaves
  the assembly at each travel extreme.
concept-tags: [magnet assembly, orientation, quarter-turn, mid-travel, hall sensor, housing channel]
status: current
serves: [mnt.dvc6200.mount-rotary-bracket, mnt.dvc6200.orient-magnet-to-sensor]
source:
  - doc: Fisher FIELDVUE DVC6200 Series Quick Start Guide (D103556X012, August 2025)
    locator: "Figure 13 'Magnet Assembly Orientation on Quarter-Turn Actuators,' p. 15"
delivery: existing figure (crop) — per Style Guide §5.8 default
used-by: []
notes: >
  The rotary counterpart of Figures 3 and 4, and set differently: the linear
  assemblies are aligned to an extreme of their valid range with a template,
  while this one is set parallel at mid-travel and checked at both extremes.
  A model that reuses the linear convention here would be wrong.
  Not visually verified.
mediaStatus: unreviewed
```

## Not indexed

Figures 14–37 — DVC6205 pipestand and wall mounting, 67CFR regulator
integral mounting, vent connections, loop and terminal wiring, THUM adapter,
DIP switches, and the DVC6200 SIS solenoid-valve set. All real, none in
scope for this request. (Figures 10–13, rotary and quarter-turn mounting,
moved INTO scope on 2026-10-17 — see the section above.)

## Related

- [[Subject-Matter Index — Fisher FIELDVUE DVC6200]] — the instruction manual
  (`D103605X012`). Figure 23 there, the `GE40185` exploded housing assembly
  with its 2:1 detail sections, remains the only geometry the vault holds for
  the instrument's own internals. **Nothing in either document
  cross-sections a DVC6200.**
- [[Subject-Matter Index — Fisher 657 Diaphragm Actuator]] — the actuator half
  of the joint, already traced to spec in the 657 Working Model.
- `Table 10, Feedback Connection Options` in `D103605X012` sizes the magnet
  assembly by travel: a 0.75 in 657 takes **SStem #19** (0.32–0.75 in /
  8–19 mm), using 100% of its valid range against that manual's rule that less
  than 60% should not be used.
