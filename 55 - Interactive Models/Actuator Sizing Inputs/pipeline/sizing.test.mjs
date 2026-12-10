/* The sizing model, checked against the Control Valve Handbook itself.
 *
 * THE BAR: reproduce a printed result.
 *
 * Same discipline the Process Core's sizing layer holds against
 * ISA-75.01.01 — the model is correct when it agrees with a published
 * answer, not when it agrees with itself. Where the Handbook and this
 * code disagree, the Handbook wins and the code is wrong.
 *
 * ONE HONEST LIMIT, STATED UP FRONT. §5.11.2's worked example SUPPOSES
 * the required force: "Suppose 275 lbf. is required to close the valve
 * calculated following the process described earlier." It does not give
 * the A/B/C/D breakdown that produces 275, so 275 cannot be re-derived
 * from the force model — it is an INPUT to the example, not an output.
 * What the Handbook does publish, and what this file reproduces exactly,
 * is the actuator check: 6 psig − 3 psig = 3 psig, × 100 sq in = 300 lbf,
 * and 300 > 275 is "an adequate selection".
 *
 * The A/B/C/D terms are therefore checked a different way: against the
 * printed values in Figures 5.2, 5.4 and 5.5, term by term.
 *
 *     node pipeline/sizing.test.mjs
 */

import { createRequire } from 'node:module';
import { fileURLToPath } from 'node:url';
import path from 'node:path';

const require = createRequire(import.meta.url);
const here = path.dirname(fileURLToPath(import.meta.url));
const S = require(path.join(here, 'sizing.js'));

let failures = 0;
const check = (label, ok, detail) => {
  console.log((ok ? '  ok  ' : '  FAIL') + '  ' + label);
  if (!ok) { failures++; if (detail) console.log('        ' + detail); }
};
const near = (a, b, tol) => Math.abs(a - b) <= tol;

console.log('actuator sizing — against the Handbook, 6th ed. D101881X012');

/* ============================================================
   §5.11.2, p.126 — THE PUBLISHED WORKED EXAMPLE
   ============================================================ */

(function publishedExample() {
  /* "An air-to-open actuator with 100 square inches of diaphragm area
      and a bench set of 6 to 15 psig is one available option. The
      expected operating range is 3 to 15 psig." */
  const p = S.precompression(6, 3, 100);

  check('precompression differential is benchSetLow − operatingStart = 3 psig',
    p.differentialPsi === 3,
    'got ' + p.differentialPsi + ' psig; the Handbook prints 3');

  check('precompression force is 3 psig x 100 sq in = 300 lbf',
    p.lbf === 300, 'got ' + p.lbf + ' lbf; the Handbook prints 300');

  const v = S.check(275, p.lbf);
  check('300 lbf exceeds the 275 lbf required', v.adequate === true);
  check('and the margin is 25 lbf', v.marginLbf === 25, 'got ' + v.marginLbf);

  console.log('        published: 6 − 3 = 3 psig, x 100 sq in = 300 lbf > 275 lbf,'
            + ' "an adequate selection"');
})();

(function notDerivable() {
  /* Guard against a future pass quietly "fixing" the model so that
     A+B+C+D lands on 275. The Handbook supposes that number; any code
     that reproduces it has invented a breakdown the source never gave. */
  const txt = require('node:fs').readFileSync(path.join(here, 'sizing.js'), 'utf8');
  check('the model does not hard-code 275 anywhere',
    !/\b275\b/.test(txt),
    'the required force in the worked example is an INPUT; a 275 in the '
    + 'model means somebody back-fitted a breakdown the Handbook omits');
})();

(function pistonPath() {
  /* "(Piston Area)(Minimum Supply Pressure) = Available Thrust" */
  const t = S.pistonThrust(50, 40);
  check('piston thrust is area x minimum supply pressure',
    t.lbf === 2000, 'got ' + t.lbf);
})();

/* ============================================================
   Figure 5.2, p.123 — unbalance areas, term A
   ============================================================ */

(function figure52() {
  const rows = [
    ['1/4', 0.028], ['3/8', 0.110], ['1/2', 0.196], ['3/4', 0.441],
    ['1', 0.785], ['1-5/16', 1.35], ['1-7/8', 2.76], ['2-5/16', 4.20],
    ['3-7/16', 9.28], ['4-3/8', 15.03], ['7', 38.48], ['8', 50.24],
  ];
  let bad = 0;
  for (const [port, area] of rows) {
    const got = S.unbalanceForce(port, false, 1).area_sqin;
    if (got !== area) { bad++; console.log('        ' + port + ': ' + got + ' vs ' + area); }
  }
  check('all twelve unbalanced areas match the printed table', bad === 0);

  const balanced = [['1-5/16', 0.04], ['1-7/8', 0.062], ['2-5/16', 0.27],
                    ['3-7/16', 0.118], ['4-3/8', 0.154], ['7', 0.81], ['8', 0.86]];
  let bb = 0;
  for (const [port, area] of balanced) {
    if (S.unbalanceForce(port, true, 1).area_sqin !== area) bb++;
  }
  check('all seven balanced areas match the printed table', bb === 0);

  /* A = net differential x net unbalance area. */
  const A = S.unbalanceForce('4-3/8', false, 100);
  check('A is differential x area', near(A.lbf, 1503, 1e-9),
    '100 psi over 15.03 sq in should be 1503 lbf, got ' + A.lbf);

  /* A DASH IS NOT ZERO. The printed table lists no balanced area for
     small ports, and the model must refuse rather than return 0 -- a
     silent zero would under-size an actuator. */
  let threw = false;
  try { S.unbalanceForce('1/2', true, 100); } catch (e) { threw = true; }
  check('a dash in the table is refused, not read as zero', threw);
})();

