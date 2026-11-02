/* Does anything collide, at any window size, in any state?
 *
 *   node lib/check-layout.mjs "<Model> Working Model/<model>.html"
 *
 * WHY THIS EXISTS. Three collisions shipped in three days, and every one
 * was the same species: an element sized against one axis while its
 * neighbour was positioned against another, so they only met at window
 * sizes nobody happened to screenshot.
 *
 *   - the lesson list ran under the hero through the whole 900-1250px
 *     band, which is an ordinary laptop
 *   - Skip sat on the presenter below about 640px of height
 *   - the Emerson mark landed on the actuator's positioner
 *
 * Each was found by Franz, on his own screen, after I had looked at mine
 * and called it clean. A screenshot at one size cannot catch this class
 * of bug; a grid can.
 *
 * WHAT IT CHECKS, per state and per size:
 *   - declared pairs of elements do not overlap (a pair may carry a
 *     minimum width, for layouts that deliberately stack below it)
 *   - declared elements stay fully inside the viewport
 *   - the page never scrolls sideways
 *
 * The pairs are DECLARED, not inferred. An automatic "nothing may ever
 * touch anything" rule would fire on every deliberate overlap in the
 * page -- the card layer sits over the drawing on purpose, the hero sits
 * under the gradient wash on purpose. Listing the pairs that matter is
 * the honest version, and the list is the specification.
 *
 * Exits 1 on the first size/state where a declared pair meets.
 */
import { spawn } from 'node:child_process';
import path from 'node:path';
import os from 'node:os';

const CHROME = 'C:/Program Files/Google/Chrome/Application/chrome.exe';
const PORT = 9551;
const sleep = ms => new Promise(r => setTimeout(r, ms));

const model = process.argv[2];
if (!model) { console.error('usage: check-layout.mjs <model.html>'); process.exit(2); }
const url = 'file:///' + path.resolve(model).replace(/\\/g, '/').replace(/ /g, '%20');

/* A spread of real window shapes, not a sweep: a wide desktop, the
   laptop band where the hero/list collision lived, and two short ones,
   which is where the Skip collision lived. */
const SIZES = [
  [1909, 950], [1600, 900], [1500, 900], [1366, 768],
  [1280, 800], [1280, 700], [1100, 760], [1100, 620],
  [ 980, 700], [ 900, 560], [ 820, 620], [ 520, 700],
  /* A phone, both ways up. Added 2026-10-27: the presenter was composed
     on desktop windows only, and on a handset it came out at a fifth of
     the screen upright and SMALLER still on its side. Nothing in a
     12-size grid of desktop shapes could have reported that. */
  [ 390, 844], [ 844, 390],
];

/* Each state says how to get into it and what must not meet there. */
const STATES = [
  {
    name: 'cover',
    enter: "Cards.hide(); if (typeof showWelcome==='function') showWelcome(function(){}); 1",
    settle: 900,
    pairs: [
      /* Only above the stacking breakpoint. Below 1250 the render is a
         deliberate faded backdrop BEHIND the column -- overlapping is
         what it is for, and flagging it would be flagging the design. */
      ['#cardLayer .card-inner', '#cardLayer .card-hero', 'text column vs the render', 1251],
      ['#cardLayer .card-list', '#cardLayer .card-hero', 'lesson list vs the render', 1251],
      ['#cardLayer .card-logo', '#cardLayer .card-hero', 'Emerson mark vs the render'],
      /* Desktop only. On a phone the mark is back INSIDE the column, at
         the top, where it was in the build sent to Tom -- so it reports
         132x62px of "overlap", which is the mark's own size: containment,
         not collision. The pair still matters above the breakpoint, where
         the mark is fixed in a corner and can genuinely land on the text. */
      ['#cardLayer .card-logo', '#cardLayer .card-inner', 'Emerson mark vs the text column', 701],
    ],
    inside: ['#cardLayer .card-logo', '#cardLayer .card-btn'],
  },
  {
    name: 'intro playing',
    enter: "Cards.hide(); if (typeof showWelcome==='function') showWelcome(function(){});" +
           " var b=document.querySelector('#cardLayer .card-btn'); if(b)b.click(); 1",
    settle: 2000,
    pairs: [
      /* Above 540px tall only. Below that the frame is full-bleed by
         design and Skip is overlaid in a corner with a scrim. */
      ['#cardLayer .card-video', '#cardLayer .card-btn', 'presenter vs Skip', 0, 541],
      ['#cardLayer .card-video', '#cardLayer .card-logo-light', 'presenter vs the light mark'],
    ],
    inside: ['#cardLayer .card-video', '#cardLayer .card-btn'],
  },
  {
    name: 'lesson playing',
    enter: "Cards.hide(); playSection(1); 1",
    settle: 1800,
    pairs: [
      ['#pbBar', '#pbCtl', 'playhead vs its controls'],
      ['#presenterSlot', '#railList', 'presenter vs the lesson list'],
    ],
    inside: ['#pbBar', '#pbCC'],
  },
  {
    name: 'task open',
    enter: "Cards.hide(); if (typeof stopPlayback==='function') stopPlayback();" +
           " taskEnterFor(1); 1",
    settle: 900,
    pairs: [
      /* Above 820 only: narrower than that there is no rail to put the
         task in, so it floats over the drawing by design. */
      ['#taskCard', '#asm', 'task card vs the drawing', 821],
      ['#taskCard', '#presenterSlot', 'task card vs the presenter'],
    ],
    inside: ['#taskCard'],
  },
];

let failures = 0;
const fail = msg => { console.log('  FAIL ' + msg); failures++; };

