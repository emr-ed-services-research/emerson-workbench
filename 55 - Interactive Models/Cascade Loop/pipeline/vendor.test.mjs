/* The vendored physics must BE what it was vendored from.
 *
 * `pipeline/physics.js` carries a copy of the Process Core's capacity
 * layer and of lib/control.js, because the page has to be one file
 * opened from disk and neither of those can be fetched at runtime.
 *
 * A copy with no gate is a fork waiting to happen — and this vault
 * already has a rule about that: never hand-edit a vendored copy, edit
 * the source and re-vendor. This file is what makes "never" checkable.
 * It runs the vendored code and the authority side by side on the same
 * inputs and requires identical doubles.
 *
 *     node pipeline/vendor.test.mjs
 */

import { createRequire } from 'node:module';
import { fileURLToPath } from 'node:url';
import path from 'node:path';

const require = createRequire(import.meta.url);
const here = path.dirname(fileURLToPath(import.meta.url));
const vault = path.join(here, '..', '..', '..');

const vendored = require(path.join(here, 'physics.js'));

global.window = {};
require(path.join(vault, '45 - Process Core', 'src', 'capacity.js'));
const capacity = global.window.LPE;
const control = require(path.join(vault, '55 - Interactive Models', 'lib', 'control.js'));

let failures = 0;
const check = (label, ok, detail) => {
  console.log((ok ? '  ok  ' : '  FAIL') + '  ' + label);
  if (!ok) { failures++; if (detail) console.log('        ' + detail); }
};

console.log('vendored physics — identical to the layers it came from');

/* ---- capacity ---------------------------------------------------- */

(function tankMatches() {
  const SPEC = { diameter_ft: 8, height_ft: 12, outletCv: 380, level_ft: 2 };
  const a = vendored.tank(Object.assign({}, SPEC));
  const b = capacity.tank(Object.assign({}, SPEC));

  let worst = 0, at = -1;
  const inflows = [0, 250, 560, 700, 900];
  for (let i = 0; i < 4000; i++) {
    const q = inflows[i % inflows.length];
    const drain = (i % 700 === 0) ? 180 : 0;
    a.step(0.5, q, drain);
    b.step(0.5, q, drain);
    const d = Math.abs(a.level_ft - b.level_ft);
    if (d > worst) { worst = d; at = i; }
  }
  check('tank integrates identically over 4000 steps',
    worst === 0, 'diverged by ' + worst + ' at step ' + at);

  for (const h of [0.5, 3, 5, 9]) {
    a.level_ft = b.level_ft = h;
    check('outflow identical at ' + h + ' ft',
      a.outflow_gpm() === b.outflow_gpm(),
      a.outflow_gpm() + ' vs ' + b.outflow_gpm());
    check('tau identical at ' + h + ' ft',
      a.tau_s() === b.tau_s(), a.tau_s() + ' vs ' + b.tau_s());
  }

  for (const q of [250, 560, 791]) {
    check('settling level identical for ' + q + ' gpm',
      a.settles_at_ft(q) === b.settles_at_ft(q));
  }
  check('constants identical',
    vendored.PSI_PER_FOOT_WATER === capacity.PSI_PER_FOOT_WATER &&
    vendored.GAL_PER_CUFT === capacity.GAL_PER_CUFT);
})();

/* ---- control ----------------------------------------------------- */

(function pidMatches() {
  const mk = (Ctor) => new Ctor({
    gains: { gain: 1.4, reset: 25, rate: 3 },
    setpoint: 55, outMin: 0, outMax: 100, manualOutput: 30,
  });
  const a = mk(vendored.PID);
  const b = mk(control.PID);
  a.toAuto(20); b.toAuto(20);

  let worst = 0, at = -1;
  let pv = 20;
  for (let i = 0; i < 3000; i++) {
    pv += Math.sin(i / 23) * 1.7 + (i % 311 === 0 ? -12 : 0);
    const oa = a.update(pv, 0.5);
    const ob = b.update(pv, 0.5);
    const d = Math.abs(oa - ob);
    if (d > worst) { worst = d; at = i; }
  }
  check('PID identical over 3000 scans, derivative and windup included',
    worst === 0, 'diverged by ' + worst + ' at scan ' + at);
})();

(function cascadeMatches() {
  const build = (lib) => {
    const outer = new lib.PID({ gains: { gain: 0.9, reset: 60 }, setpoint: 5,
                                outMin: 0, outMax: 100 });
    const inner = new lib.PID({ gains: { gain: 2.2, reset: 3 }, setpoint: 40,
                                outMin: 0, outMax: 100 });
    outer.toAuto(3); inner.toAuto(40);
    return new lib.Cascade(outer, inner);
  };
  const a = build(vendored), b = build(control);
  let worst = 0;
  for (let i = 0; i < 2000; i++) {
    const outerPv = 3 + Math.sin(i / 71) * 1.2;
    const innerPv = 40 + Math.cos(i / 13) * 6;
    if (i === 900) { a.disable(); b.disable(); }
    if (i === 1400) { a.enable(); b.enable(); }
    const d = Math.abs(a.update(outerPv, innerPv, 0.5) - b.update(outerPv, innerPv, 0.5));
    if (d > worst) worst = d;
  }
  check('Cascade identical across open and close', worst === 0,
    'diverged by ' + worst);
})();

/* ---- the valve, which has no authority elsewhere ------------------ */

(function valveIsHonest() {
  const v = new vendored.Valve({ strokeTime: 4, deadband: 0.5, position: 0 });
  v.write(50);
  for (let i = 0; i < 100; i++) v.step(0.1);
  check('valve reaches its command', Math.abs(v.position - 50) < 1e-9,
    'at ' + v.position);

  const t = new vendored.Valve({ strokeTime: 4, position: 0 });
  t.write(100);
  let elapsed = 0;
  while (t.position < 100 && elapsed < 60) { t.step(0.05); elapsed += 0.05; }
  check('full stroke takes the declared stroke time',
    Math.abs(elapsed - 4) < 0.1, 'took ' + elapsed.toFixed(2) + ' s');

  const d = new vendored.Valve({ strokeTime: 4, deadband: 2, position: 50 });
  d.write(51);
  for (let i = 0; i < 100; i++) d.step(0.1);
  check('a command inside the deadband moves nothing', d.position === 50,
    'moved to ' + d.position);

  check('the inner element is much faster than the tank',
    4 < capacity.tank({ diameter_ft: 8, height_ft: 12, outletCv: 380 })
          .tau_s(5) / 50,
    'a 4 s stroke against a 404 s tank is the precondition lesson 3 rests on');
})();

console.log(failures ? '\n  ' + failures + ' FAILED' : '\n  all passed');
process.exit(failures ? 1 : 0);
