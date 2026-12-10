/* Liquid Cv Sizing -- the seam playback.js documents.

   The engine is the 657's, embedded whole and unmodified. This file
   supplies the five functions it asks for, plus CHOREO, which build.py
   generates index-aligned with TIMING.

   WHAT A BEAT DOES. Three things, and nothing else:
     beat     which lifted figure is on screen -- 'line' (cve1-144) or
              'red' (cve1-147)
     eq       which terms of the equation are lit
     reveal   which of 147's worked-result lines are visible. These are
              CUMULATIVE within a lesson: a result that appears stays,
              because the lesson is building a result, not flipping
              between them.

   NOTHING MOVES ON ITS OWN. Carried from Stem and Plug, 2026-12-09:
   a beat is a still image and a change of beat is a cut. No easing, no
   reveal animation. The animation direction comes later and from Franz.

   SVG DOES NOT HONOUR `hidden`. The UA rule is scoped to the HTML
   namespace, so every show/hide here is setAttribute('display', ...).
   The render gate fails a page that gets this wrong.
*/

const $ = (id) => document.getElementById(id);

/* ------------------------------------------------------- the clock
   TEMPORARY, AND IT DELETES CLEANLY. playback.js clocks itself off an
   <audio> element. No narration has been rendered -- that spends
   Synthesia credits and needs written approval -- so there is no track
   to clock from, and play() on an empty <audio> rejects.

   When the tracks land: set each SECTIONS[i].audioSrc, delete this
   function and the assignment below it. */
function makeSilentClock(){
  let t = 0, running = false, timer = null, src = '';
  const attrs = {};
  return {
    get currentTime(){ return t; },
    set currentTime(v){ t = Number(v) || 0; },
    get src(){ return src; },
    set src(v){ src = v; },
    play: function(){
      running = true;
      if (!timer) timer = setInterval(function(){ if (running) t += 0.05; }, 50);
      return Promise.resolve();
    },
    pause: function(){ running = false; },
    getAttribute: function(k){ return attrs[k]; },
    setAttribute: function(k, v){ attrs[k] = v; }
  };
}
audio = makeSilentClock();

/* ------------------------------------------------------ the drawing */
const EQ_TERMS = ['t-cv', 't-q', 't-n1', 't-fp', 't-dp', 't-gf'];
const RESULTS = ['r-fp93', 'r-cv1217', 'r-rated203',
                 'r-fp97', 'r-cv1162', 'r-close', 'r-converge', 'r-travel'];

function show(id, on){
  const el = $(id);
  if (el) el.setAttribute('display', on ? 'inline' : 'none');
}

function applyBeat(c){
  show('figLine', c.beat === 'line');
  show('figRed',  c.beat === 'red');
  const lit = c.eq || [];
  EQ_TERMS.forEach(function(id){
    const el = $(id);
    if (el) el.classList.toggle('lit', lit.indexOf(id) >= 0);
  });
  const seen = c.reveal || [];
  RESULTS.forEach(function(id){ show(id, seen.indexOf(id) >= 0); });
}

/* ------------------------------------------- the seam playback.js needs */
function reset(){ /* the next segment's enter() sets the whole state */ }
function focus(){ }
function hl(){ }
function setInput(){ }
function update(){ }

const CHOREO = CHOREO_BEATS.map(function(c){
  return { enter: function(){ applyBeat(c); } };
});

/* ----------------------------------------------- interaction, gated
   The standing rule from Stem and Plug: instruction first. Nothing in
   the drawing is a target while a lesson plays. Between lessons the
   term chips are live -- clicking one lights that term in the equation
   and names where it is found. That is the whole of it: a way to hold
   and look, not a calculator. */
const WHERE = {
  't-cv': 'Cv — the capacity being solved for. Rated Cv is published ' +
          'per valve size and construction in the flow coefficient table.',
  't-q':  'q — flow rate, from the service conditions. gpm.',
  't-n1': 'N₁ — equation constant, from the equation constants ' +
          'table. 1.0 for volumetric flow in these units.',
  't-fp': 'Fp — piping geometry factor. 1.0 when the valve is ' +
          'line-sized; computed when fittings attach directly to it.',
  't-dp': 'ΔP — inlet pressure minus outlet pressure, across the ' +
          'valve itself.',
  't-gf': 'Gf — specific gravity at flowing conditions. Water is 1.0.'
};

function wireChips(){
  const root = $('eqChips');
  if (!root) return;
  root.addEventListener('click', function(e){
    const b = e.target.closest('button');
    if (!b) return;
    const id = b.dataset.term;
    EQ_TERMS.forEach(function(t){
      const el = $(t);
      if (el) el.classList.toggle('lit', t === id);
    });
    root.querySelectorAll('button').forEach(function(x){
      x.classList.toggle('on', x === b);
    });
    const note = $('eq-note');
    if (note) note.textContent = WHERE[id] || '';
  });
}

function syncInteraction(){
  const playing = document.body.classList.contains('lesson-playing');
  const chips = $('eqChips');
  if (chips) chips.classList.toggle('on', !playing);
  if (playing){
    const note = $('eq-note');
    if (note) note.textContent = '';
  }
}
new MutationObserver(syncInteraction)
  .observe(document.body, {attributes: true, attributeFilter: ['class']});

/* --------------------------------------------------------- idle state
   The line-sized figure and the whole equation, unlit, before anything
   is played. */
wireChips();
applyBeat({beat: 'line', eq: [], reveal: []});
setTimeout(syncInteraction, 60);
