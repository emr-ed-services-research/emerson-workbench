# -*- coding: utf-8 -*-
"""Put a library file into a model page so `sync.py` can hold it there.

    from inject import region, sheet_regions

    html = TEMPLATE % {"chromeCss": region("chrome.css"), ...}

WHY THIS EXISTS, AND IT IS THE WHOLE STORY OF THE 667's DRIFT.

`sync.py` compares a marked region against the WHOLE library file. The
667's build injected SLICES:

    _cjs  = _cjs[_cjs.index("function sectionDuration"):]   # header gone
    _sld  = _sld[_sld.index("function bindHSlider"):]
    _ccss = chrome.css + instruments.css                     # merged

A slice can never equal the whole file, so the regions could never be
marked, so `sync.py` found nothing to compare, so it returned 0 and
passed. Measured 2026-11-30: the 667 carried zero marked regions. Nothing
mechanical was holding it to the 657 -- Franz was the check, by eye, on
every pass, and said so repeatedly.

So this module injects files WHOLE, wrapped in the markers `sync.py`
looks for. The cost is the library's own header comments riding along in
the page. That is the right trade: a header is a few hundred bytes in a
multi-megabyte page, it makes the page say where its code came from, and
it makes "copied verbatim" literally true rather than aspirational.

WHAT A BUILD MUST NOT DO AFTERWARDS. Do not slice, concatenate, reformat
or percent-escape the returned text. If a build needs two stylesheets it
emits two regions, not one merged region. If a template needs a literal
percent it should not be a `%`-format template.
"""

from __future__ import annotations

import io
import os

HERE = os.path.dirname(os.path.abspath(__file__))


def region(name: str) -> str:
    """The library file, whole, wrapped in sync.py's markers.

    `name` may be bare (`chrome.css`) or library-relative
    (`lib/sheet/chrome.css`); both resolve to the same file and both emit
    the library-relative marker, which is what sync.py matches on.
    """
    bare = name.split("/")[-1]
    path = os.path.join(HERE, bare)
    if not os.path.exists(path):
        raise SystemExit("inject: no library file named " + bare)
    body = io.open(path, encoding="utf-8").read().rstrip(chr(10))
    tag = "lib/sheet/" + bare
    nl = chr(10)
    return ("/* >>> " + tag + " */" + nl
            + body + nl
            + "/* <<< " + tag + " */")


def sheet_regions(kind: str = "microlearning",
                  playback: bool = False) -> dict:
    """Every region a page of this kind is required to carry.

    Returns a dict keyed by the bare filename with dots replaced, so a
    template can take them by name:

        TEMPLATE % sheet_regions("microlearning")
        ...
        <style>%(chrome_css)s</style>

    `kind` must match the page's own `<!-- drafting-sheet: ... -->`
    declaration, or sync.py will ask for regions the build did not emit.
    """
    # contract.py owns the tier lists -- see its header
    import sys
    sys.path.insert(0, HERE)
    from contract import regions_for
    from_sheet = [r.split("/")[-1] for r in regions_for(kind, playback)]
    return {f.replace(".", "_"): region(f) for f in from_sheet}


def declaration(kind: str = "microlearning") -> str:
    """The HTML comment sync.py reads to decide which tier applies."""
    if kind not in ("model", "microlearning"):
        raise SystemExit("inject: kind must be 'model' or 'microlearning'")
    return "<!-- drafting-sheet: " + kind + " -->"


__all__ = ["region", "sheet_regions", "declaration"]
