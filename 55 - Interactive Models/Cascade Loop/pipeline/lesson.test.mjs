/* The lessons have to teach what they claim.
 *
 * A page can render perfectly and still be teaching a lie. These run the
 * same physics the page runs, with the same numbers, and check that the
 * thing each lesson exists to show ACTUALLY HAPPENS -- not that the code
 * executes.
 *
 * The one that matters most is `cascadeRejectsBetter`. Lesson 3's whole
 * claim is that closing the link reduces the peak deviation from a
 * disturbance. If the tuning on this page does not deliver that, the
 * lesson is a slogan with an animation attached, and this file is what
 * refuses to let that ship.
 *
 *     node pipeline/lesson.test.mjs
 */

import { createRequire } from 'node:module';
import { fileURLToPath } from 'node:url';
import path from 'node:path';

const require = createRequire(import.meta.url);
const here = path.dirname(fileURLToPath(import.meta.url));
const P = require(path.join(here, 'physics.js'));

let failures = 0;
const check = (label, ok, detail) => {
  console.log((ok ? '  ok  ' : '  FAIL') + '  ' + label);
  if (!ok) { failures++; if (detail) console.log('        ' + detail); }
};

/* The page's own constants. Kept in step by eye for now -- see the note
   in Lesson Plan.md about making the page read them from one place. */
const TANK = { diameter_ft: 8, height_ft: 12, outletCv: 380 };
const SUPPLY_DP = 15;
const NOMINAL_GPM = 560;
const DT = 0.25;

function rig(opts) {
  opts = opts || {};
  const tank = P.tank(Object.assign({}, TANK, { level_ft: 5.0 }));
  const valve = new P.Valve({ strokeTime: opts.strokeTime || 4,
                              deadband: 0.5, ratedCv: 224, position: 50,
                              loadOffset: 6 });
  const zc = new P.Positioner({ valve: valve, setpoint: 50 });
  /* OUTER: level. Slow, because the tank is slow (tau ~404 s at mid-span).
     The INNER loop is the positioner, which is an instrument rather than a
     second PID in this scan -- a level controller cascading to a position
     loop is still a cascade, and modelling the positioner as a controller
     was the mistake that made the first version oscillate. */
  const lic = new P.PID({ gains: { gain: 1.1, reset: 110 }, setpoint: 5.0,
                          outMin: 0, outMax: 100, manualOutput: 50 });
  lic.toAuto(tank.level_ft);
  return { tank, valve, zc, lic, cascadeOn: false };
}

function settle(r, cascadeOn, seconds) {
  r.cascadeOn = cascadeOn;
  if (cascadeOn) {
    // Bumpless: the outer starts where the valve already is.
    r.lic._output = r.valve.position;
    r.lic.resetIntegral(r.valve.position);
  }
  for (let t = 0; t < seconds; t += DT) step(r, cascadeOn, 0);
}

function step(r, cascadeOn, drain) {
  const out = r.lic.update(r.tank.level_ft, DT);   // always runs
  if (cascadeOn) r.zc.setpoint = out;              // only sometimes writes
  r.zc.step(DT);
  r.tank.step(DT, r.valve.flow_gpm(SUPPLY_DP), drain);
}

/** Peak absolute deviation from setpoint over a disturbance and recovery. */
function disturb(r, cascadeOn, drain_gpm, holdSeconds, recoverSeconds) {
  let peak = 0;
  const watch = () => {
    const d = Math.abs(r.tank.level_ft - r.lic.setpoint);
    if (d > peak) peak = d;
  };
  for (let t = 0; t < holdSeconds; t += DT) { step(r, cascadeOn, drain_gpm); watch(); }
  for (let t = 0; t < recoverSeconds; t += DT) { step(r, cascadeOn, 0); watch(); }
  return peak;
}

console.log('the lessons must teach what they claim');

/* ---- lesson 1 ------------------------------------------------------ */

(function tankIntegrates() {
  /* The claim: a tank keeps moving on an imbalance, where a pipe would
     reach a new flow and stop. */
  const t = P.tank(Object.assign({}, TANK, { level_ft: 5 }));
  const h0 = t.level_ft;
  for (let i = 0; i < 40; i++) t.step(DT, NOMINAL_GPM + 150, 0);
  const h1 = t.level_ft;
  for (let i = 0; i < 40; i++) t.step(DT, NOMINAL_GPM + 150, 0);
  const h2 = t.level_ft;
  check('an imbalance keeps moving the level, it does not step and stop',
    h1 > h0 && h2 > h1, 'levels ' + [h0, h1, h2].map(n => n.toFixed(3)).join(' -> '));
})();

(function balanceIsReachable() {
  /* Lesson 1's TASK is to balance by hand. It has to be possible, and it
     has to be possible at a level the learner can see. */
  const t = P.tank(Object.assign({}, TANK, { level_ft: 5 }));
  const settles = t.settles_at_ft(NOMINAL_GPM);
  check('the nominal flow balances inside the transmitter span',
    settles > 0.5 && settles < 9.5,
    'settles at ' + settles.toFixed(2) + ' ft against a 0-10 ft span');
  check('and near the middle of it, so there is room to move both ways',
    Math.abs(settles - 5) < 0.5, 'settles at ' + settles.toFixed(2) + ' ft');
})();

/* ---- lesson 2 ------------------------------------------------------ */

(function positionerReachesSetpoint() {
  const r = rig();
  r.zc.setpoint = 75;
  for (let t = 0; t < 30; t += DT) r.zc.step(DT);
  check('the positioner puts travel on setpoint',
    Math.abs(r.valve.position - 75) < 0.5,
    'at ' + r.valve.position.toFixed(2) + ' % against a setpoint of 75');
})();

