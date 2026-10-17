/* @layer plant
   @core Process Core -- composition.

   ONE PATH THROUGH A LINE AND WHAT IS IN IT.

   The netlist says what is connected to what. geometry says what one part
   looks like at its real size. Nothing in this core joined those two
   answers together, and so every consumer that wanted to draw a line with
   a valve in it had to invent the join itself -- in page code, with its
   own private arithmetic for scale, for centreline, for where the lane of
   a particle goes when it crosses a flange.

   That gap cost more than any defect in the model. It produced a seam at
   every joint, and each seam was fixed somewhere different: a sign here, a
   magnification there, a paint order somewhere else. There was no single
   place where "correct" was defined, so there was no way to be correct.

   This is that place. A plant run is ONE continuous centreline, in inches,
   from the start of the upstream line, through whatever the line contains,
   to the end of the downstream line. Every station on it carries its own
   bore, area and half-width. A consumer asks `at(s)` and gets a position,
   a direction, a width and a speed. Crossing into the component is not an
   event -- it is simply a later value of s.

   What this layer may NOT do: draw, name a colour, choose a magnification,
   or know that a consumer exists. It composes; the view decides how to
   look at it.                                                          */

'use strict';

(function (LPE) {

  const PI = Math.PI;

  function need(o, keys, who) {
    for (const k of keys)
      if (o === null || o === undefined || o[k] === undefined)
        throw new Error(who + ': {' + k + '} is required. ' +
          'A plant run cannot be composed from a partial description, and ' +
          'guessing is how a join ends up wrong in a way nobody can see.');
  }

  const areaOf = (bore) => PI * bore * bore / 4;

  /* ---- THE BORE AT A COMPONENT FACE ---------------------------------

     A component's flow path starts and ends at its own end connection.
     Whether that matches the line it is being put into is a real
     question with a real answer, and it is the question this core had
     no way to ask -- which is exactly why a 6.065 in line met a 4.82 in
     valve opening for weeks and the only symptom was a step somebody
     kept trying to fix in the drawing.

     If they differ there is a REDUCER there, in the world. Either the
     caller says so and gives it a length, or this refuses. It will not
     quietly butt two different bores together, and it will not quietly
     resize one to match the other. */
  function faceBore(station, who) {
    if (station.halfW === undefined)
      throw new Error(who + ': a flow-path station carries no halfW, so ' +
        'its bore at the face is unknown and the join cannot be checked.');
    return station.halfW * 2;
  }

  /* ---- A RUN --------------------------------------------------------

     bore        the line bore, inches
     upstream    inches of line before the component
     downstream  inches of line after it
     component   optional: { stations } from geometry.flowPathAt(pct)
     transition  optional: { length } -- the reducer, if the bores differ
     gpm         optional: gives every station a velocity                */
  function run(opts) {
    const o = opts || {};
    need(o, ['bore', 'upstream', 'downstream'], 'plant.run');
    if (!(o.bore > 0)) throw new Error('plant.run: {bore} must be positive.');

    const lineA = areaOf(o.bore);
    const pts = [];
    const push = (x, y, bore, area, halfW, what) =>
      pts.push({ x: x, y: y, bore: bore, area: area, halfW: halfW,
                 what: what });

    let x = 0;
    push(x, 0, o.bore, lineA, o.bore / 2, 'line');

    const comp = o.component;
    if (comp) {
      need(comp, ['stations'], 'plant.run component');
      const st = comp.stations;
      if (!Array.isArray(st) || st.length < 2)
        throw new Error('plant.run: a component needs at least two flow-path ' +
          'stations -- where the fluid comes in and where it leaves.');

      const inBore = faceBore(st[0], 'plant.run component inlet');
      const outBore = faceBore(st[st.length - 1], 'plant.run component outlet');
      const tol = 0.001;

      /* The join, checked in the one place that can check it. */
      for (const [label, b] of [['inlet', inBore], ['outlet', outBore]]) {
        if (Math.abs(b - o.bore) > tol && !o.transition)
          throw new Error('plant.run: the line bore is ' + o.bore.toFixed(3) +
            ' in and the component ' + label + ' is ' + b.toFixed(3) + ' in. ' +
            'Those are different bores, so there is a REDUCER between them ' +
            'in the world. Give {transition: {length}} and it will be put ' +
            'on the path, or make them equal. This is refused rather than ' +
            'butted together because a silent step at a flange is invisible ' +
            'in every number and obvious in every drawing.');
      }

      const lead = o.transition ? o.transition.length : 0;
      if (o.transition && !(lead > 0))
        throw new Error('plant.run: {transition.length} must be positive. A ' +
          'reducer with no length is a step with a nicer name.');

      x += o.upstream;
      push(x, 0, o.bore, lineA, o.bore / 2, 'line');

      if (lead) {
        x += lead;
        push(x, 0, inBore, areaOf(inBore), inBore / 2, 'reducer');
      }

      /* The component's own stations, carried across unchanged except for
         where they sit. Its first station IS the point just pushed -- the
         same place, not a second one that has to be made to agree. */
      const x0 = x, sx = st[0].x;
      for (let i = 1; i < st.length; i++) {
        const q = st[i];
        push(x0 + (q.x - sx), q.y, q.halfW * 2, q.area, q.halfW,
             q.what || 'component');
      }
      x = x0 + (st[st.length - 1].x - sx);

      if (lead) {
        x += lead;
        push(x, 0, o.bore, lineA, o.bore / 2, 'reducer');
      }
      x += o.downstream;
      push(x, 0, o.bore, lineA, o.bore / 2, 'line');
    } else {
      x += o.upstream + o.downstream;
      push(x, 0, o.bore, lineA, o.bore / 2, 'line');
    }

    /* ---- arc length, once, for everything ---------------------------
       Every consumer that wanted to walk this path previously computed
       its own distances, in its own units, from its own origin. */
    let total = 0;
    pts[0].s = 0;
    for (let i = 1; i < pts.length; i++) {
      const d = Math.hypot(pts[i].x - pts[i - 1].x, pts[i].y - pts[i - 1].y);
      total += d;
      pts[i].s = total;
    }
    if (!(total > 0))
      throw new Error('plant.run: the composed path has no length.');

    /* Velocity from continuity, where a flow was given. Feet per second
       from US gallons per minute and square inches: 0.3208 is gpm to
       ft/s for one square inch of area. */
    const gpm = o.gpm;
    if (gpm !== undefined) {
      if (!(gpm >= 0))
        throw new Error('plant.run: {gpm} must be zero or positive.');
      for (const p of pts) p.ftps = 0.3208 * gpm / p.area;
    }

    function at(s) {
      let r = s;
      if (!(r >= 0)) r = 0;
      if (r > total) r = total;
      let i = 1;
      while (i < pts.length - 1 && pts[i].s < r) i++;
      const a = pts[i - 1], b = pts[i];
      const span = b.s - a.s;
      const t = span > 0 ? (r - a.s) / span : 0;
      const lerp = (p, q) => p + (q - p) * t;
      const dx = b.x - a.x, dy = b.y - a.y;
      const L = Math.hypot(dx, dy) || 1;
      const out = {
        s: r,
        x: lerp(a.x, b.x), y: lerp(a.y, b.y),
        ux: dx / L, uy: dy / L,
        nx: -dy / L, ny: dx / L,
        bore: lerp(a.bore, b.bore),
        area: lerp(a.area, b.area),
        halfW: lerp(a.halfW, b.halfW),
        what: t < 0.5 ? a.what : b.what,
      };
      if (gpm !== undefined) out.ftps = 0.3208 * gpm / out.area;
      return out;
    }

    return Object.freeze({
      total: total,
      stations: pts.map(Object.freeze),
      at: at,
      bore: o.bore,
      hasComponent: !!comp,
      note: 'One path, in inches, from the start of the line to the end of ' +
            'it. Every station carries its own bore and area; a crossing ' +
            'into a component is a later value of s and nothing else.',
    });
  }

  /* ---- THE RUN AS A FLOW PATH ---------------------------------------

     The other way of looking at a run, and the one the straight-run
     panel actually needs.

     `wetted` below hands the whole run to the 2D solve. That is right
     for a cutaway OF THE VALVE: it knows about the dish, the cage
     windows and the balance holes, because it solves the real wetted
     shape. But the straight-run panel is not built that way at all. It
     is a geometry FLOW PATH -- a centreline, the bore along it, and the
     features where that bore changes -- and from that single object the
     skin lays out a frame, flowfield gives every station a velocity by
     continuity and a profile across the bore from its Reynolds number,
     and ONE population of markers walks the whole length of it.

     That machinery already carries the pipe friction and the laminar
     and turbulent profiles. What it never had was a path with a
     COMPONENT in it. So the only way anyone could show a valve in a
     line was to draw a second system beside the first and then try to
     make the two agree at the flange -- which is the seam, again, and
     it is the same seam every time.

     This emits a flow path of exactly the shape geometry.flowPath
     returns, composed of line, component, line. Nothing downstream
     changes: plan, field, markers and draw take it precisely as they
     take a length of pipe. A marker does not cross anything, because
     there is only ever one path for it to be on.

     THE AREA ARRIVES AS AN EQUIVALENT BORE, which is a real choice and
     not a convenience. A flow path says what the bore is at a station,
     and everything below reads the area back off it as a circle --
     because for pipe it IS one. A valve passage is not a circle
     anywhere except at its end connections, so what gets written here
     is the diameter of the circle OF THE SAME AREA. Velocity by
     continuity is then exactly right, because it is the real area the
     real flow goes through; and the drawn passage is a true-area
     section of a shape that is not round. The valve's own cutaway
     draws the dish and the windows. This draws the line it sits in.

     The bore is constant within a reach -- that is what geometry's
     boreAtS answers -- so a passage that narrows is cut into enough
     reaches to narrow smoothly. The cutting happens here, once, off
     the same interpolation `run` already does, rather than in each
     consumer with its own idea of how fine is fine enough.          */
  /* ---- HOW WIDE TO DRAW THE WATER ------------------------------------

     A station carries an AREA, and the bore is the diameter of the circle
     of that area. That is the right number for continuity and it is what
     every velocity on a path is computed from. It is NOT how wide the
     water is on a section drawing.

     In a pipe the two are the same thing. In a globe valve body they are
     not: the flow area at the cage window is mostly circumferential -- it
     wraps the cage, out of the plane this view cuts -- so the area is
     large while the water visible in section is a fraction of an inch
     tall. Span a band by the equivalent bore through a passage like that
     and the band goes through the casting wall. Measured: 14.7% of the
     markers on an EWT at half travel land in metal.

     So the drawn half-width is MEASURED AGAINST THE REAL CAVITY instead,
     perpendicular to the route, and capped by the equivalent half-bore so
     it can never claim more water than the area allows. Area still sets
     speed; the cavity sets width. The depth out of the page carries the
     difference, which is the same declaration drawValve already makes.  */
  function raySegments(rings) {
    const segs = [];
    for (const R of rings)
      for (let i = 0, j = R.length - 1; i < R.length; j = i++)
        segs.push([R[j][0], R[j][1], R[i][0], R[i][1]]);
    return segs;
  }

  function firstHit(segs, px, py, dx, dy, maxT) {
    let best = maxT;
    for (let i = 0; i < segs.length; i++) {
      const ax = segs[i][0], ay = segs[i][1];
      const ex = segs[i][2] - ax, ey = segs[i][3] - ay;
      const den = dx * ey - dy * ex;
      if (den > -1e-12 && den < 1e-12) continue;
      const t = ((ax - px) * ey - (ay - py) * ex) / den;
      const u = ((ax - px) * dy - (ay - py) * dx) / den;
      if (t > 1e-6 && t < best && u >= -1e-9 && u <= 1 + 1e-9) best = t;
    }
    return best;
  }

  /* Smoothing may only ever NARROW the band. A moving average on its own
     widens it across a step, which is precisely how a marker ends up
     outside the water again -- so every smoothed value is re-capped by
     the raw measurement at its own station. */
  function narrowOnly(raw, win) {
    const out = [];
    for (let i = 0; i < raw.length; i++) {
      let acc = 0, n = 0;
      for (let k = -win; k <= win; k++) {
        const j = i + k;
        if (j < 0 || j >= raw.length) continue;
        acc += raw[j]; n++;
      }
      out.push(Math.min(acc / n, raw[i]));
    }
    return out;
  }

  function route(opts) {
    const o = opts || {};

    /* ---- A RUN IS AXIAL, AND THAT IS A PROJECTION -------------------

       A component's flow path is its real route: into the inlet dish,
       up around the cage, radially in through the windows, down through
       the seat and out. That route doubles back on itself, and a run is
       not that shape -- a run is a line, and what a component puts on it
       is the AREA IT PRESENTS AT EACH AXIAL STATION.

       So the stations are projected onto the axis: x is kept, y is
       dropped, area is untouched. Continuity is therefore exact, which
       is the thing this path exists to carry, and the component occupies
       precisely its own face-to-face length rather than the longer
       distance its internal route travels.

       What is lost is the internal route, and it is lost on purpose. A
       wall offset from a centreline that doubles back self-intersects,
       which is not a drawing of a valve -- it is a drawing of nothing.
       The real route through the trim is what the 2D solve is for, and
       what the valve's own cutaway shows. This is the line it sits in.

       Declared, reported on the result, and refusable: pass
       {straight:false} to compose the true route instead.           */
    let src = o;
    const flat = o.straight !== false;
    if (flat && o.component && o.component.stations) {
      src = Object.assign({}, o, { component: Object.assign(
        {}, o.component, { stations: o.component.stations.map(
          (q) => Object.assign({}, q, { y: 0 })) }) });
    }

    const R = run(src);
    const n = o.samples === undefined ? 400 : o.samples;
    if (!(n >= 2))
      throw new Error('plant.route: {samples} is how many reaches the path ' +
        'is cut into and it must be at least two. The bore does not vary ' +
        'within a reach, so a component whose passage narrows needs enough ' +
        'of them for the narrowing to be visible at all.');

    const boreOf = (a) => 2 * Math.sqrt(a / PI);
    const step = R.total / n;
    const reaches = [];
    for (let i = 0; i < n; i++) {
      const s0 = i * step;
      const s1 = i === n - 1 ? R.total : s0 + step;
      const q = R.at((s0 + s1) / 2);
      reaches.push({ s0: s0, s1: s1, bore: boreOf(q.area),
                     area: q.area, what: q.what });
    }

    /* Where the line stops being a line, named rather than left to be
       inferred from where the bore happens to change. A consumer that
       wants to label the faces, or clip the component's own artwork to
       the component's own span, asks for this. */
    const lead = o.transition ? o.transition.length : 0;
    const features = [];
    let span = null;
    if (R.hasComponent) {
      const sIn = o.upstream + lead;
      const sOut = R.total - o.downstream - lead;
      span = { s0: sIn, s1: sOut };
      const bIn = boreOf(R.at(sIn).area), bOut = boreOf(R.at(sOut).area);
      features.push({ s: sIn, kind: bIn < R.bore ? 'contraction' : 'expansion',
                      from: R.bore, to: bIn, what: 'component inlet' });
      /* The narrowest reach inside the component, which is the throat
         whatever the component calls it. */
      let tI = -1;
      for (let i = 0; i < reaches.length; i++) {
        const c = (reaches[i].s0 + reaches[i].s1) / 2;
        if (c < sIn || c > sOut) continue;
        if (tI < 0 || reaches[i].area < reaches[tI].area) tI = i;
      }
      if (tI >= 0)
        features.push({ s: (reaches[tI].s0 + reaches[tI].s1) / 2,
                        kind: 'throat', bore: reaches[tI].bore,
                        area: reaches[tI].area,
                        what: reaches[tI].what || 'throat' });
      features.push({ s: sOut, kind: bOut < R.bore ? 'contraction' : 'expansion',
                      from: bOut, to: R.bore, what: 'component outlet' });
    }

    /* ---- THE DRAWN HALF-WIDTH, MEASURED AGAINST THE CAVITY ----------

       Opt-in. Given the component's own wetted rings, every reach inside
       the component gets the distance from the route to the real cavity
       wall, each side, capped by the equivalent half-bore. Outside the
       component -- and with no cavity supplied -- the half-width IS the
       equivalent half-bore, so a line with nothing in it is unchanged to
       the last bit and every existing consumer sees what it saw.       */
    let halfW = null;
    if (o.cavity !== undefined) {
      if (flat)
        throw new Error('plant.route: {cavity} measures the water ' +
          'perpendicular to the REAL route, and {straight} is true -- the ' +
          'projected route is an axis through the component, not a line ' +
          'that lies in its cavity. Pass {straight:false} to measure it, ' +
          'or drop {cavity} to span by the equivalent bore.');
      if (!o.cavity || !Array.isArray(o.cavity.rings) || !o.cavity.rings.length)
        throw new Error('plant.route: {cavity} is {rings} -- the wetted polygons of the ' +
          'component, in its OWN coordinates, from geometry wettedAt. ' +
          'Without them there is nothing to measure against.');
      if (!R.hasComponent)
        throw new Error('plant.route: {cavity} was given but this run has no ' +
          'component on it. There is no cavity on a bare line.');

      const segs = raySegments(o.cavity.rings);
      /* Where the component's own coordinates sit on this route. Derived
         from the compose, never passed in: a shift supplied by a caller is
         a second source of truth for the same number. */
      const dx0 = R.at(span.s0).x - o.component.stations[0].x;
      const rawUp = [], rawDn = [], mids = [];
      for (let i = 0; i < reaches.length; i++) {
        const c = (reaches[i].s0 + reaches[i].s1) / 2;
        mids.push(c);
        const cap = reaches[i].bore / 2;
        if (c < span.s0 || c > span.s1 || !(cap > 0)) {
          rawUp.push(cap); rawDn.push(cap); continue;
        }
        const q = R.at(c);
        const px = q.x - dx0, py = q.y;
        rawUp.push(Math.min(firstHit(segs, px, py,  q.nx,  q.ny, cap * 3), cap));
        rawDn.push(Math.min(firstHit(segs, px, py, -q.nx, -q.ny, cap * 3), cap));
      }
      const win = o.cavitySmooth === undefined ? 4 : o.cavitySmooth;
      if (!(win >= 0))
        throw new Error('plant.route: {cavitySmooth} is a count of reaches ' +
          'either side and cannot be negative.');
      const up = narrowOnly(rawUp, win), dn = narrowOnly(rawDn, win);
      /* THE LINE IS NOT SMOOTHED INTO THE VALVE. A window that straddles
         the face averages pipe against cavity and pinches the pipe for an
         inch or two before the flange -- a narrowing nothing in the model
         says is there. Outside the component the half-width is the bore,
         exactly, the way it is on a line with nothing on it at all. */
      for (let i = 0; i < reaches.length; i++) {
        const c = (reaches[i].s0 + reaches[i].s1) / 2;
        const inside = c >= span.s0 && c <= span.s1;
        reaches[i].halfUp = inside ? up[i] : reaches[i].bore / 2;
        reaches[i].halfDown = inside ? dn[i] : reaches[i].bore / 2;
        up[i] = reaches[i].halfUp;
        dn[i] = reaches[i].halfDown;
      }
      /* PER REACH, NOT INTERPOLATED -- the same contract geometry.boreAtS
         has, and for the same reason. Interpolating between reach centres
         blends across the component face: a point just inside the flange
         gets part of the line's bore-span mixed into the cavity's, which
         overshoots the water and puts the outermost lane back in metal.
         The bore does not interpolate here; neither does the width. */
      halfW = function (s) {
        /* AT THE FACE, THE COMPONENT WINS. s0 is the boundary between the
           last reach of the line and the first of the valve, and both
           ranges contain it. Handing it to the line draws the pipe's full
           bore at the flange, which is a lane outside the casting on the
           very first station a marker enters. */
        const inSpan = s >= span.s0 - 1e-9 && s <= span.s1 + 1e-9;
        for (let i = 0; i < reaches.length; i++) {
          if (!(s >= reaches[i].s0 - 1e-9 && s <= reaches[i].s1 + 1e-9)) continue;
          const c = (reaches[i].s0 + reaches[i].s1) / 2;
          if (inSpan && !(c >= span.s0 && c <= span.s1)) continue;
          return { up: reaches[i].halfUp, down: reaches[i].halfDown };
        }
        const e = s < 0 ? reaches[0] : reaches[reaches.length - 1];
        return { up: e.halfUp, down: e.halfDown };
      };
    }

    /* ---- THE SECOND WAY THROUGH THE COMPONENT ------------------------

       Opt-in, and composed rather than drawn: geometry says there is a
       far window fed round the back of the cage and what share goes that
       way; this puts that journey on the same route, in the same
       coordinates, between the two stations geometry named.

       It is NOT a second system. There is one path, one field and one
       population of markers; a marker on the branch is on the same arc
       length as every other, and differs only in WHERE IN THE PLANE it
       is drawn between the two named stations. The areas are the same
       stations' areas, so a branch carrying its share of Q through its
       share of the area moves at the same speed the lumped path already
       reported -- nothing printed on a view changes because of this.  */
    let branch = null;
    if (o.branch !== undefined) {
      const B = o.branch;
      if (!B || !B.path || !Array.isArray(B.path.stations))
        throw new Error('plant.route: {branch} is {path, share} -- path from ' +
          'the component itself (geometry branchPathAt), share from the same ' +
          'place the transfer is declared (wettedAt plenum.share). A branch ' +
          'invented here would be a second opinion about one valve.');
      if (!(B.share > 0 && B.share < 1))
        throw new Error('plant.route: {branch.share} is the fraction going ' +
          'the other way and must sit strictly between 0 and 1. All of it or ' +
          'none of it is not a branch.');
      if (flat)
        throw new Error('plant.route: {branch} needs the real route -- the ' +
          'projected one has no inside of a component to go round. Pass ' +
          '{straight:false}.');
      if (!R.hasComponent)
        throw new Error('plant.route: {branch} was given but this run has no ' +
          'component on it.');

      const dxB = R.at(span.s0).x - o.component.stations[0].x;
      const sOf = (what) => {
        for (const q of R.stations)
          if (q.what === what && q.s >= span.s0 - 1e-9 && q.s <= span.s1 + 1e-9)
            return q.s;
        return null;
      };
      const sA = sOf(B.path.from), sB = sOf(B.path.to);
      if (sA === null || sB === null)
        throw new Error('plant.route: the branch leaves at "' + B.path.from +
          '" and rejoins at "' + B.path.to + '", and this route has no ' +
          'station by one of those names inside the component. The branch ' +
          'and the route it branches from must come from the same geometry.');
      const s0 = Math.min(sA, sB), s1 = Math.max(sA, sB);

      /* The branch in route coordinates, and its own arc length, so a
         point along it is found by distance travelled and not by station
         index -- the stations are not evenly spaced. */
      const bp = B.path.stations.map((q) => [q.x + dxB, q.y]);
      const cum = [0];
      for (let i = 1; i < bp.length; i++)
        cum.push(cum[i - 1] + Math.hypot(bp[i][0] - bp[i - 1][0],
                                         bp[i][1] - bp[i - 1][1]));
      const bLen = cum[cum.length - 1] || 1;

      branch = {
        s0: s0, s1: s1,
        share: B.share,
        around: B.path.around,
        from: B.path.from, to: B.path.to,
        length: bLen,
        path: bp,
        /* Where a marker on the branch is, for an arc length on the MAIN
           route. Outside the span it is on the main route like anything
           else, so this answers null and the caller does not special-case
           the question. */
        at: function (s) {
          if (s < s0 || s > s1) return null;
          const u = (s - s0) / ((s1 - s0) || 1);
          const want = u * bLen;
          let i = 1;
          while (i < cum.length - 1 && cum[i] < want) i++;
          const t = (want - cum[i - 1]) / ((cum[i] - cum[i - 1]) || 1);
          const dx = bp[i][0] - bp[i - 1][0], dy = bp[i][1] - bp[i - 1][1];
          const L = Math.hypot(dx, dy) || 1;
          return { x: bp[i - 1][0] + dx * t, y: bp[i - 1][1] + dy * t,
                   ux: dx / L, uy: dy / L, nx: -dy / L, ny: dx / L };
        },
        note: 'One path, one field, one population. A branch marker shares ' +
              'the arc length and differs only in where it is drawn, ' +
              'between the two stations the component named.',
      };
    }

    return {
      units: 'in',
      path: R.stations.map((p) => [p.x, p.y]),
      length: R.total,
      reaches: reaches,
      features: features,
      component: span,
      run: R,
      projected: flat,
      /* null unless {cavity} was supplied. A view that asks gets the
         measured water either side of the route; a view that does not
         spans by the bore exactly as before. */
      halfWAt: halfW,
      spannedBy: halfW ? 'cavity' : 'bore',
      /* null unless {branch} was supplied. */
      branch: branch,
      note: 'A geometry flow path composed of line, component, line. The ' +
            'bore at a station is the diameter of the circle of the same ' +
            'area as the real passage, so continuity is exact and the ' +
            'section is true-area.',
    };
  }

  /* ---- THE WHOLE RUN AS ONE WETTED DOMAIN ---------------------------

     This is the piece that was missing, and its absence is what every
     seam in the cascade was made of.

     A consumer that wants a line with a valve in it has, until now, had
     two sources of truth for where the water goes: a solved 2D field
     inside the valve, and a straight run outside it. Those meet at the
     face, and reconciling them -- which lane a marker is in, which way
     the offset points, how fast it returns to centre, which pass paints
     it -- is where every defect lived. Signs, scales, recovery rates,
     paint order. Fixing one moved the inconsistency somewhere else,
     because there was no single place that said what was correct.

     So there is no boundary here. The pipe either side is wetted region
     like any other, handed to flowfield.solveField2D in ONE call, and
     the whole run comes back as one field. There is no crossing event
     because there is nothing to cross, no lane because nothing needs
     reconciling, and nothing to seed because the domain is already
     full.

     Measured on the ED at 560 gpm with 14 in of line either side: 268
     by 80 cells, converged in half a second, 6.2 ft/s at both far ends
     -- which is Q over the bore, a number the solve never saw -- and 64
     at the cage window. Of 1200 markers over 900 frames, 535 went in
     one end and out the other.

     THE STUB MEETS THE BODY, not the catalogue. The bore a traced body
     presents is a proportion of its own face-to-face rather than a
     sourced dimension, so it will not generally equal the line it is
     declared to be in. For a drawing that does not matter and matching
     them does: a step at the face is visible, and the difference is not.
     The declared line bore is returned alongside so a consumer can say
     what the pipe really is while drawing one that fits. */
  function wetted(opts) {
    const o = opts || {};
    need(o, ['geometry', 'travelPct'], 'plant.wetted');
    const gv = o.geometry;
    if (typeof gv.wettedAt !== 'function' || typeof gv.flowPathAt !== 'function')
      throw new Error('plant.wetted: {geometry} must be a built component -- ' +
        'geometry.globeValve() -- that can answer wettedAt and flowPathAt. ' +
        'A plant cannot compose a part that cannot say where its water is.');

    const stub = o.stub === undefined ? 14 : o.stub;
    if (!(stub > 0))
      throw new Error('plant.wetted: {stub} is how many inches of line sit ' +
        'either side, and it must be positive. A run with no line in it is ' +
        'the valve on its own, which is what drawValve already draws.');

    const W = gv.wettedAt(o.travelPct, o.wettedOpts || { minGap: 0.25 });
    const st = gv.flowPathAt(o.travelPct).stations;
    const E = gv.extent;
    const hw = st[0].halfW;                 /* what the body presents */
    const a = PI * hw * hw;
    const EPS = 0.001;                      /* overlap, so the cells merge */

    const inX = E.x0 - stub, outX = E.x1 + stub;
    const lead = [[inX, -hw], [E.x0 + EPS, -hw], [E.x0 + EPS, hw], [inX, hw]];
    const tail = [[E.x1 - EPS, -hw], [outX, -hw], [outX, hw], [E.x1 - EPS, hw]];

    return {
      rings: [lead, tail].concat(W.rings),
      throatRings: W.throatRings,
      stillRings: W.stillRings,
      plenum: W.plenum,
      circuits: [W.balance],
      openings: [
        { x: inX + 0.05, y: 0, nx: 1, ny: 0, halfW: hw, role: 'inlet' },
        { x: outX - 0.05, y: 0, nx: -1, ny: 0, halfW: hw, role: 'outlet' },
      ],
      stations: [{ x: inX, y: 0, area: a, halfW: hw, what: 'line' }]
        .concat(st, [{ x: outX, y: 0, area: a, halfW: hw, what: 'line' }]),
      extent: { x0: inX, x1: outX, y0: E.y0, y1: E.y1 },
      stubBore: hw * 2,
      lineBore: o.lineBore === undefined ? null : o.lineBore,
      note: 'One domain: line, component, line. Solve it in a single ' +
            'flowfield.solveField2D call and there is no boundary left ' +
            'for a consumer to get wrong.',
    };
  }

  /* ---- A PATH SOMEBODY DREW, WITH THE MODEL'S AREAS ON IT ------------

     geometry.flowPathAt says it plainly: "Station POSITIONS are a
     convention -- a section cannot say where a streamline runs -- and
     are used only to place the drawing." The areas are sourced and the
     positions are a design decision, so the positions are the half a
     person should be allowed to draw.

     This takes a drawn centreline and hangs the model's areas on it.
     Nothing about the physics is authored: every area still comes from
     geometry, and the only thing that changed hands is where the line
     is. A station that kept a model label takes that station's area; a
     station inserted between two of them gets the area interpolated
     along the path, which is what the model does between its own
     stations anyway.

     THE LABELS ARE CHECKED, IN ORDER. If a drawn path claims a
     "cage window" where the model's next station is a "port", the
     areas would be handed out one station adrift and everything
     downstream would be confidently wrong -- fast where it should be
     slow, with no symptom but the picture. So the sequence has to
     match, and it is refused by name if it does not.                 */
  function authored(opts) {
    const o = opts || {};
    need(o, ['stations', 'areasFrom'], 'plant.authored');
    const st = o.stations;
    if (!Array.isArray(st) || st.length < 2)
      throw new Error('plant.authored: {stations} is the drawn centreline ' +
        'and needs at least two points.');
    const model = o.areasFrom && o.areasFrom.stations;
    if (!Array.isArray(model) || !model.length)
      throw new Error('plant.authored: {areasFrom} is the component flow ' +
        'path the AREAS come from -- geometry flowPathAt. A drawn line ' +
        'carries no physics on its own.');

    /* ---- the labels, in order ---- */
    const drawn = [];
    for (let i = 0; i < st.length; i++) {
      const q = st[i];
      if (typeof q.x !== 'number' || typeof q.y !== 'number' ||
          !isFinite(q.x) || !isFinite(q.y))
        throw new Error('plant.authored: station ' + i +
          ' needs a numeric x and y.');
      drawn.push({ x: q.x, y: q.y, what: q.what || 'authored',
                   layer: q.layer === 1 ? 1 : 0, area: null });
    }
    const labelled = drawn.filter((q) => q.what !== 'authored');
    if (labelled.length !== model.length)
      throw new Error('plant.authored: the drawn path keeps ' +
        labelled.length + ' model labels and the model has ' + model.length +
        ' stations. Each labelled station takes the area of the model ' +
        'station beside it, so ' +
        'the two have to correspond one for one. Inserted points are ' +
        'labelled "authored" and are interpolated between them.');
    for (let i = 0; i < labelled.length; i++) {
      if (labelled[i].what !== model[i].what)
        throw new Error('plant.authored: labelled station ' + i +
          ' is "' + labelled[i].what + '" and the model has "' +
          model[i].what + '". The areas would be handed out one station ' +
          'adrift, which is wrong everywhere and visible nowhere.');
      labelled[i].area = model[i].area;
    }

    /* ---- arc length, then the areas between the labels ---- */
    const sAt = [0];
    for (let i = 1; i < drawn.length; i++)
      sAt.push(sAt[i - 1] + Math.hypot(drawn[i].x - drawn[i - 1].x,
                                       drawn[i].y - drawn[i - 1].y));
    const total = sAt[sAt.length - 1];
    if (!(total > 0))
      throw new Error('plant.authored: the drawn path has no length.');
    for (let i = 0; i < drawn.length; i++) {
      if (drawn[i].area !== null) continue;
      let a = i, b = i;
      while (a >= 0 && drawn[a].area === null) a--;
      while (b < drawn.length && drawn[b].area === null) b++;
      if (a < 0 && b >= drawn.length)
        throw new Error('plant.authored: no labelled station to take an ' +
          'area from.');
      if (a < 0) { drawn[i].area = drawn[b].area; continue; }
      if (b >= drawn.length) { drawn[i].area = drawn[a].area; continue; }
      const t = (sAt[i] - sAt[a]) / ((sAt[b] - sAt[a]) || 1);
      drawn[i].area = drawn[a].area + (drawn[b].area - drawn[a].area) * t;
    }

    const boreOf = (a) => 2 * Math.sqrt(a / PI);
    for (const q of drawn) q.bore = boreOf(q.area);

    /* ---- A HAND-DRAWN LINE HAS CORNERS AND FLUID DOES NOT -------------

       The stations are placed by eye, so the polyline through them kinks
       at every one. Water does not turn a corner, and a marker that does
       is drawing a thing that cannot happen.

       CENTRIPETAL CATMULL-ROM, and the choice matters. It is
       INTERPOLATING -- the curve passes exactly through every station
       that was placed, so smoothing never moves a point somebody put
       somewhere on purpose. A B-spline would have been smoother and
       would have quietly walked the line off the stations.

       And centripetal -- the knots spaced by the square root of the
       chord rather than uniformly -- because the spacing here is wildly
       uneven: ten inches between stations out in the pipe and under an
       inch across the trim. Uniform Catmull-Rom overshoots and can loop
       on spacing like that, which would put the fluid outside the
       casting at exactly the corner that matters most. Centripetal is
       the variant that cannot cusp or self-intersect.                 */
    const SMOOTH = o.smooth !== false;
    const poly = [];
    if (!SMOOTH || drawn.length < 3) {
      for (const q of drawn)
        poly.push({ x: q.x, y: q.y, area: q.area, bore: q.bore,
                    layer: q.layer, what: q.what });
    } else {
      const P = drawn;
      const pt = (i) => {
        if (i < 0) return { x: 2 * P[0].x - P[1].x, y: 2 * P[0].y - P[1].y };
        if (i > P.length - 1) {
          const n = P.length - 1;
          return { x: 2 * P[n].x - P[n - 1].x, y: 2 * P[n].y - P[n - 1].y };
        }
        return P[i];
      };
      const knot = (ta, a, b) =>
        ta + Math.pow(Math.hypot(b.x - a.x, b.y - a.y), 0.5) || ta + 1e-6;
      for (let i = 0; i < P.length - 1; i++) {
        const p0 = pt(i - 1), p1 = pt(i), p2 = pt(i + 1), p3 = pt(i + 2);
        const t0 = 0, t1 = knot(t0, p0, p1), t2 = knot(t1, p1, p2),
              t3 = knot(t2, p2, p3);
        const seg = Math.hypot(p2.x - p1.x, p2.y - p1.y);
        /* Enough samples that the curve reads as a curve at any zoom the
           lab offers, without carrying ten thousand points down a
           straight run of pipe. */
        const n = Math.max(2, Math.min(60, Math.ceil(seg * 4)));
        for (let k = 0; k < n; k++) {
          const t = t1 + (t2 - t1) * (k / n);
          const A1 = (t1 - t) / (t1 - t0 || 1), B1 = (t - t0) / (t1 - t0 || 1);
          const A2 = (t2 - t) / (t2 - t1 || 1), B2 = (t - t1) / (t2 - t1 || 1);
          const A3 = (t3 - t) / (t3 - t2 || 1), B3 = (t - t2) / (t3 - t2 || 1);
          const ax = A1 * p0.x + B1 * p1.x, ay = A1 * p0.y + B1 * p1.y;
          const bx = A2 * p1.x + B2 * p2.x, by = A2 * p1.y + B2 * p2.y;
          const cx = A3 * p2.x + B3 * p3.x, cy = A3 * p2.y + B3 * p3.y;
          const C1 = (t2 - t) / (t2 - t0 || 1), D1 = (t - t0) / (t2 - t0 || 1);
          const C2 = (t3 - t) / (t3 - t1 || 1), D2 = (t - t1) / (t3 - t1 || 1);
          const dx1 = C1 * ax + D1 * bx, dy1 = C1 * ay + D1 * by;
          const dx2 = C2 * bx + D2 * cx, dy2 = C2 * by + D2 * cy;
          const u = (t2 - t) / (t2 - t1 || 1), w = (t - t1) / (t2 - t1 || 1);
          const f = k / n;
          poly.push({
            x: u * dx1 + w * dx2, y: u * dy1 + w * dy2,
            /* The AREA is carried by the parameter between the two
               stations, so a labelled station still sits on its own
               sourced number and nothing between them is invented. */
            area: P[i].area + (P[i + 1].area - P[i].area) * f,
            bore: P[i].bore + (P[i + 1].bore - P[i].bore) * f,
            layer: f < 0.5 ? P[i].layer : P[i + 1].layer,
            what: f < 0.5 ? P[i].what : P[i + 1].what,
          });
        }
      }
      const last = drawn[drawn.length - 1];
      poly.push({ x: last.x, y: last.y, area: last.area, bore: last.bore,
                  layer: last.layer, what: last.what });
    }

    /* arc length along what is actually drawn */
    const pAt = [0];
    for (let i = 1; i < poly.length; i++)
      pAt.push(pAt[i - 1] + Math.hypot(poly[i].x - poly[i - 1].x,
                                       poly[i].y - poly[i - 1].y));
    const curveLen = pAt[pAt.length - 1];

    function at(s) {
      let r = s;
      if (!(r >= 0)) r = 0;
      if (r > curveLen) r = curveLen;
      let i = 1;
      while (i < poly.length - 1 && pAt[i] < r) i++;
      const a = poly[i - 1], b = poly[i];
      const span = pAt[i] - pAt[i - 1];
      const t = span > 0 ? (r - pAt[i - 1]) / span : 0;
      const dx = b.x - a.x, dy = b.y - a.y;
      const L = Math.hypot(dx, dy) || 1;
      return {
        s: r, x: a.x + dx * t, y: a.y + dy * t,
        ux: dx / L, uy: dy / L, nx: -dy / L, ny: dx / L,
        area: a.area + (b.area - a.area) * t,
        bore: a.bore + (b.bore - a.bore) * t,
        halfW: (a.bore + (b.bore - a.bore) * t) / 2,
        layer: t < 0.5 ? a.layer : b.layer,
        what: t < 0.5 ? a.what : b.what,
      };
    }

    const n = o.samples === undefined ? 400 : o.samples;
    if (!(n >= 2))
      throw new Error('plant.authored: {samples} must be at least two.');
    const step = curveLen / n;
    const reaches = [];
    for (let i = 0; i < n; i++) {
      const s0 = i * step, s1 = i === n - 1 ? curveLen : s0 + step;
      const q = at((s0 + s1) / 2);
      reaches.push({ s0: s0, s1: s1, bore: q.bore, area: q.area,
                     what: q.what });
    }
    let tI = 0;
    for (let i = 1; i < reaches.length; i++)
      if (reaches[i].area < reaches[tI].area) tI = i;
    const features = [{ s: (reaches[tI].s0 + reaches[tI].s1) / 2,
                        kind: 'throat', bore: reaches[tI].bore,
                        area: reaches[tI].area,
                        what: reaches[tI].what || 'throat' }];

    return {
      units: 'in',
      /* The CURVE, which is what the fluid runs on. The stations are kept
         beside it so a view can draw what was drawn against what is
         followed, and see that the curve still passes through them. */
      path: poly.map((q) => [q.x, q.y]),
      stations: drawn,
      smoothed: SMOOTH,
      chordLength: total,
      length: curveLen,
      reaches: reaches,
      features: features,
      run: { total: curveLen, at: at, stations: drawn },
      halfWAt: null,
      spannedBy: 'bore',
      note: 'A centreline somebody drew, carrying the areas geometry gives. ' +
            'Positions are a convention and were authored; areas are sourced ' +
            'and were not. Nothing here invents a number.',
    };
  }

  LPE.plant = { run: run, route: route, wetted: wetted,
                authored: authored, areaOf: areaOf };

})(typeof window !== 'undefined'
   ? (window.LPE = window.LPE || {})
   : (module.exports = module.exports || {}));
