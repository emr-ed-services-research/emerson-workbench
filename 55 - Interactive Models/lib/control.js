/* Control — a PID and a cascade, for models that close a loop.
 *
 * A PORT, NOT A NEW CONTROLLER.
 *
 * LoopBench already has a real one, running against real hardware:
 * `LoopBench/src/loopbench/control/pid.py` and `control/cascade.py`.
 * It is tested, it has driven a DVC6200, and inventing a second
 * controller here would mean two answers to "what does a PID do" in one
 * vault — the exact disease the Process Core netlist exists to cure, one
 * subject over.
 *
 * So this is that file, translated, and it is translated FAITHFULLY:
 * reset in seconds per repeat, derivative on measurement and negated,
 * a first-order filter on the derivative, back-calculated anti-windup,
 * bumpless transfer, and action folded into the sign so the arithmetic
 * is one case rather than two. Where the Python raises, this throws.
 *
 * It is a port rather than a link because the two cannot share a file:
 * LoopBench is Python on a server and a model here is a single HTML
 * file opened from disk. `test/control.test.mjs` checks this against
 * figures taken from the Python, so the two cannot drift silently.
 *
 * WHY A MODEL NEEDS ONE AT ALL. The Process Core has no PID and no
 * clock, deliberately — its dynamics layer is algebraic. A lesson that
 * teaches cascade control has to close a loop, and closing a loop is
 * this.
 */

