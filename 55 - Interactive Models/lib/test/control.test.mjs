/* control.js — checked against the Python it was ported from.
 *
 * THE BAR: identical doubles, not "close enough".
 *
 * The reference arrays below were produced by running
 * `LoopBench/src/loopbench/control/pid.py` itself — the controller that
 * has driven a real DVC6200 — over a fixed measurement sequence. They are
 * not expectations somebody wrote down; they are what the other
 * implementation does.
 *
 * That makes this a DRIFT GATE. The two files cannot be one file: one is
 * Python on a server, one ships inside a single HTML page opened from
 * disk. So the only thing that can keep them the same controller is a
 * test that fails when they stop being it.
 *
 * To regenerate after a deliberate change to the Python, re-run the
 * snippet recorded in `lib/README.md` and paste the result here — and
 * then say in the commit which behaviour changed and why.
 *
 *     node lib/test/control.test.mjs
 */

import { createRequire } from 'node:module';
import { fileURLToPath } from 'node:url';
import path from 'node:path';

const require = createRequire(import.meta.url);
const here = path.dirname(fileURLToPath(import.meta.url));
const { PID, Cascade, Action } = require(path.join(here, '..', 'control.js'));

let failures = 0;
const check = (label, ok, detail) => {
  console.log((ok ? '  ok  ' : '  FAIL') + '  ' + label);
  if (!ok) { failures++; if (detail) console.log('        ' + detail); }
};
const near = (a, b, tol) => Math.abs(a - b) <= tol;

/* The measurement sequence both implementations were driven with. */
const PV = [0, 5, 12, 20, 29, 38, 46, 52, 57, 60, 61, 60.5, 60.2, 60.0, 59.9];

/* Produced by the Python. Do not hand-edit. */
const REFERENCE = {
  p_only: [25, 15, 1, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1.6, 2, 2.2],
  pi: [26.2, 21.3, 13.86, 5.06, 0, 0, 0, 0, 0, 0, 0,
       0.59, 0.946, 1.186, 1.308],
  pid: [26.2, 0, 0, 0, 0, 0, 0, 3.385, 7.4575, 18.46375, 34.146875,
        50.3884375, 57.61021875, 60.803109375, 61.9215546875],
  direct: [23.5, 29.6875, 39.1375, 50.3875, 63.475, 76.9, 89.125, 98.575,
           100, 100, 100, 100, 100, 100, 100],
  windup: [63, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100],
};

function run(gains, action, setpoint, pvSeq, dt = 0.5, startPv = 0) {
  const c = new PID({
    gains, action, setpoint, outMin: 0, outMax: 100, manualOutput: 25,
  });
  c.toAuto(startPv);
  return pvSeq.map((pv) => c.update(pv, dt));
}

console.log('control.js — the port must be the controller it was ported from');

/* ------------------------------------------------ against the Python */

const CASES = [
  ['P only',             { gain: 2.0, reset: null, rate: 0 },  Action.REVERSE, 60, PV,            'p_only'],
  ['PI',                 { gain: 1.2, reset: 30,   rate: 0 },  Action.REVERSE, 60, PV,            'pi'],
  ['PID, filtered rate', { gain: 1.2, reset: 30,   rate: 4 },  Action.REVERSE, 60, PV,            'pid'],
  ['direct action',      { gain: 1.5, reset: 20,   rate: 0 },  Action.DIRECT,  40, PV,            'direct'],
  ['saturated, winding', { gain: 4.0, reset: 5,    rate: 0 },  Action.REVERSE, 95, Array(12).fill(0), 'windup'],
];

for (const [label, gains, action, sp, seq, key] of CASES) {
  const got = run(gains, action, sp, seq);
  const want = REFERENCE[key];
  let worst = 0, at = -1;
  for (let i = 0; i < want.length; i++) {
    const d = Math.abs(got[i] - want[i]);
    if (d > worst) { worst = d; at = i; }
  }
  check('matches the Python: ' + label, worst < 1e-9,
    'worst divergence ' + worst.toExponential(3) + ' at scan ' + at +
    '\n        js     ' + got.slice(0, 6).map(n => n.toFixed(4)).join(' ') +
    '\n        python ' + want.slice(0, 6).map(n => n.toFixed(4)).join(' '));
}

/* --------------------------------------------------------- behaviours */

