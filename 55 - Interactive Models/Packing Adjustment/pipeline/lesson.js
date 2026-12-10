/* Packing Adjustment -- the three lessons.

   One part, three moments: built, set, paid for. None of the three needs
   the geometry to be traced, which is deliberate -- the teaching can be
   reviewed before the drawing exists.

   Data comes from build.py: STACK (CVH Fig 3.24's nine parts in the
   figure's own order), MATERIALS (PTFE / graphite / ENVIRO-SEAL, each
   arrangement with its stopping criterion), FRICTION (Figure 5.5,
   parsed out of the Actuator Sizing lesson's model rather than retyped)
   and TRACE (the two cutaways). */

const $ = (id) => document.getElementById(id);

/* ---------------------------------------------------------- the card */
const card = document.createElement('div');
card.id = 'pkCard';
document.body.appendChild(card);

function el(tag, cls, text){
  const n = document.createElement(tag);
  if (cls) n.className = cls;
  if (text != null) n.textContent = text;
  return n;
}

function cardHead(title, sub){
  card.textContent = '';
  card.appendChild(el('h2', null, title));
  card.appendChild(el('p', 'pk-sub', sub));
}

/* -------------------------------------------------- the trace base */
/* The reference figures left the drawing when it was cropped to the
   packing region. Kept as a no-op so the material chooser does not need
   to know, and so re-adding a reference panel later is one function. */
function showTrace(which){ /* no figure panel in the cropped view */ }


/* ================================================= the packing geometry
   A JS mirror of partlib.packing_box(), so the stack can move. The
   numbers are not restated here -- they arrive in PACKBOX, measured off
   ED Fig 20B. Only the arithmetic is duplicated, and the page CHECKS
   that duplicate against partlib's own output at three compressions
   (PACKBOX_EXPECT) the moment it loads. Edit one side and not the other
   and the render gate fails on the mismatch rather than the drawing
   quietly disagreeing with the generator it came from. */

function pkRect(x, y, w, h){
  /* partlib._rect with r=0, formatted identically */
  const f = (v) => v.toFixed(1);
  return 'M ' + f(x) + ',' + f(y) + ' L ' + f(x + w) + ',' + f(y)
       + ' Q ' + f(x + w) + ',' + f(y) + ' ' + f(x + w) + ',' + f(y)
       + ' L ' + f(x + w) + ',' + f(y + h)
       + ' Q ' + f(x + w) + ',' + f(y + h) + ' ' + f(x + w) + ',' + f(y + h)
       + ' L ' + f(x) + ',' + f(y + h)
       + ' Q ' + f(x) + ',' + f(y + h) + ' ' + f(x) + ',' + f(y + h)
       + ' L ' + f(x) + ',' + f(y)
       + ' Q ' + f(x) + ',' + f(y) + ' ' + f(x) + ',' + f(y) + ' Z';
}

function pkRingPair(cx, y, h, rIn, rOut){
  return pkRect(cx - rOut, y, rOut - rIn, h) + ' '
       + pkRect(cx + rIn, y, rOut - rIn, h);
}

function pkCoilPair(cx, y, h, rIn, rOut, turns){
  const f = (v) => v.toFixed(1);
  const segs = [];
  [-1, 1].forEach(function(sign){
    const a = cx + sign * rIn, b = cx + sign * rOut;
    const n = Math.max(2, Math.floor(turns) * 2);
    const step = h / n;
    let d = 'M' + f(a) + ' ' + f(y);
    for (let i = 1; i <= n; i++)
      d += ' L' + f(i % 2 ? b : a) + ' ' + f(y + step * i);
    segs.push(d);
  });
  return segs.join(' ');
}