(function positionerIsFast() {
  const r = rig();
  r.zc.setpoint = 75;
  let t = 0;
  while (Math.abs(r.valve.position - 75) > 0.5 && t < 60) { r.zc.step(DT); t += DT; }
  check('and gets there in about the stroke time, not minutes', t <= 4.0,
    'took ' + t.toFixed(2) + ' s against a 4 s full stroke');

  const tank = P.tank(TANK);
  const ratio = tank.tau_s(5) / Math.max(t, 0.25);
  check('the inner loop is at least 10x faster than the outer', ratio > 10,
    'separation is ' + ratio.toFixed(0) + 'x -- this is the precondition');
})();

(function bypassShowsTheLoad() {
  /* The reason positioners exist, shown rather than asserted. */
  const r = rig();
  r.zc.enabled = false;
  for (let t = 0; t < 40; t += DT) r.zc.step(DT, 75);
  const off = Math.abs(75 - r.valve.position);
  check('bypassed, the valve settles off its signal by the load',
    Math.abs(off - r.valve.loadOffset) < 0.6,
    'off by ' + off.toFixed(2) + ' % against a load of ' + r.valve.loadOffset);

  r.zc.enabled = true;
  r.zc.setpoint = 75;
  for (let t = 0; t < 30; t += DT) r.zc.step(DT);
  check('and the positioner cancels it',
    Math.abs(r.valve.position - 75) < 0.5,
    'at ' + r.valve.position.toFixed(2) + ' %');
})();

/* ---- lesson 3: THE CLAIM --------------------------------------------- */

(function cascadeRejectsBetter() {
  const DRAIN = 200, HOLD = 60, RECOVER = 900;

  const open = rig();
  settle(open, false, 120);
  const peakOpen = disturb(open, false, DRAIN, HOLD, RECOVER);

  const closed = rig();
  settle(closed, true, 120);
  const peakClosed = disturb(closed, true, DRAIN, HOLD, RECOVER);

  check('closing the cascade reduces the peak deviation',
    peakClosed < peakOpen,
    'open ' + peakOpen.toFixed(3) + ' ft vs closed ' + peakClosed.toFixed(3) + ' ft');

  check('and reduces it by enough for a learner to see',
    peakOpen - peakClosed > 0.1,
    'open ' + peakOpen.toFixed(3) + ' ft vs closed ' + peakClosed.toFixed(3) +
    ' ft -- a difference smaller than the readout resolution teaches nothing');

  console.log('        peak deviation: open ' + peakOpen.toFixed(3) +
              ' ft, closed ' + peakClosed.toFixed(3) + ' ft (' +
              ((1 - peakClosed / peakOpen) * 100).toFixed(0) + ' % better)');
})();

(function cascadeReturnsToSetpoint() {
  const r = rig();
  settle(r, true, 120);
  disturb(r, true, 200, 60, 3600);
  check('and the cascade brings the level back to setpoint',
    Math.abs(r.tank.level_ft - r.lic.setpoint) < 0.1,
    'left at ' + r.tank.level_ft.toFixed(3) + ' ft against ' + r.lic.setpoint);
})();

(function innerDisturbanceIsTheRealCase() {
  /* THE CORRECTION THAT MATTERS, and the reason lesson 3 has two
     disturbances rather than one.

     A cascade's benefit is rejecting what enters the INNER loop before
     it ever reaches the outer measurement. The drain above enters the
     OUTER loop -- it acts on the tank directly -- and against that a
     cascade buys only what the outer controller's integral action buys
     anyway. Measured here: about 29 % off the peak.

     Change the valve's load instead and the inner loop is where the
     upset lands. The positioner holds travel against it and the level
     barely hears about it. Measured here: about 55 %.

     A lesson that only ever showed the drain would be demonstrating the
     weaker half of the claim and calling it the claim. */
  const loadStep = (positionerOn) => {
    const r = rig();
    settle(r, true, 120);
    let peak = 0;
    for (let t = 0; t < 1200; t += DT) {
      r.zc.enabled = positionerOn;
      if (t >= 0) r.valve.loadOffset = 20;       // the upset, held
      step(r, true, 0);
      const d = Math.abs(r.tank.level_ft - r.lic.setpoint);
      if (d > peak) peak = d;
    }
    return peak;
  };
  const held = loadStep(true);
  const bypassed = loadStep(false);

  check('the inner loop rejects an inner disturbance',
    held < bypassed, 'held ' + held.toFixed(3) + ' ft vs bypassed ' +
    bypassed.toFixed(3) + ' ft');
  check('and does so more decisively than against an outer one',
    (1 - held / bypassed) > 0.4,
    'only ' + ((1 - held / bypassed) * 100).toFixed(0) + ' % better -- the ' +
    'inner disturbance is supposed to be the strong case');
  console.log('        inner disturbance: positioner in circuit ' +
    held.toFixed(3) + ' ft, bypassed ' + bypassed.toFixed(3) + ' ft (' +
    ((1 - held / bypassed) * 100).toFixed(0) + ' % better)');
})();

(function bumplessClose() {
  const r = rig();
  settle(r, false, 120);
  const before = r.valve.position;
  r.lic._output = r.valve.position;
  r.lic.resetIntegral(r.valve.position);
  r.cascadeOn = true;
  step(r, true, 0);
  check('closing the cascade does not jump the valve',
    Math.abs(r.valve.position - before) < 1.0,
    'valve moved ' + (r.valve.position - before).toFixed(2) +
    ' % at the moment of closing -- the comparison would be unfair');
})();

console.log(failures ? '\n  ' + failures + ' FAILED' : '\n  all passed');
process.exit(failures ? 1 : 0);
