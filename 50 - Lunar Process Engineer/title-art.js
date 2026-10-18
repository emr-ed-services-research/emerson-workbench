/* Title art, lifted verbatim from level one so the game keeps the
   screen Franz already approved. Takes a context rather than looking up
   a canvas by id, which is the only change made to it.

   `viz` is the jam instrument's live state, or null. NULL IS THE APPROVED
   STILL SCREEN, pixel for pixel - everything the visualisation adds is
   inside an `if(viz)`, so a player who never clicks the status lamp sees
   exactly the painting that was signed off, and the game never starts a
   frame loop at all. Sunglasses on the Earth were the first idea and were
   dropped: a gag laid over the scene breaks the frame. Everything below
   instead uses an object already in the composition, doing something that
   object could really do. */
/* ---- THE SKY ----
   The old field was x=(i*73)%320, y=(i*131)%120. Those steps are +73 and +11
   EVERY star, an arithmetic progression, so all 110 sat on a handful of
   evenly spaced diagonals - which is the streaking: a lattice, not a sky.
   This is a jittered grid instead. One star per cell at a random offset
   inside it, some cells left empty, which scatters without the clumps and
   holes that uniform random gives. Brightness is weighted so most stars are
   faint and a few are bright, the way a real sky reads, rather than the even
   quarters i%4 produced. Seeded and built once, so it is the same sky every
   load and it does not crawl between frames. */
const LPE_STARS=(function(){
  let s=0x9e3779b9;
  const rnd=()=>{ s=s+0x6D2B79F5|0;
    let t=Math.imul(s^s>>>15,1|s);
    t=t+Math.imul(t^t>>>7,61|t)^t;
    return ((t^t>>>14)>>>0)/4294967296; };
  const out=[], COLS=17, ROWS=7, cw=320/COLS, ch=120/ROWS;
  for(let r=0;r<ROWS;r++) for(let c=0;c<COLS;c++){
    if(rnd()<0.12) continue;                      // a gap, so it is not a grid
    const v=rnd();
    out.push([ Math.min(319,Math.round(c*cw+rnd()*cw)),
               Math.min(119,Math.round(r*ch+rnd()*ch)),
               v<0.54?0 : v<0.81?1 : v<0.95?2 : 3 ]);
  }
  return out;
})();

/* ---- THE SCENE'S OWN STATE ----
   The title used to be a painting with one switch on it. It now has a valve
   you can operate, so the scene needs somewhere to keep what has been done to
   it - separate from the jam, which is a different thing that happens to live
   on the same screen.

   One deliberate choice about the at-rest picture: the line is EMPTY when you
   arrive, not full upstream of a shut valve. Physically a shut isolation
   valve would hold a full upstream side, but drawing that would put water on
   the approved still screen before anyone has touched anything, and the
   stillness of that screen is the thing worth keeping. A drained line that
   fills from the supply when the valve is opened is the honest reading of the
   same hardware, and it keeps the arrival frame exactly as it was. */
/* ---- WHAT YOU HEAR, ON A SURFACE WITH NO AIR ----
   There is nothing out there to carry a sound, so what reaches you is what
   the STRUCTURE conducts: a handwheel through your gloves, a running line
   through the pipe and the ground. That means no highs, no room, no tail -
   close, dry and dull.
   The engine already works this way and already has the vocabulary, so none
   of this is new sound: audio.flow() is noise through a 760Hz lowpass and
   its own comment calls it a dull rumble, which IS what structure-borne
   sound is like; audio.rush() is the restriction-noise voice, levelled
   against the flow hum by measurement. Reusing them also means the title
   cannot drift away from how the levels sound. */
function sceneAudio(){ return (typeof LPE!=='undefined') && LPE.audio; }
function wheelSound(){
  const AU=sceneAudio();
  if(!AU||!AU.ready||!AU.on) return;
  /* Twelve detents over the turn, then the stem seating. Bandpassed low so
     it is all body - a bright click would be a sound travelling through air
     that is not there. */
  for(let i=0;i<12;i++) setTimeout(()=>{
    if(AU.on) AU.burst(215+Math.random()*90, 1.2, 0.05, 0.05);
  }, 40+i*110);
  setTimeout(()=>{ if(AU.on&&AU.clunk) AU.clunk(); }, 40+12*110);
}