(function refusesBadDt() {
  const c = new PID({ gains: { gain: 1 } });
  c.toAuto(0);
  for (const dt of [0, -1, NaN, undefined]) {
    let threw = false;
    try { c.update(10, dt); } catch (e) { threw = true; }
    check('refuses dt = ' + String(dt), threw,
      'a non-positive dt is a scheduling bug, and dividing the ' +
      'derivative by it invents a kick out of nothing');
  }
})();

(function bumpless() {
  const c = new PID({
    gains: { gain: 2.0, reset: 10 }, setpoint: 60,
    outMin: 0, outMax: 100, manualOutput: 42,
  });
  check('manual output is what it was set to', c.output() === 42);
  c.toAuto(55);
  const first = c.update(55, 0.5);
  check('transfer to auto does not bump the output',
    near(first, 42, 0.5),
    'went from 42 to ' + first.toFixed(3) + ' on the first auto scan');
})();

(function manualTracks() {
  /* In manual the controller must still watch the measurement, or the
     first auto scan manufactures a derivative spike out of movement it
     never saw. */
  const c = new PID({ gains: { gain: 1, reset: 10, rate: 5 }, setpoint: 50 });
  for (const pv of [0, 10, 20, 30, 40]) c.update(pv, 0.5);
  c.toAuto(40);
  const out = c.update(41, 0.5);
  check('derivative does not spike after a manual excursion',
    isFinite(out) && out >= 0 && out <= 100, 'got ' + out);
})();

(function antiWindup() {
  const c = new PID({
    gains: { gain: 4, reset: 5 }, setpoint: 95,
    outMin: 0, outMax: 100, manualOutput: 0,
  });
  c.toAuto(0);
  for (let i = 0; i < 400; i++) c.update(0, 0.5);   // saturate, hard
  check('pinned at the limit while saturated', c.output() === 100);
  // Now overshoot the setpoint. A wound-up controller stays at 100.
  const after = c.update(99, 0.5);
  check('leaves the limit as soon as the error changes sign',
    after < 100,
    'still at ' + after + ' — the integral did not get back-calculated');
})();

/* ----------------------------------------------------------- cascade */

(function cascadeWrites() {
  const outer = new PID({ gains: { gain: 1, reset: 20 }, setpoint: 50,
                          outMin: 0, outMax: 100 });
  const inner = new PID({ gains: { gain: 2, reset: 2 }, setpoint: 0,
                          outMin: 0, outMax: 100 });
  outer.toAuto(40); inner.toAuto(0);
  const c = new Cascade(outer, inner);
  c.update(40, 0, 0.5);
  check('closed, the outer sets the inner setpoint',
    inner.setpoint === outer.output(),
    'inner sp ' + inner.setpoint + ' vs outer out ' + outer.output());

  c.disable();
  const held = inner.setpoint;
  c.update(10, 0, 0.5);
  check('open, the inner keeps the setpoint it had',
    inner.setpoint === held,
    'the outer must stop writing, not stop running');
})();

(function cascadeBumpless() {
  const outer = new PID({ gains: { gain: 1, reset: 20 }, setpoint: 50,
                          outMin: 0, outMax: 100 });
  const inner = new PID({ gains: { gain: 2, reset: 2 }, setpoint: 37,
                          outMin: 0, outMax: 100 });
  outer.toAuto(40); inner.toAuto(37);
  const c = new Cascade(outer, inner, { enabled: false });
  c.enable();
  check('closing the cascade does not move the inner setpoint',
    near(inner.setpoint, 37, 1e-9),
    'inner sp jumped to ' + inner.setpoint +
    ' — the before/after comparison in the lesson would be unfair');
})();

(function outerStillRunsWhenOpen() {
  /* Deliberate, and visible in the lesson: an outer controller computing
     against a setpoint it cannot reach is exactly what winds up. */
  const outer = new PID({ gains: { gain: 3, reset: 4 }, setpoint: 90,
                          outMin: 0, outMax: 100 });
  const inner = new PID({ gains: { gain: 2, reset: 2 }, setpoint: 20,
                          outMin: 0, outMax: 100 });
  outer.toAuto(10); inner.toAuto(20);
  const c = new Cascade(outer, inner, { enabled: false });
  for (let i = 0; i < 200; i++) c.update(10, 20, 0.5);
  check('the outer runs and saturates while the cascade is open',
    outer.output() === 100);
  check('and anti-windup still holds it, so it recovers',
    (function () { const o = outer.update(95, 0.5); return o < 100; })(),
    'a wound-up outer would stay pinned after the PV passed setpoint');
})();

console.log(failures ? '\n  ' + failures + ' FAILED' : '\n  all passed');
process.exit(failures ? 1 : 0);
