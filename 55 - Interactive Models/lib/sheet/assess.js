/* ============================================================
   ASSESSMENT -- judging a learner's setting against a declared
   target, and recording how they got there.

   Model-agnostic on purpose. This file knows nothing about psig,
   spring adjusters or valves: the model supplies a target, a band
   and a measured value, and gets back a verdict and a history.
   That is what lets the 667 and the next model inherit it.

   WHY THIS EXISTS. A quiz measures recall. The model can measure
   the job -- "set the spring adjuster until first stem movement
   occurs at the nameplate's lower bench-set pressure" is a task
   whose correctness the physics already decides. The verdict was
   always being computed; it was displayed as feedback and thrown
   away. This keeps it.

   THREE DECISIONS, Franz 2026-10-19, and the reasons:

   1. ASSISTING AFFORDANCES GO OFF WHILE ASSESSING. A model that
      snaps the control to the right answer is doing the work. The
      model reads `assessing` and suppresses its own snaps; this
      file only owns the flag, because which affordances assist is
      a fact about that model, not about assessment.

   2. A BAND, NOT A POINT. Sourced reason, not a convenience:
      D100306X012 step 8 says spring free-length and spring-rate
      tolerances may produce a slightly different bench set than
      specified. Real work has a tolerance, so the assessment does.
      The WIDTH is a teaching choice and is declared as one -- see
      `band` on the spec, and do not dress it up as a spec value.

   3. ATTEMPTS ARE RECORDED. How many tries, how far off, and from
      which side, is assessment data no multiple-choice question can
      produce. Approaching the target from loosen vs tighten is a
      real distinction in the procedure, so direction is kept.

   WHAT THIS IS NOT. It is training evidence, not certification.
   Nothing here is tamper-proof, and a result that leaves the page
   can be shared. Say which you are claiming.
   ============================================================ */

function Assessment(spec){
  /* spec:
       id          stable identifier for this task
       competency  the ledger id it provides evidence for
       statement   the task, in the learner's words
       target      the correct value
       band        +/- tolerance around target, in the same units
       units       for display only
       bandNote    why this width -- required, because an
                   undefended tolerance is an invented spec
       suppress    names of the affordances this task turns off.
                   PER TASK, not per mode: what gives away the
                   answer differs by task. For "set the adjuster
                   to the plate's lower bench set" the crack-
                   pressure readout IS the answer; for a travel
                   task it would be something else entirely, and
                   the travel scale -- real hardware on a real
                   657 -- would stay. The rule the names encode:
                   REAL HARDWARE STAYS, COMPUTED OVERLAYS GO.   */
  if (!spec || typeof spec.target !== "number" || typeof spec.band !== "number")
    throw new Error("Assessment needs a numeric target and band");
  if (!spec.bandNote)
    throw new Error("Assessment needs bandNote: a tolerance without a "
                  + "stated reason is an invented specification");
  this.spec = spec;
  this.spec.suppress = spec.suppress || [];
  this.history = [];
  this.assessing = false;
}

/* Does this task hide `name` right now? The model asks per affordance,
   so one global "assessing" branch never has to know what every task
   considers a giveaway. Off when not assessing, always. */
Assessment.prototype.hides = function(name){
  return this.assessing && this.spec.suppress.indexOf(name) !== -1;
};

/* Begin: clears history. Separate from the constructor so a model can
   build the task once and run it many times. */
Assessment.prototype.begin = function(){
  this.history = [];
  this.assessing = true;
  return this;
};

Assessment.prototype.end = function(){
  this.assessing = false;
  return this;
};

/* Judge a value without recording it -- for live feedback while the
   learner is still moving the control. */
Assessment.prototype.judge = function(value){
  var d = value - this.spec.target;
  return {
    value: value,
    delta: d,
    ok: Math.abs(d) <= this.spec.band,
    /* which side they are on, in the control's own terms: a value
       BELOW target means not enough preload, i.e. too loose */
    direction: Math.abs(d) <= this.spec.band ? "on" : (d < 0 ? "low" : "high")
  };
};

