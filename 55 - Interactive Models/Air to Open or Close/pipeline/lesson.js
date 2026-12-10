
/* ---------------------------------------------------------------- state */
let aoAct = null;        /* 'direct' | 'reverse'  -- the actuator */
let aoBody = null;       /* 'pdtc'   | 'pdto'     -- the valve body */
let aoS = 1;             /* signal: 1 = full supply, 0 = no air */
let aoAnim = null;
const aoSeen = {};       /* which of the four the learner has reached */

/* GEOMETRY. Travel is the same 56 px whatever is fitted -- the actuator
   does not change how far the stem goes, only which way air drives it. */
const T = 56;
const PLATE_DA = 86;     /* direct-acting: plate on top, spring beneath it */
const PLATE_RA = 194;    /* reverse-acting: plate hangs below a fixed top */
const GROUND_MID = 286;
const GROUND_TOP = 84;
const STEM_BOTTOM = { pdtc: 380, pdto: 420 };

const $ = (id) => document.getElementById(id);

/* SVG DOES NOT HONOUR `hidden`. The HTML `hidden` attribute works through
   a UA stylesheet rule that only applies in the HTML namespace, so
   `someGroup.hidden = true` on an <g> silently does nothing -- the group
   stays on screen. Measured 2026-11-30: the reverse-acting top ground
   hatching rendered on a direct-acting assembly, which is a drawing that
   contradicts the lesson. Toggle SVG with `display` instead. */
function aoShow(id, on){
  $(id).setAttribute('display', on ? 'inline' : 'none');
}

/* ---------------------------------------------------------- the physics */
/* offset = how far the stem has travelled DOWN from its topmost position.
   Direct-acting loads above the diaphragm, so air drives the stem down.
   Reverse-acting loads beneath it, so air draws the stem up and the
   spring is what drives it down. That one sign is the whole difference. */
function aoOffset(){
  return aoAct === 'direct' ? aoS * T : (1 - aoS) * T;
}

/* open fraction, 0 closed .. 1 open.
   PDTC: pushing the stem down seats the plug.
   PDTO: pushing the stem down lifts the plug off its seat. */
function aoOpen(){
  const f = aoOffset() / T;
  return aoBody === 'pdtc' ? 1 - f : f;
}

function aoPlateCy(){
  return (aoAct === 'direct' ? PLATE_DA : PLATE_RA) + aoOffset();
}

/* ------------------------------------------------------------ the spring */
function aoSpringPath(){
  const cy = aoPlateCy();
  const top = aoAct === 'direct' ? cy : GROUND_TOP;
  const bot = aoAct === 'direct' ? GROUND_MID : cy;
  const coils = 7, x0 = 170, x1 = 270;
  const step = (bot - top) / (coils * 2);
  let d = 'M' + ((x0 + x1) / 2) + ' ' + top;
  for (let i = 0; i < coils * 2; i++){
    d += ' L' + (i % 2 ? x0 : x1) + ' ' + (top + step * (i + 1));
  }
  return d;
}

/* -------------------------------------------------------------- the plug */
function aoPlugPath(){
  const b = STEM_BOTTOM[aoBody];
  if (aoBody === 'pdtc'){
    /* seats downward: narrows toward the seat ring below it */
    return 'M198 ' + b + ' L242 ' + b + ' L234 ' + (b + 34) + ' L206 '
         + (b + 34) + ' Z';
  }
  /* PDTO seats upward: narrow at the top, against a seat ring above it */
  return 'M206 ' + b + ' L234 ' + b + ' L242 ' + (b + 34) + ' L198 '
       + (b + 34) + ' Z';
}

function aoSeatGeom(){
  /* PDTC's seat ring is the LOWER travel stop, PDTO's is the upper one --
     ch3-cmp-pdtc-pdto-bodies, and it is why the same stem travel does
     opposite things in the two bodies. */
  const y = aoBody === 'pdtc' ? 470 : 420;
  return { y: y, d: 'M180 ' + y + ' H208 M232 ' + y + ' H260' };
}