const LPE_SCENE=(function(){
  const S={open:false, t0:-99, from:0};
  /* The fluid is drawn smooth on its own device-resolution layer. Add
     ?fluid=lo to the URL to get the 320x200 pixel version inside the art
     instead - the two are a straight A/B of the same fluid, so the question
     "does a smooth fluid belong in pixel-art pipework" can be answered by
     looking rather than by arguing. */
  const HIRES=!/[?&]fluid=lo/.test(location.search);
  const FILL=2.6, SPIN=1.5;                    // seconds to fill, to stop turning
  const now=()=>performance.now()/1000;
  const ease=u=>u<0?0:u>1?1:u*u*(3-2*u);
  return {
    toggle(){ const t=now(); S.from=this.fill(t); S.open=!S.open; S.t0=t;
      wheelSound(); },
    /* Ridden every frame from the fill, so the line is heard to establish
       rather than switched on. Choking it brings up the restriction. */
    sound(viz){
      const AU=sceneAudio(); if(!AU||!AU.ready) return;
      if(!AU.flowGain) AU.startFlow();
      const f=this.fill();
      AU.flow(f<0.002?0:f*0.5);
      AU.rush(viz&&viz.choke?viz.choke*0.75:0);
    },
    /* The line does not follow you off the title screen. */
    silence(){ const AU=sceneAudio(); if(AU&&AU.ready){ AU.flow(0); AU.rush(0); } },
    get isOpen(){ return S.open; },
    /* 0 = drained, 1 = full to the right-hand edge of frame. */
    fill(t){
      const u=ease(((t===undefined?now():t)-S.t0)/FILL);
      return S.from+(( S.open?1:0)-S.from)*u;
    },
    /* The wheel turns while it is being operated and then stops. Six spokes
       60deg apart means the END state cannot be read off the rotation, which
       is correct - the fluid is what tells you the valve is open. */
    spin(){
      const u=ease((now()-S.t0)/SPIN);
      return (S.open?1:-1)*u*Math.PI*2*1.25;
    },
    /* Frames are needed while it is moving, and while it is open at all -
       open means flowing, and flowing means the tracers drift. */
    live(){ return S.open || (now()-S.t0) < Math.max(FILL,SPIN); },
    get hires(){ return HIRES; },
    /* THE BULK VELOCITY. One transit of the line is exactly one pass of the
       loop. Nothing visibly rides it any more - the marker that did moved to
       the beacon - but it is still the reason this number is what it is
       rather than whatever looked right, and the tracer profile below is
       normalised against it. */
    get flow(){
      const c=(typeof LPE_JAM!=='undefined' && LPE_JAM.cycle) || 6.08;
      return 320/c;
    },
    /* The fill profile, shared by both renderers so they cannot drift: the
       front covers the line up to the valve, PASSES THROUGH it, then runs
       out to the right-hand edge of frame. */
    head(f){ const cx=238;
      return f<0.45 ? (f/0.45)*(cx-24)
           : f<0.60 ? (cx-24)+((f-0.45)/0.15)*48
                    : (cx+24)+((f-0.60)/0.40)*(320-(cx+24)); },
    t:now,
  };
})();

/* ---- THE TRACERS ----
   Seeded once, for the same reason the starfield is: indexing them with
   (i*37)%320 and a fixed y step makes every consecutive tracer land on one
   diagonal, and at device resolution with soft dots that reads as a row of
   dashes rather than as specks carried in a flow. Both renderers draw from
   this one table, so the pixel fluid and the smooth fluid are carrying the
   same particles and the A/B compares only the rendering. */
const LPE_TRACERS=(function(){
  let s=0x1f123bb5;
  const rnd=()=>{ s=s+0x6D2B79F5|0;
    let t=Math.imul(s^s>>>15,1|s);
    t=t+Math.imul(t^t>>>7,61|t)^t;
    return ((t^t>>>14)>>>0)/4294967296; };
  const out=[];
  /* 420, not 120. Density banding is made OF particles - at one tracer every
     2.7px a compression band had nothing in it to bunch. */
  for(let i=0;i<420;i++) out.push({
    x0:rnd()*320,                    // where along the line it starts
    lane:rnd(),                      // 0..1 across the bore
    r:0.20+rnd()*0.34,               // size, device-resolution only
    al:0.13+rnd()*0.28,              // and brightness - calmer; they were
                                     // washing the body out to a pale froth
  });
  /* Velocity is not random. Fluid sticks to the wall and runs fastest down
     the middle, so a tracer's speed comes from WHERE IN THE BORE it is: a
     one-seventh power profile, which is the flat, blunt shape turbulent pipe
     flow actually has, rather than the lazy parabola of laminar flow. The
     factors are normalised to a mean of 1, so whatever the line's bulk
     velocity is set to, that is genuinely the average - and the marker that
     rides at the bulk velocity is overtaken by the middle of the stream and
     leaves the wall behind, which is the dispersion a real tracer shows. */
  let sum=0;
  for(const p of out){
    const yWall=Math.max(0.08, 1-Math.abs(p.lane-0.5)*2);
    p.vf=Math.pow(yWall,1/7); sum+=p.vf;
  }
  const mean=sum/out.length;
  for(const p of out) p.vf/=mean;
  return out;
})();

/* ============================================================
   THE WAVE IN THE FLUID
   The first version drew a transverse sine down the bore. That is the
   oscilloscope convention, not the fluid: pressure in a liquid is a
   LONGITUDINAL wave - compression and rarefaction along the axis, not
   displacement across it. So nothing here draws a waveform. Each tracer is
   displaced along the pipe by the wave, and the banding is what that
   displacement does to a field of particles. Density is not drawn either; it
   is the gradient of the same displacement, so the bunching and the
   brightness come from one expression and cannot disagree.

   The valve is a boundary. Upstream carries the incident wave plus what the
   valve sends back, which is what sets up the standing pattern; downstream
   carries only what got through. The 0.45 attenuation the old version applied
   past the valve by hand now falls out of the reflection coefficient instead
   of being asserted.

   One honest label: the PROPAGATION speed is slowed for legibility. Real
   acoustic velocity in a liquid would cross this frame far faster than an eye
   can follow. What carries the meaning is the ratio of wavelengths between
   notes, and that is preserved exactly - a low note bands wide, a high note
   bands tight, in the same proportion as their pitches. The 6px floor and
   120px ceiling exist only to stop a runaway; NOTHING the pad can play
   reaches either, so across the whole instrument the proportion is exact.
   The floor was 14px while this drew at the art's own 320 wide, and that
   clamped all three lead keys to one spacing - the lead had no voice in the
   picture at all. At device resolution 8px of band is 23 real pixels.
   ============================================================ */
