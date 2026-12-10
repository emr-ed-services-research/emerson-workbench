# -*- coding: utf-8 -*-
"""Keep a model's embedded copy of a library file identical to the library.

    python lib/sheet/sync.py <model.html> [--write]

WHY THIS EXISTS. The 657 is the model the Drafting Sheet was extracted
FROM, so it predates the library and is not built by a pipeline -- it
carries its own copy of the sheet code inline. The 667 is built by
pipeline/build.py, which reads lib/sheet/ directly. Two consumers, two
mechanisms, one source.

That asymmetry is fine right up until someone fixes a bug in the library
and the 657 quietly keeps the old behaviour -- or, worse, fixes it in the
657 and leaves the library wrong for every model after it. 55's CLAUDE.md
rule 3 says the Drafting Sheet is copied verbatim and never
re-approximated; this is what makes "verbatim" mechanically true instead
of a thing a person has to remember at the end of a long session.

HOW. A model marks each embedded region:

    /* >>> lib/sheet/cards.css */
    ...the library file's contents, verbatim...
    /* <<< lib/sheet/cards.css */

Everything between the markers is replaced by the named file. Nothing
outside them is touched, so a model's own code and copy are safe.

Dry by default: it reports drift and exits 1 so a build or a check can
fail on it. --write conforms the model to the library -- never the other
way round. If the model's copy is the one that is right, edit the library
and re-run; that is the whole point.
"""
import io
import os
import sys
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.dirname(HERE)                      # .../lib
ROOT = os.path.dirname(LIB)                      # .../55 - Interactive Models
NL = chr(10)

OPEN_RE = re.compile(r"/\* >>> (lib/sheet/[A-Za-z0-9_.-]+) \*/")


# ---------------------------------------------------------------- required
#
# THE DEFAULT USED TO BE PASS, AND THAT IS WHY THIS EXISTS.
#
# `regions()` can only compare regions somebody remembered to MARK. A model
# that marks nothing has nothing to compare, so the old code printed
# "nothing to sync" and returned 0. Measured 2026-11-30: the 657 carried 2
# of 10 library files, the 667 carried ZERO, and the Cascade Loop carried
# zero. The 667 was never being held to the 657 by anything mechanical --
# Franz was the check, by eye, on every pass. That is the drift he kept
# having to correct, and it was a guard with a default-pass, not a
# discipline problem.
#
# So absence now FAILS. A model must mark every file in REQUIRED, which is
# the look and the navigation -- the two things that have to be identical
# across the library for a learner moving between models.
# TWO TIERS, because a working model is not a microlearning.
#
# Measured 2026-11-30 by rendering both: the 667 carries the Drafting
# Sheet correctly -- sheet, title block, instrument cards, rail, all
# library-built -- and opens straight onto the drawing. The 657 opens on
# a COVER: product photograph, numbered lesson list, Begin button. Those
# are different products, not a drift.
#
# Demanding the cards layer from every model would fail the 667 forever
# for something that is not a defect, and a gate that cries wolf is a
# gate people learn to skip.
# The two tiers live in contract.py, which rendercheck.py and
# furniture.py also read. One list, three readers -- the region list was
# previously copied into three files and they had already diverged.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from contract import SHEET_REGIONS as SHEET, CARDS_REGIONS as CARDS

# A page declares which it is. Default is microlearning -- the stricter
# bar -- so a page that says nothing is held to the higher standard
# rather than the lower one.
#
#     <!-- drafting-sheet: model -->          working model, SHEET only
#     <!-- drafting-sheet: microlearning -->  SHEET + CARDS
KIND_RE = re.compile(r"<!--\s*drafting-sheet:\s*(model|microlearning)\s*-->")

# Present only when the model has the feature. Checked for drift when
# marked, never required -- a model with no video has no business
# carrying playback.js.
OPTIONAL = [
    "lib/sheet/instruments.css",
    "lib/sheet/instruments.js",
    "lib/sheet/slider.js",       # SVG drag bindings
    "lib/sheet/playback.js",     # narration / video
    "lib/sheet/assess.js",       # scored tasks
]


