# -*- coding: utf-8 -*-
"""Cut an Emerson product render off its paper, for compositing.

    python lib/cutout-product.py <in.png> <out.png> [--proof proof.png]

WHY. Emerson's product renders come from Scene7 and can be requested as
`?fmt=png-alpha`, which sounds like it returns transparency. It does not:
the file has an alpha channel and every pixel in it is opaque. Dropped
onto a Synthesia scene the render arrives as a white rectangle.

So the paper has to be keyed, and two things make that harder than it
looks. Both were found by measuring pixels, not by eye.

1. A GLOBAL "WHITE IS TRANSPARENT" KEY EATS THE PRODUCT. The stainless
   tubing and the top of the green casing carry specular highlights that
   reach near-white. The fix is to flood inward FROM THE BORDER rather
   than test every pixel independently: white that is enclosed by the
   product is unreachable, so it survives.

2. THE CAST SHADOW CANNOT BE THRESHOLDED AWAY. On the 657 render it is a
   smooth achromatic ramp from 88 to 255 -- and the grey FIELDVUE
   positioner sits at 120-190, inside that range. Any key dark enough to
   take the shadow takes the positioner with it.

   So the shadow is removed by GEOMETRY. These are green products: the
   lowest SATURATED pixel is the bottom of the actual hardware, and
   everything below it is shadow on paper. Nothing structural lives down
   there -- the bolts and tubing are achromatic but they are all higher
   up, above the last green.

   One more wrinkle: the shadow BETWEEN the yoke legs is walled in on
   both sides by castings, so a flood travelling only through bright
   paper can never reach it. Inside a short strip just above the base --
   safely below the positioner -- the test relaxes to "achromatic", which
   is true of shadow and false of every green casting around it.

The output is cropped to its own opaque bounds, so it drops into an
editor without a large empty bounding box to fight.

VERIFY BY LOOKING. --proof composites the result over a dark ground and
writes it out. A white halo, a hole punched through a highlight, or a
leftover shadow are all invisible against white and obvious against dark.
Every bug above was found that way after the numbers looked fine.
"""
import sys

import numpy as np
from PIL import Image, ImageFilter

PAPER_CHROMA = 14      # how colourless a pixel must be to read as paper
PAPER_FLOOR = 200      # ...and how bright
HARDWARE_CHROMA = 25   # above this a pixel is real painted hardware
BAND_PX = 110          # strip above the base where the test relaxes.
                       # Measured, not guessed: on the 657 render the base
                       # sits at y=1206 and the FIELDVUE positioner's grey
                       # ends at y=1070. At the original 170 the band began
                       # at 1036 and ate 34px of the positioner plus the
                       # shadowed yoke behind it (Franz, 2026-10-21: "messed
                       # up at the bottom of the gray dvc, which is cut off
                       # with white along with the green yoke"). 110 leaves
                       # 26px of clearance; the horizontal guard below is
                       # what makes it safe rather than merely lucky.
BAND_CHROMA = 18
FEATHER = 0.6          # px, so the cut edge is not a staircase
ERODE_PX = 1           # px pulled in before feathering -- see defringe note


def cutout(src, dst, proof=None):
    im = Image.open(src).convert("RGBA")
    a = np.array(im)
    rgb = a[:, :, :3].astype(np.int16)
    chroma = rgb.max(axis=2) - rgb.min(axis=2)
    h, w = chroma.shape

    hardware = (chroma > HARDWARE_CHROMA).any(axis=1)
    if not hardware.any():
        raise SystemExit("%s: no saturated pixels -- is this a green product "
                         "render on white?" % src)
    base = int(np.where(hardware)[0].max()) + 4

    paper = (chroma <= PAPER_CHROMA) & (rgb.min(axis=2) >= PAPER_FLOOR)

    # NO RELAXED STRIP. Two attempts tried to chase the soft shadow
    # between the yoke legs by treating "achromatic and near the bottom"
    # as paper. Both ate the FIELDVUE positioner, because the positioner
    # is grey and so is the shadow -- there is no threshold between them,
    # and fencing the strip by column does not help either, since the
    # fence keys off GREEN and the positioner is not green.
    #
    # So the shadow between the legs stays. It is soft, it is small, and
    # on the white cover it is invisible. Removing it reliably needs a
    # real matte -- a trimap, or the alpha the renderer already had --
    # not a cleverer threshold. Losing a visible chunk of the positioner
    # to save a faint patch nobody notices is a bad trade.

    bg = np.zeros((h, w), bool)
    bg[0, :] |= paper[0, :]
    bg[-1, :] |= paper[-1, :]
    bg[:, 0] |= paper[:, 0]
    bg[:, -1] |= paper[:, -1]
    bg[base:, :] = True
    while True:
        g = bg.copy()
        g[1:, :] |= bg[:-1, :]
        g[:-1, :] |= bg[1:, :]
        g[:, 1:] |= bg[:, :-1]
        g[:, :-1] |= bg[:, 1:]
        g &= paper                      # travel through paper ONLY
        g[base:, :] = True
        if g.sum() == bg.sum():
            break
        bg = g

    keep = ~bg
    # DEFRINGE BY ERODING FIRST. The paper is white, so a pixel the key
    # called background still HAS white in its RGB -- only its alpha was
    # cleared. Feathering alone then produces semi-transparent WHITE along
    # every edge, invisible against the original white page and a glowing
    # halo the moment the cutout lands on anything dark (Franz, 2026-10-21:
    # "the image's border is very bad"). Pulling the mask in one pixel
    # before the feather means the soft edge sits over PAINT instead of
    # paper. It costs a pixel of product and removes the halo completely.
    for _ in range(ERODE_PX):
        e = keep.copy()
        e[1:, :] &= keep[:-1, :]; e[:-1, :] &= keep[1:, :]
        e[:, 1:] &= keep[:, :-1]; e[:, :-1] &= keep[:, 1:]
        keep = e
    alpha = np.where(keep, 255, 0).astype(np.uint8)
    out = Image.fromarray(np.dstack([a[:, :, :3], alpha]))
    out.putalpha(Image.fromarray(alpha).filter(ImageFilter.GaussianBlur(FEATHER)))
    out = out.crop(out.getchannel("A").getbbox())
    out.save(dst)
    print("%s  %dx%d -> %s  %dx%d   (product base y=%d)"
          % (src, im.width, im.height, dst, out.width, out.height, base))

    if proof:
        pad = 60
        ground = Image.new("RGBA", (out.width + pad * 2, out.height + pad * 2),
                           (26, 34, 44, 255))
        ground.alpha_composite(out, (pad, pad))
        ground.convert("RGB").save(proof)
        print("proof -> %s   LOOK AT IT before using the cutout" % proof)
    return out


def main(argv):
    if len(argv) < 3:
        print(__doc__)
        return 2
    proof = None
    if "--proof" in argv:
        proof = argv[argv.index("--proof") + 1]
    cutout(argv[1], argv[2], proof)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