const LPE_WAVE=(function(){
  const XV=214;                      // the valve body's upstream face, from the art
  const REFL=0.55;                   // what it sends back, wide open
  const C=70;                        // visual propagation, px/s
  /* Returns a shared object: this is called once per tracer per frame, and a
     fresh allocation each time is not worth the garbage. */
  const out={dx:0, dens:1};
  return {
    at(x,t,viz){
      out.dx=0; out.dens=1;
      if(!viz) return out;
      /* Choking the valve (key 2) sends more of the wave back up the pipe and
         starves what gets past it. One number does both, because upstream
         and downstream are two halves of the same reflection. */
      const R=REFL+(viz.choke||0)*0.30;        // 0.55 wide open, 0.85 shut
      if(viz.amp>0.015 && viz.hz>0){
        const lam=Math.max(6,Math.min(120,5200/Math.max(60,viz.hz)));
        const k=Math.PI*2/lam;
        /* Calibrated against what the instrument actually produces, measured
           rather than assumed: a held LEAD sits near amp 0.074, a held bass
           0.14-0.25, a kick peaks near 0.6. The first version needed 0.6 to
           show anything, so ordinary playing barely moved the fluid and the
           lead did not register at all. This maps the real 0.07-0.23 range
           across the whole available displacement and saturates at the top
           of it.
           lam/13 is the safe ceiling, and it is not arbitrary: upstream the
           incident and reflected gradients ADD, so the bound that matters is
           A*k*(1+REFL) < 1. An earlier lam/8 could reach 1.22 and drive
           1+grad through zero. */
        const A=Math.min(lam/13, viz.amp*lam/3.0);
        const ph=k*x-C*k*t;
        let d,grad;
        if(x<XV){
          const phr=k*(2*XV-x)-C*k*t;              // and what comes back
          d   = A*Math.sin(ph)   + R*A*Math.sin(phr);
          grad= A*k*Math.cos(ph) - R*A*k*Math.cos(phr);
        } else {
          const a2=A*(1-R);                        // only what got through
          d   = a2*Math.sin(ph);
          grad= a2*k*Math.cos(ph);
        }
        out.dx+=d; out.dens*=1/(1+grad);
      }
      /* A snare is a crack on the STRUCTURE, not a wave in the fluid. A blow
         on a pipe crosses a span in about two milliseconds, so it arrives
         everywhere at once - and that is exactly what tells it apart from
         the kick at a glance: the kick travels, the snare just happens. The
         ripple is fixed in x rather than moving, because what is ringing is
         the span itself and a span rings in place.

         It had no term here at all before - it was a 1.7px jitter of the
         particles and nothing else, which against a field already drifting
         is not an impact, it is a shiver. Now it swells and brightens the
         whole line for a moment, which is what a hit looks like. */
      if(viz.chat>0.02){
        const k2=viz.chat*viz.chat;
        const ring=0.5+0.5*Math.sin(x*0.55);
        out.dens*=1+k2*(0.70+ring*0.90);
      }
      /* A kick is a compression pulse: every particle shifted forward by a
         travelling bump, which bunches them on its leading face and opens
         them out behind. That IS a compression pulse - it is not a drawn
         bulge any more. */
      for(let i=0;i<viz.surges.length;i++){
        /* sigma 9, not 16: the same density contrast spread over a wider
           front read as a slow swell rather than as a thump. B tracks sigma
           (the gradient that sets the contrast goes as B/sigma), so tightening
           it sharpens the pulse without changing how hard it squeezes. */
        const p=viz.surges[i], xs=p*360-20, s=9, u=(x-xs)/s;
        if(u<-4||u>4) continue;
        const B=7.3*(1-p)*(x<XV?1:1-R), e=Math.exp(-u*u/2);
        out.dx+=B*e;
        out.dens*=1/(1+B*e*(-(x-xs)/(s*s)));
      }
      return out;
    }
  };
})();