const chrome = spawn(CHROME, [
  '--headless=new', '--disable-gpu', '--hide-scrollbars',
  '--remote-debugging-port=' + PORT,
  '--autoplay-policy=no-user-gesture-required', '--mute-audio',
  '--window-size=1500,900',
  '--user-data-dir=' + path.join(os.tmpdir(), 'layout-check'),
  url,
], { stdio: 'ignore' });

let target = null;
for (let i = 0; i < 60 && !target; i++) {
  await sleep(400);
  try {
    const list = await (await fetch(`http://127.0.0.1:${PORT}/json`)).json();
    target = list.find(t => t.type === 'page' && t.webSocketDebuggerUrl);
  } catch { /* not up yet */ }
}
if (!target) { chrome.kill(); console.error('Chrome did not expose a debug target'); process.exit(1); }

const ws = new WebSocket(target.webSocketDebuggerUrl);
await new Promise((res, rej) => { ws.onopen = res; ws.onerror = rej; });
let id = 0; const pending = new Map();
ws.onmessage = e => {
  const m = JSON.parse(e.data);
  if (m.id && pending.has(m.id)) { pending.get(m.id)(m); pending.delete(m.id); }
};
/* Every call is bounded. A page that holds the screen in fullscreen and
   is then resized can leave a CDP call unanswered forever; the first
   time that happened this check died on "unsettled top-level await",
   which reads as a crash rather than a result. Worse, it did not happen
   every run -- two runs of the same file disagreed about whether the
   task card fits a landscape phone. A bounded call turns a hang into a
   failure that names itself. */
const CALL_TIMEOUT_MS = 8000;
let timedOut = 0;
const cmd = (method, params) => new Promise(res => {
  const n = ++id;
  const timer = setTimeout(() => {
    if (pending.has(n)) { pending.delete(n); timedOut++; res({}); }
  }, CALL_TIMEOUT_MS);
  pending.set(n, m => { clearTimeout(timer); res(m); });
  ws.send(JSON.stringify({ id: n, method, params }));
});
const ev = async expr => {
  const r = await cmd('Runtime.evaluate', { expression: expr, returnByValue: true });
  return r.result?.result?.value;
};

/* Measured in the page: an element counts only if it is actually on
   screen -- display:none, zero size and opacity 0 are all "not there",
   and a hidden element overlapping something is not a defect. */
const PROBE = `(function(sel){
  var e = document.querySelector(sel);
  if (!e) return null;
  var cs = getComputedStyle(e);
  if (cs.display === 'none' || cs.visibility === 'hidden' || +cs.opacity === 0) return null;
  var r = e.getBoundingClientRect();
  if (r.width < 1 || r.height < 1) return null;
  return {l:r.left, t:r.top, r:r.right, b:r.bottom};
})`;

await sleep(3000);
console.log('layout, across ' + SIZES.length + ' window sizes and ' + STATES.length + ' states');

for (const st of STATES) {
  const bad = [];
  for (const [w, h] of SIZES) {
    /* Leave fullscreen BEFORE resizing, and before the next state is
       entered. The page asks for fullscreen by itself on a phone-shaped
       landscape window, and a leftover fullscreen from the previous
       size is what made this check disagree with itself. */
    await cmd('Runtime.evaluate', { expression:
      "(function(){try{if(document.fullscreenElement&&document.exitFullscreen)" +
      "document.exitFullscreen();}catch(e){}})();1" });
    await sleep(220);
    await cmd('Emulation.setDeviceMetricsOverride',
      { width: w, height: h, deviceScaleFactor: 1, mobile: false });
    await sleep(250);
    await ev(st.enter);
    await sleep(st.settle);

    if (await ev('document.documentElement.scrollWidth > document.documentElement.clientWidth'))
      bad.push(`${w}x${h}: the page scrolls sideways`);

    for (const [a, b, label, minW, minH] of st.pairs) {
      if (minW && w < minW) continue;
      /* A minimum HEIGHT, not just width. Some overlaps are deliberate
         only where there is no vertical room -- a phone on its side
         gives the presenter the whole screen and puts Skip on top of
         it, which is the point rather than a defect. */
      if (minH && h < minH) continue;
      const ra = await ev(`${PROBE}(${JSON.stringify(a)})`);
      const rb = await ev(`${PROBE}(${JSON.stringify(b)})`);
      if (!ra || !rb) continue;
      const over = ra.r > rb.l && ra.l < rb.r && ra.b > rb.t && ra.t < rb.b;
      if (over) {
        const dx = Math.round(Math.min(ra.r, rb.r) - Math.max(ra.l, rb.l));
        const dy = Math.round(Math.min(ra.b, rb.b) - Math.max(ra.t, rb.t));
        bad.push(`${w}x${h}: ${label} overlap by ${dx}x${dy}px`);
      }
    }
    for (const sel of (st.inside || [])) {
      const r = await ev(`${PROBE}(${JSON.stringify(sel)})`);
      if (!r) continue;
      if (r.l < -1 || r.t < -1 || r.r > w + 1 || r.b > h + 1)
        bad.push(`${w}x${h}: ${sel} is outside the window`);
    }
  }
  if (bad.length) { bad.forEach(fail); }
  else console.log('  ok   ' + st.name + ' — nothing collides at any size');
}

ws.close(); chrome.kill();
if (timedOut) {
  console.log('');
  console.log('  ' + timedOut + ' call(s) timed out: the page stopped answering, so');
  console.log('  whatever came after that point was not actually measured.');
  failures++;
}
console.log(failures ? '\nLAYOUT CHECK FAILED' : '\nlayout ok');
process.exit(failures ? 1 : 0);
