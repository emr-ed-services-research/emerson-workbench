# -*- coding: utf-8 -*-
"""Extract an IOM figure at its NATIVE resolution, as the pipeline's input.

    python lab/trials/native.py <pdf> <page> [-o outdir]
    python lab/trials/native.py --verify        # reproduce the 657 frame

WHY. The 657 pipeline starts by rendering the PDF *page* at 600 DPI
(`preprocess.py`). The figure in these IOMs is not vector and is not
600 DPI -- it is an embedded CCITT G4 **stencil bitmap at 300 ppi**. So
that first step is a 2x upsample, and every stage downstream has been
measuring interpolation:

    stroke width       p25   p50   p75   p90
    native stencil     2.0   2.0   2.0   4.0      every line is ONE pixel
    600 DPI render     2.0   4.0   5.6   8.0      manufactured spread

That explains a run of failures that all look different and are the same
mistake: `preprocess.py`'s abandoned leader removal, two deleader attempts,
and a frontier-thickness merge. All four thresholded a difference between
leaders and part boundaries that does not exist in the source -- there,
both are one pixel wide.

Scored against the painting, segmenting the native stencil instead of the
600 DPI render moves strict IoU from 0.152 to 0.232 (floor 0.117) with a
third of the fragmentation.

HOW THE PLACEMENT IS FOUND, AND WHY NOT FROM THE PDF. A crop is specified
in page coordinates, so the stencil's position and orientation on the page
are needed. Parsing that out of `pdftocairo -svg` works for the 657 (clip
rect (199,127)-(421,390.559) pt, exactly the 926x1098 px at 300 ppi) and
fails for the 667, which has no clip path and no transform attribute at
all. So instead the stencil is located by TEMPLATE MATCHING against a mono
page render at the stencil's own ppi, over the four right-angle rotations.

That is not a workaround, it is the better instrument: it returns a
CONFIDENCE. A parse either silently succeeds or silently misplaces; a match
score says whether the registration is real. The 657 scores 0.9991 and
agrees with the PDF clip rect to 2 px -- two independent methods, same
answer. The 667 turned out to be stored ROTATED 180 degrees (0.910 at 180,
0.128 at 0) which a naive parse would have got wrong without complaint.
Below MIN_MATCH the stage refuses rather than returning a wrong offset.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys

import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
VAULT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
POPPLER = r"C:/Users/E1552882/poppler/poppler-26.02.0/Library/bin"
MIN_MATCH = 0.60          # below this the registration is not believable
OUT_DEFAULT = os.path.join(HERE, "out", "native")


def _tool(name):
    return os.path.join(POPPLER, name + ".exe")


def list_images(pdf, page):
    """`pdfimages -list` for one page, as dicts."""
    r = subprocess.run([_tool("pdfimages"), "-list", "-f", str(page),
                        "-l", str(page), pdf],
                       capture_output=True, text=True)
    rows = []
    for ln in r.stdout.splitlines()[2:]:
        f = ln.split()
        if len(f) < 15:
            continue
        rows.append({"num": int(f[1]), "type": f[2],
                     "w": int(f[3]), "h": int(f[4]), "enc": f[8],
                     "xppi": float(f[12]), "yppi": float(f[13])})
    return rows


def as_ink(g):
    """Return an image with ink DARK, whatever polarity it arrived in.

    The extracted stencil came out inverted -- 94% 'ink' on the first
    measurement -- because a stencil marks where paint goes. Ink is the
    minority class on any parts drawing, so that settles the polarity
    without trusting the encoder.
    """
    return g if (g < 128).mean() < 0.5 else 255 - g


def extract(pdf, page, outdir=OUT_DEFAULT):
    os.makedirs(outdir, exist_ok=True)
    imgs = list_images(pdf, page)
    if not imgs:
        raise SystemExit("no images on page %d of %s" % (page, pdf))
    big = max(imgs, key=lambda d: d["w"] * d["h"])
    ppi = big["yppi"] or big["xppi"] or 300.0

    stem = os.path.join(outdir, "_raw")
    for f in os.listdir(outdir):
        if f.startswith("_raw"):
            os.remove(os.path.join(outdir, f))
    subprocess.run([_tool("pdfimages"), "-png", "-f", str(page),
                    "-l", str(page), pdf, stem],
                   capture_output=True, text=True)
    got = sorted(f for f in os.listdir(outdir) if f.startswith("_raw"))
    if not got:
        raise SystemExit("pdfimages produced nothing")
    nat = as_ink(cv2.imread(os.path.join(outdir, got[big["num"]
                                         if big["num"] < len(got) else 0]),
                            cv2.IMREAD_GRAYSCALE))

    # locate it on the page, over the four rotations
    pg = os.path.join(outdir, "_page")
    subprocess.run([_tool("pdftoppm"), "-mono", "-r", str(int(ppi)),
                    "-f", str(page), "-l", str(page), pdf, pg],
                   capture_output=True, text=True)
    pgf = [f for f in os.listdir(outdir) if f.startswith("_page")]
    page_img = as_ink(cv2.imread(os.path.join(outdir, pgf[0]),
                                 cv2.IMREAD_GRAYSCALE))

    best = None
    for k in range(4):
        t = np.ascontiguousarray(np.rot90(nat, k))
        if t.shape[0] > page_img.shape[0] or t.shape[1] > page_img.shape[1]:
            continue
        r = cv2.matchTemplate(page_img, t, cv2.TM_CCOEFF_NORMED)
        _, mx, _, loc = cv2.minMaxLoc(r)
        if best is None or mx > best[0]:
            best = (mx, k, loc, t)
    if best is None or best[0] < MIN_MATCH:
        raise SystemExit("could not register the stencil on the page "
                         "(best match %.3f < %.2f) -- refusing to guess"
                         % (best[0] if best else 0.0, MIN_MATCH))

    score, rot, (ox, oy), up = best

    # SUB-NATIVE REFINEMENT. The match above is integer-accurate in NATIVE
    # pixels, so it can sit a whole native pixel out -- two pixels in the
    # 600 DPI frame the painted masks live in. Measured on the 657 that
    # residual was (-2,-1) at 600 DPI and it cost real IoU: 0.414 raw
    # against 0.826 once shifted. Scoring misalignment reads exactly like
    # a bad segmentation, so it has to be removed before any score means
    # anything.
    #
    # The refinement renders the page at 2x the stencil's ppi and matches
    # the upscaled stencil against it. The upsample is used ONLY to locate
    # the stencil -- never as data -- so it does not bring back the
    # interpolation problem this whole stage exists to avoid.
    fine = [0, 0]
    pg2 = os.path.join(outdir, "_page2")
    subprocess.run([_tool("pdftoppm"), "-mono", "-r", str(int(ppi * 2)),
                    "-f", str(page), "-l", str(page), pdf, pg2],
                   capture_output=True, text=True)
    pg2f = [f for f in os.listdir(outdir) if f.startswith("_page2")]
    if pg2f:
        page2 = as_ink(cv2.imread(os.path.join(outdir, pg2f[0]),
                                  cv2.IMREAD_GRAYSCALE))
        big2 = cv2.resize(up, (up.shape[1] * 2, up.shape[0] * 2),
                          interpolation=cv2.INTER_NEAREST)
        win = 6
        y0, x0 = oy * 2, ox * 2
        bestv = None
        for dy in range(-win, win + 1):
            for dx in range(-win, win + 1):
                yy, xx = y0 + dy, x0 + dx
                if yy < 0 or xx < 0 or yy + big2.shape[0] > page2.shape[0] \
                        or xx + big2.shape[1] > page2.shape[1]:
                    continue
                sub = page2[yy:yy + big2.shape[0], xx:xx + big2.shape[1]]
                a = (sub < 128)
                b = (big2 < 128)
                u = int((a | b).sum())
                v = int((a & b).sum()) / float(u or 1)
                if bestv is None or v > bestv[0]:
                    bestv = (v, dx, dy)
        if bestv:
            fine = [bestv[1], bestv[2]]
            score2 = bestv[0]

    base = "%s-p%d" % (os.path.splitext(os.path.basename(pdf))[0][:40], page)
    png = os.path.join(outdir, base + "-native.png")
    cv2.imwrite(png, up)
    meta = {
        "pdf": os.path.relpath(pdf, VAULT).replace("\\", "/"),
        "page": page, "ppi": ppi,
        "nativeW": int(up.shape[1]), "nativeH": int(up.shape[0]),
        "rotationCCW": int(rot) * 90,
        "pageOffsetPx": [int(ox), int(oy)],
        "fineShift2x": [int(fine[0]), int(fine[1])],
        "matchScore": round(float(score), 4),
        "fineIoU": round(float(score2), 4) if fine != [0, 0] or True else None,
        "png": os.path.basename(png),
        "_note": ("pageOffsetPx and the native size are in pixels at `ppi`. "
                  "A page box given at R DPI maps to native as "
                  "(x*ppi/R - ox, y*ppi/R - oy)."),
    }
    with open(os.path.join(outdir, base + "-native.json"), "w",
              encoding="utf-8", newline="\n") as fh:
        json.dump(meta, fh, indent=2)
    for f in os.listdir(outdir):
        if f.startswith("_raw") or f.startswith("_page"):
            os.remove(os.path.join(outdir, f))
    return meta, up


def crop_page_box(meta, img, box, dpi):
    """Crop `img` (the native stencil) to a box given in page pixels at
    `dpi`. Pads where the box runs outside the stencil, which it can: the
    657's crop starts 4 px above the figure bitmap."""
    s = meta["ppi"] / float(dpi)
    # the refined origin, carried at 2x native precision
    fx, fy = meta.get("fineShift2x", [0, 0])
    ox = meta["pageOffsetPx"][0] + fx / 2.0
    oy = meta["pageOffsetPx"][1] + fy / 2.0
    x0 = int(round(box[0] * s - ox))
    y0 = int(round(box[1] * s - oy))
    x1 = x0 + int(round((box[2] - box[0]) * s))
    y1 = y0 + int(round((box[3] - box[1]) * s))
    pad = max(0, -x0, -y0, x1 - img.shape[1], y1 - img.shape[0]) + 1
    p = cv2.copyMakeBorder(img, pad, pad, pad, pad, cv2.BORDER_CONSTANT,
                           value=255)
    return p[y0 + pad:y1 + pad, x0 + pad:x1 + pad]


