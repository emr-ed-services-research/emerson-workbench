# -*- coding: utf-8 -*-
"""What a conformant page must CONTAIN. One list, read by everything.

    from contract import ELEMENTS, SEAM, regions_for

THE POINT. `sync.py` compares embedded code bytes. It proved four
microlearnings "in sync" while they shared exactly two structural
elements with the 657 -- the rail, the sheet border, the theme toggle and
the mobile lesson list were simply absent, and `chrome.js` sat there with
nothing to build. Byte-identical code is not a conformant page.

So the page contract lives here, as data, and three things read it:

    furniture.py      EMITS these elements
    rendercheck.py    FAILS the build when one is missing from the render
    new-micro.py      starts every lesson from the thing that emits them

Add a piece of furniture and you add it here, or the gate will not know
to look for it. That is the intended friction: this file is the single
place the Drafting Sheet's shape is written down.
"""

from __future__ import annotations

# ---------------------------------------------------------------- elements
#
# (selector, why it matters, must_be_visible)
#
# `must_be_visible` is False for things that are correctly hidden until a
# lesson uses them -- the task card, the presenter slot -- and True for the
# furniture that IS the Drafting Sheet. A present-but-display:none rail is
# the same failure as a missing one.

SHEET_ELEMENTS = [
    ("#sheetBorder", "the bordered sheet the drawing sits in", False),
    (".pagehead", "page head; carries the theme toggle", False),
    ("#theme-toggle", "light/dark, bottom right", True),
    ("#indexRail", "THE LESSONS RAIL -- the collapsed strip on the right", True),
    ("#railToggle", "opens the rail; dead without it", False),
    ("#railPanel", "the pane the rail expands into", False),
    ("#railNums", "the numbered strip, built from SECTIONS", False),
    ("#railList", "the lesson list, built from SECTIONS", False),
    ("#railClose", "closes the pane", False),
    ("#playAllBtn", "Play all lessons", False),
    ("#playAllDur", "summed run time; chrome.js writes it unguarded", False),
    ("#mPlayAllBtn", "mobile Play all; chrome.js binds it at every width", False),
    ("#mPlayAllDur", "chrome.js writes it unguarded -- absent throws", False),
    ("#mPlayAllStop", "chrome.js binds it unguarded", False),
    ("#mobileLessons", "mobile lesson list", False),
    ("#statusline", "status text under the sheet", False),
    ("#titleblock", "the bar along the foot", True),
    (".tb-title-main", "the title; .tb-sub/.tb-src are NOT styled", False),
    (".tb-provenance", "competency, bloom and source", False),
]

CARDS_ELEMENTS = [
    ("#cardLayer", "cards.js looks this up by id", False),
    ("#cardLayer .card-inner", "cards.js writes into it; null throws", False),
    ("#taskCard", "practice/assessment card, hidden until used", False),
]

# ------------------------------------------------------------- playback
#
# A page that carries `playback.js` -- the 657's narration engine -- needs
# four more elements and six more bindings. playback.js DEREFERENCES all
# of these without guarding, so a page that declares playback and omits
# one does not degrade, it throws on the first click.
#
# `showLessonTransition()` is the sharp one: the 657 itself later replaced
# `#lessonTransition`, but the extracted copy still reads it and calls
# `.querySelector` on the result. Absent, Play All throws.

PLAYBACK_ELEMENTS = [
    ("#pb-audio", "the narration track playback.js clocks itself from", False),
    ("#cap", "the caption line pbFrame() writes each segment into", False),
    ("#pb-status", "playback.js writes load failures here, unguarded", False),
    ("#lessonTransition", "Play All's interstitial; absent, Play All throws",
     False),
    ("#lessonTransition .lt-num", "showLessonTransition writes it", False),
    ("#lessonTransition .lt-title", "showLessonTransition writes it", False),
]

