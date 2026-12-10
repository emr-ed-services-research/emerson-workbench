# -*- coding: utf-8 -*-
"""The Drafting Sheet's MARKUP, copied verbatim from the 657.

    from furniture import skeleton
    html = skeleton(title="Packing Adjustment", asm=..., cards=...)

WHY THIS EXISTS, AND IT IS THE SECOND HALF OF THE 667'S LESSON.

`sync.py` proves a page carries the library's CSS and JS byte-for-byte.
It has never looked at markup. So four microlearnings passed every gate
while sharing exactly TWO structural elements with the 657 --
`#cardLayer` and `#titleblock`. Measured 2026-12-01. Missing: the index
rail and its whole panel, the sheet border, the theme toggle, the mobile
lesson list, the playback bar, the task card, the status line.

The consequences were not cosmetic:

  * `chrome.js` builds the lessons rail from `SECTIONS`, and `scaffold.py`
    already defined `SECTIONS`. The rail was behaviour we shipped and
    markup we forgot -- inert on every page.
  * `layout.js` places the instrument cards against `#asm`'s real
    geometry. No page had an `#asm`, so the file CLAUDE.md rule 3 calls
    "a dozen rounds of work" did nothing at all.
  * With no sheet and no rail, each lesson invented its own page layout
    to fill the space. That is exactly the drift rule 3 exists to stop,
    arrived at from the other direction.

So the Drafting Sheet is CSS + JS + **markup**, and all three live here
now. A model supplies its drawing and its cards; it does not supply the
furniture, and it must not re-approximate it.

WHAT IS 657-SPECIFIC AND IS NOT HERE. The pressure band, the bench-set
adjuster, the animator panel and the physics reference are that model's
own instruments. `index_rail(refs=...)` takes reference links as an
argument so a model adds its own without editing this file.
"""

from __future__ import annotations

NL = chr(10)


def theme_boot(key: str = "sheet-theme") -> str:
    """Restores the saved theme BEFORE first paint.

    Inline and synchronous on purpose: deferred, the page paints in the
    wrong theme and then flips, which reads as a bug.
    """
    return NL.join([
        "<script>",
        "(function(){",
        "  try{",
        "    var saved = localStorage.getItem('" + key + "');",
        "    if (saved === 'light' || saved === 'dark')",
        "      document.documentElement.setAttribute('data-theme', saved);",
        "  }catch(e){}",
        "})();",
        "</script>",
    ])


def pagehead(title: str) -> str:
    """The page's own heading and the theme toggle, as the 657 has them."""
    return NL.join([
        '<div class="pagehead">',
        "<h1>" + title + "</h1>",
        '<button id="theme-toggle" title="Toggle light/dark mode"'
        ' aria-label="Toggle light/dark mode">',
        '  <span id="theme-glyph" aria-hidden="true">&#9680;</span>'
        '<span class="theme-label"></span>',
        "</button>",
        "</div>",
    ])


def index_rail(refs=None, presenter: bool = True) -> str:
    """The collapsed strip that expands into the lessons pane.

    `chrome.js` fills `#railNums` and `#railList` from `SECTIONS`; nothing
    here is populated by hand. `refs` is a list of (id, label) for a
    model's own reference links -- the 657 passes its Physics panel.
    """
    out = [
        '<nav id="indexRail" aria-label="Lessons">',
        '  <button id="railToggle" class="rail-toggle" aria-expanded="false"'
        ' aria-controls="railPanel" aria-label="Open lesson list"'
        ' title="Lessons">',
        '    <svg viewBox="0 0 18 18" width="16" height="16"'
        ' aria-hidden="true"><path d="M3 4.5h12M3 9h12M3 13.5h12"'
        ' stroke="currentColor" stroke-width="1.6"'
        ' stroke-linecap="round"/></svg>',
        "  </button>",
        '  <div class="rail-label" aria-hidden="true">Lessons</div>',
        '  <div id="railNums" class="rail-nums"></div>',
        '  <div id="railPanel" class="rail-panel" aria-hidden="true">',
        '    <div class="rail-panel-head"><h2>Lessons</h2>'
        '<button id="railClose" class="rp-close">Close</button></div>',
    ]
    if presenter:
        out += [
            "",
            "    <!-- The presenter sits IN the pane, not floating over the",
            "         drawing: on the 657 it overlapped the spring adjuster,",
            "         the very part the lesson asks you to operate. Hidden",
            "         until a lesson has a presenter track. -->",
            '    <div id="presenterSlot" hidden>',
            '      <video id="pb-video" playsinline preload="auto"></video>',
            '      <div id="pbBar" role="slider" tabindex="0"'
            ' aria-label="Playback position" aria-valuemin="0"'
            ' aria-valuemax="100" aria-valuenow="0"><i id="pbFill"></i></div>',
            '      <div id="pbCtl">',
            '        <button type="button" id="pbCC" aria-pressed="false"'
            ' title="Captions">CC</button>',
            '        <span id="pbTime"></span>',
            "      </div>",
            "    </div>",
        ]
    out += [
        '    <div class="row-wrap">',
        '      <button type="button" id="playAllBtn"'
        ' class="play-all-btn sop-topic" data-label="Play all lessons">',
        '        <span class="num">&#9654;</span>'
        '<span class="label">Play all lessons</span>'
        '<span class="dur" id="playAllDur"></span>',
        "      </button>",
        '      <button type="button" id="playAllStop" class="row-stop"'
        ' aria-label="Stop" hidden>&#10005;</button>',
        "    </div>",
        '    <p id="courseProgress"></p>',
        '    <ol id="railList" class="rp-list"></ol>',
    ]
    for ref_id, label in (refs or []):
        if not out[-1].startswith("    <hr"):
            out.append('    <hr class="rail-divider">')
            out.append('    <div class="rail-refs-head">References</div>')
        out.append('    <button type="button" class="rail-ref-link" id="'
                   + ref_id + '">' + label + "</button>")
    out += ["  </div>", "</nav>"]
    return NL.join(out)


