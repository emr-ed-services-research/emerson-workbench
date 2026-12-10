# -*- coding: utf-8 -*-
"""Check every interactive model and microlearning in this folder.

    python check.py              every page
    python check.py "Packing Adjustment/packing-adjustment.html"

ONE COMMAND, because two commands means one of them stops being run.
It runs both gates over every page and prints one verdict:

    sync.py          the embedded library files are byte-identical
    rendercheck.py   the built page renders, with the full page contract

A page that passes both is conformant to the Drafting Sheet in code AND
in shape. Before 2026-12-01 only the first existed, and four
microlearnings passed it while missing the lessons rail entirely.

Exit code is non-zero if anything fails, so this is usable as a gate.
"""

from __future__ import annotations

import glob
import io
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SHEET = os.path.join(HERE, "lib", "sheet")
sys.path.insert(0, SHEET)

# Pages that are deliberately not conformant, with the reason. Anything
# here is REPORTED, never silently skipped -- a suppressed failure is how
# the 667's drift survived for months.
KNOWN = {
    "Fisher 657 Working Model/657-working-model.html":
        "the baseline. Carries its own copies of everything the library "
        "was extracted FROM; conforming it would mean editing Tom's "
        "shipped artifact.",
    "Fisher 667 Working Model/667-working-model.html":
        "its build still slices library files before injecting them, so a "
        "region can never match. Migrate it to inject.py.",
    "Cascade Loop/cascade-loop.html":
        "built with its own chrome before the sheet was extractable. "
        "Needs rebuilding on the template.",
}


def pages():
    out = []
    for d in sorted(os.listdir(HERE)):
        full = os.path.join(HERE, d)
        if not os.path.isdir(full) or d.startswith((".", "_", "lib")):
            continue
        for p in sorted(glob.glob(os.path.join(full, "*.html"))):
            if not os.path.basename(p).startswith("_"):
                out.append(p)
    return out


def rel(p):
    return os.path.relpath(p, HERE).replace(os.sep, "/")


def main(argv) -> int:
    targets = [os.path.abspath(a) for a in argv] if argv else pages()
    if not targets:
        print("check: no pages found")
        return 1

    from rendercheck import check as render_check

    bad, known_bad, offsheet = [], [], []
    for p in targets:
        name = rel(p)
        problems = []

        # A PAGE MAY DECLARE ITSELF OFF THE SHEET, and some should be.
        # A proof or a sandbox exists to be argued with before anything
        # is built; holding it to the Drafting Sheet would mean dressing
        # it as a product first, which defeats the point.
        #
        # It has to SAY SO, in the same place the tier is declared. The
        # marker is the audit trail: grep it and you have every page
        # that opted out, which a filename convention would not give
        # you and which nobody could dodge by accident.
        head = io.open(p, encoding="utf-8").read(4096)
        if "<!-- drafting-sheet: none -->" in head:
            offsheet.append(name)
            print("  OFF   " + name)
            print("          declares itself off the sheet: a proof or a "
                  "sandbox, not a product page")
            continue

        r = subprocess.run([sys.executable, os.path.join(SHEET, "sync.py"), p],
                           capture_output=True, text=True)
        if r.returncode:
            for line in r.stdout.strip().splitlines():
                line = line.strip()
                if line and not line.endswith(".html"):
                    problems.append("sync: " + line)

        problems += ["render: " + x for x in render_check(p)]

        if not problems:
            print("  ok    " + name)
        elif name in KNOWN:
            known_bad.append(name)
            print("  KNOWN " + name)
            print("          " + KNOWN[name])
            print("          (%d finding(s), not counted as a failure)"
                  % len(problems))
        else:
            bad.append(name)
            print("  FAIL  " + name)
            for x in problems[:14]:
                print("          " + x)
            if len(problems) > 14:
                print("          ... and %d more" % (len(problems) - 14))

    print()
    if offsheet:
        print("  %d page(s) declared off the sheet: %s"
              % (len(offsheet), ", ".join(offsheet)))
    print("  %d checked, %d failing, %d known-exempt"
          % (len(targets), len(bad), len(known_bad)))
    if known_bad:
        print("  Known-exempt pages are listed in KNOWN at the top of this"
              " file, with the reason. Fix one, delete its entry.")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
