# -*- coding: utf-8 -*-
"""Load a built page in a real browser and fail the build if it is wrong.

    python lib/sheet/rendercheck.py "<Model>/<model>.html"
    python lib/sheet/rendercheck.py --all

WHY THIS EXISTS.

`sync.py` proves a page carries the library's code byte-for-byte. It
cannot prove the page WORKS. Three defects shipped past it on
2026-11-30, all four pages conformed and green:

  * `hidden` set on an SVG <g> does nothing -- the attribute works
    through a UA stylesheet rule scoped to the HTML namespace. The
    Packing Adjustment page displayed its green BOTTOMED stop mark
    permanently, including while its own readouts said the follower was
    free. The drawing contradicted the lesson.
  * `scaffold.py` emitted `.tb-sub` / `.tb-src`, classes the library has
    never styled, so the absolutely-positioned title painted on top of
    its own subtitle.
  * `--sheet-inset` and `--tb-h` were used 25 times in `chrome.css` and
    defined nowhere in `lib/`. An undefined custom property with no
    fallback makes the whole declaration invalid, so the fixed title
    block fell to its static position -- off the bottom of the page.

Every one of those is invisible to a text diff and obvious in a render.
Rule 5 in the vault's CLAUDE.md says never claim a page renders clean
without naming the view inspected; this names it, and checks it.

WHAT IT CHECKS. Console errors, the page contract the scaffold
guarantees, and the title block actually being placed. It does not and
cannot check that a lesson teaches the right thing.

NO SILENT SKIP. If Chrome cannot be found this FAILS. A guard whose
default is pass is a comment -- that is the exact lesson `sync.py`
already learned the hard way (see rule 3).
"""

from __future__ import annotations

import glob
import io
import json
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
MODELS = os.path.dirname(os.path.dirname(HERE))

CHROME = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
]

