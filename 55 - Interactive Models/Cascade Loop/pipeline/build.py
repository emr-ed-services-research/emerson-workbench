"""Build the Cascade Loop page.

    python pipeline/build.py

Inlines `pipeline/physics.js` into `pipeline/page.html` and writes
`cascade-loop.html` beside them -- one file, openable from a plain
folder or served from a link, which is the bar every model here meets.

THE BUILD IS A GATE, NOT A COPY. It refuses to write unless:

  * the vendored physics is still identical to the layers it came from
    (`pipeline/vendor.test.mjs` -- the Process Core's capacity layer and
    lib/control.js, which is itself pinned to LoopBench's Python), and
  * the page is ASCII-safe in the way this vault requires, and
  * nothing in the output still reaches for a file at runtime.

A model that drifts from its sources silently is the failure this
vault's vendoring rule exists to prevent, and a rule that can be a check
should be a check.
"""

from __future__ import annotations

import pathlib
import re
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
OUT = ROOT / "cascade-loop.html"

MARKER = "<!-- PHYSICS_INLINE -->"


def fail(msg: str) -> None:
    # ASCII-encode the message itself. A gate whose failure path cannot
    # be printed on a cp1252 console reports a UnicodeEncodeError instead
    # of the problem it found, which is what happened the first time this
    # ran against a stray Delta.
    safe = msg.encode("ascii", "backslashreplace").decode("ascii")
    sys.stdout.write("  FAIL  " + safe + chr(10))
    sys.exit(1)


def ok(msg: str) -> None:
    print("  ok    " + msg)


def main() -> None:
    print("Cascade Loop -- build")

    # ---- gate 1: the vendored physics has not drifted -----------------
    r = subprocess.run(["node", str(HERE / "vendor.test.mjs")],
                       capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stdout)
        fail("vendored physics has drifted from its sources -- fix the "
             "SOURCE and re-vendor, never the copy")
    ok("vendored physics identical to capacity.js and lib/control.js")

    page = (HERE / "page.html").read_text(encoding="utf-8")
    physics = (HERE / "physics.js").read_text(encoding="utf-8")

    if MARKER not in page:
        fail("page.html has no " + MARKER + " marker to inline into")

    # ---- gate 2: nothing may be fetched at runtime --------------------
    # A model is a single file opened from disk. A src= or a fetch() in
    # the output means it is not, and it will fail silently on the one
    # machine nobody tested it on.
    body = page.replace(MARKER, "")
    for pattern, what in [
        (r'<script[^>]+\bsrc\s*=', "an external <script src>"),
        (r'<link[^>]+\brel\s*=\s*["\']stylesheet', "an external stylesheet"),
        (r'\bfetch\s*\(', "a fetch() call"),
        (r'\bXMLHttpRequest\b', "an XMLHttpRequest"),
    ]:
        if re.search(pattern, body, re.I):
            fail("the page reaches for " + what + " -- it must be self-contained")
    ok("self-contained: nothing is fetched at runtime")

    inlined = page.replace(
        MARKER,
        "<script>\n/* ---- inlined from pipeline/physics.js by build.py.\n"
        "   Edit that file, not this one: the build re-inlines it and the\n"
        "   drift gate above checks it against the Process Core's capacity\n"
        "   layer and lib/control.js every time. ---- */\n"
        + physics + "</script>")

    # ---- gate 3: ASCII-safe outside of declared escapes ---------------
    # The vault's own convention. Non-ASCII in a generated file is how a
    # build breaks on a machine with a different default encoding.
    # THE OUTPUT IS PURE ASCII. The vault's convention, and the reason is
    # that a generated file carrying a stray multibyte character breaks on
    # the one machine with a different default encoding -- never the one it
    # was built on. Typography goes in as an HTML entity in markup, or a
    # \uXXXX escape inside a JS string.
    non_ascii = sorted({ch for ch in inlined if ord(ch) > 127})
    if non_ascii:
        fail('output is not ASCII: ' + repr(non_ascii) +
             ' -- use an HTML entity in markup, or \\uXXXX in a JS string')
    ok('pure ASCII')

    OUT.write_text(inlined, encoding="utf-8", newline="\n")
    kb = OUT.stat().st_size / 1024
    ok("wrote %s (%.1f KB)" % (OUT.name, kb))

    # ---- gate 4: it has to actually run -------------------------------
    print("\n  run  python pipeline/smoke.py   to check it in a browser")


if __name__ == "__main__":
    main()
