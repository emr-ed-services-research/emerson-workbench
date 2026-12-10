/* Actuator sizing — the A + B + C + D force balance.
 *
 * EVERY NUMBER IN THIS FILE IS TRANSCRIBED FROM THE CONTROL VALVE
 * HANDBOOK, SIXTH EDITION (D101881X012), chapter 5. Read from the PDF
 * text directly, not from a paraphrase. The locators are on each table.
 * Nothing here is interpolated, rounded, or filled in.
 *
 * THE METHOD, §5.11.1, p.123:
 *
 *   "The force required to operate a globe valve includes:
 *      Force to overcome static unbalance of the valve plug
 *      Force to provide a seat load
 *      Force to overcome packing friction
 *      Additional forces required for certain applications or
 *      constructions
 *    Total force required = A + B + C + D"
 *
 * WHAT THIS IS NOT. It is not bench-span arithmetic. `SPRING_RATE *
 * RATED_TRAVEL / DIA_AREA` gives the bench SPAN of a spring-and-diaphragm
 * actuator, which is a different quantity and answers a different
 * question. Required thrust is a force balance against process
 * conditions. That distinction cost a wrong scope estimate earlier in
 * this project and is recorded here so it is not made twice.
 */

'use strict';
(function (root) {

  /* ---- Figure 5.2, p.123 --------------------------------------------
     "Typical Unbalance Areas of Control Valves", in square inches.
     A dash in the printed table means the configuration is not listed;
     it is NOT zero, and this model refuses rather than guessing. */
  const UNBALANCE_AREA = [
    { port: '1/4',    inches: 0.25,   unbalanced: 0.028, balanced: null },
    { port: '3/8',    inches: 0.375,  unbalanced: 0.110, balanced: null },
    { port: '1/2',    inches: 0.5,    unbalanced: 0.196, balanced: null },
    { port: '3/4',    inches: 0.75,   unbalanced: 0.441, balanced: null },
    { port: '1',      inches: 1.0,    unbalanced: 0.785, balanced: null },
    { port: '1-5/16', inches: 1.3125, unbalanced: 1.35,  balanced: 0.04  },
    { port: '1-7/8',  inches: 1.875,  unbalanced: 2.76,  balanced: 0.062 },
    { port: '2-5/16', inches: 2.3125, unbalanced: 4.20,  balanced: 0.27  },
    { port: '3-7/16', inches: 3.4375, unbalanced: 9.28,  balanced: 0.118 },
    { port: '4-3/8',  inches: 4.375,  unbalanced: 15.03, balanced: 0.154 },
    { port: '7',      inches: 7.0,    unbalanced: 38.48, balanced: 0.81  },
    { port: '8',      inches: 8.0,    unbalanced: 50.24, balanced: 0.86  },
  ];

  /* ---- Figure 5.4, p.124 --------------------------------------------
     "Recommended Seat Load", pounds per lineal inch of port
     circumference, by ANSI/FCI 70-2 and IEC 60534-4 leak class.

     Two rows do not carry a number, and that is the source's doing:

       Class I  -- "As required by user specification, no factory leak
                    test required"
       Class V  -- "Metal Seat -- determine pounds per lineal inch of
                    port circumference from Figure 5.2"

     The Class V cross-reference prints as "Figure 5.2", which is the
     unbalance-area table; the seat-load GRAPH is Figure 5.3. The index
     entry for this table records the same oddity. It is reproduced here
     as printed rather than silently corrected -- if the reader is being
     sent somewhere, they should be sent where the book sends them.

     Class IV splits on port diameter, 4-3/8 in being the boundary. */
  const SEAT_LOAD = {
    I:   { lbfPerInch: null, note: 'As required by user specification, no factory leak test required' },
    II:  { lbfPerInch: 20,   note: '20 pounds per lineal inch of port circumference' },
    III: { lbfPerInch: 40,   note: '40 pounds per lineal inch of port circumference' },
    IV:  { lbfPerInch: 'split', note: 'Standard (lower) seat only — 40 lb/in up through a 4-3/8 in port, 80 lb/in larger than 4-3/8 in' },
    V:   { lbfPerInch: null, note: 'Metal seat — determine from Figure 5.2 (as printed); depends on the valve’s own unbalance area' },
    VI:  { lbfPerInch: 300,  note: 'Metal seat — 300 pounds per lineal inch of port circumference' },
  };
  const CLASS_IV_BOUNDARY_IN = 4.375;

  /* ---- Figure 5.5, p.125 --------------------------------------------
     "Typical Packing Friction", lbf. PTFE is quoted per stem size
     regardless of class ("All" in the printed Class column for 5/16, and
     a single spanned value for the rest); graphite ribbon/filament is
     quoted per class. A dash means not listed. */
  const PACKING_FRICTION = {
    '5/16': { ptfeSingle: 20,  ptfeDouble: 30,    graphite: {} },
    '3/8':  { ptfeSingle: 38,  ptfeDouble: 56,    graphite: { 150: 125, 300: 190, 600: 250, 900: 320, 1500: 380 } },
    '1/2':  { ptfeSingle: 50,  ptfeDouble: 75,    graphite: { 150: 180, 300: 230, 600: 320, 900: 410, 1500: 500, 2500: 590 } },
    '5/8':  { ptfeSingle: 63,  ptfeDouble: 95,    graphite: { 150: 218, 300: 290, 600: 400 } },
    '3/4':  { ptfeSingle: 75,  ptfeDouble: 112.5, graphite: { 150: 350, 300: 440, 600: 660, 900: 880, 1500: 1100, 2500: 1320 } },
    '1':    { ptfeSingle: 100, ptfeDouble: 150,   graphite: { 300: 610, 600: 850, 900: 1060, 1500: 1300, 2500: 1540 } },
    '1-1/4':{ ptfeSingle: 120, ptfeDouble: 180,   graphite: { 300: 800, 600: 1100, 900: 1400, 1500: 1700, 2500: 2040 } },
    '2':    { ptfeSingle: 200, ptfeDouble: 300,   graphite: { 300: 1225, 600: 1725, 900: 2250, 1500: 2750, 2500: 3245 } },
  };

  /* THE TABLE'S OWN FOOTNOTE, and it is load-bearing: "Values shown are
     frictional forces typically encountered when using standard packing
     flange bolt torquing procedures." So force C assumes the packing was
     set by the printed torque procedure. Set it any other way and these
     numbers do not describe the valve in front of you -- which is the
     link between actuator sizing and packing maintenance, stated by the
     source rather than inferred. */
  const PACKING_FRICTION_NOTE =
    'Typical values, assuming standard packing flange bolt torquing '
    + 'procedures (Figure 5.5 footnote, p.125).';

  function portRow(port) {
    const row = UNBALANCE_AREA.find(r => r.port === port);
    if (!row) throw new Error('sizing: no port diameter ' + port + ' in Figure 5.2');
    return row;
  }

  /**
   * A — unbalance force, §5.11.1.1 p.123.
   *
   *   "Unbalance force = net pressure differential X net unbalance area"
   *
   * The Handbook's guidance on the differential, quoted because it is a
   * judgement the engineer makes and not a lookup: "Frequent practice is
   * to take the maximum upstream gauge pressure as the net pressure
   * differential unless the process design always ensures a back
   * pressure at the maximum inlet pressure."
   */
  function unbalanceForce(port, balanced, netDifferentialPsi) {
    const row = portRow(port);
    const area = balanced ? row.balanced : row.unbalanced;
    if (area === null || area === undefined) {
      throw new Error('sizing: Figure 5.2 lists no ' +
        (balanced ? 'balanced' : 'unbalanced') + ' unbalance area for a ' +
        port + ' in port — the printed table shows a dash, which is not zero');
    }
    return { lbf: netDifferentialPsi * area, area_sqin: area };
  }

  /** Port circumference, inches. Geometry, not a table. */
  function portCircumference(port) {
    return Math.PI * portRow(port).inches;
  }

  /**
   * B — seat load, §5.11.1.2 p.124, via Figure 5.4.
   *
   * Returns `lbf: null` with a reason for the two classes the source
   * does not give a number for. A caller that wants a figure for those
   * must supply one; this will not invent it.
   */
  function seatLoadForce(port, leakClass, overrideLbfPerInch) {
    const spec = SEAT_LOAD[leakClass];
    if (!spec) throw new Error('sizing: no leak class ' + leakClass + ' in Figure 5.4');
    const circumference = portCircumference(port);

    let perInch = spec.lbfPerInch;
    if (perInch === 'split') {
      perInch = portRow(port).inches <= CLASS_IV_BOUNDARY_IN ? 40 : 80;
    }
    if (perInch === null) {
      if (typeof overrideLbfPerInch === 'number') {
        perInch = overrideLbfPerInch;
      } else {
        return { lbf: null, perInch: null, circumference: circumference,
                 reason: spec.note };
      }
    }
    return { lbf: perInch * circumference, perInch: perInch,
             circumference: circumference, reason: spec.note };
  }

  /**
   * C — packing friction, §5.11.1.3 p.125, via Figure 5.5.
   *
   * The source's own caveat, which belongs with the number: "Packing
   * friction is not 100% repeatable in its friction characteristics.
   * Live-loaded packing designs can have significant friction forces
   * especially if graphite packing is used."
   */
  function packingFriction(stemSize, packingType, pressureClass) {
    const row = PACKING_FRICTION[stemSize];
    if (!row) throw new Error('sizing: no stem size ' + stemSize + ' in Figure 5.5');
    if (packingType === 'ptfe-single') return { lbf: row.ptfeSingle };
    if (packingType === 'ptfe-double') return { lbf: row.ptfeDouble };
    if (packingType === 'graphite') {
      const v = row.graphite[pressureClass];
      if (v === undefined) {
        throw new Error('sizing: Figure 5.5 lists no graphite friction for a ' +
          stemSize + ' in stem at class ' + pressureClass +
          ' — the printed table shows a dash');
      }
      return { lbf: v };
    }
    throw new Error('sizing: unknown packing type ' + packingType);
  }

  /**
   * Total required force. D is the caller's, per §5.11.1.4: "The
   * manufacturer should either supply this information or take it into
   * account when sizing an actuator." This model does not guess it.
   */
  function requiredForce(spec) {
    const A = unbalanceForce(spec.port, spec.balanced, spec.netDifferentialPsi);
    const B = seatLoadForce(spec.port, spec.leakClass, spec.seatLoadPerInch);
    const C = packingFriction(spec.stemSize, spec.packingType, spec.pressureClass);
    const D = spec.additionalLbf || 0;
    const total = (B.lbf === null) ? null : A.lbf + B.lbf + C.lbf + D;
    return { A: A, B: B, C: C, D: D, total: total };
  }

  /**
   * The actuator check, §5.11.2 p.126 — and the point of the lesson.
   *
   *   "Knowing the required force is not the same as selecting an
   *    actuator."
   *
   * For a spring-and-diaphragm air-to-open actuator the available net
   * force at the start of travel is the PRECOMPRESSION, and the
   * Handbook defines the differential explicitly:
   *
   *   "The precompression can be calculated as the difference between
   *    the lower end of the bench set (6 psig) and the beginning of the
   *    operating range (3 psig). This 3 psig is used to overcome the
   *    precompression so the net precompression force must be:
   *        3 psig X 100 sq. in. = 300 lbf."
   *
   * So the differential is benchSetLow - operatingRangeStart. It is NOT
   * the bench-set low alone, and it is not the bench-set span.
   */
  function precompression(benchSetLowPsig, operatingRangeStartPsig, areaSqin) {
    const dp = benchSetLowPsig - operatingRangeStartPsig;
    return { differentialPsi: dp, lbf: dp * areaSqin };
  }

  /**
   * Piston actuators without springs, §5.11.2 p.126:
   *   "(Piston Area)(Minimum Supply Pressure) = Available Thrust"
   */
  function pistonThrust(pistonAreaSqin, minSupplyPsig) {
    return { lbf: pistonAreaSqin * minSupplyPsig };
  }

  /**
   * Adequacy, with BOTH directions reported.
   *
   * The source names the opposite risk and it is not a footnote: "In
   * some circumstances an actuator could supply too much force and cause
   * the stem to buckle, to bend sufficiently to cause a leak, or to
   * damage valve internals." So this returns `adequate` and also
   * `available`, and the lesson says that bigger is not always safer.
   * No margin is asserted, because the Handbook states none — it says
   * "The manufacturer normally takes responsibility for actuator sizing
   * and should have methods documented to check for maximum stem loads."
   */
  function check(requiredLbf, availableLbf) {
    return {
      requiredLbf: requiredLbf,
      availableLbf: availableLbf,
      adequate: availableLbf >= requiredLbf,
      marginLbf: availableLbf - requiredLbf,
    };
  }

  const api = {
    UNBALANCE_AREA: UNBALANCE_AREA,
    SEAT_LOAD: SEAT_LOAD,
    PACKING_FRICTION: PACKING_FRICTION,
    PACKING_FRICTION_NOTE,
    CLASS_IV_BOUNDARY_IN: CLASS_IV_BOUNDARY_IN,
    portCircumference: portCircumference,
    unbalanceForce: unbalanceForce,
    seatLoadForce: seatLoadForce,
    packingFriction: packingFriction,
    requiredForce: requiredForce,
    precompression: precompression,
    pistonThrust: pistonThrust,
    check: check,
  };
  root.Sizing = api;
  if (typeof module === 'object' && module.exports) module.exports = api;

})(typeof window !== 'undefined' ? window : globalThis);