/* --------------------------------------------------------------- render */
function aoRender(){
  /* Nothing is drawn until BOTH choices are in. Half an assembly -- a
     stem hanging off an actuator whose action is not yet chosen -- is a
     drawing of something that does not exist. */
  const ready = !!(aoAct && aoBody);
  ['aoMoving', 'aoSpring', 'aoSeat', 'aoSeatLabel'].forEach(function(id){
    aoShow(id, ready);
  });
  aoShow('aoPrompt', !ready);
  if (!ready){
    aoShow('aoGroundTop', false);
    aoShow('aoGroundMid', false);
    aoShow('aoAir', false);
    return;
  }

  const cy = aoPlateCy();
  const base = aoAct === 'direct' ? PLATE_DA : PLATE_RA;
  const off = aoOffset();

  aoShow('aoGroundTop', aoAct === 'reverse');
  aoShow('aoGroundMid', aoAct === 'direct');

  $('aoPlate').setAttribute('cy', base);
  $('aoStem').setAttribute('y', base);
  $('aoStem').setAttribute('height', STEM_BOTTOM[aoBody] - base);
  $('aoPlug').setAttribute('d', aoPlugPath());
  $('aoMoving').setAttribute('transform', 'translate(0,' + off + ')');

  $('aoSpring').setAttribute('d', aoSpringPath());

  const seat = aoSeatGeom();
  $('aoSeat').setAttribute('d', seat.d);
  /* clear of the body outline: PDTC's ring is on the floor, PDTO's is
     on the roof, so the label goes below one and above the other */
  $('aoSeatLabel').setAttribute('x', 284);
  $('aoSeatLabel').setAttribute('y', seat.y + (aoBody === 'pdtc' ? 15 : -7));
  $('aoSeatLabel').textContent = 'SEAT RING';

  /* the air, drawn on the side of the diaphragm it actually loads */
  const hasAir = aoS > 0.02;
  aoShow('aoAir', hasAir);
  if (hasAir){
    const up = aoAct === 'reverse';
    const tip = cy + (up ? 14 : -14);
    const tail = cy + (up ? 52 : -52);
    $('aoAirArrow').setAttribute('d', 'M338 ' + tail + ' V' + tip);
    $('aoAirLabel').setAttribute('x', 348);
    $('aoAirLabel').setAttribute('y', (tip + tail) / 2);
    $('aoAirLabel').textContent = up ? 'AIR BELOW' : 'AIR ABOVE';
  }

  const open = aoOpen();
  const st = $('aoState');
  st.textContent = open > 0.97 ? 'OPEN'
                 : open < 0.03 ? 'CLOSED'
                 : Math.round(open * 100) + '% open';
  st.setAttribute('fill', open > 0.97 ? 'var(--accent)'
                        : open < 0.03 ? 'var(--accent-alt)' : 'var(--muted)');

  aoReadouts();
  aoVerdict();
}

function aoReadouts(){
  $('aoRdAct').textContent = aoAct === 'direct' ? 'Direct' : 'Reverse';
  $('aoRdBody').textContent = aoBody.toUpperCase();
  /* "spring opens" / "spring closes" is the source figure's own wording */
  $('aoRdSpring').textContent = aoFailOpen() ? 'opens' : 'closes';
  $('aoRdSignal').textContent = aoS > 0.98 ? 'full supply'
                              : aoS < 0.02 ? 'none' : Math.round(aoS * 100) + '%';
}

/* the fail state: where the spring puts it with no air at all */
function aoFailOpen(){
  const f = (aoAct === 'direct' ? 0 : 1);          /* offset/T at s = 0 */
  return (aoBody === 'pdtc' ? 1 - f : f) > 0.5;
}

