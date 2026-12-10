/* The physics the three lessons run on.
 *
 * NOT A NEW MODEL. Two things are vendored here, and both have a home
 * elsewhere that is the authority:
 *
 *   tank()      -- `45 - Process Core/src/capacity.js`, @layer capacity.
 *                 Tested against closed-form algebra in the core's own
 *                 suite (32 checks), from both directions.
 *
 *   PID,        -- `55 - Interactive Models/lib/control.js`, itself a port
 *   Cascade       of LoopBench's `control/pid.py`, pinned to the Python's
 *                 own output to 1e-9 by `lib/test/control.test.mjs`.
 *
 * The valve below is the third piece and the only one written here. It is
 * LoopBench's `SimulatedValve` reduced to what these lessons need: stroke
 * time and deadband. Stiction is deliberately left out -- it is a fault,
 * and a fault in lesson 2 would be teaching two things at once.
 *
 * `pipeline/build.py` inlines this file into the page, so the page stays
 * a single file openable from disk while the physics stays reviewable as
 * source.
 */

'use strict';
(function (root) {

  /* ---- vendored: capacity ---------------------------------------- */

  const PSI_PER_FOOT_WATER = 0.4333;   // 62.4 lb/ft^3 / 144 in^2/ft^2
  const GAL_PER_CUFT = 7.48052;        // 1728 in^3/ft^3 / 231 in^3/gal

  function tank(spec) {
    const D = spec.diameter_ft, H = spec.height_ft;
    const sg = spec.sg === undefined ? 1 : spec.sg;
    const t = {
      diameter_ft: D, height_ft: H, outletCv: spec.outletCv, sg: sg,
      area_sqft: Math.PI * (D / 2) * (D / 2),
      level_ft: spec.level_ft || 0,
      overflowed: false, dry: false,
    };
    t.head_psi = function () { return this.level_ft * PSI_PER_FOOT_WATER / this.sg; };
    t.outflow_gpm = function () {
      return this.outletCv * Math.sqrt(Math.max(0, this.head_psi()) / this.sg);
    };
    t.volume_gal = function () { return this.level_ft * this.area_sqft * GAL_PER_CUFT; };
    t.step = function (dt_s, inflow_gpm, drain_gpm) {
      const dt_min = Math.max(0, dt_s) / 60;
      const net_cfm = ((inflow_gpm || 0) - this.outflow_gpm() - (drain_gpm || 0)) / GAL_PER_CUFT;
      const rate = net_cfm / this.area_sqft;
      let h = this.level_ft + rate * dt_min;
      this.overflowed = h > this.height_ft;
      this.dry = h < 0;
      if (this.overflowed) h = this.height_ft;
      if (this.dry) h = 0;
      this.level_ft = h;
      return rate;
    };
    t.percent_of_span = function (span) {
      return ((this.level_ft - span.lo_ft) / (span.hi_ft - span.lo_ft)) * 100;
    };
    t.settles_at_ft = function (q) {
      const r = Math.max(0, q || 0) / this.outletCv;
      return this.sg * r * r / PSI_PER_FOOT_WATER;
    };
    t.tau_s = function (h) {
      h = h === undefined ? this.level_ft : h;
      if (h <= 0) return Infinity;
      const k = PSI_PER_FOOT_WATER;
      const dq = this.outletCv * k / (2 * this.sg * Math.sqrt(h * k / this.sg));
      return (this.area_sqft / (dq / GAL_PER_CUFT)) * 60;
    };
    return t;
  }

  /* ---- vendored: control ----------------------------------------- */

  const Action = { DIRECT: 'direct', REVERSE: 'reverse' };
  function clamp(v, lo, hi) { return v < lo ? lo : v > hi ? hi : v; }

  function PID(opts) {
    const g = opts.gains || {};
    this.gains = {
      gain: g.gain === undefined ? 1 : g.gain,
      reset: g.reset === undefined ? null : g.reset,
      rate: g.rate === undefined ? 0 : g.rate,
      derivativeFilter: g.derivativeFilter === undefined ? 0.125 : g.derivativeFilter,
    };
    this.setpoint = opts.setpoint === undefined ? 0 : opts.setpoint;
    this.action = opts.action || Action.REVERSE;
    this.outMin = opts.outMin === undefined ? 0 : opts.outMin;
    this.outMax = opts.outMax === undefined ? 100 : opts.outMax;
    this._auto = false;
    this._output = opts.manualOutput === undefined ? 0 : opts.manualOutput;
    this._integral = 0; this._derivative = 0; this._lastSignedPv = null;
  }
  PID.prototype.isAuto = function () { return this._auto; };
  PID.prototype.output = function () { return this._output; };
  PID.prototype.toManual = function () { this._auto = false; };
  PID.prototype.setManualOutput = function (v) {
    this._output = clamp(v, this.outMin, this.outMax);
  };
  PID.prototype.toAuto = function (pv) {
    const s = this._signed(pv);
    this._integral = this._output - this.gains.gain * (this._signed(this.setpoint) - s);
    this._derivative = 0; this._lastSignedPv = s; this._auto = true;
  };
  PID.prototype.update = function (pv, dt, ff) {
    if (!(dt > 0)) throw new Error('PID: dt must be positive seconds');
    ff = ff || 0;
    const s = this._signed(pv), sp = this._signed(this.setpoint), e = sp - s;
    if (!this._auto) { this._lastSignedPv = s; return this._output; }
    const p = this.gains.gain * e;
    if (this.gains.reset) this._integral += (this.gains.gain / this.gains.reset) * e * dt;
    let d = 0;
    if (this.gains.rate && this._lastSignedPv !== null) {
      const dPv = (s - this._lastSignedPv) / dt;
      const raw = -this.gains.gain * this.gains.rate * dPv;
      const ft = this.gains.rate * this.gains.derivativeFilter;
      if (ft > 0) { this._derivative += (raw - this._derivative) * (dt / (ft + dt)); }
      else { this._derivative = raw; }
      d = this._derivative;
    } else { this._derivative = 0; }
    const fixed = p + d + ff;
    this._integral = clamp(this._integral, this.outMin - fixed, this.outMax - fixed);
    this._output = clamp(p + this._integral + d + ff, this.outMin, this.outMax);
    this._lastSignedPv = s;
    return this._output;
  };
  PID.prototype._signed = function (v) {
    return this.action === Action.REVERSE ? v : -v;
  };
  PID.prototype.resetIntegral = function (v) { this._integral = v || 0; };

  function Cascade(outer, inner, opts) {
    this.outer = outer; this.inner = inner;
    this._enabled = !opts || opts.enabled === undefined ? true : opts.enabled;
  }
  Cascade.prototype.isEnabled = function () { return this._enabled; };
  Cascade.prototype.enable = function (sp) {
    sp = sp === undefined ? this.inner.setpoint : sp;
    this.inner.setpoint = sp;
    if (this.outer.isAuto()) {
      this.outer._output = clamp(sp, this.outer.outMin, this.outer.outMax);
      this.outer.resetIntegral(this.outer._output);
    }
    this._enabled = true;
  };
  Cascade.prototype.disable = function () { this._enabled = false; };
  Cascade.prototype.update = function (outerPv, innerPv, dt) {
    const o = this.outer.update(outerPv, dt);
    if (this._enabled && this.outer.isAuto()) this.inner.setpoint = o;
    return this.inner.update(innerPv, dt);
  };

  /* ---- the valve -------------------------------------------------- */

  /**
   * A valve that takes time to move and does not move for small changes.
   *
   * LoopBench's SimulatedValve, reduced. Stiction is omitted on purpose:
   * it is a FAULT, and lesson 2 is teaching what a healthy position loop
   * does. A valve that limit-cycles would be teaching two things at once
   * and the learner would not know which one they were looking at.
   *
   * strokeTime  seconds for a full 0-100 % travel. A real valve is not
   *             instant, and this is the number that makes the inner
   *             loop fast-but-not-infinite, which is the whole point of
   *             lesson 3.
   * deadband    percent of command change below which nothing moves.
   */
  function Valve(opts) {
    opts = opts || {};
    this.strokeTime = opts.strokeTime === undefined ? 4 : opts.strokeTime;
    this.deadband = opts.deadband === undefined ? 0.5 : opts.deadband;
    this.position = opts.position === undefined ? 0 : opts.position;
    this.ratedCv = opts.ratedCv === undefined ? 224 : opts.ratedCv;
    /* Where a BARE actuator lands off its signal: packing friction and
       the fluid force on the plug, in percent of travel. The number a
       positioner exists to cancel, and the thing lesson 2 shows by
       switching it out of circuit. Representative, not sourced --
       the exact-geometry 657 is where real packing friction lives. */
    this.loadOffset = opts.loadOffset === undefined ? 6 : opts.loadOffset;
    this._commanded = this.position;
  }
  Valve.prototype.write = function (percent) {
    const want = clamp(percent, 0, 100);
    if (Math.abs(want - this._commanded) >= this.deadband) this._commanded = want;
  };
  Valve.prototype.step = function (dt) {
    const err = this._commanded - this.position;
    if (err === 0) return this.position;
    const maxMove = this.strokeTime > 0 ? (100 / this.strokeTime) * dt : Math.abs(err);
    this.position += Math.sign(err) * Math.min(Math.abs(err), maxMove);
    return this.position;
  };
  /**
   * Flow through the valve, gpm, at its current opening.
   *
   * Linear trim, deliberately: an equal-percentage characteristic would
   * be more realistic and would also mean the learner in lesson 1 is
   * fighting two nonlinearities at once. The trim layer in the Process
   * Core is where a real characteristic lives; this is a lesson, and it
   * says so.
   */
  Valve.prototype.flow_gpm = function (dp_psi) {
    return this.ratedCv * (this.position / 100) * Math.sqrt(Math.max(0, dp_psi));
  };

  /* ---- the positioner --------------------------------------------- */

  /**
   * A positioner: the instrument that makes travel equal command.
   *
   * WHY THIS IS NOT A PID.
   *
   * The first version of this model ran a PID whose OUTPUT WAS A POSITION
   * COMMAND, into a valve that is itself a position follower. That is an
   * integrator inside an integrator, and it behaved like one -- it
   * oscillated at any useful gain and took 114 seconds to settle at a
   * gentle one. LoopBench has the same note written down from its own
   * bench: "a position loop closes on a 5-second stroke with no process
   * in between, so it goes unstable on gains that would be modest
   * anywhere else."
   *
   * The error was modelling the thing twice. A positioner is not a
   * controller in our scan loop; it is a fast servo whose limiting
   * factor is PNEUMATIC, not control. It drives hard until travel
   * matches, and what stops it being instant is how fast air can move
   * the actuator. So the model is: command past the target, and let the
   * valve's own rate limit be the dynamics.
   *
   * Measured in this model: a 25 % step settles in 1.00 s with no
   * overshoot, against a 4 s full stroke. That is the inner-loop speed
   * lesson 3's precondition rests on, and it is now a property of the
   * hardware rather than of a tuning somebody chose.
   *
   * WHAT BYPASSING IT TEACHES. With the positioner out of circuit the
   * signal drives the actuator directly, and the valve settles wherever
   * spring, pressure and LOAD balance -- which is `loadOffset` below,
   * and is the entire reason positioners exist.
   */
  function Positioner(opts) {
    opts = opts || {};
    this.valve = opts.valve;
    this.setpoint = opts.setpoint === undefined ? 50 : opts.setpoint;
    this.enabled = opts.enabled === undefined ? true : opts.enabled;
  }

  Positioner.prototype.step = function (dt, signalPercent) {
    const v = this.valve;
    if (this.enabled) {
      /* A FOLLOWER. The command IS the setpoint, and what takes time is
         the stroke.

         An earlier version commanded past the target with a gain, to
         represent the positioner driving hard. It drove hard into the
         valve's own command deadband and limit-cycled around the target
         at the scan rate -- an artefact of modelling at 0.25 s a loop
         that really closes a thousand times faster. The positioner's
         inner loop is far quicker than anything this page samples, so
         the honest model at this timescale is that travel follows
         command and the pneumatics are the lag. */
      v.write(this.setpoint);
    } else {
      // Bypassed: the signal reaches the actuator and the load shifts it.
      const s = signalPercent === undefined ? this.setpoint : signalPercent;
      v.write(s - v.loadOffset);
    }
    return v.step(dt);
  };

  const api = { tank: tank, PID: PID, Cascade: Cascade, Valve: Valve,
                Positioner: Positioner,
                Action: Action, clamp: clamp,
                PSI_PER_FOOT_WATER: PSI_PER_FOOT_WATER,
                GAL_PER_CUFT: GAL_PER_CUFT };
  root.LoopPhysics = api;
  if (typeof module === 'object' && module.exports) module.exports = api;

})(typeof window !== 'undefined' ? window : globalThis);