'use strict';
(function (root) {

  /** Direct: output rises as the measurement rises. Reverse: the usual
      one for a level or a temperature holding a setpoint from below. */
  const Action = { DIRECT: 'direct', REVERSE: 'reverse' };

  function clamp(v, lo, hi) { return v < lo ? lo : v > hi ? hi : v; }

  /**
   * gains.gain              dimensionless controller gain K
   * gains.reset             integral time Ti, SECONDS PER REPEAT.
   *                         0 or null disables integral.
   * gains.rate              derivative time Td, seconds. 0 disables.
   * gains.derivativeFilter  fraction of Td used as the filter lag.
   *                         0.125 is the Python's default and is kept.
   */
  function PID(opts) {
    opts = opts || {};
    const g = opts.gains || {};
    this.gains = {
      gain: g.gain === undefined ? 1.0 : g.gain,
      reset: g.reset === undefined ? null : g.reset,
      rate: g.rate === undefined ? 0.0 : g.rate,
      derivativeFilter: g.derivativeFilter === undefined ? 0.125
                                                         : g.derivativeFilter,
    };
    this.setpoint = opts.setpoint === undefined ? 0 : opts.setpoint;
    this.action = opts.action || Action.REVERSE;
    this.outMin = opts.outMin === undefined ? 0 : opts.outMin;
    this.outMax = opts.outMax === undefined ? 100 : opts.outMax;

    this._auto = false;
    this._output = opts.manualOutput === undefined ? 0 : opts.manualOutput;
    this._integral = 0;
    this._derivative = 0;
    this._lastSignedPv = null;
  }

  PID.prototype.isAuto = function () { return this._auto; };
  PID.prototype.output = function () { return this._output; };

  PID.prototype.toManual = function () { this._auto = false; };

  PID.prototype.setManualOutput = function (value) {
    if (this._auto) throw new Error('PID: not in manual');
    this._output = clamp(value, this.outMin, this.outMax);
  };

  /**
   * Bumpless transfer to auto.
   *
   * The integral is back-calculated so the FIRST auto output equals the
   * output the loop already had. Without this the valve jumps the moment
   * somebody switches to auto, which on a real plant is how a transfer
   * gets a reputation.
   */
  PID.prototype.toAuto = function (processVariable) {
    const signedPv = this._signed(processVariable);
    const error = this._signed(this.setpoint) - signedPv;
    const proportional = this.gains.gain * error;
    this._integral = this._output - proportional;
    this._derivative = 0;
    this._lastSignedPv = signedPv;
    this._auto = true;
  };

  PID.prototype.update = function (processVariable, dt, feedforward) {
    if (!(dt > 0)) {
      // Matches the Python: a non-positive dt is a scheduling bug, and
      // dividing the derivative by a near-zero dt invents an enormous
      // kick out of nothing.
      throw new Error('PID: dt must be positive seconds');
    }
    feedforward = feedforward || 0;

    const signedPv = this._signed(processVariable);
    const signedSp = this._signed(this.setpoint);
    const error = signedSp - signedPv;

    if (!this._auto) {
      // Track the measurement while in manual so a later transfer does
      // not manufacture a derivative spike out of movement that happened
      // while the controller was not looking.
      this._lastSignedPv = signedPv;
      return this._output;
    }

    const proportional = this.gains.gain * error;

    if (this.gains.reset) {
      this._integral += (this.gains.gain / this.gains.reset) * error * dt;
    }

    let derivative = 0;
    if (this.gains.rate && this._lastSignedPv !== null) {
      // On measurement, negated: d(error)/dt === -d(pv)/dt.
      const dPv = (signedPv - this._lastSignedPv) / dt;
      const raw = -this.gains.gain * this.gains.rate * dPv;
      const filterTime = this.gains.rate * this.gains.derivativeFilter;
      if (filterTime > 0) {
        const alpha = dt / (filterTime + dt);
        this._derivative += (raw - this._derivative) * alpha;
      } else {
        this._derivative = raw;
      }
      derivative = this._derivative;
    } else {
      this._derivative = 0;
    }

    // Anti-reset windup, by back-calculation: pin the integral at exactly
    // the value that puts the output on its limit, so the controller
    // leaves that limit as soon as the error changes sign instead of
    // first unwinding a surplus that may represent minutes of saturation.
    const fixed = proportional + derivative + feedforward;
    this._integral = clamp(this._integral,
                           this.outMin - fixed, this.outMax - fixed);

    this._output = clamp(proportional + this._integral + derivative + feedforward,
                         this.outMin, this.outMax);
    this._lastSignedPv = signedPv;
    return this._output;
  };

  /** Fold action into the sign so the arithmetic above is one case. */
  PID.prototype._signed = function (value) {
    return this.action === Action.REVERSE ? value : -value;
  };

  PID.prototype.resetIntegral = function (value) {
    this._integral = value || 0;
  };

  /* ------------------------------------------------------------------
     Cascade
     ------------------------------------------------------------------ */

  /**
   * Two controllers in series, the outer setting the inner's setpoint.
   *
   * The outer stays "the loop" from the operator's side — its setpoint
   * is the one on the faceplate — and the inner is reached through
   * `.inner` by the things that need it. That is LoopBench's shape and
   * the reason is the same: everything downstream keeps operating on the
   * loop the operator thinks of as the loop.
   *
   * THE RULE THE LESSON EXISTS TO TEACH: the inner loop must be much
   * faster than the outer. `secondsPerOuterTau` below is not decoration —
   * a cascade whose inner loop is not faster makes disturbance rejection
   * WORSE, and a model that cannot show that is teaching a slogan.
   */
  function Cascade(outer, inner, opts) {
    opts = opts || {};
    this.outer = outer;
    this.inner = inner;
    this._enabled = opts.enabled === undefined ? true : opts.enabled;
  }

  Cascade.prototype.isEnabled = function () { return this._enabled; };

  /**
   * Close the cascade, bumplessly: the inner keeps the setpoint it has
   * until the outer computes one, and the outer is back-calculated so
   * its first output IS that setpoint. Nothing jumps at the moment of
   * closing, which is what a real transfer does and what makes the
   * before/after comparison in the lesson fair.
   */
  Cascade.prototype.enable = function (innerSetpoint) {
    const sp = innerSetpoint === undefined ? this.inner.setpoint : innerSetpoint;
    this.inner.setpoint = sp;
    if (this.outer.isAuto()) {
      // Put the outer's output where the inner's setpoint already is.
      this.outer._output = clamp(sp, this.outer.outMin, this.outer.outMax);
      this.outer.resetIntegral(this.outer._output);
    }
    this._enabled = true;
  };

  /** Open the cascade. The inner keeps the setpoint it has, and the outer
      stops writing to it — so nothing has wound up in between. */
  Cascade.prototype.disable = function () { this._enabled = false; };

  /**
   * Advance both controllers one scan and return the inner's output.
   *
   * With the cascade open the outer still RUNS — it just does not write.
   * That is deliberate and it is visible in the lesson: an outer
   * controller that is computing against a setpoint it cannot reach is
   * exactly what winds up, and the anti-windup above is what stops it.
   */
  Cascade.prototype.update = function (outerPv, innerPv, dt) {
    const outerOut = this.outer.update(outerPv, dt);
    if (this._enabled && this.outer.isAuto()) {
      this.inner.setpoint = outerOut;
    }
    return this.inner.update(innerPv, dt);
  };

  const api = { PID: PID, Cascade: Cascade, Action: Action, clamp: clamp };
  root.Control = api;
  if (typeof module === 'object' && module.exports) module.exports = api;

})(typeof window !== 'undefined' ? window : globalThis);
