/* PLUG VIEW -- the 3D valve plug, as a reusable core.
 *
 * Two pages draw this part: `plug-3d.html`, a standalone proof with its
 * own buttons, and the Stem and Plug microlearning, where the lessons
 * drive it. Writing it twice would be two copies of the same revolve
 * arithmetic, and this folder's history is a list of what that costs.
 *
 * It owns the model and the camera. It owns NO chrome: no buttons, no
 * captions, no beat list. A host supplies DATA from partlib, calls
 * setPlug/setRegion, and runs frame() from its own loop.
 *
 * INTERACTION IS THE HOST'S TO ALLOW. `setInteractive(false)` detaches
 * drag and wheel, which is what the micro does while a lesson is
 * playing -- Franz, 2026-12-09: "Interaction here can simply be a way
 * to hold and see when the lesson is not running."
 */

var PlugView = (function(){
  'use strict';

  var SEG = 360, GOUGE_DEG = 26, SCRATCH_N = 5;

  var D, scene, cam, rend, stage, canvas;
  var plugGrp, plugMesh, seatMesh, hiMesh, markGrp, markMat, lapMesh;
  var sealMesh;
  var type = 'balanced', region = 'part';
  var gouge = 0, scratched = false;
  var SHOW_SEAT = false;      /* see applyRegion() */
  var lapW = -1;          /* <0 = the band still needs building */
  /* HOME is the only camera this view has. See goTo(). */
  var HOME = {yaw: 1.15, pitch: 0.16, dist: 27, ty: 3.4};
  var homed = false;
  var yaw = 0.7, pitch = 0.22, dist = 27, ty = 3.4;
  var want = {yaw:0.7, pitch:0.22, dist:27, ty:3.4};
  var drag = null, interactive = true, onCaption = null;

  function wrap(d){
    return Math.abs(((d + Math.PI * 3) % (Math.PI * 2)) - Math.PI);
  }

  /* ---------------------------------------------------- the revolve
     NOT LatheGeometry. A gouge occupies a few degrees of one
     circumference and a surface of revolution cannot have one, so the
     cut is applied per vertex inside its own angular window.

     EVERY PROFILE SEGMENT GETS ITS OWN VERTICES. computeVertexNormals
     averages the normals of every face meeting at a vertex, and a
     corner in the profile IS one vertex shared by the cylinder wall
     and the flat face beside it -- so every edge came out rounded.
     Splitting the segments keeps each face's normals to itself. */
  function revolve(profile, defects, rOffset, arc){
    var pos = [], idx = [], n = profile.length;
    var a0 = arc ? arc[0] : 0, a1 = arc ? arc[1] : Math.PI * 2;
    var SEGS = arc ? 36 : SEG;
    var Dx = defects || [];

    function touched(j){
      for (var k = 0; k < Dx.length; k++){
        var q = Dx[k].pts[j];
        if (q && q.depth > 0) return true;
      }
      return false;
    }
    var keep = [];
    for (var j = 0; j < n - 1; j++){
      var same = Math.abs(profile[j][0] - profile[j+1][0]) < 1e-9 &&
                 Math.abs(profile[j][1] - profile[j+1][1]) < 1e-9;
      /* a zero-length pair is the cone split: degenerate until a defect
         pulls it apart, and then it is the notch's own side wall */
      if (!same || touched(j) || touched(j + 1)) keep.push(j);
    }
    function radius(j, a){
      var r = profile[j][0];
      if (r > 1e-9) r += (rOffset || 0);
      for (var k = 0; k < Dx.length; k++){
        var q = Dx[k].pts[j];
        if (!q || q.depth <= 0) continue;
        var da = wrap(a - q.at);
        if (da < q.half) r -= q.depth * Math.cos(da / q.half * Math.PI / 2);
      }
      return r;
    }
    keep.forEach(function(j){
      for (var s = 0; s <= SEGS; s++){
        var a = a0 + (a1 - a0) * (s / SEGS);
        var ca = Math.cos(a), sa = Math.sin(a);
        var r0 = radius(j, a), r1 = radius(j + 1, a);
        pos.push(ca * r0, profile[j][1], sa * r0);
        pos.push(ca * r1, profile[j + 1][1], sa * r1);
      }
    });
    for (var k2 = 0; k2 < keep.length; k2++)
      for (var s2 = 0; s2 < SEGS; s2++){
        var b = (k2 * (SEGS + 1) + s2) * 2;
        idx.push(b, b + 2, b + 1, b + 1, b + 2, b + 3);
      }
    var g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
    g.setIndex(idx);
    g.computeVertexNormals();
    return g;
  }

  /* ------------------------------------------------------- defects
     Deterministic, so the same damage appears every time the page is
     opened and what a learner sees can be discussed. */
  function jit(a, b){
    var x = Math.sin(a * 127.1 + b * 311.7) * 43758.5453;
    return x - Math.floor(x);
  }

  /* TWO SURFACES, TWO KINDS OF DAMAGE. The seal groove and the stem do
     not get scratched by the same thing, so they do not share one set
     of numbers -- they share the generator and state their own.

     The seal groove is pried at with a flat blade: short, wide, gouging
     marks. The stem is drawn through packing and handled: long, thin,
     shallow scratches that run at a slant.

     Every quantity here is in INCHES and is converted to an angle at
     each point's own radius. It used to be stated in radians and shared
     by both, which could not be right for both -- the groove sits at
     r 3.50 and the stem at r 0.504, so one angle is seven times less
     travel on the stem, and the stem's marks came out as straight
     vertical bars. Franz, 2026-12-09: "more like angled scratches, less
     linear or geometric, more jagged."

     SLANT is what makes them angled: a steady lateral drift per inch of
     axial run, its own sign and size per scratch, so the mark crosses
     the surface instead of running down it. The jitter on top is what
     makes it jagged. The groove keeps slant 0 and the values it already
     had -- at r 3.50 these resolve to the radians it used before, so
     the beat Franz approved is unchanged. */
  var GROOVE_SCRATCH = {wander:0.91, drift:0.16, slant:0,
                        half:[0.049, 0.070], run:[0, 0]};
  /* A HANDLING SCRATCH IS SHORT. Run it the whole four inches of the
     stem and it cannot also be slanted: at r 0.504 the stem is 3.17 in
     around, so any slant steep enough to see wraps the mark out of
     sight behind the part. Short marks can be steep and stay on the
     face you are looking at. `run` is [min, range] in inches. */
  var STEM_SCRATCH   = {wander:0.05, drift:0.02, slant:0.55,
                        half:[0.008, 0.010], run:[0.35, 0.85]};

  function scratchSet(prof, idx, seed, baseDepth, P){
    var out = [];
    for (var s = 0; s < SCRATCH_N; s++){
      var base = -1.15 + 0.58 * s + 0.30 * (jit(seed, s) - 0.5);
      var n = idx.length;
      var start = Math.floor(jit(seed + 101, s) * (n - 2));
      var len = 2 + Math.floor(jit(seed + 211, s) * (n - start - 1));
      var y0 = prof[idx[start]][1];
      /* clip the run to its own length in inches, when one is stated */
      if (P.run[1] > 0){
        var want = P.run[0] + P.run[1] * jit(seed + 503, s);
        for (var q = start + 1; q < Math.min(n, start + len); q++){
          if (Math.abs(prof[idx[q]][1] - y0) > want){ len = q - start + 1; break; }
        }
      }
      /* its own slant, its own direction */
      var slant = P.slant * (jit(seed + 401, s) * 1.6 - 0.8);
      var pts = {};
      for (var k = start; k < Math.min(n, start + len); k++){
        var j = idx[k];
        var t = (k - start) / Math.max(1, len - 1);
        /* radians per inch of arc at THIS point */
        var perIn = 1 / Math.max(0.05, prof[j][0]);
        var lat = slant * (prof[j][1] - y0)
                + (jit(seed + s * 13, j) - 0.5) * P.wander
                + Math.sin(t * 5.3 + s) * P.drift;
        var taper = Math.sin(Math.PI * Math.min(1, Math.max(0, t)));
        pts[j] = {
          at: base + lat * perIn,
          half: (P.half[0] + P.half[1] * jit(seed + 7 + s, j)) * perIn,
          depth: baseDepth * (0.20 + 0.80 * jit(seed + 31 + s, j))
                           * (0.30 + 0.70 * taper)
        };
      }
      out.push({pts: pts});
    }
    return out;
  }

  function defectsFor(P){
    var out = [];
    if (gouge > 0){
      var pts = {};
      P.coneIdx.forEach(function(j){
        pts[j] = {at: 0, half: GOUGE_DEG * Math.PI / 360, depth: gouge};
      });
      out.push({pts: pts});
    }
    if (region === 'scratch' && P.grooveIdx)
      scratchSet(P.profile, P.grooveIdx, 11, 0.075, GROOVE_SCRATCH).forEach(function(x){ out.push(x); });
    if (region === 'stem' && P.stemIdx)
      scratchSet(P.profile, P.stemIdx, 29, 0.028, STEM_SCRATCH).forEach(function(x){ out.push(x); });
    return out;
  }

  /* --------------------------------------------------- the materials */
  /* ALWAYS STAINLESS. There was a second, duller finish and a button
     to swap to it. Franz, 2026-12-09: "The option between painted and
     stainless shouldn't be there, just make it stainless always." */
  function steelMat(){
    /* A PBR metal is almost all reflection and barely any diffuse, so
       with nothing to reflect it renders near-black however many lights
       are added. The environment below is what makes it read as steel. */
    return new THREE.MeshStandardMaterial({color:0xd7dee6, metalness:0.96,
      roughness:0.24, envMapIntensity:0.85, side:THREE.DoubleSide});
  }

  function build(hostCanvas, data){
    D = data;
    canvas = hostCanvas;
    /* THE CANVAS IS ITS OWN STAGE. This used to be canvas.parentNode,
       which in the microlearning is the BODY -- so the renderer sized
       its buffer to the whole page (1482x903) while the canvas's box
       was the drawing's rect (607x792) and everything came out
       stretched, and drag was attached to the entire document
       including the lessons rail. Measure and listen on the element
       that is actually being drawn into. */
    stage = canvas;

    scene = new THREE.Scene();
    scene.background = null;
    cam = new THREE.PerspectiveCamera(32, 1, 0.1, 400);
    rend = new THREE.WebGLRenderer({canvas:canvas, antialias:true,
                                    alpha:true});
    rend.outputEncoding = THREE.sRGBEncoding;
    rend.toneMapping = THREE.ACESFilmicToneMapping;
    rend.toneMappingExposure = 0.88;

    var sky = document.createElement('canvas');
    sky.width = 8; sky.height = 256;
    var sg = sky.getContext('2d');
    var grad = sg.createLinearGradient(0, 0, 0, 256);
    /* THE BOTTOM OF THIS GRADIENT IS WHAT THE CHAMFER REFLECTS. The
       plug is metalness 0.90, so it is almost all reflection and the
       lights barely touch it -- a face pointing DOWN sees only the
       lower half of this sky. With the old floor at #10151b the
       seating cone rendered near-black, which is a poor way to show
       the one surface the lesson is about. Raised so a downward face
       still reads as metal. The gradient is still darker below than
       above; it just no longer bottoms out at nearly black. */
    grad.addColorStop(0.00, '#ffffff');
    grad.addColorStop(0.34, '#cfe0f2');
    grad.addColorStop(0.52, '#8fa3b8');
    grad.addColorStop(0.70, '#5d6a78');
    grad.addColorStop(1.00, '#39434f');
    sg.fillStyle = grad; sg.fillRect(0, 0, 8, 256);
    var envTex = new THREE.CanvasTexture(sky);
    envTex.mapping = THREE.EquirectangularReflectionMapping;
    envTex.encoding = THREE.sRGBEncoding;
    scene.environment = envTex;

    scene.add(new THREE.HemisphereLight(0xcfe3ff, 0x39434f, 0.55));
    var key = new THREE.DirectionalLight(0xffffff, 0.62);
    key.position.set(14, 20, 12); scene.add(key);
    var rim = new THREE.DirectionalLight(0x89b4ff, 0.5);
    rim.position.set(-16, 7, -11); scene.add(rim);
    var fill = new THREE.DirectionalLight(0xbcd2ea, 0.42);
    fill.position.set(2, -14, 9); scene.add(fill);

    seatMesh = new THREE.Mesh(revolve(D.seat, null, 0),
      new THREE.MeshStandardMaterial({color:0xaab4bf, metalness:0.90,
        roughness:0.36, envMapIntensity:0.7, side:THREE.DoubleSide}));
    scene.add(seatMesh);

    plugGrp = new THREE.Group();
    scene.add(plugGrp);

    /* THE 657's BLUE, MEASURED. Rendering the 657 with its cover
       dismissed and counting pixels, #48628a is the largest blue area
       on the page -- 2.33 per cent against 1.38 for the next. Two
       guesses from the stylesheet were both too light. */
    /* BRIGHT ENOUGH TO READ AS A HIGHLIGHT. #48628a is the 657's own
       blue and it is right for a page, but on a lit metal part it sat
       at about the brightness of the steel around it -- Franz,
       2026-12-09: "not blue enough to show it is highlighted, it
       should be a brighter blue." The hue is the 657's; the value and
       the emissive are lifted so the surface reads as MARKED. */
    hiMesh = new THREE.Mesh(new THREE.BufferGeometry(),
      new THREE.MeshStandardMaterial({color:0x5b9cff, emissive:0x1d4fa8,
        metalness:0.2, roughness:0.55, side:THREE.DoubleSide,
        polygonOffset:true, polygonOffsetFactor:-2,
        polygonOffsetUnits:-2}));
    hiMesh.visible = false;
    scene.add(hiMesh);

    /* Damage gets its own colour. A notch cuts a few per cent of the
       radius and a scratch far less; head-on either is a depth change
       the eye does not catch. */
    markGrp = new THREE.Group();
    markMat = new THREE.MeshStandardMaterial({color:0xf85149,
      emissive:0x6e1713, metalness:0.2, roughness:0.6,
      side:THREE.DoubleSide, polygonOffset:true,
      polygonOffsetFactor:-4, polygonOffsetUnits:-4});
    scene.add(markGrp);

    lapMesh = new THREE.Mesh(new THREE.BufferGeometry(),
      new THREE.MeshStandardMaterial({color:0x5b9cff, emissive:0x1d4fa8,
        metalness:0.2, roughness:0.55, side:THREE.DoubleSide,
        polygonOffset:true, polygonOffsetFactor:-3,
        polygonOffsetUnits:-3}));
    lapMesh.visible = false;
    scene.add(lapMesh);

    /* THE C-SEAL, SO IT CAN BE TAKEN AWAY. Franz, 2026-12-09: "The
       seal ring should probably be in the balanced plug, so that we
       can animate it fading away and showing the surface behind it."
       It is a separate mesh with a transparent-capable material for
       exactly that reason -- the fade is one tween on `opacity` when
       he gives the animation direction. Until then it is simply
       absent on the two beats that inspect the surface under it. */
    if (D.sealRing){
      sealMesh = new THREE.Mesh(revolve(D.sealRing, null, 0),
        new THREE.MeshStandardMaterial({color:0x6a7079, metalness:0.55,
          roughness:0.42, envMapIntensity:0.6, side:THREE.DoubleSide,
          transparent:true, opacity:1}));
      sealMesh.visible = false;
      scene.add(sealMesh);
    }

    attach();
    makePlug();
    resize();
  }

  function makePlug(){
    while (plugGrp.children.length) plugGrp.remove(plugGrp.children[0]);
    var P = D.plugs[type];
    plugMesh = new THREE.Mesh(revolve(P.profile, defectsFor(P), 0),
                              steelMat());
    plugGrp.add(plugMesh);

    var dark = new THREE.MeshStandardMaterial({
      color:0x0b0f14, metalness:0.1, roughness:0.95});

    if (P.passages){
      var q = P.passages;
      for (var i = 0; i < q.count; i++){
        var a = i / q.count * Math.PI * 2;
        var c = new THREE.Mesh(new THREE.CylinderGeometry(
          q.boreR, q.boreR, q.topY - q.botY + 0.05, 20), dark);
        c.position.set(Math.cos(a) * q.circleR, (q.topY + q.botY) / 2,
                       Math.sin(a) * q.circleR);
        plugGrp.add(c);
      }
    }
    if (P.pin){
      /* ONE SIDE, AND IT STOPS IN THE METAL. The cylinder is centred on
         its own length, so placing its centre at half the length puts
         one end on the axis and the other at `outR` -- just inside the
         waist. It used to be twice as long and centred on the axis,
         which ran it clean through and stood it proud on both faces. */
      var pc = new THREE.Mesh(new THREE.CylinderGeometry(
        P.pin.r, P.pin.r, P.pin.lenR, 36), dark);
      pc.rotation.z = Math.PI / 2;
      pc.position.set(P.pin.outR - P.pin.lenR / 2, P.pin.y, 0);
      plugGrp.add(pc);
    }
    applyRegion();
  }

  function regionOf(key){
    var rs = D.plugs[type].regions.filter(function(r){ return r.key === key; });
    return rs[0];
  }

  function applyRegion(){
    var P = D.plugs[type];
    var key = (region === 'gouge') ? 'tip'
            : (region === 'scratch') ? 'seal' : region;
    var r = regionOf(key) || regionOf(region);

    hiMesh.visible = false;
    while (markGrp.children.length){
      var m = markGrp.children.pop();
      m.geometry.dispose();
    }
    if (r && r.from !== null && r.to !== null){
      var lo = Math.min(r.from, r.to), hi = Math.max(r.from, r.to);
      var sub = P.profile.slice(lo, hi + 1);
      if (sub.length >= 2){
        var local = defectsFor(P).map(function(d){
          var pts = {}, any = false;
          for (var j in d.pts){
            var k = (+j) - lo;
            if (k >= 0 && k < sub.length){ pts[k] = d.pts[j]; any = true; }
          }
          return any ? {pts: pts} : null;
        }).filter(Boolean);

        hiMesh.geometry.dispose();
        /* NO RADIAL OFFSET. Every one of these materials already has
           polygonOffset, which is the right way to lift a coplanar
           overlay off the surface it sits on -- it biases DEPTH and
           leaves the geometry where it is. Pushing the geometry
           outward by 0.030 in instead moved it in the one direction
           that changes the part's silhouette, and the groove's top and
           bottom faces run all the way out to the plug's outer
           diameter, so the highlight stood 0.030 in proud of it.
           Franz, 2026-12-09: "The seal ring's top and bottom surfaces
           extrude past the edge of the plug." */
        hiMesh.geometry = revolve(sub, local, 0);
        hiMesh.visible = true;

        /* paint only the points the defect touches: the mark is clipped
           along the profile as well as around the axis */
        /* PAINT FOLLOWS THE SCRATCH, SEGMENT BY SEGMENT. This used to
           take the BOUNDING angular window of a whole scratch and
           paint one patch across it. A straight mark was fine; a mark
           that wanders is not, and once the groove floor went from 8
           points to 44 the bound got wide enough to read as a red
           rectangle sitting on the part. Each pair of adjacent points
           now gets its own narrow band, so the paint bends with the
           channel instead of boxing it in. */
        local.forEach(function(d){
          var keys = Object.keys(d.pts).map(Number)
                       .sort(function(a, b){ return a - b; });
          for (var i = 0; i + 1 < keys.length; i++){
            var ja = keys[i], jb = keys[i + 1];
            if (jb !== ja + 1) continue;
            var qa = d.pts[ja], qb = d.pts[jb];
            var lo2 = Math.min(qa.at - qa.half * 1.25, qb.at - qb.half * 1.25);
            var hi2 = Math.max(qa.at + qa.half * 1.25, qb.at + qb.half * 1.25);
            markGrp.add(new THREE.Mesh(
              revolve(sub.slice(ja, jb + 1), [{pts:{0: qa, 1: qb}}],
                      0, [lo2, hi2]), markMat));
          }
        });
      }
    }
    if (onCaption) onCaption(region, type, r);
  }

  function lapProfile(w){
    var cr = D.contact[0], cy = D.contact[1];
    var t = Math.tan(D.d.plugAngleDeg * Math.PI / 180);
    var half = Math.min(w, D.d.chamferHIn) / 2;
    return [[cr - half * t, cy - half], [cr + half * t, cy + half]];
  }

  /* ------------------------------------------------- framing a beat
     WHAT THE BEAT MUST FIT, IN INCHES. The camera's field of view is
     VERTICAL and fixed, so vertical coverage does not depend on the
     viewport but HORIZONTAL coverage does: it is the vertical coverage
     times the aspect. The beats were authored against the standalone
     proof's landscape box; the Drafting Sheet's figure is portrait
     (607x792, aspect 0.77), which loses a third of the horizontal
     angle. The plug is 8.09 in across and 9.17 in tall, so in a
     portrait box it is WIDTH that runs out first.

     This used to be one blanket factor -- dist * 1.45/aspect -- which
     multiplied every beat by 1.89 on the sheet and pushed the close-ups
     so far back they framed the whole part. A single factor cannot be
     right for both a whole-part beat and a close-up, because they do
     not have the same subject. So each beat states its own half-extents
     and the distance is solved from them; the authored `dist` stays as
     the floor, the author's call on how much context to carry. */
  function extentOf(key){
    var P = D.plugs[type], prof = P.profile, lo = 0, hi = prof.length - 1;
    /* The same aliasing applyRegion() uses: the gouge and the lap line
       both live ON the chamfer, so they are framed by the tip's extent,
       not the whole part's. A region with no from/to -- the unbalanced
       plug's "nothing here to inspect" beats -- correctly falls back to
       the whole part, because the absence IS the whole part. */
    if (key !== 'part'){
      var k = (key === 'scratch') ? 'seal'
            : (key === 'gouge' || key === 'lap') ? 'tip' : key;
      var r = regionOf(k);
      if (r && r.from != null && r.to != null){ lo = r.from; hi = r.to; }
    }
    var halfW = 0, yLo = 1e9, yHi = -1e9;
    for (var i = lo; i <= hi; i++){
      halfW = Math.max(halfW, prof[i][0]);
      yLo = Math.min(yLo, prof[i][1]);
      yHi = Math.max(yHi, prof[i][1]);
    }
    return {halfW: halfW, yLo: yLo, yHi: yHi};
  }

  /* --------------------------------------------------------- camera */
  function goTo(key){
    region = key;
    gouge = (key === 'gouge') ? 0.22 : 0;
    scratched = (key === 'scratch');
    /* THE SEAT IS OUT UNTIL FRANZ ASKS FOR IT BACK. 2026-12-09: "The
       seat is really not helpful until I say so, so let's not include
       it until I say to bring it back." The geometry stays built and
       `D.seat` is untouched, so restoring it is this one flag. */
    seatMesh.visible = SHOW_SEAT && (key === 'part');
    /* The seal sits in the groove on the whole-part view, and comes
       OFF for the two beats that inspect the surface it covers --
       which is the point of those beats. Only the balanced plug has
       a groove to put it in. */
    if (sealMesh)
      sealMesh.visible = !!D.plugs[type].grooveIdx &&
                         (key === 'part' || key === 'tip' || key === 'stem');
    lapW = -1;
    lapMesh.visible = (key === 'lap');
    makePlug();

    /* ONE VIEW. THE BEAT CHANGES WHAT IS MARKED, NOT WHERE YOU STAND.
       Every beat used to carry its own yaw, pitch, distance and
       look-at, so moving between them jumped the camera. Franz,
       2026-12-09: "The zoom view should not change for each button, it
       is abrupt and dizzying. Just keep the same view and we can zoom
       in if needed."

       So the camera is set ONCE, at HOME, and after that only the
       learner moves it -- dragging and scrolling survive a change of
       beat, which is the point: pick a view, then step through the
       surfaces without losing it.

       The two beats that used to face the camera at the defect are the
       reason `yaw` still matters: the gouge and the screwdriver
       scratches are cut at angle 0, the +X axis. They are placed where
       HOME already looks rather than the camera being swung to them. */
    if (!homed){ want = {yaw:HOME.yaw, pitch:HOME.pitch,
                         dist:HOME.dist, ty:HOME.ty}; homed = true; }
    /* the whole part is always what has to fit, because the whole part
       is always what is on screen */
    want.ext = extentOf('part');
  }

  function setType(t){
    type = t;
    if (!D.plugs[t].grooveIdx && (region === 'seal' || region === 'scratch'))
      region = 'part';
    goTo(region);
  }

  /* ----------------------------------------------- pointer handling
     Detachable, because the micro takes interaction away while a
     lesson is playing and gives it back when one stops. */
  function onDown(e){
    if (!interactive) return;
    drag = {x:e.clientX, y:e.clientY, yaw:yaw, pitch:pitch};
    stage.setPointerCapture(e.pointerId);
  }
  function onMove(e){
    if (!interactive || !drag) return;
    yaw = want.yaw = drag.yaw + (e.clientX - drag.x) * 0.008;
    pitch = want.pitch = Math.max(-1.25, Math.min(1.25,
              drag.pitch + (e.clientY - drag.y) * 0.006));
  }
  function onUp(){ drag = null; }
  function onWheel(e){
    if (!interactive) return;
    e.preventDefault();
    want.dist = dist = Math.max(6, Math.min(60, dist + e.deltaY * 0.02));
  }
  function attach(){
    stage.addEventListener('pointerdown', onDown);
    stage.addEventListener('pointermove', onMove);
    stage.addEventListener('pointerup', onUp);
    stage.addEventListener('wheel', onWheel, {passive:false});
  }

  function resize(){
    if (!rend) return;
    /* the CSS box, not clientWidth: the canvas is positioned by its
       host and its layout box is what must match the draw buffer */
    var r = canvas.getBoundingClientRect();
    var w = Math.round(r.width), h = Math.round(r.height);
    if (!w || !h) return;
    rend.setPixelRatio(Math.min(2, window.devicePixelRatio || 1));
    rend.setSize(w, h, false);
    cam.aspect = w / h;
    cam.updateProjectionMatrix();
  }

  /* NOTHING MOVES ON ITS OWN. Franz, 2026-12-09: "I think I want you
     to not handle the animation and zoom levels out of the gates. I
     want just the image changing during the narrative, then I will
     give the animation direction when the bones are solid everywhere
     else."

     So every moving part is gone, not merely slowed: the camera used to
     ease toward each beat on a 0.085 lerp, the view drifted on a spin,
     the lap band grew over two and a half seconds, and the jets flowed.
     A beat is now a STILL IMAGE and changing beat is a CUT. The lap
     band is drawn at full width at once and the jets are placed once
     and left there. Dragging still moves the camera, because that is
     the learner moving it, not the page.

     The animation direction comes later and will come from him. */
  function frame(now){
    if (!rend) return;

    yaw = want.yaw; pitch = want.pitch; dist = want.dist; ty = want.ty;

    if (region === 'lap' && lapW < 0){
      lapW = D.lapWidthIn;
      lapMesh.geometry.dispose();
      lapMesh.geometry = revolve(lapProfile(Math.max(lapW, 0.0015)),
                                 null, 0);
    }

    /* THE JETS ARE GONE. Fourteen red spheres used to stand in the
       escape path on the gouge beat. Franz, 2026-12-09: "The red balls
       should be removed." The gouge itself carries the point. */

    /* Solve the distance this beat actually needs at this viewport --
       see extentOf(). The authored `dist` is the floor. */
    var fit = dist, ex = want.ext;
    if (ex){
      var tan = Math.tan(cam.fov * Math.PI / 360);
      var halfH = Math.max(Math.abs(ex.yHi - ty), Math.abs(ty - ex.yLo));
      fit = Math.max(fit, halfH / tan,
                     ex.halfW / (tan * Math.max(0.2, cam.aspect)));
    }
    var cy = Math.cos(pitch), sy = Math.sin(pitch);
    cam.position.set(Math.sin(yaw) * fit * cy, ty + sy * fit,
                     Math.cos(yaw) * fit * cy);
    cam.lookAt(0, ty, 0);
    rend.render(scene, cam);
  }

  return {
    init: build,
    setPlug: setType,
    setRegion: goTo,
    plug: function(){ return type; },
    region: function(){ return region; },
    frame: frame,
    resize: resize,
    setInteractive: function(v){ interactive = !!v; if (!v) drag = null; },
    onCaption: function(fn){ onCaption = fn; },
    snap: function(){ yaw = want.yaw; pitch = want.pitch;
                      dist = want.dist; ty = want.ty; }
  };
})();