def mobile_lessons() -> str:
    """The mobile lesson list and its own Play All row.

    Not optional, and not only for mobile: `chrome.js:buildTopicList()`
    dereferences `#mPlayAllDur`, `#mPlayAllBtn` and `#mPlayAllStop`
    unguarded at every width. Omitting them throws
    "Cannot set properties of null" before the rail is ever built --
    which is precisely how the template proof first rendered an empty
    rail with a dead toggle. Both are hidden by default and turned on
    for mobile.

    THE PLAY ALL ROW USED TO HAVE NO DISPLAY RULE AT ALL. Only the
    `<ul>` was hidden, and the row showed at every width -- invisible
    purely because the viewport-height `.row` above it pushed it off
    the bottom of the page. Collapsing that row on a page with no
    drawing (2026-12-10) brought it straight to the top left corner,
    which is how it was found.
    """
    return NL.join([
        # IDENTIFIED so the desktop rule can hide it. `.row-wrap` is a
        # shared class -- the desktop rail uses it too -- so hiding the
        # class would take the rail's rows with it.
        '<div class="row-wrap" id="mPlayAllRow">',
        '  <button type="button" id="mPlayAllBtn"'
        ' class="play-all-btn mobile-lesson-row" data-label="Play all lessons">',
        '    <span class="num">&#9654;</span>'
        '<span class="label">Play all lessons</span>'
        '<span class="dur" id="mPlayAllDur"></span>',
        "  </button>",
        '  <button type="button" id="mPlayAllStop" class="row-stop"'
        ' aria-label="Stop" hidden>&#10005;</button>',
        "</div>",
        '<ul id="mobileLessons" aria-label="Lessons"></ul>',
    ])


def task_card() -> str:
    """Practice/assessment card. Hidden until a lesson has tasks."""
    return NL.join([
        '<div id="taskCard" hidden>',
        '  <div class="tc-head">',
        '    <span class="tc-eyebrow" id="tcEyebrow">Practice</span>',
        '    <span class="tc-count" id="tcCount"></span>',
        "  </div>",
        '  <p class="tc-statement" id="tcStatement"></p>',
        '  <p class="tc-feedback" id="tcFeedback"></p>',
        '  <div class="tc-actions">',
        '    <button type="button" id="tcCheck" class="tc-btn tc-primary">'
        "Check</button>",
        '    <button type="button" id="tcMode" class="tc-btn">'
        "Start assessment</button>",
        "  </div>",
        '  <div class="tc-actions tc-actions-minor">',
        '    <button type="button" id="tcWatch" class="tc-btn tc-quiet">'
        "Watch again</button>",
        '    <button type="button" id="tcDone" class="tc-btn tc-quiet">'
        "Leave task</button>",
        "  </div>",
        "</div>",
    ])


def card_layer() -> str:
    """cards.js looks this up by id and queries two children inside it."""
    return NL.join([
        '<div id="cardLayer" aria-hidden="true">',
        '  <div class="card-stage"></div>',
        '  <div class="card-inner"></div>',
        "</div>",
    ])


