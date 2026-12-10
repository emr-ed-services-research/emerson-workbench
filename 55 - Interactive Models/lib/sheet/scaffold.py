# -*- coding: utf-8 -*-
"""Emit a conformant standalone microlearning page.

    from scaffold import build
    build(out="packing-adjustment.html", spec=SPEC)

WHY A SCAFFOLD AND NOT FOUR PAGES.

Four microlearnings were commissioned at once. Writing four page shells
is four chances to diverge, and divergence is exactly what cost the 667 --
see rule 3 in this folder's CLAUDE.md. One scaffold, four content specs:
the shell is then not a thing anyone can get wrong, because nobody writes
it twice.

WHAT IT GUARANTEES

  * `<!-- drafting-sheet: microlearning -->` is declared, so sync.py
    holds the page to the five-region bar rather than the three.
  * All five regions are injected WHOLE and wrapped, via inject.py, so
    `python lib/sheet/sync.py <page>` passes by construction.
  * The SEAM chrome.js documents -- SECTIONS, TIMING, playSection(),
    stopPlayback(), updateTopicButtons(), playing, paused,
    activeSection -- exists before chrome.js runs. chrome.js throws
    without it, which is how a page can be perfectly conformant and
    still be blank.
  * `#cardLayer` exists, which is the one element cards.js looks up.

WHAT IT DOES NOT DO

No physics, no drawing, no lesson. Those are the spec's `body` and
`script`, authored per topic. A scaffold that tried to generalise the
teaching would be a template, and templates are how every model ends up
looking like a slightly worse version of the last one.
"""

from __future__ import annotations

import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from inject import declaration, sheet_regions          # noqa: E402
from furniture import skeleton                         # noqa: E402
from contract import PLAYBACK_DECL                     # noqa: E402

NL = chr(10)


