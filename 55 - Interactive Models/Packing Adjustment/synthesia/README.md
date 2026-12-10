# Packing Adjustment — narration scripts

Plain text, one file per lesson, same convention as the 657's
`synthesia/` folder. **These are the editable source.** Revise them here;
nothing reads them automatically yet.

| File | Words | ~Runtime |
|---|---|---|
| `welcome-script.txt` | 127 | 0:52 |
| `lesson-01-script.txt` | 103 | 0:42 |
| `lesson-02-script.txt` | 211 | 1:27 |
| `lesson-03-script.txt` | 179 | 1:14 |
| `outro-script.txt` | 73 | 0:30 |

Runtimes are at 145 words per minute, the rate the 657's own scripts
imply. **The rail's lesson times in `pipeline/build.py` are derived from
these word counts** — if you rewrite a script, re-derive the matching
`seconds` value or the page will advertise a time it does not deliver,
which it did before these existed.

## Written to the 657's register

Third person for mechanism, imperative for procedure, second person only
in the welcome and the outro. Numbers spelled out, because these are read
aloud. No rhetorical beats.

## What is open

**The safety moment in `welcome-script.txt` is a marked gap, not a
draft.** The 657 carries one; the packing equivalent needs your words or
a held source. It has not been invented.

**Nothing renders these yet.** Turning them into audio is the narration
pass, and a presenter needs the avatar question settled — the 657's
avatar is not usable through the v2 API, which is recorded in
`lib/synthesia-avatars.json`.

## Facts stated, and where they come from

| Claim | Source |
|---|---|
| PTFE below about 450 °F | `ch2-cmp-stem-packing-by-service` |
| Graphite torqued in two passes, zinc washer per ribbon ring | ET IM D100398X012 Table 4 |
| HIGH-SEAL set by load scale | HIGH-SEAL bulletin D101453X012 |
| ENVIRO-SEAL spring-flat method | ENVIRO-SEAL bulletin D101642X012 |
| Follower travel 0.437 in; spring 1.78 in from solid | measured, ED NPS 8 D100390X012 Fig 20B |
| 1/2 in @ Class 600: PTFE 50 lbf, graphite 320 lbf; table spans 20–3245 | CVH Figure 5.5 |
| Force C conditional on standard torquing procedure | CVH Figure 5.5 footnote |