/* Record a submitted attempt. This is the one that counts. */
Assessment.prototype.attempt = function(value){
  var r = this.judge(value);
  r.n = this.history.length + 1;
  r.at = Date.now();
  this.history.push(r);
  return r;
};

/* The result, for a ledger row or a report. */
Assessment.prototype.summary = function(){
  var h = this.history, passed = false, firstPassAt = null, best = null;
  for (var i = 0; i < h.length; i++){
    if (h[i].ok && !passed){ passed = true; firstPassAt = h[i].n; }
    if (best === null || Math.abs(h[i].delta) < Math.abs(best.delta)) best = h[i];
  }
  return {
    id: this.spec.id,
    competency: this.spec.competency,
    target: this.spec.target,
    band: this.spec.band,
    units: this.spec.units || "",
    passed: passed,
    attempts: h.length,
    /* 1 means they got it first time, which is worth distinguishing
       from getting there on the ninth */
    firstPassAt: firstPassAt,
    closest: best ? best.delta : null,
    /* approach direction of the first attempt -- whether they came at
       it from loose or tight before any correction */
    openedFrom: h.length ? h[0].direction : null,
    history: h.map(function(a){
      return {n: a.n, value: a.value, delta: a.delta, ok: a.ok,
              direction: a.direction};
    })
  };
};

/* A short human line, for the model to show without inventing wording. */
Assessment.prototype.line = function(){
  var s = this.summary(), u = s.units ? " " + s.units : "";
  if (!s.attempts) return "Not attempted.";
  if (!s.passed)
    return "Not yet — closest was " + s.closest.toFixed(2) + u
         + " off after " + s.attempts
         + (s.attempts === 1 ? " attempt." : " attempts.");
  return "Set correctly on attempt " + s.firstPassAt
       + " of " + s.attempts + ", within ±" + s.band + u + ".";
};

/* ---- THE COMPLETION CODE -------------------------------------------
   The result has to leave the page, and the page has nowhere to send it:
   a model is a single file with no backend, and the Model Ledger is a
   coverage map, not a results store.

   So the learner carries it. On a pass the model shows a short code; the
   Synthesia knowledge check asks for it. That division is the useful
   part: SYNTHESIA ALREADY KNOWS WHO IS WATCHING, so it supplies identity,
   and the code supplies the one thing Synthesia cannot see -- what they
   did on the actuator.

   The code is opaque on purpose. Attempts are folded into the hash rather
   than printed, so a learner cannot read "7 attempts" off it and redo the
   task to manufacture a cleaner one. `lib/read-code.py` recovers it by
   trying each attempt count.

   HONEST LIMIT: this is training evidence, not certification. The code
   says a task was completed to this standard, NOT who completed it, and
   it can be passed between people. Identity comes from Synthesia or it
   does not exist. Claim accordingly.                                   */
function fnv1a(str){
  var h = 0x811c9dc5;
  for (var i = 0; i < str.length; i++){
    h ^= str.charCodeAt(i);
    /* h * 16777619, as shifts, so it stays exact in 32 bits */
    h = (h + ((h<<1) + (h<<4) + (h<<7) + (h<<8) + (h<<24))) >>> 0;
  }
  return h >>> 0;
}
/* no I, O, 0 or 1 -- this gets read off a screen and typed into a box */
var CODE_ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789";

Assessment.prototype.code = function(){
  var s = this.summary();
  if (!s.passed) return null;          // nothing to carry
  var seed = [this.spec.id, s.attempts, s.target, s.band].join("|");
  var h = fnv1a(seed), out = "";
  for (var i = 0; i < 5; i++){ out += CODE_ALPHABET[h & 31]; h = h >>> 5; }
  return (this.spec.codePrefix || "XX") + "-" + out;
};