def regions(text):
    """[(name, start_of_body, end_of_body)] for every marked region."""
    out = []
    for m in OPEN_RE.finditer(text):
        name = m.group(1)
        close = "/* <<< " + name + " */"
        end = text.find(close, m.end())
        if end == -1:
            raise SystemExit("unclosed region %s -- expected %s" % (name, close))
        body = text[m.end():end]
        if body.startswith(NL):
            body = body[1:]
            start = m.end() + 1
        else:
            start = m.end()
        out.append((name, start, end, body))
    return out


def all_models():
    """Every built model page under 55 - Interactive Models.

    Discovered, not listed. A model added to the folder is a model this
    check covers -- the alternative is a list somebody forgets to append
    to, which is the same failure mode as a marker somebody forgets to
    write.
    """
    out = []
    for d in sorted(os.listdir(ROOT)):
        folder = os.path.join(ROOT, d)
        if d == "lib" or not os.path.isdir(folder):
            continue
        for f in sorted(os.listdir(folder)):
            if f.endswith(".html") and not f.startswith("_"):
                out.append(os.path.join(folder, f))
    return out


def main(argv):
    if "--all" in argv:
        pages = all_models()
        bad = []
        for page in pages:
            print("=" * 62)
            print(os.path.relpath(page, ROOT))
            if main([argv[0], page] + [a for a in argv[1:] if a == "--write"]):
                bad.append(os.path.relpath(page, ROOT))
        print("=" * 62)
        if bad:
            print("%d of %d models are NOT conformed to the Drafting Sheet:"
                  % (len(bad), len(pages)))
            for b in bad:
                print("  " + b)
            return 1
        print("all %d models conformed" % len(pages))
        return 0

    if len(argv) < 2:
        print(__doc__)
        return 2
    model = argv[1]
    write = "--write" in argv

    text = io.open(model, encoding="utf-8").read()
    found = regions(text)

    # ABSENCE FAILS. See REQUIRED above for why this is not a style note.
    km = KIND_RE.search(text)
    kind = km.group(1) if km else "microlearning"
    required = SHEET + (CARDS if kind == "microlearning" else [])

    marked = set(name for name, _s, _e, _b in found)
    missing = [r for r in required if r not in marked]
    if missing:
        print("%s: NOT CONFORMED (declared: %s)"
              % (os.path.basename(model), kind))
        for r in missing:
            print("  MISSING   %s" % r)
        for name, _s, _e, _b in found:
            print("  marked    %s" % name)
        print(NL + "This %s does not carry %d of the %d required library "
              "regions." % (kind, len(missing), len(required)))
        if kind == "microlearning" and not km:
            print("It declares no kind, so it is held to the microlearning bar.")
            print("If it is a working model, add:  <!-- drafting-sheet: model -->")
        print("Uniform look and navigation are not a convention here, they are")
        print("this check. Wrap each missing file in the model as:")
        print(NL + "    /* >>> lib/sheet/chrome.css */")
        print("    ...the library file, verbatim...")
        print("    /* <<< lib/sheet/chrome.css */")
        print(NL + "then run with --write to fill them from the library.")
        return 1

    if not found:
        print("%s: no regions and none required -- nothing to sync"
              % os.path.basename(model))
        return 0

    drift, out, cursor = [], [], 0
    for name, start, end, body in found:
        src = os.path.join(ROOT, name.replace("/", os.sep))
        if not os.path.exists(src):
            raise SystemExit("region names %s, which does not exist" % name)
        want = io.open(src, encoding="utf-8").read().rstrip(NL)
        have = body.rstrip(NL)
        status = "ok" if have == want else "DRIFTED"
        if have != want:
            drift.append(name)
        print("  %-26s %s  (%d -> %d bytes)"
              % (name, status, len(have), len(want)))
        out.append(text[cursor:start]); out.append(want + NL)
        cursor = end
    out.append(text[cursor:])

    if not drift:
        print("in sync")
        return 0
    if not write:
        print(NL + "%d region(s) drifted from the library. Re-run with --write to"
              % len(drift))
        print("conform the MODEL to the LIBRARY. If the model's copy is the one")
        print("that is right, edit the library first -- never the other way round.")
        return 1
    io.open(model, "w", encoding="utf-8", newline=NL).write("".join(out))
    print(NL + "written: %d region(s) conformed" % len(drift))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