def build(out: str, spec: dict) -> str:
    """Write the page. Returns the path written.

    spec keys:
      kicker      e.g. "FISHER 657"            -- over the title on the cover
      title       e.g. "Packing Adjustment"
      subtitle    e.g. "Interactive Microlearning"
      lessons     [{name, seconds}]            -- one entry for a single-topic
      welcome     {body: [paragraph, ...]}     -- cover copy
      outro       {kicker, title, body}        -- the card the end returns to
      competency  the id this serves           -- printed in the title block
      bloom       its level, read from a curriculum, never decided here
      source      provenance line for the title block
      body        HTML for the working area
      script      the page's own JS, runs after the library
      head        optional extra <style> or <link>
      playback    True to carry lib/sheet/playback.js -- the 657's
                  narration engine. The no-op stubs below are then NOT
                  emitted, because playback.js defines the real ones and
                  `let playAllMode` twice is a SyntaxError, not a
                  shadow. A page that declares playback must supply the
                  seam playback.js documents; contract.PLAYBACK_SEAM
                  lists it and rendercheck fails without it.

    A lesson may carry `segments` instead of a single `seconds`:

        {"name": "Identification", "segments": [
            {"text": "...", "seconds": 7.4}, ...]}

    TIMING then has one entry PER SEGMENT and each SECTION spans its
    own range, which is what CHOREO indexes against. Without segments
    the old shape is unchanged: one TIMING entry per lesson.
    """
    for key in ("kicker", "title", "lessons", "competency", "bloom", "source"):
        if key not in spec:
            raise SystemExit("scaffold: spec is missing %r" % key)
    if not spec["lessons"]:
        raise SystemExit("scaffold: a microlearning needs at least one lesson")

    playback = bool(spec.get("playback"))
    r = sheet_regions("microlearning", playback)
    lessons = spec["lessons"]

    # THE SEAM. chrome.js reads these; they must exist before it does.
    # TIMING is per-lesson start/duration in seconds -- for a single-topic
    # microlearning with no narration track it is one entry whose duration
    # is the authored estimate, which is what the cover's run time shows.
    sections, timing, t = [], [], 0.0
    for les in lessons:
        segs = les.get("segments")
        if segs:
            start = len(timing)
            for sg in segs:
                timing.append({"start": round(t, 3),
                               "duration": float(sg["seconds"]),
                               "text": sg.get("text", "")})
                t += float(sg["seconds"])
            sections.append({"name": les["name"], "startIdx": start,
                             "endIdx": len(timing) - 1,
                             "audioSrc": les.get("audioSrc", "")})
        else:
            secs = float(les.get("seconds", 0))
            sections.append({"name": les["name"], "startIdx": len(timing),
                             "endIdx": len(timing),
                             "audioSrc": les.get("audioSrc", "")})
            timing.append({"start": round(t, 3), "duration": secs,
                           "text": les.get("name", "")})
            t += secs

    seam_lines = [
        "/* ---- the SEAM chrome.js documents. Declared before it runs. ---- */",
        "const SECTIONS = " + json.dumps(sections, indent=2) + ";",
        "const TIMING   = " + json.dumps(timing, indent=2) + ";",
        "let playing = false, paused = false, activeSection = -1;",
        "",]
    if playback:
        seam_lines += [
            "/* ---- playback.js's own bindings ----",
            "   It declares functions only; every name below is one it",
            "   dereferences at call time and does not define. `audio` is",
            "   `let` on purpose: a page with no rendered narration",
            "   replaces it with a clock of its own and nothing else in",
            "   the engine changes. */",
            "const capEl = document.getElementById('cap');",
            "let audio = document.getElementById('pb-audio');",
            "let curSeg = -1, firedCues = [], pendingAdvanceTimer = null;",
            "const LESSON_TRANSITION_MS = 3000;",
            "let playAllMode = false;",
            "",
        ]
        seam = NL.join(seam_lines)
    else:
        seam = NL.join(seam_lines + [
        "/* A single-topic microlearning has nothing to play unless the page",
        "   overrides these. Defined as no-ops rather than left undefined, so",
        "   chrome.js's rail renders instead of throwing on the first click. */",
        "function playSection(idx){ activeSection = idx; "
        "if (window.onPlaySection) window.onPlaySection(idx); }",
        "function stopPlayback(){ playing = false; paused = false; "
        "activeSection = -1; }",
        "function updateTopicButtons(){ "
        "if (window.onTopicButtons) window.onTopicButtons(); }",
        "function pbPauseToggle(){ paused = !paused; }",
        "",
        "/* chrome.js reads playAllMode and binds playAllToggle by reference",
        "   on BOTH the rail button and the mobile one. Neither is defined in",
        "   chrome.js -- the 657 defines them -- so without these the rail",
        "   throws before it is built and the toggle never wires up. */",
        "let playAllMode = false;",
        "function playAllToggle(){",
        "  if (playAllMode){ playAllMode = false; stopPlayback(); }",
        "  else { playAllMode = true; playSection(0); }",
        "  updateTopicButtons();",
        "}",
    ])

    welcome = spec.get("welcome", {}) or {}
    outro = spec.get("outro", {}) or {}
    cover = NL.join([
        "/* THE PAGE OPENS HERE. */",
        "const LESSON_SET = {",
        "  welcome: " + json.dumps({
            "kicker": spec["kicker"],
            "title": spec["title"],
            "body": welcome.get("body", []),
        }, indent=2) + ",",
        "  outro: " + json.dumps({
            "kicker": outro.get("kicker", "Complete"),
            "title": outro.get("title", spec["title"]),
            "body": outro.get("body", []),
        }, indent=2) + ",",
        "};",
        "function openCover(){",
        "  Cards.show({",
        "    role: 'welcome',",
        "    kicker: LESSON_SET.welcome.kicker,",
        "    title: LESSON_SET.welcome.title,",
        "    body: LESSON_SET.welcome.body,",
        "    list: SECTIONS.map(s => s.name),",
        "    actions: [{ label: 'Begin', primary: true,"
        " onClick: function(){ Cards.hide(); } }],",
        "  });",
        "}",
    ])

    html = NL.join([
        "<!doctype html>",
        '<html lang="en" data-theme="dark">',
        "<head>",
        declaration("microlearning"),
        # Names the OPTION, separately from the tier above, so sync.py and
        # rendercheck.py can each read the one they care about.
        (PLAYBACK_DECL if playback else ""),
        '<meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width, initial-scale=1">',
        # The typeface --display names. Without it every model silently
        # falls back to Arial Narrow and stops looking like the 657.
        '<link rel="preconnect" href="https://fonts.googleapis.com">',
        '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>',
        '<link href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:'
        'wght@400;500;600;700&family=Caveat:wght@400;600;700&display=swap" '
        'rel="stylesheet">',
        "<title>" + spec["title"] + " &mdash; " + spec["kicker"] + "</title>",
        "<style>",
        r["tokens_css"],
        "</style>",
        "<style>",
        r["sheet_css"],
        "</style>",
        "<style>",
        r["chrome_css"],
        "</style>",
        "<style>",
        r["cards_css"],
        "</style>",
        spec.get("head", ""),
        "</head>",
        "<body>",
        "",
        # THE DRAFTING SHEET'S MARKUP. Not assembled here -- the 657's
        # own skeleton, emitted by furniture.py: sheet border, pagehead
        # and theme toggle, the figure row with #asm, the mobile lesson
        # list, the index rail, the task card, the status line, the card
        # layer and the title block, in that order.
        #
        # Before 2026-12-01 this function emitted only #cardLayer and
        # #titleblock, so every scaffolded page shared exactly two
        # structural elements with the 657 and each lesson invented its
        # own layout to fill the gap. sync.py could not see it: it
        # compares embedded CSS and JS, never markup.
        skeleton(
            title=spec["title"],
            subtitle=spec.get("subtitle", "Interactive Microlearning"),
            provenance=(spec["competency"] + " &middot; " + spec["bloom"]
                        + "<br>" + spec["source"]),
            asm=spec.get("asm", ""),
            viewbox=spec.get("viewbox", "0 0 1480 2250"),
            cards=spec.get("cards", ""),
            body=spec.get("body", ""),
            refs=spec.get("refs"),
            presenter=spec.get("presenter", True),
            theme_key=spec.get("theme_key", "sheet-theme"),
            playback=playback,
        ),
        "",
        "<script>",
        seam,
        "</script>",
        "",
        "<script>",
        r["chrome_js"],
        "</script>",
        "",
        "<script>",
        r["cards_js"],
        "</script>",
        "",
        "<script>",
        r["layout_js"],
        "</script>",
        "",
        "<script>",
        r["boot_js"],
        "</script>",
        "",
        # The 657's narration engine, when the page declares it. After
        # boot_js so the stubs it replaces were never emitted, before the
        # page's own script, which supplies its seam.
        ("<script>" + NL + r["playback_js"] + NL + "</script>"
         if playback else ""),
        "",
        "<script>",
        cover,
        "</script>",
        "",
        "<script>",
        spec.get("script", ""),
        "",
        "/* The sheet boots LAST: buildTopicList() reads SECTIONS and",
        "   layoutAll() calls the page's own layoutTopBar()/update() if it",
        "   has them, so both must already be defined. */",
        "bootSheet({ themeKey: " + repr(spec.get("theme_key", "sheet-theme"))
        .replace("'", '"') + " });",
        "openCover();",
        "</script>",
        "",
        "</body>",
        "</html>",
        "",
    ])

    io.open(out, "w", encoding="utf-8", newline=NL).write(html)
    return out


__all__ = ["build"]