/* ------------------------------------------------------------- the state
   STATE IT, DO NOT MARK IT. The 657 narrates the mechanism and lets the
   learner see the result; scored tasks were taken out of its lesson flow
   on 2026-10-28 (LESSON_TASKS_ENABLED = false). So this reports where
   the assembly goes on loss of air and leaves the requirement standing
   beside it. The learner compares the two. No tick, no cross. */
function aoVerdict(){
  const v = $('aoVerdict');
  const failOpen = aoFailOpen();
  const asked = (failOpen === REQUIRE_OPEN);

  v.className = 'ao-verdict ' + (asked ? 'meets' : 'misses');
  v.textContent = '';

  const b = document.createElement('b');
  b.textContent = failOpen
    ? 'On loss of air this assembly goes OPEN'
    : 'On loss of air this assembly goes CLOSED';
  v.appendChild(b);

  const p = document.createElement('div');
  p.textContent = COMBOS[aoAct + '-' + aoBody].why;
  v.appendChild(p);

  if (!asked){
    const fix = document.createElement('div');
    fix.style.marginTop = '7px';
    /* The mechanism, not a correction. Two things set the fail state, so
       there are two ways to change it, and ordering a different actuator
       is only one of them. */
    fix.textContent = 'The service above calls for the other position. '
      + 'Two things set the fail state, so either one will change it: the '
      + 'actuator action, or the body. Changing both returns it to where '
      + 'it started.';
    v.appendChild(fix);
  }

  const d = document.createElement('span');
  d.className = 'doc';
  d.textContent = 'ch3-cmp-fail-mode-matrix';
  v.appendChild(d);

  aoSeen[aoAct + '-' + aoBody] = true;
  aoMaybeMatrix();
}

/* The 2x2 is the ANSWER, so it is not printed until the learner has
   reached all four corners themselves. Showing it up front turns an
   evaluate task into a lookup. */
function aoMaybeMatrix(){
  const host = $('aoMatrix');
  if (Object.keys(aoSeen).length < 4){ host.hidden = true; return; }
  host.hidden = false;
  host.textContent = '';

  const rows = [['direct', 'pdtc'], ['direct', 'pdto'],
                ['reverse', 'pdtc'], ['reverse', 'pdto']];
  const t = document.createElement('table');

  const hr = document.createElement('tr');
  ['Actuator', 'Body', 'Spring', 'Fail'].forEach(function(h){
    const th = document.createElement('th');
    th.textContent = h;
    hr.appendChild(th);
  });
  t.appendChild(hr);

  rows.forEach(function(r){
    const c = COMBOS[r[0] + '-' + r[1]];
    const tr = document.createElement('tr');
    if (r[0] === aoAct && r[1] === aoBody) tr.className = 'here';
    const cells = [r[0] === 'direct' ? 'Direct' : 'Reverse',
                   r[1].toUpperCase(),
                   c.failOpen ? 'opens' : 'closes',
                   c.failOpen ? 'Fail-Open' : 'Fail-Closed'];
    cells.forEach(function(txt, i){
      const td = document.createElement('td');
      td.textContent = txt;
      if (i === 3) td.className = c.failOpen ? 'fo' : 'fc';
      tr.appendChild(td);
    });
    t.appendChild(tr);
  });
  host.appendChild(t);
}

/* ---------------------------------------------------------- the choosers */
function aoPick(host, item, onPick){
  const b = document.createElement('button');
  b.className = 'ao-pick';
  b.type = 'button';
  b.dataset.k = item.key;
  const n = document.createElement('b');
  n.textContent = item.name;
  const s = document.createElement('span');
  s.textContent = item.note;
  b.appendChild(n);
  b.appendChild(s);
  b.addEventListener('click', function(){
    host.querySelectorAll('.ao-pick').forEach(function(x){
      x.classList.toggle('on', x.dataset.k === item.key);
    });
    onPick();
  });
  host.appendChild(b);
}

