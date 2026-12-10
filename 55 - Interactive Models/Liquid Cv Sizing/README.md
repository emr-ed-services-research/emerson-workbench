# Liquid Cv Sizing

<!-- One paragraph: what the learner does, and why it is worth their
     time. Not what the page contains. -->

Class <!-- 14101 / 13101 / ... -->, competency `eng.sizing.fundamentals-liquid-and-compressible.calculate-liquid-cv`, bloom
**apply**.

- **Open:** `liquid-cv-sizing.html` -- one self-contained file, no server.
- **Build:** `python pipeline/build.py`

---

## What is real here

<!-- Every figure, value and convention, with its source. Where the page
     refuses to state something because the source does not give it, say
     so here -- that refusal is a feature and reviewers should see it. -->

---

## The gates

| | What it checks |
|---|---|
| `lib/sheet/sync.py` | the embedded library files are byte-identical |
| `lib/sheet/rendercheck.py` | the built page renders, with the full page contract present |

Both run from `python pipeline/build.py`. A build that fails either
writes no page.

---

## Known gaps

<!-- Number them. An honest gap list is worth more than a clean one. -->