PLAYBACK_SEAM = [
    ("audio", "playback.js clocks every frame off it"),
    ("capEl", "pbFrame writes the current segment's text"),
    ("curSeg", "which segment is showing"),
    ("firedCues", "cues already fired this segment"),
    ("pendingAdvanceTimer", "Play All's interstitial timer"),
    ("LESSON_TRANSITION_MS", "how long that interstitial holds"),
    ("CHOREO", "per-segment enter/cues/tick -- the page supplies it"),
    ("reset", "the model's neutral state"),
    ("focus", "light these, dim the rest"),
    ("hl", "the annotation layer, or a no-op"),
    ("setInput", "the model's driven input"),
    ("update", "re-render from current state"),
]

# Classes the library styles and a page must NOT invent its own version of.
# `.tb-sub` / `.tb-src` were emitted for weeks and styled by nothing.
FORBIDDEN = [
    (".tb-sub, .tb-src",
     "the library styles .tb-title-main/.tb-title-sub/.tb-provenance; "
     "these are a scaffold mistake that let the title paint over itself"),
]

# ------------------------------------------------------------------- seam
#
# Symbols chrome.js reads or binds but does not define. Every one of these
# has broken a page by being absent.

SEAM = [
    ("SECTIONS", "chrome.js builds the rail from it"),
    ("TIMING", "per-lesson start/duration"),
    ("playing", "chrome.js reads it"),
    ("paused", "chrome.js reads it"),
    ("activeSection", "chrome.js reads it"),
    ("playSection", "called by a rail row"),
    ("stopPlayback", "bound to the stop buttons"),
    ("updateTopicButtons", "called after state changes"),
    ("pbPauseToggle", "playback bar"),
    ("playAllMode", "chrome.js reads it"),
    ("playAllToggle", "bound by reference to both Play all buttons"),
    ("layoutAll", "boot.js and the rail call it"),
    ("bootSheet", "wires the rail, the theme and the resize observer"),
]

# ---------------------------------------------------------------- regions
#
# The embedded library files sync.py holds byte-identical. Kept here so the
# two tiers are described in ONE place; sync.py imports them.

SHEET_REGIONS = [
    "lib/sheet/tokens.css",     # the LOOK, as values
    "lib/sheet/sheet.css",      # the sheet's LAYOUT -- page head, figure row
    "lib/sheet/chrome.css",     # title block, rail, instruments
    "lib/sheet/chrome.js",      # builds the rail from SECTIONS
    "lib/sheet/layout.js",      # responsive pinning -- a dozen rounds of work
    "lib/sheet/boot.js",        # wires the rail, the theme, layoutAll()
]

CARDS_REGIONS = [
    "lib/sheet/cards.css",
    "lib/sheet/cards.js",
]


def elements_for(kind: str = "microlearning", playback: bool = False):
    """Every element a page of this kind must carry."""
    if kind == "model":
        out = list(SHEET_ELEMENTS)
    elif kind == "microlearning":
        out = list(SHEET_ELEMENTS) + list(CARDS_ELEMENTS)
    else:
        raise SystemExit("contract: kind must be 'model' or 'microlearning'")
    return out + list(PLAYBACK_ELEMENTS) if playback else out


def regions_for(kind: str = "microlearning", playback: bool = False):
    """Every embedded library file a page of this kind must carry."""
    if kind == "model":
        out = list(SHEET_REGIONS)
    elif kind == "microlearning":
        out = list(SHEET_REGIONS) + list(CARDS_REGIONS)
    else:
        raise SystemExit("contract: kind must be 'model' or 'microlearning'")
    return out + ["lib/sheet/playback.js"] if playback else out


def seam_for(kind: str = "microlearning", playback: bool = False):
    """Seam symbols. A model has no cards but still drives the rail."""
    return list(SEAM) + list(PLAYBACK_SEAM) if playback else list(SEAM)


# The marker a built page carries when it declares playback. sync.py's
# own `drafting-sheet:` declaration names the TIER; this names the option,
# so the two can be read independently.
PLAYBACK_DECL = "<!-- drafting-sheet-playback -->"

__all__ = ["SHEET_ELEMENTS", "CARDS_ELEMENTS", "FORBIDDEN", "SEAM",
           "SHEET_REGIONS", "CARDS_REGIONS",
           "PLAYBACK_ELEMENTS", "PLAYBACK_SEAM", "PLAYBACK_DECL",
           "elements_for", "regions_for", "seam_for"]
