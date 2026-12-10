/* Liquid Cv Sizing -- the seam playback.js documents.

   The engine is the 657's, embedded whole and unmodified. This file
   supplies the five functions it asks for, plus CHOREO, which build.py
   generates index-aligned with TIMING.

   THE REVEAL IS THE DECK'S, NOT OURS. Each lifted figure and each
   lifted equation is organised into `data-part` groups whose names
   match across the two, and gallery.css gives a part three states:

     unrevealed     dim -- named but not yet reached
     .is-revealed   settled -- introduced earlier, still known
     .is-on         current -- what the narration is naming right now

   A beat therefore sets two lists and nothing else: `on`, and the
   cumulative `revealed`. Figures only ever GAIN parts within a lesson,
   which is the deck's own rule.

   NOTHING MOVES ON ITS OWN. Carried from Stem and Plug: a beat is a
   still image and a change of beat is a cut.

   SVG DOES NOT HONOUR `hidden` -- the UA rule is scoped to the HTML
   namespace -- so SVG groups are shown with setAttribute('display').
   The equation wrappers are HTML and use `hidden` correctly.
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
function showSvg(id, on){
  const el = $(id);
  if (el) el.setAttribute('display', on ? 'inline' : 'none');
}

function setParts(root, on, revealed){
  if (!root) return;
  root.querySelectorAll('[data-part]').forEach(function(el){
    const p = el.dataset.part;
    el.classList.toggle('is-revealed', revealed.indexOf(p) >= 0);
    el.classList.toggle('is-on', on.indexOf(p) >= 0);
  });
}

function applyBeat(c){
  const line = c.fig === 'line';
  showSvg('figLine', line);
  showSvg('figRed', !line);

  const eqL = $('eqLine'), eqR = $('eqRed');
  if (eqL) eqL.hidden = !(c.eq && line);
  if (eqR) eqR.hidden = !(c.eq && !line);

  /* The figure and the equation take SEPARATE lists. They are the same
     on almost every beat, and must not be on the ones where 147's
     artwork carries a number the narration has not reached -- see
     `figOff` in build.py. */
  setParts($(line ? 'figLine' : 'figRed'),
           c.figOn || c.on || [], c.figRevealed || c.revealed || []);
  setParts($(line ? 'eqLine' : 'eqRed'), c.on || [], c.revealed || []);

  /* 147's size label tracks the trial, because the trial CHANGES
     mid-lesson and the artwork is drawn with one size on it. */
  const t = $('trialSize');
  if (t && c.trial) t.textContent = c.trial;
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
   Instruction first -- nothing in the drawing is a target while a
   lesson plays. Between lessons the chips are live: clicking one lights
   that term and names where it is found. A way to hold and look, not a
   calculator. */
const WHERE = {
  'cv-intro': 'Cv — the capacity being solved for. Rated Cv is published ' +
              'per valve size and construction in the flow coefficient table.',
  'q':  'q — flow rate, from the service conditions. gpm.',
  'n1': 'N₁ — equation constant, from the equation constants table. ' +
        '1.0 for volumetric flow in these units.',
  'fp': 'Fp — piping geometry factor. 1.0 when the valve is line-sized; ' +
        'computed when fittings attach directly to it.',
  'dp': 'ΔP — inlet pressure minus outlet pressure, across the valve itself.',
  'gf': 'Gf — specific gravity at flowing conditions. Water is 1.0.'
};
const CHIP_PARTS = ['cv-intro', 'q', 'dp', 'gf', 'n1', 'fp'];

function wireChips(){
  const root = $('eqChips');
  if (!root) return;
  root.addEventListener('click', function(e){
    const b = e.target.closest('button');
    if (!b) return;
    const p = b.dataset.term;
    /* idle shows the line-sized figure, so everything is settled and
       the clicked term is the one lit */
    setParts($('figLine'), [p], CHIP_PARTS);
    setParts($('eqLine'), [p], CHIP_PARTS);
    root.querySelectorAll('button').forEach(function(x){
      x.classList.toggle('on', x === b);
    });
    const note = $('eqNote');
    if (note) note.textContent = WHERE[p] || '';
  });
}

function syncInteraction(){
  const playing = document.body.classList.contains('lesson-playing');
  const chips = $('eqChips'), note = $('eqNote');
  if (chips) chips.classList.toggle('on', !playing);
  if (note) note.classList.toggle('on', !playing);
  if (playing && note) note.textContent = '';
}
new MutationObserver(syncInteraction)
  .observe(document.body, {attributes: true, attributeFilter: ['class']});

/* --------------------------------------------------------- idle state
   The line-sized figure with every part settled, and the equation
   whole -- so the chips have something to point at before anything is
   played. During a lesson the parts arrive one at a time instead. */
wireChips();
applyBeat({fig: 'line', eq: true, on: [], revealed: CHIP_PARTS});
setTimeout(syncInteraction, 60);
