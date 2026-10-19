---
title: Vault Structure
type: reference
tags:
  - project
  - meta
updated: 2026-10-08
---

# Vault Structure

How this Obsidian vault is organized and how to work in it.

## Top-level folders

| Folder | Holds |
| --- | --- |
| `00 - Project` | Charter, roadmap, open questions, glossary, this note |
| `05 - Home` | **Layer 1.** The landing page that hosts the courses, with its icon, launcher and local server |
| `10 - Courses` | One folder per course; [[Courses]] is the map of content |
| `20 - Source Library` | Handbooks and technical publications; [[Source Library]] is the MOC. **Interactive Models moved out 2026-10-12** — see `55 - Interactive Models`. The reasoning that put them here was that courses reference them rather than own them, which is true and is also true of the Process Core; what settled it is that a library holds documents, and a model with its own ground truth, its own build pipeline and its own narration is a product. |
| `25 - Vitruvius` | The expert-engineer persona the CVE pipeline reasons through, plus its findings ledger. Scoped to CVE1→CVE2→CVE-Industry, not department-wide. |
| `30 - Templates` | Obsidian **note** templates (configured as the Templates plugin folder) — `Bench Book Module`, `Bench Notes Module`, `Course Home`, `Source Document` |
| `40 - Engine` | The shared **course runtime** — the presentation engine every course is assembled from. See [[Engine]]. |
| `45 - Process Core` | The shared **process model** — netlist, schematic view, and later dynamics. Consumers (LPE, eventually LoopBench) **vendor** a copy plus a SHA-256 lock, the same way a course vendors the engine. See its `README.md`. |
| `50 - Lunar Process Engineer` | The process-simulation game. First consumer of `45 - Process Core`. |
| `55 - Interactive Models` | Exact-geometry equipment models people operate, and the microlearning built on them — the Fisher 657 Working Model first, the 667 second. **Carries its own `CLAUDE.md`; its architecture (Library > Drawing > Drafting Sheet > Lesson) is registered in `System Architecture.md` as of 2026-10-19.** Moved out of `20 - Source Library` 2026-10-12: a library holds documents, and a model with its own ground truth, build pipeline and narration is a product. **This row was missing until 2026-10-17.** |
| `60 - Flow Controls Microlearning` | The microlearning programme, and the **reusable asset library** that is its real goal. `library/` the build sequence and competency map, `deck/` Tom Dillavou's deck work and the Model Ledger generator, `notes/` the working notes, `lab/` the Automation Lab. Moved out of `00 - Project` 2026-10-17, where none of it had ever been committed. |
| `99 - Attachments` | PDFs, images, exported decks — the default attachment folder |
| `docs` | What GitHub Pages publishes, built from **`main`** — so it lags any work branch |
| `narration` | Chatterbox TTS pipeline: script → voiced audio + per-line timing. Own venv |
| `voice` | Voice experiments |

`Emerson Workbench.md` at the vault root is the home note.

### `30 - Templates` vs `40 - Engine`

Two different kinds of "template", kept apart deliberately:

- **`30 - Templates`** holds Obsidian Markdown note skeletons — what the
  Templates core plugin inserts when you create a new note.
- **`40 - Engine`** holds the code that renders a course: the design system
  (`emerson-workbench.css`, `tokens.css`), the deck runner and learning-shell
  skeleton (`index.html`, `course.js`, `course.css`, `slides.js`), the four
  reusable **slide** card templates (`build/css/TEMPLATES.md`), a reusable
  **ISA schematic symbol library** for redrawn piping/loop diagrams
  (`Presentation/build/assets/symbol-library.svg`, with its own
  `reference.md` documenting exactly which symbols are vault-grounded vs.
  general ISA 5.1 convention — see Style Guide §5.15) — reuse it rather than
  redrawing a valve/reducer/instrument-bubble glyph inline, the PPT→HTML
  generator (`generator/`), and the assembly + verification scripts
  (`build-course.ps1`, `verify.ps1`). A course under `10 - Courses` is
  assembled from it and keeps only its own content (`course.json`,
  `slides/*.html`, media). It is separate from `30 - Templates` because it is
  executable runtime shared across courses, not authoring boilerplate.

## Course folder layout

Each course under `10 - Courses` follows the same shape:

```
10 - Courses/
  <course> /
    <course> — Course Home.md      ← overview, module list, status
    Bench Notes/                   ← instructor guide, one note per module
    Bench Book/                    ← student guide, one note per module
    Presentation/                  ← the built HTML course — assembled from 40 - Engine
      build/   slides/*.html, css/, assets/, the standalone deck runner
      course/  course.json (+ course-data.js), the learning-shell instance
    Source Deck/                   ← the original PowerPoint + extracted assets
```

Everything under `Presentation/` except the course's own `course.json`,
`slides/*.html` and media is placed there by `40 - Engine/build-course.ps1`
and must be edited in the engine, not in the course. See [[Engine]].

## Conventions

- **Links:** use `[[wikilinks]]`. New links resolve to the shortest unique path.
- **Properties:** every note starts with YAML frontmatter — at minimum `title`,
  `type`, `tags`, `updated`.
- **`type` values:** `home`, `moc`, `reference`, `course`, `module`, `source`,
  `template`.
- **Naming:** course modules are prefixed with the course number, e.g.
  `14101.02 Trim Removal`.
- **Templates:** create notes from `30 - Templates` via the Templates core
  plugin.
- **Shared source content (Stage 2):** lives in the Source Library or a future
  `15 - Source Content` folder and is transcluded, never copied.