function pkBands(compress, built){
  /* Mirrors build.py's moving_paths(). The column grows from the packing
     box FLOOR upward, because that is how the set is assembled. */
  const D = PACKBOX.dims, SC = PACKBOX.scale, cx = PACKBOX.cx;
  const F = PACKBOX.f2fIn;
  const yOf = function(dt){
    return PACKBOX.yOffset + (PACKBOX.topDatum - dt) * F * SC; };

  const rs = D.stemDiaIn * SC / 2, rb = D.boreDiaIn * SC / 2;
  const n = Math.max(0, Math.min(BUILD_ORDER.length, built|0));
  const full = (n >= BUILD_ORDER.length);
  const travel = D.followerTravelIn * SC *
                 (full ? Math.max(0, Math.min(1, compress)) : 0);

  let y = yOf(PACKBOX.boxBotDatum);
  const out = [];
  for (let i = 0; i < n; i++){
    const key = BUILD_ORDER[i].key;
    let h;
    if (key === 'spring'){
      h = D.springHIn * SC - travel;
      const solid = D.springTurns * D.springWireIn * SC;
      if (h < solid) h = solid;
      out.push(['pkSpring', pkCoilPair(cx, y - h, h, rs, rb, D.springTurns)]);
    } else {
      h = PACKBOX.bands[key] * SC;
      out.push(['pkBand' + i, pkRingPair(cx, y - h, h, rs, rb)]);
    }
    y -= h;
  }
  const fh = D.followerHIn * SC;
  out.push(['pkFollower', full ? pkRingPair(cx, y - fh, fh, rs, rb) : 'M0 0']);
  return out;
}

/* the cross-language check, run once at load */
(function pkVerifyGeometry(){
  let bad = 0;
  Object.keys(PACKBOX_EXPECT).forEach(function(key){
    const parts = key.split('|');
    const mine = pkBands(parseFloat(parts[0]), parseInt(parts[1], 10));
    const theirs = PACKBOX_EXPECT[key];
    if (mine.length !== theirs.length){ bad++; return; }
    for (let i = 0; i < mine.length; i++)
      if (mine[i][0] !== theirs[i][0] || mine[i][1] !== theirs[i][1]) bad++;
  });
  if (bad)
    throw new Error('packing geometry: the JS mirror disagrees with '
      + 'partlib.packing_box() in ' + bad + ' band(s). One of the two was '
      + 'edited without the other.');
})();

let pkCompress = 0;
let pkBuilt = 0;          /* how many parts are in the box */

function pkDraw(){
  if (!$('pkStack')) return;
  /* clear every band first: a part that is no longer placed must not
     linger from the previous state */
  $('pkStack').querySelectorAll('path').forEach(function(p){
    p.setAttribute('d', 'M0 0');
  });
  pkBands(pkCompress, pkBuilt).forEach(function(b){
    const el = $(b[0]);
    if (el) el.setAttribute('d', b[1]);
  });
  const mark = $('pkBottomed');
  if (mark) mark.setAttribute('display',
    pkCompress >= 0.999 ? 'inline' : 'none');
}


/* ======================================================== LESSON 1 ===
   BUILD THE STACK.

   THE METHOD IS THE 657'S, not a quiz. The 657 narrates while the model
   demonstrates, then the learner works the same cutaway themselves --
   "You will not only watch." Scored tasks were deliberately taken OUT of
   its lesson flow (LESSON_TASKS_ENABLED = false, 2026-10-28), so this
   lesson has no Check button and no score. The drawing shows whether a
   part belongs by accepting it or not. */

let pkDemo = null;

function lesson1(){
  cardHead('01 · Build the stack',
           'A standard PTFE V-ring set is installed from the floor of the '
           + 'packing box upward, one part at a time, each seated with the '
           + 'packing follower. Watch it built, then build it yourself.');

  const run = el('button', 'pk-act', 'Show the set being built');
  run.type = 'button';
  run.addEventListener('click', demoBuild);
  card.appendChild(run);

  const strip = el('div', 'pk-parts');
  BUILD_ORDER.forEach(function(part, i){
    const b = el('button', 'pk-part', part.label);
    b.type = 'button';
    b.dataset.i = i;
    b.addEventListener('click', function(){ placePart(i); });
    strip.appendChild(b);
  });
  card.appendChild(el('p', 'pk-sub', 'Place each part in turn. The box '
                      + 'takes them from the bottom up; a part offered out '
                      + 'of turn has nothing to sit on.'));
  card.appendChild(strip);
  card.appendChild(el('div', 'pk-state'));
  refreshBuild();
}

function stopDemo(){
  if (pkDemo){ clearTimeout(pkDemo); pkDemo = null; }
}

function demoBuild(){
  stopDemo();
  pkBuilt = 0; pkCompress = 0; pkDraw(); refreshBuild();
  const step = function(){
    if (pkBuilt >= BUILD_ORDER.length){ pkDemo = null; refreshBuild(); return; }
    pkBuilt += 1;
    pkDraw();
    refreshBuild();
    pkDemo = setTimeout(step, 900);
  };
  pkDemo = setTimeout(step, 400);
}