function LPE_TITLE(g, viz){

  
  g.fillStyle='#05060c'; g.fillRect(0,0,320,200);
  // starfield. It is scenery and stays scenery - the sky does not answer the
  // instrument, which was tried and was wrong twice over: it lit a lattice,
  // and a reacting sky competed with the one thing that should be moving.
  const SKY=[ '#2a3350','#4a5878','#8a97b8','#d6dcf0' ];
  for(let i=0;i<LPE_STARS.length;i++){
    const st=LPE_STARS[i];
    g.fillStyle=SKY[st[2]]; g.fillRect(st[0],st[1],1,1);
  }
  // --- Earth: a full blue marble, not a crescent. From the lunar surface Earth
  //     hangs big and mostly lit; a crescent read as a moon, which is backwards.
  const ex=270, ey=44, er=17;
  g.save(); g.beginPath(); g.arc(ex,ey,er,0,Math.PI*2); g.clip();
  g.fillStyle='#1b4f8c'; g.fillRect(ex-er,ey-er,er*2,er*2);          // ocean
  g.fillStyle='#2a6fb0';                                              // shallow seas
  g.fillRect(ex-er,ey-6,er*2,5); g.fillRect(ex-er,ey+7,er*2,4);
  g.fillStyle='#3f7f4a';                                              // land
  g.fillRect(ex-12,ey-11,9,7); g.fillRect(ex-6,ey-5,7,9);
  g.fillRect(ex+3,ey-9,8,5);   g.fillRect(ex+5,ey+3,6,8);
  g.fillStyle='#5a9a5e'; g.fillRect(ex-10,ey-9,4,3); g.fillRect(ex+5,ey+5,3,3);
  // Clouds as scattered irregular patches. Drawing them as full-width bands put
  // long straight white stripes across the disc, which read as lines, not weather.
  g.fillStyle='#dfe8f2';
  [[-13,-11,5,2],[3,-10,4,2],[-14,-4,4,2],[7,-3,5,2],[-5,8,5,2],[-10,12,4,2]
  ].forEach(([ox,oy,w,h])=>g.fillRect(ex+ox,ey+oy,w,h));
  g.fillStyle='#f2f6fb';
  [[-10,-10],[8,3]].forEach(([ox,oy])=>g.fillRect(ex+ox,ey+oy,2,2));
  g.fillStyle='rgba(5,6,12,0.42)';                                    // terminator
  g.beginPath(); g.arc(ex+er-3,ey+3,er,0,Math.PI*2); g.fill();
  /* Aurora on the NIGHT limb - where the sunglasses idea went instead. Same
     instinct, that Earth answers, with no gag in it, and an aurora on the
     dark side of a planet is a real thing rather than a joke about one. The
     bass drives it because the low end is the part you feel, and it is drawn
     inside the disc's clip so it can only ever appear on Earth itself. */
  if(viz){
    let lo=0; for(let i=0;i<9;i++) if(viz.bands[i]>lo) lo=viz.bands[i];
    if(lo>0.05){
      /* At the POLES. The first version ran one arc along the limb centred on
         the equator, which is simply where aurora is not: it forms in ovals
         around the MAGNETIC POLES, so from out here it reads as two short
         arcs near the top and bottom of the disc, on the night side. Two
         arcs, then, and clipped to the terminator as well as to the globe -
         so any part of an oval that swings onto the daylit side is removed
         by construction rather than by my getting the angles right.

         Contiguous, not scattered: an earlier version put seven isolated
         1x2 marks down at low alpha and measured out at 14 pixels, three of
         them bluer than green because the mint blended into the ocean
         beneath. Step the angle finely enough that neighbours touch, floor
         the alpha so green stays green over a blue ground, and shimmer by
         moving the curtain rather than flickering it. */
      g.save();
      g.beginPath(); g.arc(ex+er-3,ey+3,er,0,Math.PI*2); g.clip();   // night only
      /* Out at 13 of the globe's 17, not in at 10: an auroral oval rides high
         toward the pole, and drawn further in it read as a glyph sitting on
         the disc rather than as a ring around its top. The ripple is slow
         enough that less than one cycle crosses the arc - at thirteen cycles
         it zig-zagged instead of hanging. Each arc is cut short wherever it
         crosses into daylight, which is the clip doing it, and the two come
         out different lengths because the terminator is not centred on the
         globe. That asymmetry is correct, not a bug. */
      const span=0.22+lo*0.17;
      g.globalAlpha=Math.min(0.92,0.5+lo*0.42);
      [-1,1].forEach(pole=>{
        const mid=pole*1.0;                         // up is north, y runs down
        for(let a=mid-span;a<=mid+span;a+=0.035){
          const w=Math.sin((a-mid)*5+viz.t*2.2);    // the curtain's own ripple
          const rr=13.0+w*0.9;
          g.fillStyle = w>0.25 ? '#8fffd0' : '#4effa8';
          g.fillRect(Math.round(ex+Math.cos(a)*rr),Math.round(ey+Math.sin(a)*rr),1,1);
        }
      });
      g.globalAlpha=1;
      g.restore();
    }
  }
  g.restore();
  g.strokeStyle='#5f86b8'; g.lineWidth=1;
  g.beginPath(); g.arc(ex,ey,er,0,Math.PI*2); g.stroke();

  // --- lunar surface: layered regolith with lit crater rims and cast shadow
  g.fillStyle='#43434b'; g.fillRect(0,132,320,68);
  g.fillStyle='#4e4e57'; g.fillRect(0,132,320,26);
  g.fillStyle='#39393f'; g.fillRect(0,176,320,24);
  g.fillStyle='#5c5c66';                                              // horizon lip
  for(let x=0;x<320;x+=2){
    const h=132+Math.round(Math.sin(x*0.07)*2.2+Math.sin(x*0.23)*1.4);
    g.fillRect(x,h,2,2);
  }
  [[42,154,14],[124,172,10],[236,160,16],[292,184,9],[168,190,12]].forEach(([x,y,r])=>{
    g.fillStyle='#34343a';                                            // crater floor
    g.beginPath(); g.ellipse(x,y,r,r*0.40,0,0,Math.PI*2); g.fill();
    g.strokeStyle='#6a6a75'; g.lineWidth=1;                           // lit rim, sun left
    g.beginPath(); g.ellipse(x,y,r,r*0.40,0,Math.PI*0.86,Math.PI*1.94); g.stroke();
    g.strokeStyle='#2b2b31';                                          // shadowed rim
    g.beginPath(); g.ellipse(x,y,r,r*0.40,0,Math.PI*1.94,Math.PI*0.86); g.stroke();
  });
  g.fillStyle='#55555e';                                              // scattered rock
  [[88,166],[200,150],[262,196],[20,188],[148,160]].forEach(([x,y])=>g.fillRect(x,y,2,2));

  /* --- the flag ---
     The horizontal rod along the top hem is the whole point of it. There is
     no wind up here, so an Apollo flag is HELD out rather than blown, and a
     flag drawn streaming or drooping on the moon would be the same class of
     mistake as drawing a crescent Earth. The crinkle is from being folded in
     stowage, which is why the photographs look like it is waving.
     Thirteen stripes will not fit in ten pixels of height, so this reads
     five and five. That is a limit of the scale, not a claim about the flag. */
  /* Right of the wheel rather than between the dome and it. The valve keeps
     the centre to itself, the dome anchors the left, and the flag lands
     directly beneath the Earth - which is a pairing worth having on purpose. */
  const flx=282, fly=152, flh=34;
  g.fillStyle='#9aa4ad'; g.fillRect(flx,fly-flh,1,flh);             // the staff
  g.fillRect(flx,fly-flh,17,1);                                     // the top rod
  for(let c=0;c<15;c++){
    const crinkle=Math.round(Math.sin(c*0.85)*0.9);
    for(let r=0;r<10;r++){
      g.fillStyle=(c<6&&r<5) ? '#36407a' : ((r%2) ? '#dfe4ea' : '#b02a37');
      g.fillRect(flx+1+c, fly-flh+1+r+crinkle, 1,1);
    }
  }
  g.fillStyle='#e8ecf4';                                            // as many stars as fit
  [[0,1],[2,1],[4,1],[1,3],[3,3]].forEach(([sx,sy])=>
    g.fillRect(flx+1+sx, fly-flh+1+sy+Math.round(Math.sin(sx*0.85)*0.9), 1,1));
  g.fillStyle='#2b2b31';                                            // its shadow, sun left
  g.fillRect(flx+1,fly,9,1);

  // --- habitat: ribbed dome with a lit window band and an airlock
  const dx=66, dy=133, dr=31;
  g.fillStyle='#243039'; g.beginPath(); g.arc(dx,dy,dr,Math.PI,0); g.fill();
  g.fillStyle='#2c3b46'; g.beginPath(); g.arc(dx,dy,dr-6,Math.PI,0); g.fill();
  g.fillStyle='#b9872f';                                              // warm interior band
  g.save(); g.beginPath(); g.rect(dx-dr,dy-16,dr*2,8); g.clip();
  g.beginPath(); g.arc(dx,dy,dr-9,Math.PI,0); g.fill();
  g.restore();
  g.strokeStyle='#54707f'; g.lineWidth=1;                             // structural ribs
  for(let k=0;k<=4;k++){
    const a=Math.PI+k*(Math.PI/4);
    g.beginPath(); g.moveTo(dx,dy); g.lineTo(dx+Math.cos(a)*dr,dy+Math.sin(a)*dr); g.stroke();
  }
  g.beginPath(); g.arc(dx,dy,dr,Math.PI,0); g.stroke();
  g.beginPath(); g.arc(dx,dy,dr-11,Math.PI,0); g.stroke();
  g.fillStyle='#1b242b'; g.fillRect(dx+dr-6,dy-11,13,11);             // airlock
  g.strokeStyle='#54707f'; g.strokeRect(dx+dr-6,dy-11,13,11);
  g.fillStyle='#39ff6a'; g.fillRect(dx+dr+1,dy-8,2,2);                // status lamp
  g.strokeStyle='#54707f';                                            // mast, centred on the dome
  g.beginPath(); g.moveTo(dx,dy-dr); g.lineTo(dx,dy-dr-9); g.stroke();
  /* The beacon is the looper's indicator. A mast light that flashes you in
     and then shows it is recording is something that antenna would
     plausibly do, and it puts the state where the eye already goes - the
     top of the base - instead of in the bore, where it was one more moving
     object competing with the wave. Four flashes to the bar: a count-in you
     can actually count. Off-beat it dims rather than vanishing, so it reads
     as a lamp blinking and not as a lamp that keeps disappearing. */
  let bcon='#ff5050', bhalo=null;
  if(viz && viz.pos>=0){
    const armed=viz.loopState==='armed', rec=viz.loopState==='rec';
    if(armed||rec){
      /* Four flashes to the bar, and a DOUBLE on the first, so the turn of
         the loop is legible from the art and not only from the panel. */
      const lit = viz.pos<0.25 ? ((viz.pos*8)%1)<0.45 : ((viz.pos*4)%1)<0.35;
      bcon = lit ? (armed?'#39ff6a':'#ff6b6b') : (armed?'#1d6b35':'#5e1f1f');
      if(lit) bhalo = armed?'rgba(57,255,106,0.34)':'rgba(255,107,107,0.34)';
    } else if(viz.loopState==='play' && viz.pos<0.13){
      /* Playing, the beacon goes back to being scenery - except for one
         green double-blink as the loop comes round. That is the thing you
         want to feel while you are watching the line rather than the panel,
         and it is all you want: a beacon that marked every beat forever
         would be a metronome bolted to the skyline. */
      if(((viz.pos*16)%1)<0.5){ bcon='#39ff6a'; bhalo='rgba(57,255,106,0.30)'; }
    }
  }
  if(bhalo){ g.fillStyle=bhalo; g.fillRect(dx-2,dy-dr-13,5,5); }
  g.fillStyle=bcon; g.fillRect(dx-1,dy-dr-12,3,3);                    // beacon
  g.fillStyle='#2b3740'; g.fillRect(dx-dr-3,dy,dr*2+6,4);             // foundation skirt
  // Surface isolation valve \u2014 the hero object. A bare wheel floating on a stem
  // read as an unexplained sculpture, so it now sits on an actual valve body in
  // an actual pipe run, teed off the line that feeds the dome.
  const cx=238, cy=140, R=26;
  const pipeY=cy+32, pr=6;
  // The run crosses the whole frame: a transfer line passing through the site
  // with an isolation valve on it. Stopping it mid-frame left two bare ends
  // that read as a floating bar, and a regolith berm over them looked like a slab.
  g.fillStyle='#3d5468';
  g.fillRect(0,pipeY-pr,320,pr*2);
  g.fillStyle='#4e6a82'; g.fillRect(0,pipeY-pr,320,2);                // lit top of pipe
  /* The looper's running light used to live on this lit edge. It is in the
     fluid now - see the marker in LPE_TITLE_FX - because a step cursor that
     is carried by the flow is the same thing as a tracer, and the line
     already had a flow to carry it. */
  /* ---- THE PROCESS FLUID ----
     Drawn here, between the bare pipe and the flanges/body/wheel, so the
     valve paints over it: the fluid runs INTO the valve and out the far
     side rather than across the front of it.

     The front advances left to right from the supply and HESITATES at the
     valve - it has to get through it, and that pause is the only part of
     this animation that says what the handwheel just did. Past the valve it
     carries on to the right-hand edge of frame.

     Tracers are what make it read as moving once it is full; a flat fill
     just sits there. They drift at the bulk velocity, which in phase five
     becomes the thing the sequencer rides. */
  const bore0=pipeY-pr+2, bore1=pipeY+pr-1;         // inside the wall
  const fill=LPE_SCENE.fill();
  if(fill>0.001 && !LPE_SCENE.hires){            // ?fluid=lo - see LPE_TITLE_FX
    const head=LPE_SCENE.head(fill);
    const t=LPE_SCENE.t();
    for(let x=0;x<320 && x<head;x++){
      /* A little body shading so the bore reads as round and full rather
         than as a painted stripe: darker at the bottom, a sheen on top. */
      g.fillStyle='#143b4e'; g.fillRect(x,bore0,1,bore1-bore0+1);
      g.fillStyle='#1d5a74'; g.fillRect(x,bore0+1,1,3);
      g.fillStyle='#2b7f9d'; g.fillRect(x,bore0,1,1);
    }
    /* The leading edge is brighter - a wetting front, not a cut. */
    if(head<320){
      for(let k=0;k<3;k++){
        const x=Math.round(head)-k;
        if(x<0) continue;
        g.fillStyle=k?'#2b7f9d':'#4ea8c8';
        g.fillRect(x,bore0,1,bore1-bore0+1);
      }
    }
    /* Tracers, from the shared seeded table, displaced by the shared wave -
       so ?fluid=lo shows the same physics at the art's own resolution. */
    const U=LPE_SCENE.flow;
    for(let i=0;i<140;i++){
      const p=LPE_TRACERS[i];
      let x=(p.x0+t*U*p.vf)%320;
      const w=LPE_WAVE.at(x,t,viz);
      x+=w.dx;
      if(x<0||x>head) continue;
      const y=bore0+1+Math.round(p.lane*(bore1-bore0-2));
      g.fillStyle=(w.dens*p.al)>0.5?'#9fe2f4':'#3f9cbb';
      g.fillRect(Math.round(x),y,1,1);
    }
  }
  /* The transverse sine that used to live here is gone: see LPE_WAVE. A
     note is carried by the tracers in the fluid now, not drawn over them. */
  g.fillStyle='#2b3d4c';                                              // flanges either side
  g.fillRect(cx-30,pipeY-pr-3,5,pr*2+6); g.fillRect(cx+25,pipeY-pr-3,5,pr*2+6);
  g.fillStyle='#46606f';                                              // valve body
  g.fillRect(cx-24,pipeY-pr-6,48,pr*2+12);
  g.fillStyle='#55738a'; g.fillRect(cx-24,pipeY-pr-6,48,3);
  g.strokeStyle='#2b3d4c'; g.lineWidth=1; g.strokeRect(cx-24,pipeY-pr-6,48,pr*2+12);
  g.fillStyle='#39414a'; g.fillRect(cx-9,cy+R-2,18,pipeY-pr-6-(cy+R-2)); // bonnet
  g.fillStyle='#5f7f99'; g.fillRect(cx-2,cy+6,4,cy+R-2-(cy+6));          // rising stem
  g.strokeStyle='#8fb6d8'; g.lineWidth=4;                                // hand wheel
  g.beginPath(); g.arc(cx,cy,R,0,Math.PI*2); g.stroke();
  g.lineWidth=3;
  const spin=LPE_SCENE.spin();                                           // it turns
  for(let k=0;k<6;k++){ const a=k*Math.PI/3+spin;
    g.beginPath(); g.moveTo(cx,cy); g.lineTo(cx+Math.cos(a)*R,cy+Math.sin(a)*R); g.stroke(); }
  g.fillStyle='#3a5a74'; g.beginPath(); g.arc(cx,cy,6,0,Math.PI*2); g.fill();
  // title
  g.textAlign='center';
  g.fillStyle='#0d2a16'; g.font='bold 25px monospace';
  g.fillText('LUNAR PROCESS',160,66);
  g.fillStyle='#39ff6a'; g.fillText('LUNAR PROCESS',160,65);
  g.fillStyle='#0d2a16'; g.font='bold 19px monospace';
  g.fillText('ENGINEER',160,88);
  g.fillStyle='#39ff6a'; g.fillText('ENGINEER',160,87);
  /* "Chapter" language is dropped, and the title no longer names one
     level now that a menu sits beneath it. */
  g.fillStyle='#ffb627'; g.font='9px monospace';
  g.fillText('EDUCATIONAL SYSTEMS GROUP',160,104);

}


