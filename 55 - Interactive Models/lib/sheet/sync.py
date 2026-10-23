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
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.dirname(HERE)                      # .../lib
ROOT = os.path.dirname(LIB)                      # .../55 - Interactive Models
NL = chr(10)

OPEN_RE = re.compile(r"/\* >>> (lib/sheet/[A-Za-z0-9_.-]+) \*/")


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


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    model = argv[1]
    write = "--write" in argv

    text = io.open(model, encoding="utf-8").read()
    found = regions(text)
    if not found:
        print("%s: no /* >>> lib/sheet/... */ regions -- nothing to sync"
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