function placePart(i){
  stopDemo();
  /* The box takes the next part and nothing else. A part out of turn is
     simply not accepted -- the model refuses rather than marking. */
  if (i === pkBuilt){ pkBuilt += 1; }
  else if (i === pkBuilt - 1){ pkBuilt -= 1; }   /* take the last one back */
  pkDraw();
  refreshBuild();
}

function refreshBuild(){
  const strip = card.querySelector('.pk-parts');
  if (strip) strip.querySelectorAll('.pk-part').forEach(function(b){
    const i = +b.dataset.i;
    b.classList.toggle('placed', i < pkBuilt);
    b.classList.toggle('next', i === pkBuilt);
  });
  const st = card.querySelector('.pk-state');
  if (!st) return;
  st.textContent = '';
  if (pkBuilt === 0){
    st.appendChild(el('div', null, 'The packing box is empty. The spring '
                      + 'goes in first, against the box floor.'));
  } else if (pkBuilt < BUILD_ORDER.length){
    st.appendChild(el('b', null, BUILD_ORDER[pkBuilt - 1].label + ' placed'));
    st.appendChild(el('div', null, 'Next: ' + BUILD_ORDER[pkBuilt].label
                      + '.'));
  } else {
    st.appendChild(el('b', null, 'The set is complete'));
    st.appendChild(el('div', null, 'The packing follower now seats the '
                      + 'column. The adapters face the V-rings: female '
                      + 'above, male below. On a leak-off arrangement the '
                      + 'lantern ring sits at the port.'));
    st.appendChild(el('span', 'doc',
                      'CVH Figure 3.24 · ET IM D100398X012 Figure 4'));
  }
}

/* ======================================================== LESSON 2 ===
   SET IT. Divided by MATERIAL -- PTFE, graphite, ENVIRO-SEAL -- which is
   how ch2-cmp-stem-packing-by-service divides it. Within a material, each
   arrangement carries its own stopping criterion, and `visible` says
   whether that criterion is something on the assembly or a number in a
   manual. That distinction is the lesson; the material is the shelf it
   sits on, and it is also Figure 5.5's own axis in lesson 3. */

let mat = null, arr = null;

function lesson2(){
  cardHead('02 · Set it, and know what stopped you',
           'Packing is selected by material. Each material is compressed '
           + 'by its own method, and the method determines what indicates '
           + 'the stopping point.');

  MATERIALS.forEach(function(M){
    const box = el('div', 'pk-fam' + (mat === M.key ? ' on' : ''));
    box.appendChild(el('b', null, M.name));
    box.appendChild(el('span', null, M.character));
    box.addEventListener('click', function(){
      mat = M.key; arr = null;
      pkCompress = 0; pkDraw();
      showTrace(M.trace);
      lesson2();
    });
    if (mat === M.key){
      M.arrangements.forEach(function(A){
        const b = el('button',
                     'pk-member' + (arr === A.name ? ' on' : ''), A.name);
        b.type = 'button';
        b.addEventListener('click', function(ev){
          ev.stopPropagation();
          arr = A.name;
          lesson2();
        });
        box.appendChild(b);
      });
    }
    card.appendChild(box);
  });

  if (!arr){
    card.appendChild(el('div', 'pk-verdict',
                        'Pick a material, then an arrangement.'));
  } else {
    let A = null;
    MATERIALS.forEach(function(M){
      if (M.key === mat)
        M.arrangements.forEach(function(x){ if (x.name === arr) A = x; });
    });
    showVerdict(A);
  }
}

function showVerdict(A){
  const v = el('div', 'pk-verdict ' + (A.visible ? 'seen' : 'lookup'));
  v.appendChild(el('b', null, A.visible
    ? 'The stopping point is visible on the assembly'
    : 'Nothing on the assembly indicates the stopping point'));
  v.appendChild(el('div', null, A.stop));
  if (!A.visible)
    v.appendChild(el('div', null,
      'The torque and load scale values are published in the instruction '
      + 'manuals and are not reproduced here.'));
  if (A.doc) v.appendChild(el('span', 'doc', A.doc));
  card.appendChild(v);
  tightenControl(A);
}

/* THE DRAWING IS ONE ARRANGEMENT. ED Fig 20B draws the spring-loaded
   single PTFE V-ring box, so that is the only arrangement whose stack we
   can actually move. The others get a plain statement instead of an
   animation of a box that is not theirs -- a graphite stack has lantern
   rings and no coil spring, and recolouring this one would be a lie with
   a slider on it. */