# Injected into a COPY of the page. Dismisses the cover, then reports on
# the things that have actually broken here before.
PROBE = """
<script>
/* Installed FIRST, before anything else can throw. Chrome logs an
   uncaught exception as INFO:CONSOLE, not ERROR:CONSOLE -- measured
   2026-11-30, when a deliberately broken page with a ReferenceError
   passed this check. Catching it in the page is namespace-correct and
   does not depend on how Chrome happens to label its log lines. */
window.__pageErrors = [];
window.addEventListener('error', function(e){
  window.__pageErrors.push('uncaught: ' + (e.message || e.type));
});
window.addEventListener('unhandledrejection', function(e){
  window.__pageErrors.push('unhandled rejection: ' + (e.reason && e.reason.message
    ? e.reason.message : String(e.reason)));
});
</script>
<script>
setTimeout(function(){
  var fail = (window.__pageErrors || []).slice();

  /* WHICH CONTRACT APPLIES. A `model` carries the sheet but no cards and
     no cover -- the 667 is one -- so holding it to the microlearning
     contract reports failures that are the page working as designed.
     Mirrors sync.py's two tiers, read from the same declaration.

     Decided in Python and substituted here, NOT sniffed from the DOM:
     this probe is injected into the page, so its own source text is part
     of documentElement.innerHTML and a search for the declaration string
     matches the search itself. Measured 2026-11-30 -- every page came
     back as a microlearning, the 667 included. */
  var isMicro = __IS_MICRO__;

  if (isMicro) {
    try { Cards.hide(); }
    catch (e) { fail.push('Cards.hide() threw: ' + e.message); }
  }
  setTimeout(function(){
    if (isMicro) {
      var cl = document.getElementById('cardLayer');
      if (!cl) fail.push('no #cardLayer');
      /* cards.js recreates .card-stage when it is missing (cards.js:237),
         so only .card-inner is actually load-bearing here. */
      else if (!cl.querySelector('.card-inner'))
        fail.push('#cardLayer has no .card-inner');
    }

    /* THE PAGE CONTRACT, injected from contract.py. Hard-coding a few
       assertions here is how the rail went missing for weeks: the check
       only ever looked for what somebody remembered. */
    __CONTRACT__.forEach(function(c){
      var el = document.querySelector(c.sel);
      if (!el){ fail.push('missing ' + c.sel + '  (' + c.why + ')'); return; }
      if (c.visible && getComputedStyle(el).display === 'none')
        fail.push(c.sel + ' is display:none  (' + c.why + ')');
    });
    __FORBIDDEN__.forEach(function(c){
      if (document.querySelector(c.sel))
        fail.push('page uses ' + c.sel + '  (' + c.why + ')');
    });

    /* a FIXED title block must be pinned on screen; a static one is a
       deliberate per-page choice and sits in flow, so it is exempt */
    var tb = document.getElementById('titleblock');
    if (tb){
      var cs = getComputedStyle(tb), r = tb.getBoundingClientRect();
      if (r.height < 20)
        fail.push('title block collapsed to ' + Math.round(r.height) + 'px high');
      if (cs.position === 'fixed' && (r.bottom > innerHeight + 1 || r.top < 0))
        fail.push('fixed title block is off screen (top ' + Math.round(r.top)
                  + ', bottom ' + Math.round(r.bottom) + ', viewport '
                  + innerHeight + ')');
    }

    /* THE LESSON ITSELF MUST BE ON SCREEN. Every check above can pass
       on a page that shows the learner nothing: Actuator Sizing Inputs
       had its contract elements, a clean console, a built rail and a
       pinned title block, and 1929px of calculator sitting below a
       viewport-height empty `.row` that `body{overflow:hidden}` made
       unreachable. It looked like a blank sheet and both gates called
       it fine (2026-12-10).

       So: after the cover is dismissed, SOMETHING of the lesson -- the
       drawing or the working area, not the furniture -- has to be
       visible inside the viewport. The furniture is excluded by
       construction, because furniture being on screen is exactly what
       made the page look healthy while it taught nothing. */
    var stage = document.querySelector('#asm, .work');
    if (!stage){
      fail.push('no #asm and no .work -- the page has no lesson content '
                + 'at all, only Drafting Sheet furniture');
    } else {
      var sr = stage.getBoundingClientRect();
      var onScreen = sr.width > 40 && sr.height > 40
                     && sr.bottom > 0 && sr.top < innerHeight
                     && sr.right > 0 && sr.left < innerWidth;
      if (!onScreen)
        fail.push('the lesson content (' + (stage.id ? '#' + stage.id
                  : '.' + stage.className) + ') is not on screen -- '
                  + Math.round(sr.width) + 'x' + Math.round(sr.height)
                  + ' at ' + Math.round(sr.left) + ',' + Math.round(sr.top)
                  + ' in a ' + innerWidth + 'x' + innerHeight + ' viewport');
    }

    /* the rail must actually have been BUILT from SECTIONS, not merely
       present -- an empty rail is the exact failure this check exists for */
    if (isMicro && typeof SECTIONS !== 'undefined'){
      var rows = document.querySelectorAll('#railList li').length;
      if (rows !== SECTIONS.length)
        fail.push('rail has ' + rows + ' row(s) for ' + SECTIONS.length
                  + ' SECTIONS -- buildTopicList() did not run');
    }

    /* A CLASS USED ON SVG WITH NO RULE renders as default BLACK, which
       looks deliberate and is not. Third time this family of bug has
       shipped here, after inert `hidden` and undefined custom
       properties -- so it is a check now rather than a habit. */
    var unstyled = [];
    document.querySelectorAll('svg [class]').forEach(function(el){
      var cls = (el.getAttribute('class') || '').trim();
      if (!cls || unstyled.indexOf(cls) >= 0) return;
      var f = getComputedStyle(el).fill, st = getComputedStyle(el).stroke;
      if (f === 'rgb(0, 0, 0)' && st === 'none') unstyled.push(cls);
    });
    if (unstyled.length)
      fail.push('SVG class(es) with no fill rule, rendering default black: '
                + unstyled.join(', '));

    /* SVG never honours `hidden` */
    var ghosts = 0;
    document.querySelectorAll('svg [hidden]').forEach(function(el){
      if (getComputedStyle(el).display !== 'none') ghosts++;
    });
    if (ghosts) fail.push(ghosts + ' SVG element(s) carry `hidden` but are '
                          + 'still displayed -- use display="none"');

    __SEAM__.forEach(function(n){
      if (eval('typeof ' + n.name) === 'undefined')
        fail.push('missing seam symbol: ' + n.name + '  (' + n.why + ')');
    });

    fail = fail.concat((window.__pageErrors || []).slice(fail.length ? 0 : 0)
                       .filter(function(m){ return fail.indexOf(m) === -1; }));
    console.log('RENDERCHECK ' + JSON.stringify(fail));
  }, 400);
}, 120);
</script>
"""

# Chrome logs plenty that is not the page's fault.
IGNORE = re.compile(
    r"Fontconfig|GPU|gpu|Failed to send GpuControl|dbus|Vulkan|DevTools|"
    r"Autofill|ERROR:device_event_log|voice_transcription|GroupMarkerNotSet|"
    r"registration_protocol_win|google_apis", re.I)


