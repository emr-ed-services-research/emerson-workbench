/* Drive a model the way a learner does, through its own buttons.
 *
 *   node lib/check-course-flow.mjs "<Model> Working Model/<model>.html"
 *
 * WHY THIS EXISTS, STATED PLAINLY. The assessments in the 657 were
 * unreachable twice, on two consecutive days, and both times the unit
 * tests passed:
 *
 *   1. The hand-off that starts a task sat inside playAllFinish(), where
 *      the variable it reads is not in scope. No lesson ever started a
 *      task. The tests called taskEnterFor() directly.
 *   2. Fixed, it still never fired for anyone, because Play All -- the
 *      one button a learner actually presses -- returns to the next
 *      lesson before reaching the hand-off. The tests called
 *      playSection() directly.
 *
 * Both times the pieces worked and the door was locked. A test that
 * reaches past the UI to call the function under test cannot catch that,
 * by construction. So this one presses buttons: it dismisses the welcome
 * card by clicking it, presses Play all lessons, and asserts what the
 * course does.
 *
 * WHAT IT ASSERTS CHANGED ON 2026-10-28. The assessments were taken out
 * of the lesson flow at Franz's request, so the thing this check was
 * written to catch -- a lesson failing to hand over to its task -- is no
 * longer a defect but the specification. It now asserts the opposite
 * with the same rigour: that NOTHING interrupts the four lessons, and
 * that the course still reaches its completion screen on its own. The
 * check was not weakened, it was pointed the other way; if a task ever
 * reappears mid-course, this fails.
 *
 * It skips each video to its last half-second rather than waiting out
 * four minutes of narration. That is the only shortcut taken, and it is
 * taken on the MEDIA, not on the page's logic -- the lesson still ends
 * the way it ends for a learner, by the video running out.
 *
 * Exits 1 on the first thing that does not happen.
 */
import { spawn } from 'node:child_process';
import path from 'node:path';
import os from 'node:os';

const CHROME = 'C:/Program Files/Google/Chrome/Application/chrome.exe';
const PORT = 9471;
const sleep = ms => new Promise(r => setTimeout(r, ms));

const model = process.argv[2];
if (!model) { console.error('usage: check-course-flow.mjs <model.html>'); process.exit(2); }
const url = 'file:///' + path.resolve(model).replace(/\\/g, '/').replace(/ /g, '%20');

let failures = 0;
function check(label, ok, detail) {
  console.log('  ' + (ok ? 'ok   ' : 'FAIL ') + label + (detail ? '   ' + detail : ''));
  if (!ok) failures++;
}

const chrome = spawn(CHROME, [
  '--headless=new', '--disable-gpu', '--hide-scrollbars',
  '--remote-debugging-port=' + PORT,
  '--autoplay-policy=no-user-gesture-required', '--mute-audio',
  '--window-size=1500,900',
  '--user-data-dir=' + path.join(os.tmpdir(), 'course-flow'),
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
ws.onmessage = ev => {
  const m = JSON.parse(ev.data);
  if (m.id && pending.has(m.id)) { pending.get(m.id)(m); pending.delete(m.id); }
};
const ev = expr => new Promise(res => {
  const n = ++id; pending.set(n, m => res(m.result?.result?.value));
  ws.send(JSON.stringify({ id: n, method: 'Runtime.evaluate',
                           params: { expression: expr, returnByValue: true } }));
});

const state = async () => JSON.parse(await ev(
  "JSON.stringify({sec:activeSection,playing:playing,pending:" +
  "(typeof playAllPending!=='undefined'?playAllPending:-1)," +
  "task:(typeof activeTask!=='undefined'&&activeTask)?activeTask.assess.spec.competency:null," +
  "cardTitle:(document.querySelector('#cardLayer .card-title')||{}).textContent||''})"));

await ev("window.__e=[];window.addEventListener('error',function(e){window.__e.push(''+e.message)});1");
await sleep(3000);

console.log('course flow, driven through the page\'s own controls');
check('no errors on load', (await ev("(window.__e||[]).join('|')||'none'")) === 'none');

/* The welcome card: Begin, then the hand-off button. Clicked, not called. */
await ev("var b=document.querySelector('#cardLayer .card-btn'); if(b)b.click(); 1");
await sleep(700);
await ev("var b=document.querySelector('#cardLayer .card-btn'); if(b)b.click(); 1");
await sleep(800);
/* The cover hands over to the actuator and stops; starting the course is
   a separate press. So the layer really should be blank here. */
check('cover dismissed to the actuator, nothing auto-started',
      !(await ev("document.getElementById('cardLayer').classList.contains('visible')")) &&
      !(await ev("playing")));

/* The button a learner actually presses. */
check('the rail offers Play all lessons',
      (await ev("document.querySelector('#playAllBtn .label').textContent")) === 'Play all lessons',
      await ev("document.querySelector('#playAllBtn .label').textContent"));
await ev("document.getElementById('playAllBtn').click();1");
const interrupted = [];
const played = new Set();
for (let guard = 0; guard < 400; guard++) {
  const st = await state();
  /* Anything that opens a task mid-course is now a defect. Recorded
     rather than cleared, so the failure names which lesson did it. */
  if (st.task) { interrupted.push('L' + (st.pending + 1) + ':' + st.task); await sleep(400); continue; }
  if (st.cardTitle === 'Lessons complete') break;
  if (st.playing) {
    played.add(st.sec);
    await ev("(function(){var v=document.getElementById('pb-video');" +
             "if(v.duration&&v.currentTime<v.duration-0.4)v.currentTime=v.duration-0.3;})();1");
  }
  await sleep(250);
}

check('nothing interrupted the lessons', interrupted.length === 0, interrupted.join(' '));
check('all four lessons played', played.size === 4,
      'played ' + [...played].sort().join(','));
const fin = await state();
check('course ends on its completion screen', fin.cardTitle === 'Lessons complete', fin.cardTitle);
check('the task card never opened',
      !(await ev("(function(){var c=document.getElementById('taskCard');" +
                 "return c && !c.hidden && getComputedStyle(c).display!=='none';})()")));
check('no errors at the end', (await ev("(window.__e||[]).join('|')||'none'")) === 'none');

ws.close(); chrome.kill();
console.log(failures ? '\nCOURSE FLOW FAILED' : '\ncourse flow ok');
process.exit(failures ? 1 : 0);
