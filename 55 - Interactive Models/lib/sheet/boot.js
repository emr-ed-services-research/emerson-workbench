/* The Drafting Sheet's BOOT, copied verbatim from the 657.
   ==========================================================================

   WHY THIS FILE EXISTS -- the third hole found the same week, and the one
   that makes the other two visible.

   `chrome.js` DEFINES buildTopicList() and layoutRail(). Nothing in the
   library ever CALLS them, and the rail's open/close behaviour was never in
   the library at all -- it lived in the 657's own page (its lines 3966-3980).
   So a scaffolded page could carry chrome.js byte-for-byte, pass every gate,
   and still render an empty rail whose toggle did nothing. Measured
   2026-12-01 on the template proof: `#railList` 0 items, `#railNums` 0
   items, clicking `#railToggle` left `document.body.className` empty.

   Put together with sheet.css and furniture.py, the finding is one thing
   said three ways: `lib/sheet/` held the Drafting Sheet's CODE but not its
   PAGE -- not the markup, not the layout CSS, not the boot. `sync.py`
   compared the third we had and reported "in sync".

   THE 657 IS NOT CHANGED. It keeps its own copies; this is an extraction
   for every other page.

   WHAT A LESSON STILL OWNS. Its drawing, its instruments, and its own
   update()/render(). `layoutAll()` below calls layoutTopBar() and update()
   only if the page defines them, so a lesson adds those without editing
   this file.
   ========================================================================== */

/* Index rail open/close (Stage 1, 2026-09-28): a body class drives the
   #indexRail/#titleblock/#theme-toggle width/position via the shared
   var(--railw-*) CSS custom properties (see the desktop media query), so
   they reflow in lockstep from one toggle. layoutAll() re-runs afterward so
   layoutDesktopControls() picks up the rail's new width immediately rather
   than waiting for the next resize event. */
function openIndexRail(){
  document.body.classList.add('rail-open');
  document.getElementById('railToggle').setAttribute('aria-expanded', 'true');
  document.getElementById('railPanel').setAttribute('aria-hidden', 'false');
  layoutAll();
}
function closeIndexRail(){
  document.body.classList.remove('rail-open');
  document.getElementById('railToggle').setAttribute('aria-expanded', 'false');
  document.getElementById('railPanel').setAttribute('aria-hidden', 'true');
  layoutAll();
}

/* The 657 composes this from three calls. layoutTopBar() and update() are
   that model's own, so they are called only when the page defines them --
   a lesson with neither still gets the rail and the sheet. */
function layoutAll(){
  if (typeof layoutRail === 'function') layoutRail();
  if (typeof layoutDesktopControls === 'function') layoutDesktopControls();
  if (typeof layoutTopBar === 'function') layoutTopBar();
}

/* Theme toggle. The boot script in <head> has already restored the saved
   choice before first paint; this is the click half. */
function bootThemeToggle(key){
  var btn = document.getElementById('theme-toggle');
  if (!btn) return;
  var glyph = document.getElementById('theme-glyph');
  function isDark(){
    var attr = document.documentElement.getAttribute('data-theme');
    if (attr) return attr === 'dark';
    return window.matchMedia('(prefers-color-scheme: dark)').matches;
  }
  function paint(){ if (glyph) glyph.textContent = isDark() ? '◐' : '◑'; }
  btn.addEventListener('click', function(){
    var next = isDark() ? 'light' : 'dark';
    document.documentElement.setAttribute('data-theme', next);
    try { localStorage.setItem(key || 'sheet-theme', next); } catch(e){}
    paint();
    layoutAll();
  });
  paint();
}

function bootSheet(opts){
  opts = opts || {};

  /* the rail's contents come from SECTIONS, which the page declares */
  if (typeof buildTopicList === 'function') buildTopicList();

  var toggle = document.getElementById('railToggle');
  var close = document.getElementById('railClose');
  if (toggle) toggle.addEventListener('click', function(){
    document.body.classList.contains('rail-open')
      ? closeIndexRail() : openIndexRail();
  });
  if (close) close.addEventListener('click', closeIndexRail);

  bootThemeToggle(opts.themeKey);

  layoutAll();
  window.addEventListener('resize', layoutAll);

  /* The 657 watches .fig rather than the window because the figure's own
     box changes when the rail opens, which no resize event reports. */
  var fig = document.querySelector('.fig');
  if (fig && window.ResizeObserver)
    new ResizeObserver(function(){ layoutAll(); }).observe(fig);

  /* First-visit auto-open (2026-10-05, Franz): a cold viewer lands on a
     bare interactive model with nothing prompting them to look for the
     lessons, so the panel opens once, automatically, on a genuine first
     visit. Desktop only -- mobile's lesson list is already inline. Read and
     write are separate try/catches on purpose: a blocked read (private
     browsing, cleared storage) should still open the panel, correctly
     treating that as a first visit; it just should not let a failed write
     silently skip the open. */
  if (window.innerWidth > 700 && opts.autoOpenRail !== false){
    var key = (opts.themeKey || 'sheet') + '-visited';
    var visited = false;
    try { visited = !!localStorage.getItem(key); } catch(e){}
    if (!visited){
      openIndexRail();
      try { localStorage.setItem(key, '1'); } catch(e){}
    }
  }
}
