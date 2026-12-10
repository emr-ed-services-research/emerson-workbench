/* Stem and Plug Inspection -- the seam `playback.js` documents.

   The engine is the 657's, embedded whole and unmodified. This file
   supplies the five functions it asks for, plus CHOREO, which build.py
   generates index-aligned with TIMING.

   ONE MEDIUM. All four lessons run on the model. The previous build
   carried photographs for two lessons and the model for the other two,
   and the switching between them produced every defect in it: a
   renderer sized to the wrong element, a canvas pinned to a rect that
   moved when the rail opened, plate placement that applied to half the
   page. Franz, 2026-12-09: "The photo lessons could be replaced by our
   new 3d, why not do that."

   INTERACTION ONLY WHEN NOTHING IS PLAYING. playback.js calls
   setControlsFrozen() on every start and stop and puts `lesson-playing`
   on the body; this keys off that. A lesson drives the camera. Between
   lessons the part is the learner's to turn over. */

const $ = (id) => document.getElementById(id);

/* ------------------------------------------------------- the clock
   TEMPORARY, AND IT DELETES CLEANLY. playback.js clocks itself off an
   <audio> element. No narration has been rendered -- that spends
   Synthesia credits and needs written approval -- so there is no track
   to clock from, and play() on an empty <audio> rejects.

   This supplies the five members the engine actually touches. When the
   tracks land: set each SECTIONS[i].audioSrc, delete this function and
   the assignment below it. `audio` is already `let` and already points
   at #pb-audio. */
function makeSilentClock(){
  let t = 0, running = false, timer = null, src = '';
  const attrs = {};
  const tick = function(){ if (running) t += 0.05; };
  return {
    get currentTime(){ return t; },
    set currentTime(v){ t = Number(v) || 0; },
    get src(){ return src; },
    set src(v){ src = v; },
    play: function(){
      running = true;
      if (!timer) timer = setInterval(tick, 50);
      return Promise.resolve();
    },
    pause: function(){ running = false; },
    getAttribute: function(k){ return attrs[k]; },
    setAttribute: function(k, v){ attrs[k] = v; }
  };
}
audio = makeSilentClock();

/* --------------------------------------------------------- the view */
let viewReady = false;

function ensureView(){
  if (viewReady) return true;
  if (typeof THREE === 'undefined' || typeof PlugView === 'undefined')
    return false;
  PlugView.init($('plugCanvas'), MODEL);
  viewReady = true;
  sizeCanvas();
  return true;
}

/* THE CANVAS IS PUT ON THE DRAWING'S OWN RECT. The Drafting Sheet
   measures the SVG -- `.fig svg` height-fits, and layout.js reads that
   rect to centre the title block -- so the SVG stays as the anchor and
   the canvas is laid over whatever box it ends up with. */
function sizeCanvas(){
  const fig = document.querySelector('.fig svg');
  const cv = $('plugCanvas');
  if (!fig || !cv) return;
  const r = fig.getBoundingClientRect();

  /* THE SVG GIVES THE HEIGHT, THE SHEET GIVES THE WIDTH.
     The figure slot is SVG-shaped and the SVG height-fits, so its rect
     came out about 607 px wide in a 1482 px window -- the canvas was
     the middle third of the page and zooming in clipped the sides of
     the plug off. Franz, 2026-12-09: "The view window for the
     animation is about the center 3rd of the space available. It
     should be wider so that zooming in doesn't clip the edges."

     The SVG stays the vertical anchor, because layout.js measures it
     to place the title block and nothing that the sheet measures may
     move. The width is taken from the sheet instead: everything from
     the left inset to wherever the rail starts. */
  const rail = document.getElementById('indexRail');
  const pad = parseFloat(getComputedStyle(document.documentElement)
                .getPropertyValue('--sheet-inset')) || 18;
  const railL = rail ? rail.getBoundingClientRect().left : window.innerWidth;
  const left = pad;
  const right = Math.min(window.innerWidth - pad, railL - 8);

  cv.style.left = left + 'px';
  cv.style.top = r.top + 'px';
  cv.style.width = Math.max(240, right - left) + 'px';
  cv.style.height = r.height + 'px';
  if (viewReady) PlugView.resize();
}