function aoBuildPicks(){
  ACTUATORS.forEach(function(a){
    aoPick($('aoActs'), a, function(){
      aoAct = a.key; aoS = 1; aoEnable(); aoRender();
    });
  });
  BODIES.forEach(function(o){
    aoPick($('aoBodies'), o, function(){
      aoBody = o.key; aoS = 1; aoEnable(); aoRender();
    });
  });
}

function aoEnable(){
  const ready = !!(aoAct && aoBody);
  $('aoCut').disabled = !ready;
  $('aoRestore').disabled = !ready;
}

/* ------------------------------------------------------- cutting the air */
/* The spring releases stored energy -- ogas-topic-fail-safe-action-mechanism.
   Animated rather than snapped, because the point is that the spring DRIVES
   it there, not that a number changes. */
/* STEPPED ON A TIMER, NOT requestAnimationFrame. rAF needs the browser
   to be producing frames, and headless Chrome under --virtual-time-budget
   is not -- measured 2026-11-30: zero rAF callbacks in 2 s, so the valve
   never moved and the build's own render check could not see the page's
   single most important interaction. A 900 ms one-shot on a focused
   lesson page gains nothing from vsync alignment, and this way the thing
   that gates the build can actually watch it happen. */
function aoRamp(to){
  if (aoAnim) clearTimeout(aoAnim);
  const from = aoS, t0 = Date.now(), ms = 900;
  const step = function(){
    const k = Math.min(1, (Date.now() - t0) / ms);
    const e = k < 0.5 ? 2 * k * k : 1 - Math.pow(-2 * k + 2, 2) / 2;
    aoS = from + (to - from) * e;
    aoRender();
    if (k < 1){ aoAnim = setTimeout(step, 16); }
    else { aoAnim = null; aoS = to; aoRender(); }
  };
  step();
}

$('aoCut').addEventListener('click', function(){ aoRamp(0); });

/* WATCH IT FIRST. The 657's welcome promises "You will not only watch",
   and the watching comes before the doing. This runs the chosen assembly
   through a loss of air on its own so the learner sees the spring drive
   it before they cut the air themselves. */
function aoDemo(){
  if (!aoAct || !aoBody) return;
  aoS = 1; aoRender();
  setTimeout(function(){ aoRamp(0); }, 700);
}
if ($('aoDemo')) $('aoDemo').addEventListener('click', aoDemo);
$('aoRestore').addEventListener('click', function(){ aoRamp(1); });

/* ----------------------------------------------------------- orientation */
function aoBuildOrients(){
  ORIENTS.forEach(function(o){
    aoPick($('aoOrients'), o, function(){
      $('aoOrot').setAttribute('transform', 'rotate(' + o.deg + ' 210 221)');
      const v = $('aoOVerdict');
      v.className = 'ao-verdict ' + (o.ideal ? 'meets' : 'misses');
      v.textContent = '';
      const t = document.createElement('b');
      t.textContent = o.verdict;
      v.appendChild(t);
      const p = document.createElement('div');
      p.textContent = o.cost;
      v.appendChild(p);
      const d = document.createElement('span');
      d.className = 'doc';
      d.textContent = 'pss-topic-actuator-body-orientation';
      v.appendChild(d);
    });
  });
}

/* -------------------------------------------------------- the two lessons */
window.onPlaySection = function(i){
  $('aoTask1').hidden = (i !== 0);
  $('aoTask2').hidden = (i !== 1);
};

$('aoArtNote').textContent =
  'The assembly is drawn to the convention the source figure uses, '
  + 'which is itself a schematic. The traced article is in the 657 and '
  + '667 Working Models. What is exact here is the matrix: all four '
  + 'outcomes are read off 14101 slide 89, none of them derived.';
  

$('aoONote').textContent =
  'Gravity is fixed to the page and not to the assembly, which is why '
  + 'orientation matters at all. Fisher sliding-stem assemblies are not '
  + 'strictly position-sensitive. What is at stake is wear and service '
  + 'life, not a failure to stroke.';

aoBuildPicks();
aoBuildOrients();
aoEnable();
