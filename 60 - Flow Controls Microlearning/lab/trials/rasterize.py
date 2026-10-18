"""Rasterize trials — measured, not eyeballed.

    python lab/trials/rasterize.py            # run every variant
    python lab/trials/rasterize.py noaa-600   # run one

WHAT IS ACTUALLY BEING OPTIMISED. Not speed. The 657's rasterize takes
2.3 seconds and nothing downstream waits on it. What rasterize decides is
the QUALITY OF THE INPUT to the two steps that cost real time — painting
the masks by hand, and recovering those masks by colour. Both of those
depend on one property of the image: whether the linework CLOSES.

A flood fill that escapes the part it was seeded in is the failure mode,
and it has two causes this stage controls:

  - ANTIALIASING puts a grey halo on every edge. The painting is done over
    that halo and `masks-from-paint.py` then assigns colours by nearest
    match, so halo pixels land in whichever part wins by a hair.
  - THIN LINES rendering sub-pixel break the boundary outright. Poppler's
    `-thinlinemode` exists for exactly this, and the 657 was rasterised
    with it at its default: none.

So the metrics below are about closure and crispness, with time and size
recorded because they are free to record, not because they are the point.

METRICS

  greyFrac        pixels that are neither ink nor paper, over the figure.
                  The antialiasing halo, directly. Lower is better.
  inkFrac         dark pixels. The linework's weight. Not better or worse
                  on its own — it is context for the rest.
  whiteRegions    enclosed white areas above a minimum size. Each one is a
                  region a flood fill could own. More is better.
  biggestWhiteFrac the largest white region as a share of all white. THE
                  closure metric: if one region holds most of the white,
                  the linework is leaking and the parts are all connected.
                  Lower is better, and it is the number to watch.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import time

import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
LAB = os.path.dirname(HERE)
PROJECT = os.path.dirname(LAB)
VAULT = os.path.dirname(PROJECT)
OUT = os.path.join(HERE, "out")
POPPLER = r"C:/Users/E1552882/poppler/poppler-26.02.0/Library/bin"

INK = 72          # <= this is ink
PAPER = 200       # >= this is paper; between the two is halo
MIN_REGION = 400  # px, below this a white blob is speckle not a part


def load_spec():
    with open(os.path.join(HERE, "rasterize-spec.json"), encoding="utf-8") as fh:
        return json.load(fh)


def measure(path):
    """Everything the downstream steps care about, from one image.

    MEASURED ON THE FIGURE, NOT THE PAGE. The first run of this harness
    reported biggestWhiteFrac at 91.4% for every single variant, which is
    not a finding about rasterising — it is the page margin, one connected
    white region swamping everything inside the drawing. The 657 pipeline
    crops before it does anything (`s0_crop`, the master frame), so the
    trial crops too: to the ink's own bounding box with a small margin.
    """
    full = cv2.imread(path, cv2.IMREAD_GRAYSCALE)
    if full is None:
        return {"error": "could not read the output as an image"}

    dark = np.argwhere(full <= INK)
    if dark.size:
        y0, x0 = dark.min(axis=0)
        y1, x1 = dark.max(axis=0)
        pad = max(4, int(0.004 * max(full.shape)))
        img = full[max(0, y0 - pad):y1 + pad, max(0, x0 - pad):x1 + pad]
    else:
        img = full

    h, w = img.shape
    total = float(h * w)

    ink = int((img <= INK).sum())
    halo = int(((img > INK) & (img < PAPER)).sum())

    # ENCLOSED white regions — the ones a flood fill can own.
    #
    # Second correction to this metric. Counting all white regions, and the
    # biggest one's share, both came back flat across every variant: the
    # white OUTSIDE the actuator outline is a single region touching the
    # crop edge, and it swamps the drawing whether the crop is the page or
    # the figure. What predicts painting effort is the white the linework
    # actually encloses, so border-touching components are excluded.
    binary = (img >= PAPER).astype(np.uint8)
    n, labels, stats, _ = cv2.connectedComponentsWithStats(binary, 8)
    enclosed, enclosed_area = 0, 0
    for i in range(1, n):
        x, y, bw, bh, area = stats[i]
        if x == 0 or y == 0 or x + bw >= w or y + bh >= h:
            continue                       # touches the border: outside
        if area < MIN_REGION:
            continue
        enclosed += 1
        enclosed_area += int(area)
    areas = stats[1:, cv2.CC_STAT_AREA] if n > 1 else np.array([], dtype=int)
    big = areas[areas >= MIN_REGION]
    white_total = float(areas.sum()) if areas.size else 1.0

    return {
        "w": int(full.shape[1]), "h": int(full.shape[0]),
        "cropW": int(w), "cropH": int(h),
        "bytes": os.path.getsize(path),
        "inkFrac": round(ink / total, 5),
        "greyFrac": round(halo / total, 5),
        "whiteRegions": int(big.size),
        "enclosed": enclosed,
        "enclosedFrac": round(enclosed_area / white_total, 4) if white_total else 0,
        "biggestWhiteFrac": round(float(areas.max()) / white_total, 4)
                            if areas.size else 1.0,
    }


def run_variant(spec, v):
    os.makedirs(OUT, exist_ok=True)
    stem = os.path.join(OUT, v["id"])
    for old in os.listdir(OUT):
        if old.startswith(v["id"] + "-") or old == v["id"] + ".png":
            os.remove(os.path.join(OUT, old))

    page = str(spec["source"]["page"])
    pdf = os.path.join(VAULT, spec["source"]["pdf"].replace("/", os.sep))
    argv = ([os.path.join(POPPLER, "pdftoppm.exe")] + list(v["args"])
            + ["-f", page, "-l", page])
    # -mono and -gray pick their own format; everything else gets -png.
    if "-mono" not in v["args"] and "-gray" not in v["args"]:
        argv.append("-png")
    argv += [pdf, stem]

    t0 = time.time()
    proc = subprocess.run(argv, capture_output=True, text=True)
    ms = int((time.time() - t0) * 1000)

    produced = sorted(f for f in os.listdir(OUT) if f.startswith(v["id"]))
    if proc.returncode != 0 or not produced:
        return dict(v, ms=ms, error=(proc.stderr or "no output").strip()[:200])

    path = os.path.join(OUT, produced[0])
    # Normalise to PNG so the lab can show every variant the same way.
    if not path.endswith(".png"):
        img = cv2.imread(path, cv2.IMREAD_GRAYSCALE)
        png = os.path.join(OUT, v["id"] + ".png")
        cv2.imwrite(png, img)
        os.remove(path)
        path = png

    return dict(v, ms=ms, file=os.path.basename(path), **measure(path))


def main(argv):
    spec = load_spec()
    want = set(argv[1:])
    variants = [v for v in spec["variants"] if not want or v["id"] in want]
    if not variants:
        print("no variant matched " + ", ".join(want))
        return 1

    print("\n  source: %s  page %s" % (os.path.basename(spec["source"]["pdf"]),
                                       spec["source"]["page"]))
    print("  %s\n" % spec["source"]["what"][:90])
    print("  %-18s %7s %6s %9s %8s %9s %10s" %
          ("variant", "ms", "MB", "halo%", "regions", "enclosed", "enclosed%"))
    print("  " + "-" * 76)

    rows = []
    for v in variants:
        r = run_variant(spec, v)
        rows.append(r)
        if r.get("error"):
            print("  %-18s %7d   FAILED  %s" % (r["id"], r["ms"], r["error"][:40]))
            continue
        print("  %-18s %7d %6.1f %8.3f%% %8d %9d %9.2f%%" % (
            r["id"], r["ms"], r["bytes"] / 1e6, r["greyFrac"] * 100,
            r["whiteRegions"], r["enclosed"], r["enclosedFrac"] * 100))

    ok = [r for r in rows if not r.get("error")]
    if ok:
        best_halo = min(ok, key=lambda r: r["greyFrac"])
        best_split = max(ok, key=lambda r: r["enclosed"])
        most_regions = max(ok, key=lambda r: r["enclosedFrac"])
        print("\n  least halo      %s (%.2f%%)"
              % (best_halo["id"], best_halo["greyFrac"] * 100))
        print("  most enclosed   %s (%d fillable regions)"
              % (best_split["id"], best_split["enclosed"]))
        print("  most enclosed %% %s (%.2f%% of the white is enclosed)"
              % (most_regions["id"], most_regions["enclosedFrac"] * 100))

    with open(os.path.join(HERE, "results.json"), "w", encoding="utf-8",
              newline="\n") as fh:
        json.dump({"source": spec["source"], "ran": time.strftime("%Y-%m-%d %H:%M"),
                   "results": rows}, fh, indent=2)
    print("\n  wrote results.json  (%d variants)\n" % len(rows))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