/* ============================================================
   Figure 5.4, p.124 — recommended seat load, term B
   ============================================================ */

(function figure54() {
  const circ = S.portCircumference('1');
  check('port circumference is pi x port diameter',
    near(circ, Math.PI, 1e-12), 'got ' + circ);

  const ii = S.seatLoadForce('1', 'II');
  check('Class II is 20 lb per lineal inch',
    ii.perInch === 20 && near(ii.lbf, 20 * Math.PI, 1e-9));

  const iii = S.seatLoadForce('1', 'III');
  check('Class III is 40 lb per lineal inch', iii.perInch === 40);

  const vi = S.seatLoadForce('1', 'VI');
  check('Class VI is 300 lb per lineal inch', vi.perInch === 300);

  /* Class IV splits on port diameter at 4-3/8 in. */
  check('Class IV is 40 lb/in up THROUGH a 4-3/8 in port',
    S.seatLoadForce('4-3/8', 'IV').perInch === 40,
    'got ' + S.seatLoadForce('4-3/8', 'IV').perInch);
  check('Class IV is 80 lb/in LARGER than a 4-3/8 in port',
    S.seatLoadForce('7', 'IV').perInch === 80,
    'got ' + S.seatLoadForce('7', 'IV').perInch);
  check('the boundary is inclusive, as printed ("up through")',
    S.seatLoadForce('3-7/16', 'IV').perInch === 40);

  /* The two classes the source gives no number for. */
  const i = S.seatLoadForce('1', 'I');
  check('Class I returns no number and says why',
    i.lbf === null && /user specification/i.test(i.reason));
  const v = S.seatLoadForce('1', 'V');
  check('Class V returns no number and says why',
    v.lbf === null && /Figure 5\.2/.test(v.reason),
    'the source sends the reader to Figure 5.2 for Class V — reproduced as printed');

  /* ...but accepts one when the engineer supplies it. */
  const vOverride = S.seatLoadForce('1', 'V', 500);
  check('Class V accepts an engineer-supplied seat load',
    near(vOverride.lbf, 500 * Math.PI, 1e-9));
})();

/* ============================================================
   Figure 5.5, p.125 — packing friction, term C
   ============================================================ */

(function figure55() {
  const ptfe = [
    ['5/16', 20, 30], ['3/8', 38, 56], ['1/2', 50, 75],
    ['5/8', 63, 95], ['3/4', 75, 112.5], ['1', 100, 150],
  ];
  let bad = 0;
  for (const [stem, single, dbl] of ptfe) {
    if (S.packingFriction(stem, 'ptfe-single').lbf !== single) bad++;
    if (S.packingFriction(stem, 'ptfe-double').lbf !== dbl) bad++;
  }
  check('all PTFE single and double values match the printed table', bad === 0);

  check('graphite, 3/4 in stem, class 2500 is 1320 lbf',
    S.packingFriction('3/4', 'graphite', 2500).lbf === 1320);
  check('graphite, 1 in stem, class 300 is 610 lbf',
    S.packingFriction('1', 'graphite', 300).lbf === 610);

  /* Dashes again. 5/16 lists no graphite at all; 1 in lists none at 150. */
  for (const [stem, cls] of [['5/16', 150], ['1', 150], ['5/8', 900]]) {
    let threw = false;
    try { S.packingFriction(stem, 'graphite', cls); } catch (e) { threw = true; }
    check('graphite ' + stem + ' in at class ' + cls + ' is refused, not guessed',
      threw);
  }

  check('PTFE double is more friction than single, every size',
    ptfe.every(([, s, d]) => d > s));
})();

/* ============================================================
   The total, and what it refuses
   ============================================================ */

(function total() {
  const r = S.requiredForce({
    port: '4-3/8', balanced: false, netDifferentialPsi: 100,
    leakClass: 'IV', stemSize: '3/4', packingType: 'ptfe-single',
    additionalLbf: 0,
  });
  const expectA = 100 * 15.03;
  const expectB = 40 * Math.PI * 4.375;
  const expectC = 75;
  check('total is A + B + C + D',
    near(r.total, expectA + expectB + expectC, 1e-9),
    'got ' + r.total + ' want ' + (expectA + expectB + expectC));
  check('and each term is reported separately, not just the sum',
    near(r.A.lbf, expectA, 1e-9) && near(r.B.lbf, expectB, 1e-9)
    && r.C.lbf === expectC && r.D === 0);

  /* D is the manufacturer's, per §5.11.1.4. The model takes it and does
     not invent it -- omitting it yields zero, which is honest. */
  const withD = S.requiredForce({
    port: '4-3/8', balanced: false, netDifferentialPsi: 100,
    leakClass: 'IV', stemSize: '3/4', packingType: 'ptfe-single',
    additionalLbf: 250,
  });
  check('D is added as given', near(withD.total - r.total, 250, 1e-9));

  /* A class with no printed seat load must not silently produce a total. */
  const noB = S.requiredForce({
    port: '1', balanced: false, netDifferentialPsi: 100,
    leakClass: 'V', stemSize: '1/2', packingType: 'ptfe-single',
  });
  check('a total is withheld when the seat load is not knowable',
    noB.total === null && noB.B.lbf === null,
    'Class V has no printed figure; a total here would be fiction');
})();

console.log(failures ? '\n  ' + failures + ' FAILED' : '\n  all passed');
process.exit(failures ? 1 : 0);
