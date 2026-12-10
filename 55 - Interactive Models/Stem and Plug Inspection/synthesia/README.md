# Narration — Stem and Plug Inspection

Three scripts, one per lesson. **Nothing here has been rendered.** Rendering
spends Synthesia credits, and credits need Franz's written approval
(`synthesia-credits-need-written-approval`).

## The rail's run times are derived from these files

`pipeline/build.py` advertises 1:26 / 1:27 / 2:08 in the lessons rail.
Those are these scripts at **145 words per minute**, the rate Packing
Adjustment's were derived at — not an estimate, and not a round number
somebody liked. Rewrite a script and re-derive its number with it:

```
python - <<'PY'
import io, glob, os
for f in sorted(glob.glob("synthesia/lesson-0*.txt")):
    w = len(io.open(f, encoding="utf-8").read().split())
    print(os.path.basename(f), w, "words", round(w/145.0*60.0), "s")
PY
```

A rail that advertises 3:00 while the script runs 1:26 is the defect this
replaced.

## Where the words came from

Lesson 1 is **Franz's own**, from his mark-up of
`REVIEW — outline, storyboard, narration.md` on 2026-12-08. It is kept in
his wording. Three corrections only: "gauges" to **gouges** (3×, the
manual's own words are nicks and scratches), "An damaged" to "A damaged",
and the manual's names for the two leak paths folded in — ED IM
D100390X012 Figure 10 calls them the **lower** and the **upper seating
surface**, which is exactly the structure he reached independently.

Lessons 2 and 3 are written from the manuals and quote them. The previous
drafts were written from Subject-Matter Index entries while citing manual
locators; see the header of `pipeline/build.py` for what that cost.

## No presenter

Franz's custom avatar is not reachable through the v2 API — only stock
avatars are. Recorded in `lib/synthesia-avatars.json` with the test
results. Until that changes these are scripts, not videos.