function tightenControl(A){
  const isDrawn = (A.name.indexOf('Spring-loaded') === 0);
  if (!isDrawn){
    pkCompress = 0; pkDraw();
    const n = el('p', 'pk-note',
      'The drawing is the spring-loaded PTFE arrangement, taken from ED '
      + 'NPS 8 Figure 20B. The graphite and ENVIRO-SEAL arrangements use '
      + 'different stacks and are not drawn here.');
    card.appendChild(n);
    return;
  }

  const wrap = el('div', 'pk-tighten');
  wrap.appendChild(el('label', null, 'Tighten the flange nuts'));
  const sl = document.createElement('input');
  sl.type = 'range'; sl.min = '0'; sl.max = '1000';
  sl.value = String(Math.round(pkCompress * 1000));
  sl.addEventListener('input', function(){
    pkCompress = (+sl.value) / 1000;
    pkDraw();
    readout();
  });
  wrap.appendChild(sl);
  const out = el('div', 'pk-travel');
  wrap.appendChild(out);
  card.appendChild(wrap);

  function readout(){
    const D = PACKBOX.dims;
    const moved = D.followerTravelIn * pkCompress;
    out.textContent = '';
    const b = el('b', null, moved.toFixed(3) + ' in');
    out.appendChild(b);
    out.appendChild(el('span', null,
      ' of ' + D.followerTravelIn.toFixed(3) + ' in to the packing box face'));
    if (pkCompress >= 0.999){
      const done = el('div', 'pk-stopmsg');
      done.textContent = 'The follower shoulder is against the packing '
        + 'box face. Further tightening does not move it. The spring still '
        + 'has '
        + (D.springHIn - D.springTurns * D.springWireIn
           - D.followerTravelIn).toFixed(2)
        + ' inches of travel before it is solid, so the follower is the '
        + 'stop, not the spring.';
      out.appendChild(done);
    }
  }
  readout();
}

/* ======================================================== LESSON 3 ===
   WHAT IT COSTS YOU. Force C off Figure 5.5, against a bench-set span so
   the number has a scale. */

const STEMS = Object.keys(FRICTION);
let stem = '1/2', cls = '600', ptype = 'graphite';
const AREA = 100;          /* sq in -- the Handbook's own worked actuator */

function forceC(){
  const row = FRICTION[stem];
  if (!row) return null;
  if (ptype === 'ptfeSingle') return row.ptfeSingle;
  if (ptype === 'ptfeDouble') return row.ptfeDouble;
  const g = row.graphite[cls];
  return (g === undefined) ? null : g;      /* a printed dash is NOT zero */
}

function sel(label, opts, value, onChange){
  const wrap = el('label', null, label);
  const s = document.createElement('select');
  opts.forEach(function(o){
    const val = (o instanceof Array) ? o[0] : o;
    const txt = (o instanceof Array) ? o[1] : o;
    const op = document.createElement('option');
    op.value = val;
    op.textContent = txt;
    if (val === value) op.selected = true;
    s.appendChild(op);
  });
  s.addEventListener('change', function(){ onChange(s.value); });
  wrap.appendChild(s);
  return wrap;
}

function paintColumn(material){
  /* The drawing carries the material, so force C is read off the thing
     being looked at rather than from a detached panel. Colour is the
     material: PTFE white, graphite grey. */
  const cls = (material === 'graphite') ? 'pk-graphite' : 'pk-ring';
  for (let i = 0; i < BUILD_ORDER.length; i++){
    const el = $('pkBand' + i);
    if (!el) continue;
    const adapter = BUILD_ORDER[i].key.indexOf('adapter') >= 0;
    el.setAttribute('class',
      material === 'graphite' ? 'pk-graphite'
                              : (adapter ? 'pk-adapter' : 'pk-ring'));
  }
}

function annotateForce(C, frac){
  const g = $('pkForce');
  if (!g) return;
  if (C === null){ g.setAttribute('display', 'none'); return; }
  g.setAttribute('display', 'inline');
  const bar = $('pkForceBar'), txt = $('pkForceTxt'), sub = $('pkForceSub');
  if (bar) bar.setAttribute('width', String(Math.max(2, 300 * frac)));
  if (txt) txt.textContent = C + ' lbf';
  if (sub) sub.textContent = Math.round(frac * 100)
      + '% of the 6-15 psig span on 100 sq in';
}

