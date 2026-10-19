# 55 - Interactive Models

Exact-geometry models of real equipment that a learner can operate. Traced from
instruction-manual figures, not illustrated.

Moved out of `20 - Source Library` on 2026-10-12: a library holds documents,
and these are products with their own build pipelines.

| Model | State |
| --- | --- |
| `Fisher 657 Working Model` | **Built, and the declared baseline.** Interactive cutaway of the 657 (Size 30) diaphragm actuator with real bench-set physics, four lessons, narration |
| `Fisher 667 Working Model` | **Built.** Size 30, bench set 7-15, travel 3/4 in, from nameplate and IOM D100310X012 Fig 6. The second build — what it proved about method is in `Modelling Conventions.md`. Lesson content beyond the first is open |

## Start here

`CLAUDE.md` is the front door and is read automatically when you work in
this folder. `Building a Model.md` is the route, start to finish.
`Modelling Conventions.md` is the ledger of why each rule exists, with the
measurements — it is long, and it is not a starting point.

A model is a **library plus three assemblies**:

```
Library  >  Drawing  >  Drafting Sheet  >  Lesson
             audit        page check        ledger check, then Franz
```

Everything shared lives in `lib/`. Start a new model there, never from a
copy of the last model's folder.

## The rule that governs everything here

**Geometry is traced, never drawn.** Every casting comes from the source figure
point-for-point, via Franz's hand-painted part masks, which are immutable
ground truth. Animation deforms those exact point sets; it never substitutes a
parametric lookalike. Parametric parts (spring, seat, adjuster, scale) use
dimensions *measured from the masks* and are adopted only with explicit
sign-off.

Refinement is **per part, with sign-off** — never a wholesale pass.

## Before reusing any artwork from here

Read the model's own `README.md` first and find which file the pipeline says is
authoritative. The nearest-looking export is routinely a stale pre-refinement
pass — `657-cross-section.svg` is one commit from Sep 25 and has never been
touched since, while the working model has eight commits and the refinement
work landed *after* that SVG was written. Pulling the SVG because it looked
like clean vector artwork is a mistake that has already been made once.