/* THE CANVAS FOLLOWS THE SHEET'S OWN LAYOUT PASS.
   boot.js's layoutAll() calls layoutTopBar() if the page defines one,
   and it runs on resize AND whenever the rail opens or closes. That
   matters: opening the rail changes `.fig`'s padding, which moves the
   SVG, and a canvas pinned to a stale rect ends up over the rail
   itself. Listening only to window resize was not enough. */
function layoutTopBar(){ sizeCanvas(); }
addEventListener('resize', sizeCanvas);
if (window.ResizeObserver){
  const fig = document.querySelector('.fig svg');
  if (fig) new ResizeObserver(sizeCanvas).observe(fig);
}

/* ------------------------------------------- the seam playback.js needs */
function reset(){ /* the next segment's enter() sets the whole state */ }
function focus(){ }
function hl(){ }
function setInput(){ }
function update(){ }

/* ------------------------------------------------------- choreography */
function showModel(plug, beat){
  if (!ensureView()) return;
  if (PlugView.plug() !== plug) PlugView.setPlug(plug);
  PlugView.setRegion(beat);
}

const CHOREO = CHOREO_BEATS.map(function(c){
  return {
    enter: function(){
      if (c.model) showModel(c.model[0], c.model[1]);
    }
  };
});

/* ------------------------------------------------- the intro controls
   The proof page's own two rows, wired to the SAME PlugView the
   lessons drive -- not a second implementation of it. Franz,
   2026-12-09: "Just switching between the buttons was good as it 3d
   model was before."

   They are live only when nothing is playing. A lesson owns the view
   while it runs; between lessons the learner does. */
function markRow(row, el){
  row.querySelectorAll('button').forEach(b => b.classList.toggle('on', b === el));
}

function syncButtons(){
  if (!viewReady) return;
  const type = PlugView.plug(), region = PlugView.region();
  const typeRow = document.querySelector('.pc-type');
  const viewRow = document.querySelector('.pc-view');
  if (typeRow) typeRow.querySelectorAll('[data-plug]').forEach(
    b => b.classList.toggle('on', b.dataset.plug === type));
  if (!viewRow) return;
  /* a plug with no groove has no seal ring area and no scratches on
     it: the buttons are absent, not greyed */
  const hasGroove = !!MODEL.plugs[type].grooveIdx;
  viewRow.querySelectorAll('[data-region]').forEach(b => {
    const gated = (b.dataset.region === 'seal' || b.dataset.region === 'scratch');
    b.hidden = gated && !hasGroove;
    b.classList.toggle('on', b.dataset.region === region);
  });
}

function wireControls(){
  const root = $('plugControls');
  if (!root) return;
  root.addEventListener('click', function(e){
    const b = e.target.closest('button');
    if (!b || !ensureView()) return;
    if (b.dataset.plug)   PlugView.setPlug(b.dataset.plug);
    else if (b.dataset.region) PlugView.setRegion(b.dataset.region);
    syncButtons();
  });
}

/* --------------------------------------------- interaction, gated */
function syncInteraction(){
  const playing = document.body.classList.contains('lesson-playing');
  if (viewReady) PlugView.setInteractive(!playing);
  const hint = $('turnHint');
  if (hint) hint.classList.toggle('on', !playing);
  const ctl = $('plugControls');
  if (ctl) ctl.classList.toggle('on', !playing);
  if (!playing) syncButtons();
}
new MutationObserver(syncInteraction)
  .observe(document.body, {attributes: true, attributeFilter: ['class']});

/* --------------------------------------------------------- the loop */
function tick(now){
  requestAnimationFrame(tick);
  if (viewReady) PlugView.frame(now);
}
requestAnimationFrame(tick);

/* ------------------------------------------------------- idle state
   The part is on screen before anything is played, and it can be
   turned. That is the whole of the interaction this page offers. */
ensureView();
wireControls();
if (CHOREO.length) CHOREO[0].enter();
setTimeout(function(){ sizeCanvas(); syncInteraction(); }, 60);