function lesson3(){
  cardHead('03 · Force C, and what it costs',
           'Packing friction is force C in the A plus B plus C plus D '
           + 'total that sizes an actuator. Figure 5.5 publishes the '
           + 'values by stem size, pressure class and packing material.');

  const r1 = el('div', 'pk-row');
  r1.appendChild(sel('Stem size, in', STEMS, stem,
                     function(v){ stem = v; lesson3(); }));
  r1.appendChild(sel('Pressure class',
                     ['150', '300', '600', '900', '1500', '2500'], cls,
                     function(v){ cls = v; lesson3(); }));
  card.appendChild(r1);

  const r2 = el('div', 'pk-row');
  r2.appendChild(sel('Packing',
    [['ptfeSingle', 'PTFE, single'], ['ptfeDouble', 'PTFE, double'],
     ['graphite', 'Graphite ribbon / filament']], ptype,
    function(v){ ptype = v; lesson3(); }));
  card.appendChild(r2);

  /* the drawing answers first */
  pkBuilt = BUILD_ORDER.length;
  pkDraw();
  paintColumn(ptype === 'graphite' ? 'graphite' : 'ptfe');

  const C = forceC();
  const box = el('div', 'pk-C');
  if (C === null){
    box.appendChild(el('b', null, '—'));
    box.appendChild(el('span', null, 'not listed at this combination'));
  } else {
    box.appendChild(el('b', null, String(C)));
    box.appendChild(el('span', null, 'lbf'));
  }
  card.appendChild(box);

  if (C === null){
    annotateForce(null, 0);
    card.appendChild(el('div', 'pk-verdict',
      'Figure 5.5 prints a dash at this combination. No value is '
      + 'published, so none is reported here.'));
  } else {
    /* The Handbook's own worked actuator, CVH 5.11.2 p.126 -- 100 sq in
       with a 6-15 psig bench set -- reused as the yardstick so force C
       has a scale instead of being an abstract lbf. */
    const avail = (15 - 6) * AREA;
    const frac = Math.min(1, C / avail);
    annotateForce(C, frac);
    card.appendChild(el('div', 'pk-sub',
      Math.round(frac * 100) + ' per cent of the 6 to 15 psig span on a '
      + '100 square inch diaphragm (' + avail + ' lbf), the Handbook’s '
      + 'own worked actuator. The figure is marked on the drawing.'));

    const v = el('div', 'pk-verdict ' + (frac > 0.33 ? 'lookup' : 'seen'));
    v.appendChild(el('b', null, frac > 0.33
      ? 'Force C is a significant share of the actuator output'
      : 'Force C is small at this combination'));
    v.appendChild(el('div', null, frac > 0.33
      ? 'At this combination force C accounts for a third or more of the '
        + 'force the actuator delivers across its full bench set range. '
        + 'Packing material is a force input to actuator sizing, not a '
        + 'detail of it.'
      : 'On graphite at a high pressure class the same stem can require '
        + 'an order of magnitude more. The published values span 20 to '
        + '3245 pounds force.'));
    card.appendChild(v);
  }

  card.appendChild(el('p', 'pk-note',
    'Figure 5.5 states that these are the frictional forces typically '
    + 'encountered when standard packing flange bolt torquing procedures '
    + 'are used. Force C therefore depends on the packing having been set '
    + 'by the published procedure. The Handbook also notes that C, unlike '
    + 'A, B and D, is not 100 percent repeatable.'));
}

/* The drawing's provenance, shown under every lesson. It used to sit
   inside the SVG; the crop left no room, and text belongs in the card
   anyway. The distinction it draws is the one that matters: the bonnet
   is TRACED, the packing column is MEASURED. */
function provenanceNote(){
  const p = el('p', 'pk-note');
  p.textContent =
    'The bonnet section is traced from ED NPS 8, instruction manual '
    + 'D100390X012, Figure 20B. The packing column is measured from the '
    + 'same figure. The stem measures 1.008 inches against a published '
    + '1.000 inches.';
  card.appendChild(p);
}

/* ------------------------------------------------------- the rail */
const LESSONS = [lesson1, lesson2, lesson3];

window.onPlaySection = function(i){
  stopDemo();
  if (i !== 2){ paintColumn('ptfe'); annotateForce(null, 0); }
  if (LESSONS[i]){ LESSONS[i](); provenanceNote(); }
};

/* Open on lesson 1 so the card is never empty behind the cover. */
lesson1();
provenanceNote();