def titleblock(title: str, subtitle: str, provenance: str) -> str:
    """The bar along the foot. chrome.css styles .tb-title-main /
    .tb-title-sub / .tb-provenance; layout.js centres .tb-title on the
    figure. Emit this shape or the title paints over its own subtitle."""
    return NL.join([
        '<div id="titleblock">',
        '  <div class="tb-brand">EMERSON</div>',
        '  <div class="tb-title">',
        '    <div class="tb-title-main">' + title + "</div>",
        '    <div class="tb-title-sub">' + subtitle + "</div>",
        "  </div>",
        '  <div class="tb-provenance">' + provenance + "</div>",
        "</div>",
    ])


def figure(asm: str, viewbox: str, cards: str = "") -> str:
    """The drawing, centred in the sheet, as `#asm`.

    The id is not decorative: `layout.js` measures `#asm`'s real bounding
    box to place the instrument cards and to centre the title. A lesson
    whose working area is not a drawing passes `asm=""` and puts its
    content in `cards`.
    """
    # A PAGE WITH NO DRAWING MUST NOT RESERVE A DRAWING'S WORTH OF
    # SPACE. `.row` is `height:100vh` on desktop so the drawing owns the
    # viewport; with no `asm` it reserved a whole empty screen and the
    # page's own content landed below it -- unreachable, because the
    # same rule sets `body{overflow:hidden}`. Measured 2026-12-10 on
    # Actuator Sizing Inputs: `.row` 884px tall and empty, `.sz` at
    # y=884 with 1929px of calculator nobody could scroll to. Both gates
    # passed it, because neither looks at whether the LESSON is on
    # screen.
    #
    # The marker goes in the markup rather than being sniffed in CSS so
    # the rule is plain and `:has()` is not needed.
    out = ['<div class="row%s">' % ("" if asm else " row--nofig")]
    if asm:
        out += ['<div class="fig">',
                '<svg id="asm" viewBox="' + viewbox + '">',
                asm,
                "</svg>",
                "</div>"]
    if cards:
        out.append(cards)
    out.append("</div>")
    return NL.join(out)


def playback_furniture() -> str:
    """The four elements `playback.js` dereferences without guarding.

    Lifted from the 657: `#pb-audio` is its narration track, `#cap` the
    caption line, `#pb-status` where a load failure is reported. The
    interstitial is the one worth naming -- the 657 later replaced its
    own `#lessonTransition`, but the extracted engine still reads it and
    calls `.querySelector` on the result, so Play All throws on a page
    that leaves it out. Emitted hidden; playback.js adds `.visible`.
    """
    return NL.join([
        '<audio id="pb-audio" preload="auto"></audio>',
        '<div id="cap"></div>',
        '<span class="readout" id="pb-status"></span>',
        '<div id="lessonTransition">',
        '  <div class="lt-num"></div>',
        '  <div class="lt-title"></div>',
        '</div>',
    ])


def skeleton(title: str, subtitle: str, provenance: str,
             asm: str = "", viewbox: str = "0 0 1480 2250",
             cards: str = "", body: str = "",
             refs=None, presenter: bool = True,
             theme_key: str = "sheet-theme",
             playback: bool = False) -> str:
    """The whole page skeleton, in the 657's own order.

    `body` is for content that is not a drawing and not an instrument
    card. It is wrapped in `.work`, and on a page with no drawing that
    wrapper takes the sheet's own box and scrolls inside it -- see
    `.work--sheet` in sheet.css. Before 2026-12-10 it was emitted bare
    and a calculator fell off the bottom of the page.
    """
    parts = [
        theme_boot(theme_key),
        '<div id="sheetBorder"></div>',
        pagehead(title),
        figure(asm, viewbox, cards),
    ]
    if body:
        parts.append('<div class="work%s">%s%s%s</div>'
                     % ("" if asm else " work--sheet", NL, body, NL))
    parts += [
        mobile_lessons(),
        index_rail(refs, presenter),
        task_card(),
        '<div id="statusline"></div>',
        card_layer(),
        titleblock(title, subtitle, provenance),
    ]
    if playback:
        parts.append(playback_furniture())
    return (NL + NL).join(parts)


__all__ = ["skeleton", "theme_boot", "pagehead", "index_rail",
           "mobile_lessons", "task_card", "playback_furniture",
           "card_layer", "titleblock", "figure"]