/* ============================================================
   THE FLUID, AT DEVICE RESOLUTION
   Everything above draws at 320x200 and is upscaled with nearest-neighbour,
   which is right for the hardware: that pipework is manufactured, and
   manufactured things in this idiom are blocky. The fluid is the one thing in
   the scene that was never machined, so it is drawn here instead, on its own
   canvas at the real pixel count, with curves instead of steps.

   `k` is device pixels per unit of the art's own 320-wide space, so every
   number below is in the SAME coordinates as the art and the two cannot drift
   apart. The art's own fill profile is reused rather than restated.

   The one thing this layer has to earn back is OCCLUSION. Inside the art the
   fluid is painted before the flanges and the valve body, so the valve covers
   it and the line runs into the valve rather than across its face. Sitting on
   top, this layer would lose that - so it clips to the two spans of bore the
   valve assembly does not cover (it occupies 208 to 267 inclusive).
   ============================================================ */
function LPE_TITLE_FX(g, k, viz){
  g.clearRect(0,0,320*k,200*k);
  if(!LPE_SCENE.hires) return;
  const fill=LPE_SCENE.fill();
  if(fill<=0.001) return;
  const cx=238, cy=140, pipeY=cy+32, pr=6;
  const top=pipeY-pr+2, bot=pipeY+pr-1;          // the same bore as the art
  const head=Math.min(320,LPE_SCENE.head(fill)), t=LPE_SCENE.t();
  const TAU=Math.PI*2;

  /* The clip is the WHOLE pipe, not the resting bore. It used to be the
     latter, which silently ate the swell: the crest is drawn above the
     resting waterline by design, and a clip set to the waterline removed
     exactly the thing the breathing was for. 166..178 is the drawn pipe, so
     the fluid can rise into the lit crown and still never escape the metal. */
  /* Wide enough for the SNARE's bulge, not just the music's. At pr+4 the
     crest of a full hit landed exactly on the clip and came back flat-topped,
     which reads as a drawing error rather than as an impact. */
  const pTop=pipeY-pr-6, pBot=pipeY+pr+6;
  g.save();
  g.beginPath();
  g.rect(0,pTop*k,208*k,(pBot-pTop)*k);
  g.rect(267*k,pTop*k,(320-267)*k,(pBot-pTop)*k);
  g.clip();

  /* ---- THE BODY, BREATHING ----
     The wave gets a SHAPE back here. Banding is more correct than the sine
     it replaced and more interesting once you know what you are looking at,
     but it reads as texture: you have to look at it. A sinuous line
     travelling down the bore read from across the room. More honest is not a
     defence against less legible, so the silhouette now carries the same
     pressure field the banding does.

     It swells OUTWARD ONLY, into the pipe's own wall thickness, and never
     pinches below its resting line - a full line stays full, and fluid
     visibly leaving the wall would be a worse lie than the sine ever was.
     At rest the swell is zero and the body is exactly what it was.

     So the two channels divide the work rather than duplicating it:
     compression shows as the SWELL, rarefaction as the DARKENING further
     down. Neither is saying what the other already said. */
  /* SYMMETRIC. The first version swelled upward only, because the resting
     fluid already reached the bottom of the bore and there was no headroom
     below - and a wave on one edge only reads as a FREE SURFACE, which says
     there is air in the line. That is a worse thing to tell someone than the
     transverse sine this replaced. The bore dilates instead, both ways, with
     the pipe's own wall carried along with it below, which is also the honest
     picture: a pressure wave in a full elastic line is radial.

     And it is pinned at the supports. A pipe cannot flex where it is clamped,
     so the swell goes to zero at each one - which is both correct and the
     reason the bulge never collides with the support blocks. */
  /* The hit gets MORE headroom than the music does. 1.6px is what a note is
     allowed, and a sustained one sits at that ceiling - so a snare fed the
     same allowance cannot move the edge at all, which is exactly how it ended
     up reading as a shrug. An impact is permitted to push the line further
     than anything you can hold down. */
  const SUP=[40,110,300], SW=2.4;
  const SWMAX=1.6+(viz&&viz.chat>0.02 ? viz.chat*viz.chat*1.1 : 0);
  const nodeF=x=>{ let f=1;
    for(let s=0;s<SUP.length;s++){ const dd=Math.abs(x-SUP[s])/9; if(dd<f) f=dd; }
    return f>1?1:f; };
  const cols=Math.ceil(head/2)+1, sw=new Float32Array(cols);
  if(viz) for(let i=0;i<cols;i++){
    const x=i*2, d=LPE_WAVE.at(x,t,viz).dens-1;
    sw[i]= d>0 ? Math.min(SWMAX,Math.min(1.2,d)*SW)*nodeF(x) : 0;
  }
  /* Hue moved off the pipe's 208 and down to ~180, and the body lifted well
     clear of the metal's 41-51% value. It was not short of saturation - it
     was the same blue at the same brightness as its own container, which is
     exactly how a thing disappears. */
  const grd=g.createLinearGradient(0,(top-SWMAX)*k,0,(bot+1.6)*k);
  grd.addColorStop(0,   '#a6f6ef');
  grd.addColorStop(0.20,'#4fd6d2');
  grd.addColorStop(0.52,'#22a3ab');
  grd.addColorStop(1,   '#146a78');
  g.beginPath();
  g.moveTo(0,(top-sw[0])*k);
  for(let i=1;i<cols;i++) g.lineTo(Math.min(head,i*2)*k,(top-sw[i])*k);
  for(let i=cols-1;i>=0;i--) g.lineTo(Math.min(head,i*2)*k,(bot+1+sw[i])*k);
  g.closePath();
  g.fillStyle=grd; g.fill();
  /* The metal goes with it. Without this the fluid would appear to swell out
     of the pipe and onto the regolith; with it, the pipe is what is straining
     and the fluid is simply still full. */
  g.lineWidth=1.1*k;
  g.strokeStyle='#4e6a82';                          // the lit crown, displaced
  g.beginPath(); g.moveTo(0,(top-sw[0]-0.55)*k);
  for(let i=1;i<cols;i++) g.lineTo(Math.min(head,i*2)*k,(top-sw[i]-0.55)*k);
  g.stroke();
  g.strokeStyle='#2b3d4c';                          // and its underside
  g.beginPath(); g.moveTo(0,(bot+1.55+sw[0])*k);
  for(let i=1;i<cols;i++) g.lineTo(Math.min(head,i*2)*k,(bot+1.55+sw[i])*k);
  g.stroke();

  /* The sheen rides the top edge, so the crest of a swell is also its
     brightest line - which is what makes the shape read as a wave rather
     than as a lumpy edge. */
  g.lineWidth=0.55*k; g.strokeStyle='rgba(206,255,250,0.55)';
  g.beginPath(); g.moveTo(0,(top-sw[0]+0.35)*k);
  for(let i=1;i<cols;i++) g.lineTo(Math.min(head,i*2)*k,(top-sw[i]+0.35)*k);
  g.stroke();

  /* The wetting front. A liquid advancing into a dry bore does not end in a
     straight cut - it wets the wall ahead of the centre and trails behind,
     so the front is a meniscus with a bright rim and a short soft tail. */
  if(head<320){
    const mid=(top+bot+1)/2, halfH=(bot+1-top)/2;
    g.beginPath();
    g.moveTo(head*k,top*k);
    g.quadraticCurveTo((head+2.4)*k,mid*k,head*k,(bot+1)*k);
    g.lineTo((head-3)*k,(bot+1)*k);
    g.lineTo((head-3)*k,top*k);
    g.closePath();
    const fg2=g.createLinearGradient((head-3)*k,0,(head+2.4)*k,0);
    fg2.addColorStop(0,'rgba(53,147,178,0)');
    fg2.addColorStop(0.55,'rgba(110,200,226,0.75)');
    fg2.addColorStop(1,'rgba(190,243,255,0.95)');
    g.fillStyle=fg2; g.fill();
    void halfH;
  }

  /* Tracers. Soft sub-pixel dots at a spread of velocities - this is what
     makes a full line read as RUNNING rather than as a painted stripe, and in
     the phase after next it is what the sequencer rides. */
  const chat=viz?viz.chat:0, U=LPE_SCENE.flow;
  for(let i=0;i<LPE_TRACERS.length;i++){
    const p=LPE_TRACERS[i];
    let x=(p.x0+t*U*p.vf)%320;
    const w=LPE_WAVE.at(x,t,viz);
    x+=w.dx;                                  // displaced ALONG the pipe
    let y=top+0.6+p.lane*(bot-top-0.4);
    /* A snare is the bore going turbulent for a moment - the particles stop
       travelling in lanes. Decorrelated per tracer and moving in time, so it
       boils rather than shivers in place. */
    if(chat>0.02){
      const j=chat*chat*2.8;                  // squared: it hits, then lets go
      x+=Math.sin(i*12.9898+t*41)*j;
      y+=Math.sin(i*78.233 +t*37)*j*0.45;
    }
    if(x<0||x>head||y<top||y>bot+1) continue;
    const dn=w.dens<0.25?0.25:w.dens>2.2?2.2:w.dens;
    const al=p.al*(0.35+dn*0.85);
    g.fillStyle='rgba(214,255,250,'+(al>0.92?0.92:al).toFixed(2)+')';
    g.beginPath(); g.arc(x*k,y*k,p.r*k*(0.78+dn*0.26),0,TAU); g.fill();
  }
  /* ---- CAVITATION (key 3) ----
     Downstream only. Cavitation is what happens after the restriction, where
     the pressure has dropped and the liquid flashes to vapour - putting
     bubbles on the upstream side would be drawing the one thing about this
     phenomenon that every valve course spends a chapter on, backwards. They
     collapse as the pressure recovers along the run, so the field thins out
     towards the right-hand edge rather than filling it. */
  if(viz && viz.cav){
    for(let i=0;i<70;i++){
      const q=LPE_TRACERS[i*5];
      const age=((t*1.7+q.x0/320)%1);
      const x=268+((q.x0/320)*52+age*34)%52;
      if(x>318) continue;
      const y=bot-0.5-age*(bot-top-1.5)-q.lane*1.2;
      const r=(0.22+q.r*0.7)*(1-age*0.45);
      const a=(0.30+q.al*0.5)*(1-age*0.8);
      if(a<=0.02) continue;
      g.fillStyle='rgba(222,250,255,'+a.toFixed(2)+')';
      g.beginPath(); g.arc(x*k,y*k,r*k,0,TAU); g.fill();
    }
  }

  /* The sequencer's dye slug used to ride the flow here. It is on the
     habitat's beacon now - a mast light that flashes the count-in and the
     record state is a thing that antenna would plausibly do, where a marker
     in the pipe was one more object competing with the wave for the same
     twelve pixels of bore. */
  /* RAREFACTION only. This used to brighten on compression as well, and it
     had to: 420 particles scattered at random carry a Poisson noise floor of
     their own, and the banding was measured drowning in it. The swelling
     silhouette is a far stronger carrier of exactly that half of the signal,
     so keeping both would be redundancy dressed as richness. What the
     silhouette CANNOT show is the other half - it never pinches - so the
     darkening stays and now has the rarefaction to itself. */
  if(viz&&(viz.amp>0.015||viz.surges.length)){
    for(let x=0;x<head;x+=2){
      const d=LPE_WAVE.at(x,t,viz).dens-1;
      if(d>=-0.02) continue;
      g.fillStyle='rgba(5,22,32,'+Math.min(0.30,-d*0.50).toFixed(3)+')';
      g.fillRect(x*k,(top+0.6)*k,2*k,(bot-top)*k);
    }
  }

  /* ---- THE SNARE LANDING ----
     Its own layer, deliberately NOT routed through the density the note is
     already using. The swell is capped and the tracer brightness is clamped,
     and a sustained note sits at BOTH ceilings - so an impact fed through the
     same channel arrives with nowhere left to go. Measured that way it lifted
     the line 23% and moved the edge a quarter of a pixel, which is not a hit,
     it is a shrug. On top of everything, it cannot be swallowed by whatever
     happens to be playing underneath it.
     Squared, so it lands hard and lets go; and the ripple is fixed in x
     because what is ringing is the span, and a span rings in place. */
  if(viz && viz.chat>0.02){
    const k2=viz.chat*viz.chat;
    for(let x=0;x<head;x+=2){
      const ring=0.5+0.5*Math.sin(x*0.55);
      g.fillStyle='rgba(236,255,255,'+(k2*(0.20+ring*0.45)).toFixed(3)+')';
      g.fillRect(x*k,(top-1)*k,2*k,(bot-top+3)*k);
    }
  }
  g.restore();
}