def chrome_path() -> str:
    for p in CHROME:
        if os.path.exists(p):
            return p
    raise SystemExit(
        "rendercheck: Chrome not found. Looked in:" + chr(10)
        + chr(10).join("  " + p for p in CHROME) + chr(10)
        + "This check does not skip. Install Chrome or add its path to "
          "CHROME in lib/sheet/rendercheck.py.")


def check(page: str, width: int = 1500, height: int = 980) -> list:
    """Returns a list of problems. Empty means the page rendered clean."""
    html = io.open(page, encoding="utf-8").read()

    tmp = tempfile.mkdtemp(prefix="rendercheck-")
    probe_page = os.path.join(tmp, "probe.html")
    # `</body>` is OPTIONAL in HTML and the 657 omits it entirely, so
    # inject before whichever closer exists and append if neither does.
    # the declaration sync.py reads; default is the stricter tier, as there
    decl = re.search(r"<!--\s*drafting-sheet:\s*(model|microlearning)\s*-->",
                     html)
    kind = decl.group(1) if decl else "microlearning"
    # The playback option is declared separately from the tier -- a page
    # carrying the 657's narration engine needs four more elements and six
    # more bindings, and playback.js dereferences every one of them
    # without guarding. See contract.PLAYBACK_ELEMENTS.
    from contract import (elements_for, seam_for, FORBIDDEN,   # noqa: E402
                          PLAYBACK_DECL)
    playback = PLAYBACK_DECL in html
    probe = PROBE.replace("__IS_MICRO__",
                          "true" if kind == "microlearning" else "false")
    probe = probe.replace("__CONTRACT__", json.dumps(
        [{"sel": sel, "why": why, "visible": vis}
         for sel, why, vis in elements_for(kind, playback)]))
    probe = probe.replace("__FORBIDDEN__", json.dumps(
        [{"sel": sel, "why": why} for sel, why in FORBIDDEN]))
    probe = probe.replace("__SEAM__", json.dumps(
        [{"name": n, "why": w} for n, w in seam_for(kind, playback)]))

    if "</body>" in html:
        probed = html.replace("</body>", probe + "</body>", 1)
    elif "</html>" in html:
        probed = html.replace("</html>", probe + "</html>", 1)
    else:
        probed = html + probe
    io.open(probe_page, "w", encoding="utf-8", newline=chr(10)).write(probed)

    shot = os.path.join(tmp, "shot.png")
    proc = subprocess.run(
        [chrome_path(), "--headless=new", "--disable-gpu", "--no-sandbox",
         "--enable-logging=stderr", "--v=0", "--hide-scrollbars",
         "--window-size=%d,%d" % (width, height),
         "--screenshot=" + shot, "--virtual-time-budget=10000",
         "file:///" + os.path.abspath(probe_page).replace(os.sep, "/")],
        capture_output=True, text=True)

    problems, reported = [], False
    for line in (proc.stderr or "").splitlines():
        if "RENDERCHECK " in line:
            reported = True
            raw = line.split("RENDERCHECK ", 1)[1]
            raw = raw.rsplit('"', 1)[0] if raw.rstrip().endswith('"') else raw
            try:
                problems += json.loads(raw[:raw.rindex("]") + 1])
            except Exception:
                problems.append("could not parse probe output: " + raw[:120])
        elif ("Uncaught" in line or "CONSOLE" in line and ":ERROR:" in line)                 and not IGNORE.search(line):
            problems.append("console error: " + line.strip()[:200])

    if not reported:
        problems.append("the page never reached the probe -- it threw before "
                        "the cover could be dismissed, or Cards is missing")
    if not os.path.exists(shot) or os.path.getsize(shot) < 2000:
        problems.append("Chrome produced no usable screenshot")
    return problems


def main(argv) -> int:
    if not argv:
        print(__doc__.strip().splitlines()[0])
        return 2

    if argv[0] == "--all":
        pages = []
        for d in sorted(os.listdir(MODELS)):
            full = os.path.join(MODELS, d)
            if os.path.isdir(full) and not d.startswith(("lib", ".", "_")):
                pages += sorted(glob.glob(os.path.join(full, "*.html")))
        pages = [p for p in pages if not os.path.basename(p).startswith("_")]
    else:
        pages = argv

    bad = 0
    for p in pages:
        problems = check(p)
        name = os.path.relpath(p, MODELS).replace(os.sep, "/")
        if problems:
            bad += 1
            print("  FAIL  " + name)
            for x in problems:
                print("          " + x)
        else:
            print("  ok    " + name + "  (1500x980, cover dismissed, "
                  "console clean)")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
