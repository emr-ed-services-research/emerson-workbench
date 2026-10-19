# lib — shared across the Interactive Models

Code, parts and page every model inherits instead of rediscovering. The
Fisher 657 Working Model is the baseline these were derived from; the 667
is what proved they transfer.

**This is the inheritance.** A new model starts here, not from a copy of
the last model's folder. Conventions these enforce are written up in
`../Modelling Conventions.md`; the route that uses them is
`../Building a Model.md`.

| | what it is |
|---|---|
| `castfinish.py` | casting geometry and the **binding** shape audit |
| `partlib.py` | the parts library and the parametric standard parts |
| `parts/` | approved part geometry, as JSON |
| `sheet/` | the **Drafting Sheet** — the page a model is operated in |

---

## `castfinish.py` — castings, and the audit

```python
import os, sys
sys.path.insert(0, os.path.join(VAULT, "55 - Interactive Models", "lib"))
import castfinish

d = castfinish.round_outline(traced_d, 1)
castfinish.audit(d, mask, label=name)   # raises AuditFailed on drift
```

**The audit raises. That is the design.** A build that changes a casting's
shape must not be able to succeed quietly — two shell rebuilds destroyed the
667's casings and shipped because nothing failed.

Audit against the mask the geometry came from: `sym-NNN.png` where the part
was symmetrised, since declared symmetry deliberately overrides the paint.
If an audit fails, work out which reference is right before touching the
tolerance. `maxDevPx` is a 99.5-percentile gate, not a ruler.

| | |
|---|---|
| `audit(d, mask, tol=6.0, label)` | IoU + deviation gate. **Raises.** |
| `shell(mask, axis, …)` | rebuild a casting as a constant-thickness wall — ridge of the distance transform, feature-zone exclusion, ±t/2 offset, trace splice |
| `round_outline(d, iters)` | Chaikin corner-cutting; provably cannot move the shape outward |
| `round_lips(mask, radius)` | semicircular lip caps, measuring thickness inboard and stopping at the section jump |
| `bridge_occlusion(mask)` | rejoin a casting the drawing cut, interpolating band edges across the gap |
| `raise_lip(mask, axis, lift, …)` | lift a clamp lip as a rigid block |
| `stack(masks, x, y0, y1)` | inspect a layered joint down a column |
| `ridge`, `uniform_runs`, `parse_path`, `to_path`, `rasterise` | the parts the above are built from |

> `shell()` has a precondition: it needs a band whose thickness varies by
> less than roughly a third. Outside that it produces a plausible-looking
> wall that is wrong. The precondition table is in the ledger.

**Note the word.** `castfinish.shell()` is a *casting wall*. The page
furniture is the **Drafting Sheet**, in `sheet/`. These are unrelated and
the shared word has already cost time — see `../CLAUDE.md`.

---

## `partlib.py` — parts are assets

Two kinds of thing live here, and the distinction matters.

**Approved geometry, placed.** Parts already traced and signed off on
another model, reused rather than re-traced:

```python
import partlib
partlib.place("spring-seat", dst=(cx, top, w, h), fit="width")
partlib.compare("spring-seat", mask, dst)   # overlay diff: blue=library, red=target
```

`fit="width"` scales both axes by one ratio. **Stretching a part is not
sizing it** — a bounding-box fit squashed the 657's adjuster by 1.64× before
this existed.

**Parametric standard parts, generated.** Where the part is a standard
construction, it is built from measured dimensions, not traced:

| | |
|---|---|
| `spring_seat(cx, top, boss, flange, hub)` | |
| `spring_adjuster(cx, top, rod, flats, rx)` | the rod is **one** uniform width its full length |
| `hex_nut(cx, top, w, h)` / `hex_nut_faces(…)` | 25 \| 50 \| 25 across-corners faces |
| `cap_screw(cx, top, head, shank, thread)` | |
| `seal(cx, cy, w, h, r)` | a solid rounded **rectangle** — measured fill 0.90–0.96, against a circle's 0.785 |
| `bonnet_mount(cx, boss_top, boss_bottom, stem_w)` / `locknut_faces(…)` | the yoke locknut sits **on top of** the actuator base |
| `neck_threads(cx, neck_w, y0, y1, stem_w)` | |
| `valve_silhouette(cx, top, stem_w)` | |

`REF_657`, `MOUNT_657` and `BONNET_FIG8` carry the measured reference
dimensions these were derived from, with their sources.

> **Look here before building anything by hand.** Rebuilding a part that
> already exists is the most repeated mistake in this folder's history, and
> the hand-made version has been worse every single time — a superseded
> traced contour, a squashed fit, a width taken from offset segments.
> `describe()` lists what a model's part file holds.

---

## `parts/` — approved geometry

| | |
|---|---|
| `fisher-657.json` | the 657's signed-off parts |
| `valve-silhouette-657.json` | the muted valve body below the yoke |

A `WARNING` field marks entries that are **superseded traced contours**,
pointing at the parametric generator that replaced them. Read it. Taking a
superseded contour because it was the nearest-looking file is exactly the
failure the vault's second hard rule exists for.

---

## `sheet/` — the Drafting Sheet

The page a model is operated in: title block along the bottom, lessons rail
down the right, theme toggle in the corner, drawing centred in a sheet, two
instrument cards placed in the margins.

**Copied verbatim into a model's build, never re-approximated.**
`layout.js` in particular is a dozen rounds of work and is not reproducible
by eye. See `sheet/README.md` for the file table and the wiring a model has
to provide.
