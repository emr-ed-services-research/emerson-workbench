# Narration — Actuator Sizing Inputs

5 scripts, one per lesson. **Nothing here has been rendered.**
Rendering spends Synthesia credits, and credits need Franz's written
approval.

| | lesson | words | at 145 wpm |
|---|---|---|---|
| 1 | lesson-01 | 178 | 1:13 |
| 2 | lesson-02 | 161 | 1:06 |
| 3 | lesson-03 | 109 | 0:45 |
| 4 | lesson-04 | 96 | 0:39 |
| 5 | lesson-05 | 184 | 1:16 |
| | **total** | **728** | **5:01** |

## These files are GENERATED

The words live in LESSON_A … LESSON_E in `pipeline/build.py`. The build rewrites
this folder on every run, so **editing a script here does nothing**.
Mark one up by all means — then move the change into the source and
rebuild.

## One paragraph is one segment, and one segment is one beat

A blank line separates segments. Each segment has its own duration,
derived from its own word count, and each is pinned to something
happening on the page — a term lighting, a control changing. Cutting,
adding or reordering a paragraph moves the beats with it, so say which
paragraph changed when handing a revision back.

## The timings are derived, not chosen

Word count divided by 145 words per minute, the rate the other micros in
this folder were derived at. Rewrite a line and the lessons rail, the
cover and the run times all re-derive on the next build. Nothing is
typed in by hand and nothing needs updating when the words change.

```
import io, glob, os
for f in sorted(glob.glob('synthesia/lesson-*-script.txt')):
    w = len(io.open(f, encoding='utf-8').read().split())
    print(os.path.basename(f), w, 'words', round(w / 145.0 * 60.0), 's')
```

## Written to be SPOKEN, not read

Numbers are spelled out — "five point two", "four and three-eighths",
"zero point nine zero" — because these go to a text-to-speech engine,
where a numeral reads badly. If the voice should take digits instead,
that is a change to the source lists, not to these files.

## The register

Objective statements. No second person, no asides, no sign-off. Say what
a thing IS before saying how big it is; describe a mechanism rather than
assert authority; prefer the operational phrase to the closed one.
Franz's rules, and the reason several of these were rewritten.
