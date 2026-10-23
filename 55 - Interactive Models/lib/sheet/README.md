# sheet — the Drafting Sheet

The page furniture every model is operated in: the title block along the
bottom (brand, title, provenance), the lessons rail down the right, the
theme toggle in the corner, the drawing centred in a sheet, and the two
instrument cards placed in the margins. Copied from the Fisher 657, which
is the declared baseline.

Renamed from `shell/` on 2026-10-19. "Shell" was already taken in this
codebase -- `castfinish.shell()` rebuilds a diaphragm casing as a
constant-thickness wall -- and one word for two unrelated things is a trap
for anyone arriving without context. "Drafting Sheet" is what the 657's own
comments call it ("drafting template"), and it is now a reserved term; see
`../../CLAUDE.md`.

| file | what it is |
|---|---|
| `chrome.css` | the sheet: title block, rail, theme toggle, page frame |
| `instruments.css` | the instrument cards, gauges, dials and sliders |
| `layout.js` | **desktop instrument placement** -- the hardest-won part. Not optional, not reproducible by eye |
| `instruments.js` | the 657's gauge and dial builders, verbatim |
| `slider.js` | `bindHSlider`, which refuses input while a lesson plays |
| `chrome.js` | the lesson rail and topic list |
| `playback.js` | lesson playback, narration-clocked |
| `cards.css` / `cards.js` | the **card layer** -- the full-window surface a lesson set opens on, steps through, and ends on |
| `assess.js` | judging a learner's setting against a declared target and band |
| `sync.py` | keeps a model's embedded copy of any file here identical to the file here |

## Lesson playback

`playback.js` is the Fisher 657 Working Model's playback core, copied

`playback.js` is the Fisher 657 Working Model's playback core, copied
verbatim and rebound. 13 functions, 8.5 KB. The 657 is untouched — its
build, its file and its published artifacts are exactly as they were.

**A correction.** An earlier version of this file said the shell could
not be reused because lifting it as a *shared module* would mean
refactoring the 657, which is published. That was true and beside the
point. Franz: *"So why can't you extract or copy the calibration and
setup so that we have it for the 667 and the rest of them when we need
it?"* — copying it and binding it to another model needs no change to
the 657 at all. Same move `partlib` already makes for parts.

## The seam

Five model functions:

| | 657's | |
|---|---|---|
| `reset()` | `benchReset` | the model's neutral state |
| `focus(...ids)` | — | light these, dim the rest |
| `hl(...)` | — | highlight/annotation layer, or a no-op |
| `setInput(v)` | `setPress` | the model's driven input |
| `update()` | — | re-render from current state |

and the data:

```js
SECTIONS = [ {name, startIdx, endIdx, audioSrc} ]
CHOREO   = [ {enter(), cues:[[frac, fn]], tick(p)} ]
TIMING   = [ {start, end} ]   // narration timing, or null
```

## Why copy rather than rewrite

**`cues`.** A step can shift focus at a *fraction* through its own
narration line, not only at the line boundary. That is what Franz's
rhythm rule needs — a spoken line often names two things in sequence,
and the picture should follow the words rather than jump ahead of them.
A hand-rolled `enter`/`tick` runner cannot do it, which is exactly what
the 667's first attempt got wrong.

`playSection` also carries lesson-to-lesson transitions, play-all
sequencing, pause/resume and control freezing — all of it earned, none
of it worth rediscovering.

## What is NOT here

The **authoring animator** (33 `an*` functions — timeline, waveform,
audio import, lane editing). Models play lessons back; the 657 is where
choreography gets written.

## layout.js is not optional

The desktop instrument placement is the single hardest-won part of the
657 and it does not survive being approximated. A model that pins its
cards with static CSS offsets looks fine in one window size and is wrong
in every other, loses the shared scale, the symmetric canvas, the
rail-width race fix and the label levelling. Include `layout.js`, give
the SVG `id="asm"`, call the pressure card `#pressrow` and the adjuster
card `#adjCtl`, define `ADJ_CENTER_Y` from your own drawing, and wire the
kickoff (synchronous + rAF + fonts.ready + ResizeObserver + resize).

See `../../Modelling Conventions.md`, "Where the instrument panels go".

## If you extract from a page again

Three failures cost a day on the 667, all silent. Carry each rule's
enclosing `@media` condition with it — a selector filter cannot see one,
and flattening them put a mobile kill switch next to a desktop placement.
Take the rules a variant *varies*, not just the variant (`#theme-toggle`
base and desktop rules were missed, only `body.rail-open #theme-toggle`
came). And check every `var(--x)` the copied CSS reads against the
consuming page's defined tokens — an undefined custom property fails to
the initial value with no error, which is how `.htrack` rendered with no
background at all.

Match the 657's DOM too, not just its CSS: the readout and label sizes are
written `#ctrlbar .digitalreadout`, so panels have to be `#ctrlbar`
children or those rules never fire.

Full write-up: `../../Modelling Conventions.md`, "The shell is copied".

## The card layer

Four roles on one full-window surface:

| role | holds |
|---|---|
| `intro` | what this is and why it matters -- the opening |
| `step` | "Lesson N of M" -- the original between-lessons interstitial |
| `outro` | what the learner can now do, and the hand-off to practice |
| `result` | score, band, attempts, completion code, retry |

This generalises the 657's old `#lessonTransition`, which was the right
mechanism scoped to one job. A lesson SET also needs an opening, an
ending and somewhere to report a result, and those are the same surface
wearing different clothes (Franz, 2026-10-20: "Do we need to make sure we
have a clear space for the intro and outro").

**Dwell and actions are mutually exclusive, and `show()` throws if given
both.** A card that auto-advances *and* offers a button races itself: the
viewer reaches for "Begin" while a timer is already starting the lesson,
and whichever wins is arbitrary. A continuous watch (Play All) uses
dwell; a stepped flow uses actions.

**Pointer events are per-role.** A `step` card must not take clicks --
the viewer can jump to another lesson during those three seconds, and
that is how the pending advance gets cancelled. Only roles carrying
actions become `.interactive`.

The copy on an `intro`/`outro` card is CONTENT and lives in the model, not
here, in a `LESSON_SET` object beside `SECTIONS`. `cards.js` only knows
how to draw it.

## Keeping a model's copy honest

The 667 is built by `pipeline/build.py`, which reads this directory. The
657 predates the library -- the library was extracted *from* it -- so it
carries its copy inline. Two consumers, two mechanisms, one source, and a
standing opportunity for the two to drift.

So a model marks each embedded region:

```
/* >>> lib/sheet/cards.css */
...the library file, verbatim...
/* <<< lib/sheet/cards.css */
```

and `sync.py` enforces it:

```
python lib/sheet/sync.py "Fisher 657 Working Model/657-working-model.html"
```

Dry by default; exits 1 on drift so a check can fail on it. `--write`
conforms the **model** to the **library**, never the reverse. If the
model's copy is the one that is right, edit the library and re-run --
that is the whole point, and it is what makes CLAUDE.md's "copied
verbatim, never re-approximated" mechanically true instead of something
a person has to remember at the end of a long session.