def verify():
    """Reproduce the 657's own crop frame from the native stencil.

    The 657 pipeline's `s0_crop.png` is that frame at 600 DPI. The native
    crop should be exactly half its size and, upscaled, should agree with
    it -- not bit-for-bit (one is an upsample of the other) but closely.
    """
    model = os.path.join(VAULT, "55 - Interactive Models",
                         "Fisher 657 Working Model")
    pdf = os.path.join(VAULT, "20 - Source Library", "Equipment Manuals",
                       "Actuators", "instruction-manual-fisher-657-diaphra"
                       "gm-actuator-sizes-30-30i-through-70-70i-87-en-"
                       "11746662.pdf")
    meta, img = extract(pdf, 24)
    print("\n  registered: rot %d deg, offset %s, match %.4f, %d ppi"
          % (meta["rotationCCW"], meta["pageOffsetPx"], meta["matchScore"],
             meta["ppi"]))

    BBOX = (1820, 1050, 3300, 3300)          # preprocess.py, verbatim
    crop = crop_page_box(meta, img, BBOX, 600)
    ref = cv2.imread(os.path.join(model, "ground-truth", "s0_crop.png"),
                     cv2.IMREAD_GRAYSCALE)
    print("  native crop %dx%d   committed s0_crop %dx%d  (expect exactly 2x)"
          % (crop.shape[1], crop.shape[0], ref.shape[1], ref.shape[0]))

    up = cv2.resize(crop, (ref.shape[1], ref.shape[0]),
                    interpolation=cv2.INTER_NEAREST)
    a, b = (up < 128), (ref < 128)
    inter = int((a & b).sum())
    union = int((a | b).sum())
    print("  ink agreement with the committed crop: IoU %.4f  "
          "(native ink %.2f%%, committed %.2f%%)"
          % (inter / float(union or 1), 100 * a.mean(), 100 * b.mean()))
    cv2.imwrite(os.path.join(OUT_DEFAULT, "verify-657-crop.png"), crop)
    print("  wrote out/native/verify-657-crop.png\n")
    return 0


def main(argv):
    if "--verify" in argv:
        return verify()
    if len(argv) < 3:
        print(__doc__.strip().split("\n\n")[0])
        print("\n    native.py <pdf> <page> [-o outdir]")
        print("    native.py --verify\n")
        return 1
    out = OUT_DEFAULT
    if "-o" in argv:
        out = argv[argv.index("-o") + 1]
    meta, _ = extract(argv[1], int(argv[2]), out)
    print("\n  %s page %d" % (os.path.basename(meta["pdf"]), meta["page"]))
    print("  %dx%d at %g ppi, rotation %d deg, match %.4f"
          % (meta["nativeW"], meta["nativeH"], meta["ppi"],
             meta["rotationCCW"], meta["matchScore"]))
    print("  page offset %s px\n  wrote %s\n"
          % (meta["pageOffsetPx"], os.path.join(out, meta["png"])))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
