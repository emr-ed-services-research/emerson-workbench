/* Capture a lesson's choreography as frames.
 *
 *   node lib/capture-lesson.mjs <model.html> --section 1 --from 36.4 --to 60.5
 *                               [--fps 25] [--out DIR] [--width 1600] [--height 1000]
 *
 * WHY THIS EXISTS. A Synthesia scene takes a video or an image as its
 * background, and left to itself Synthesia invents one -- on our own
 * narration it produced a nameplate reading "MFG: APEX CONTROLS, 150 PSI"
 * while the voice said 3 to 11 psig. Every visual has to be supplied, and
 * the only correct, sourced picture of this actuator that MOVES is the
 * model. This turns it into footage.
 *
 * HOW. Chrome headless with the DevTools Protocol -- node 24 has WebSocket
 * built in, so no puppeteer and no install. One browser, one connection,
 * one screenshot per frame.
 *
 * The clock is NOT real time. pbFrame() reads audio.currentTime and runs
 * off requestAnimationFrame, which a headless capture cannot pace
 * reliably. Instead each frame REPLAYS the choreography from the section's
 * start up to t: every segment's enter(), every cue already passed, and
 * tick(p) for the segment in progress. Deterministic, frame-exact, and it
 * re-renders identically if you run it again -- which is the point. The
 * footage is a build artifact, not a recording of a performance.
 */
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';

const CHROME = 'C:/Program Files/Google/Chrome/Application/chrome.exe';
const PORT = 9333;

function arg(name, dflt) {
  const i = process.argv.indexOf('--' + name);
  return i > -1 ? process.argv[i + 1] : dflt;
}

const model = process.argv[2];
if (!model) { console.error('usage: capture-lesson.mjs <model.html> --section N --from T --to T'); process.exit(2); }
const section = +arg('section', 1);
const from = +arg('from', 0);
const to = +arg('to', 10);
const fps = +arg('fps', 25);
const width = +arg('width', 1600);
const height = +arg('height', 1000);
const outDir = arg('out', path.join(os.tmpdir(), 'lesson-frames'));

const sleep = ms => new Promise(r => setTimeout(r, ms));

/* ---- the seek, injected once and called per frame ---- */
const SEEK = `
window.__capSeek = function(secIdx, t){
  if (typeof reset === 'function') reset();          // clean state every frame
  var sec = SECTIONS[secIdx];
  for (var i = sec.startIdx; i <= sec.endIdx; i++){
    var st = TIMING[i].start, du = TIMING[i].duration;
    if (st > t) break;
    if (CHOREO[i] && CHOREO[i].enter) CHOREO[i].enter();
    var p = Math.min(1, Math.max(0, (t - st) / du));
    if (CHOREO[i] && CHOREO[i].cues)
      CHOREO[i].cues.forEach(function(c){ if (p >= c[0]) c[1](); });
    if (CHOREO[i] && CHOREO[i].tick) CHOREO[i].tick(p);
  }
  update();
  return true;
};
/* the lessons rail and the task card are page furniture, not the subject */
(function(){
  var r = document.getElementById('indexRail'); if (r) r.style.display = 'none';
  var c = document.getElementById('taskCard');  if (c) c.hidden = true;
  var t = document.getElementById('theme-toggle'); if (t) t.style.display = 'none';
})();
true;`;

async function main() {
  fs.mkdirSync(outDir, { recursive: true });
  for (const f of fs.readdirSync(outDir)) if (f.endsWith('.png')) fs.unlinkSync(path.join(outDir, f));

  const url = 'file:///' + path.resolve(model).replace(/\\/g, '/').replace(/ /g, '%20');
  const chrome = spawn(CHROME, [
    '--headless=new', '--disable-gpu', '--hide-scrollbars',
    '--remote-debugging-port=' + PORT,
    '--window-size=' + width + ',' + height,
    '--user-data-dir=' + path.join(os.tmpdir(), 'cap-profile'),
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
  if (!target) { chrome.kill(); throw new Error('Chrome did not expose a debug target'); }

  const ws = new WebSocket(target.webSocketDebuggerUrl);
  await new Promise((res, rej) => { ws.onopen = res; ws.onerror = rej; });

  let id = 0;
  const pending = new Map();
  ws.onmessage = ev => {
    const m = JSON.parse(ev.data);
    if (m.id && pending.has(m.id)) { pending.get(m.id)(m); pending.delete(m.id); }
  };
  const send = (method, params = {}) => new Promise(res => {
    const n = ++id; pending.set(n, res);
    ws.send(JSON.stringify({ id: n, method, params }));
  });

  /* Chrome's --window-size includes its own furniture, so a request for
     1600x1000 came back 1582x904. Force the viewport instead: the frames
     have to be an exact, known size or the video is not 16:9. */
  await send('Emulation.setDeviceMetricsOverride',
    { width, height, deviceScaleFactor: 1, mobile: false });

  // wait for the page's own script to have defined the lesson data
  for (let i = 0; i < 60; i++) {
    const r = await send('Runtime.evaluate',
      { expression: 'typeof SECTIONS !== "undefined" && typeof CHOREO !== "undefined"', returnByValue: true });
    if (r.result?.result?.value === true) break;
    await sleep(400);
  }
  await send('Runtime.evaluate', { expression: SEEK, returnByValue: true });

  const n = Math.max(1, Math.round((to - from) * fps));
  process.stdout.write(`capturing ${n} frames, ${from}s..${to}s at ${fps}fps\n`);
  for (let k = 0; k < n; k++) {
    const t = from + k / fps;
    await send('Runtime.evaluate',
      { expression: `__capSeek(${section}, ${t})`, returnByValue: true });
    const shot = await send('Page.captureScreenshot', { format: 'png' });
    fs.writeFileSync(path.join(outDir, String(k).padStart(5, '0') + '.png'),
      Buffer.from(shot.result.data, 'base64'));
    if (k % 25 === 0) process.stdout.write(`  ${k}/${n}\n`);
  }
  ws.close(); chrome.kill();
  process.stdout.write(`done -> ${outDir}\n`);
}

main().catch(e => { console.error(e.message); process.exit(1); });
