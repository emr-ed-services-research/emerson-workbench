/* ============================================================
   MUSIC + THE JAM INSTRUMENT
   Both lifted from level one's title screen so the tune and the pad are
   the ones already approved. The pad is an easter egg: it is reached by
   clicking the habitat's status lamp on the title, not shown outright.
   ============================================================ */
window.LPE_JAM=(function(){
'use strict';
const A=LPE.audio;
const JAM={armed:false, host:null};

/* ============================================================
   THE BUS, AND WHAT THE TITLE ART READS OFF IT
   Every jam voice used to connect straight to ctx.destination, which left
   nothing to measure: the art could only ever have guessed at the envelope.
   One unity gain into one analyser into the destination gives it a real one
   for the price of a single node, and unity means none of the voice levels
   measured in the comments below move.

   The BACKING TRACK deliberately stays OFF this bus - musNote() keeps its
   own MUS.gain straight to the destination. The brief is that the line
   answers what you PLAY, and a bus that also heard the backing loop would
   leave the pipe permanently moving, so nothing would read as a response.
   ============================================================ */
const BUS={g:null,an:null,wave:null,spec:null};
function jamOut(){
  if(!BUS.g){
    BUS.g=A.ctx.createGain(); BUS.g.gain.value=1;
    BUS.an=A.ctx.createAnalyser();
    BUS.an.fftSize=256; BUS.an.smoothingTimeConstant=0.55;
    BUS.wave=new Uint8Array(BUS.an.fftSize);
    BUS.spec=new Uint8Array(BUS.an.frequencyBinCount);
    buildLadder();
    BUS.g.connect(MOD.l1); MOD.comp.connect(BUS.an);
    BUS.an.connect(A.ctx.destination);
  }
  return BUS.g;
}

/* ============================================================
   THE MODULATORS - keys 2 and 3
   Not two more notes. These are held like a pedal and reshape whatever is
   already sounding, which is what a modulator is.

   The filter is TWO cascaded lowpasses, not one. A single biquad is 12dB per
   octave and sounds like a tone control; the Moog ladder everybody is
   actually thinking of is 24, and two in series is how you get there. At the
   resonance used here the peak adds a lot of level, so a compensating gain
   comes down as Q goes up - without it, holding 2 clips the bus.

   Both run a quiet noise excitation through the ladder while held, so they
   make a sound on their own rather than only colouring something else. At
   high Q a filter fed noise sings at its own cutoff, which is the whistle.

   And both do something real to the line, because that is the whole point of
   this screen: 2 CHOKES the valve, which sends more of the wave back up the
   pipe and starves what gets past it; 3 is the stepped grit of CAVITATION,
   which is a downstream phenomenon and shows up as bubbles there.
   ============================================================ */
const STEP=0.380;                               // one sixteenth, same as the loop
const MOD={l1:null,l2:null,comp:null,lfo:null,lfoG:null,
           exc:null,excG:null,seqTimer:null,seqI:0,seqHz:0,seqV:null,seqLast:-1,
           t0:0, lad:null, seq:null, walk:0, n:{ladder:0,grit:0}};

/* ---- THE ROLL ----
   Both of these were one-offs: every press did the identical thing, so you
   heard each once and had heard it. Randomising a synth's PARAMETERS is the
   obvious fix and the wrong one - most of parameter space sounds bad, and
   you end up spending the gesture re-rolling until something is merely not
   awful. These are hand-picked characters instead, so every roll is one of
   six things already judged worth having, and pressing repeatedly becomes a
   gesture rather than a shrug.

   The name goes on the cap, because a roll you cannot recognise is a roll
   you cannot chase: hit one you like and you can see what it was.

   The depth of each still has to stay under its base cutoff - the LFO is
   summed into the cutoff, and a deeper one drives the filter through zero
   and stops it passing anything. That is checked below, not assumed. */
const LADDERS=[
  {n:'SLO',  cut:340,  q:11, comp:0.25, glide:1.40, hz:1/(STEP*2), dep:260},
  {n:'SNAP', cut:260,  q:16, comp:0.18, glide:0.25, hz:1/(STEP*2), dep:120},
  {n:'OPEN', cut:300,  q:12, comp:0.22, glide:1.30, hz:1/(STEP*2), dep:200, up:6000},
  {n:'GATE', cut:700,  q:9,  comp:0.30, glide:0.18, hz:1/STEP,     dep:620},
  {n:'WIDE', cut:1200, q:7,  comp:0.35, glide:1.00, hz:1/(STEP*8), dep:900},
  {n:'BARK', cut:450,  q:14, comp:0.20, glide:0.90, hz:1/(STEP*3), dep:340},
];
LADDERS.forEach(L=>{ if(L.dep>=L.cut) throw new Error('ladder '+L.n+' depth >= cutoff'); });
/* Patterns, not sounds. What makes an arpeggiator musical is the SHAPE it
   walks and whether it leaves gaps - a run of notes with no rhythm in it is
   a scale. */
const SEQS=[
  {n:'UP',   f:(i,n)=>({k:i%n,o:0})},
  {n:'DOWN', f:(i,n)=>({k:n-1-(i%n),o:0})},
  {n:'UPDN', f:(i,n)=>{ const p=n>1?2*n-2:1, j=i%p; return {k:j<n?j:p-j,o:0}; }},
  {n:'OCT',  f:(i,n)=>({k:Math.floor(i/2)%n,o:i%2})},
  {n:'WALK', f:(i,n)=>{ MOD.walk=Math.max(0,Math.min(n-1,
                MOD.walk+(Math.random()<0.5?-1:1))); return {k:MOD.walk,o:0}; }},
  {n:'REST', f:(i,n)=>(i%4===3?null:{k:i%n,o:0})},
];
const roll=a=>a[Math.floor(Math.random()*a.length)];
function setCap(k,txt){
  const el=capOf(k); if(!el) return;
  const i=el.querySelector('i'); if(i) i.textContent=txt;
}
function buildLadder(){
  const c=A.ctx;
  MOD.l1=c.createBiquadFilter(); MOD.l1.type='lowpass';
  MOD.l2=c.createBiquadFilter(); MOD.l2.type='lowpass';
  MOD.l1.frequency.value=18000; MOD.l2.frequency.value=18000;
  MOD.l1.Q.value=0.7;           MOD.l2.Q.value=0.7;
  MOD.comp=c.createGain(); MOD.comp.gain.value=1;
  MOD.l1.connect(MOD.l2); MOD.l2.connect(MOD.comp);
  MOD.lfoG=c.createGain(); MOD.lfoG.gain.value=0;
  MOD.lfoG.connect(MOD.l1.frequency); MOD.lfoG.connect(MOD.l2.frequency);
}
/* The next sixteenth, on the loop's own grid. An oscillator started at a
   given time starts at phase zero, so building the LFO per engagement and
   starting it HERE is what phase-locks the wobble to the beat. The first
   version ran one free oscillator and merely matched the TEMPO, which lands
   every wobble at a different offset from the downbeat - in time, and still
   wrong under the hand. */
function nextStep(){
  const since=A.ctx.currentTime-LOOP.origin;
  return LOOP.origin+Math.ceil(since/STEP)*STEP;
}
function excite(on){
  const c=A.ctx,t=c.currentTime;
  if(on){
    if(MOD.exc) return;
    const n=c.createBufferSource(); n.buffer=A.noise; n.loop=true;
    MOD.excG=c.createGain();
    MOD.excG.gain.setValueAtTime(0,t);
    MOD.excG.gain.linearRampToValueAtTime(0.050,t+0.05);
    n.connect(MOD.excG); MOD.excG.connect(MOD.l1);
    n.start(); MOD.exc=n;
  } else if(MOD.exc){
    const n=MOD.exc, gn=MOD.excG; MOD.exc=null; MOD.excG=null;
    gn.gain.cancelScheduledValues(t);
    gn.gain.setValueAtTime(gn.gain.value,t);
    gn.gain.linearRampToValueAtTime(0,t+0.10);
    try{ n.stop(t+0.14); }catch(_){}
  }
}
function setCut(f,q,comp,glide){
  const c=A.ctx,t=c.currentTime;
  [MOD.l1,MOD.l2].forEach(l=>{
    l.frequency.cancelScheduledValues(t);
    l.frequency.setValueAtTime(Math.max(40,l.frequency.value),t);
    l.frequency.exponentialRampToValueAtTime(Math.max(40,f),t+glide);
    l.Q.setTargetAtTime(q,t,0.05);
  });
  MOD.comp.gain.setTargetAtTime(comp,t,0.05);
}
/* One step of the sequencer. It arpeggiates what you are HOLDING, so it is
   an instrument rather than a pattern; with nothing held it walks the pad's
   own A-minor triad, which is the chord the whole loop sits on. */
const SEQ_IDLE=[220,261.63,329.63,440,523.25,659.25];
/* POLLED against the loop's own clock, not fired by an interval. A
   setInterval at the step length drifts against the audio context, so an
   arpeggio started in time slides out of it - the longer you hold, the
   worse. This asks which sixteenth we are actually in and plays once per
   change, which is the same shape loopTick already uses and cannot drift. */
function seqTick(){
  if(!A.ready||!A.on) return;
  const pos=((A.ctx.currentTime-LOOP.origin)%CYCLE_SEC+CYCLE_SEC)%CYCLE_SEC;
  const step=Math.floor(pos/STEP);
  if(step===MOD.seqLast) return;
  MOD.seqLast=step;
  const held=[];
  Object.keys(voices).forEach(k=>{ if(PAD[k]&&PAD[k].f) held.push(PAD[k].f); });
  if(TROMB_LIVE.sounding) held.push(TROMB_LIVE.pitch);
  const notes=held.length?held.sort((a,b)=>a-b):SEQ_IDLE;
  const pat=(MOD.seq||SEQS[0]).f(MOD.seqI++,notes.length);
  if(MOD.seqV){ releaseVoice(MOD.seqV); MOD.seqV=null; }
  if(!pat){ MOD.seqHz=0; return; }             // a rest is part of the pattern
  const f=notes[pat.k]*(pat.o?2:1);
  MOD.seqV=startLead(f);
  MOD.seqHz=f;
}
/* How far shut the valve is, 0..1. The art reads this, and past about 60% it
   is what makes the line cavitate - which is where cavitation belongs: you
   get it by THROTTLING a valve, not by playing a burble through one. */
function chokeAmount(){
  if(!MOD.n.ladder||!A.ready) return 0;
  const g=(MOD.lad&&MOD.lad.glide)||1.4;
  let u=(A.ctx.currentTime-MOD.t0)/g; u=u<0?0:u>1?1:u;
  return (MOD.lad&&MOD.lad.up) ? 1-u : u;      // OPEN opens the valve
}
function modOn(kind){
  if(!A.ready||!A.on||!MOD.l1) return;
  if(++MOD.n[kind]>1) return;                   // already held, by key or by loop
  const c=A.ctx, now=c.currentTime;
  if(kind==='ladder'){
    /* Base 900 with a depth of 600 sweeps 300-1500Hz. The depth MUST stay
       under the base: the LFO is summed into the cutoff, so a depth above it
       drives the filter frequency through zero for part of every cycle, and
       a biquad asked for a negative cutoff stops passing anything. The first
       version was 430 base with 900 depth, and holding 2 silenced the jam. */
    /* 0.25, measured not guessed. At Q=11 the resonant peak put the bus
       +9.8dB over its unmodulated level - holding 2 swamped everything, the
       same way the bass once did. This lands it about +3dB, which is a lift
       you hear as drama rather than as a fault. */
    /* A SWELL, not a setting. What makes a Moog musical is that you RIDE the
       cutoff; a key gives you one value and its absence, which leaves exactly
       one gesture - stabbing it in rhythm. So the filter now closes
       PROGRESSIVELY for as long as it is held, and opens again from wherever
       it got to. How long you hold it is the amount. */
    const L=MOD.lad=roll(LADDERS); setCap('2',L.n);
    excite(true);
    MOD.t0=now;
    if(L.up){
      /* OPEN runs the other way: shut to begin with, opening for as long as
         you hold it. Snap down first, then climb. */
      setCut(L.cut,L.q,L.comp,0.05);
      setTimeout(()=>{ if(MOD.n.ladder) setCut(L.up,L.q,L.comp,L.glide); },70);
    } else setCut(L.cut,L.q,L.comp,L.glide);
    MOD.lfo=c.createOscillator(); MOD.lfo.type='triangle';
    MOD.lfo.frequency.value=L.hz;
    MOD.lfo.connect(MOD.lfoG);
    MOD.lfo.start(nextStep());                  // ...landing on the beat
    MOD.lfoG.gain.cancelScheduledValues(now);
    MOD.lfoG.gain.setValueAtTime(0,now);
    MOD.lfoG.gain.linearRampToValueAtTime(L.dep,now+L.glide);
  } else {
    /* The SEQUENCER. Sample-and-hold was the other obvious Moog thing to
       reach for, and it was the wrong one: unpitched, so it could never join
       the melody, and the line reads PITCH - so it was mute in the picture as
       well as in the music. This steps the held notes a sixteenth at a time,
       which is just as much Moog land and is played rather than applied. */
    MOD.seq=roll(SEQS); setCap('3',MOD.seq.n);
    MOD.seqI=0; MOD.seqLast=-1; MOD.walk=0; seqTick();
    MOD.seqTimer=setInterval(seqTick,40);
  }
}
function modOff(kind){
  if(!MOD.l1) return;
  if(MOD.n[kind]===0) return;
  if(--MOD.n[kind]>0) return;
  const now=A.ctx.currentTime;
  if(kind==='grit'){
    clearInterval(MOD.seqTimer); MOD.seqTimer=null;
    if(MOD.seqV){ releaseVoice(MOD.seqV); MOD.seqV=null; }
    MOD.seqHz=0;
  } else {
    MOD.lfoG.gain.cancelScheduledValues(now);
    MOD.lfoG.gain.setValueAtTime(MOD.lfoG.gain.value,now);
    MOD.lfoG.gain.linearRampToValueAtTime(0,now+0.18);
    if(MOD.lfo){ try{ MOD.lfo.stop(now+0.25); }catch(_){} MOD.lfo=null; }
    setCut(18000,0.7,1,0.45); excite(false);
  }
}
/* Percussion is a transient, so the envelope has already decayed by the time
   the art next draws. Both drums therefore ALSO leave a mark: a kick is a
   surge that walks the length of the line, a snare is a burst of chatter. */
const VIZ={surge:[], chat:-9};
/* 40 bands spread logarithmically over 60Hz-5kHz rather than the analyser's
   own linear bins: linear puts every note this pad can play inside the first
   two bins of 128, so a reading taken off the low end would be one bin wide.
   The aurora is what consumes these - it wants the BASS specifically, not the
   overall level, so it reads the bottom nine bands. */
const BANDS=40, bands=new Float32Array(BANDS);
function readBands(){
  const ny=A.ctx.sampleRate/2, n=BUS.spec.length;
  for(let i=0;i<BANDS;i++){
    const f0=60*Math.pow(5000/60,i/BANDS), f1=60*Math.pow(5000/60,(i+1)/BANDS);
    let a=Math.max(1,Math.round(f0/ny*n)), z=Math.min(n-1,Math.round(f1/ny*n));
    if(z<a) z=a;
    let m=0; for(let k=a;k<=z;k++) if(BUS.spec[k]>m) m=BUS.spec[k];
    bands[i]=m/255;
  }
}
/* The panel is an instrument, and it is wired to the same line the fluid is -
   so it blooms off the signal that drives the wave, in the state colour the
   dye marker is already using. The glow idiom is the vault's own: the same
   box-shadow bloom .alert-box and the title text carry.

   Quantised to thirteen steps before it is written. The value changes every
   frame and a style write every frame is a layout recalculation every frame,
   for a difference nobody can see. */
let glowKey='', stepKey='';
function padGlow(v){
  if(!JAM.host) return;
  /* The sixteen steps, lit one at a time. Written only when the step
     actually changes - sixteen className writes every frame is a layout
     recalculation every frame for something that moves six times a second. */
  const steps=JAM.host.querySelector('#steps');
  if(steps){
    const st=(v&&v.step>=0)?v.step:-1;
    /* Keyed on the STATE as well as the step. Keyed on the step alone, a
       transition part way through one - armed to recording, say - did not
       repaint until the next sixteenth, so the strip wore the wrong colour
       for up to 380ms after the thing it is there to report. */
    const k=st+'|'+((v&&v.loopState)||'');
    if(k!==stepKey){
      stepKey=k;
      steps.className=(v&&v.step>=0)?v.loopState:'';
      const kids=steps.children;
      for(let i=0;i<kids.length;i++)
        kids[i].className='st'+(i%4===0?' bar':'')+(i===st?' on':'');
    }
  }
  const pad=JAM.host.querySelector('#pad'); if(!pad) return;
  const col = !v                      ? '54,224,255'
            : v.loopState==='rec'     ? '255,80,80'
            : v.loopState==='armed'   ? '255,182,39'
            : v.loopState==='play'    ? '77,255,154'
            :                           '54,224,255';
  const q=v?Math.round(Math.min(1,v.amp*3.4)*12):0;
  const key=q+'|'+col;
  if(key===glowKey) return;
  glowKey=key;
  const a=q/12;
  pad.style.boxShadow='0 0 '+(8+a*30).toFixed(0)+'px rgba('+col+','+(0.07+a*0.33).toFixed(2)+')';
  pad.style.borderColor='rgba('+col+','+(0.30+a*0.55).toFixed(2)+')';
}

/* Null unless the instrument is armed, which is what keeps the still title
   exactly the still title for anyone who never finds the lamp. */
function vizState(){
  if(!JAM.armed||!A.ready||!BUS.an) return null;
  const now=A.ctx.currentTime;
  BUS.an.getByteTimeDomainData(BUS.wave);
  let s=0;
  for(let i=0;i<BUS.wave.length;i++){ const v=(BUS.wave[i]-128)/128; s+=v*v; }
  const amp=Math.min(1,Math.sqrt(s/BUS.wave.length)*7.5);
  BUS.an.getByteFrequencyData(BUS.spec); readBands();
  /* Wavelength comes from the SLIDE, not from the key that was pressed.
     TROMB.pitch reads the oscillator mid-glide, so the wave in the pipe
     stretches through a slide exactly as the note does - which is the whole
     reason the instrument is a trombone and not an organ. */
  let hz=0;
  if(TROMB_LIVE.sounding) hz=TROMB_LIVE.pitch;
  else if(TROMB_LOOP.sounding) hz=TROMB_LOOP.pitch;
  if(MOD.seqHz) hz=MOD.seqHz;                  // the sequencer is the melody
  if(!hz) Object.keys(voices).concat(Object.keys(LOOP.voices)).forEach(k=>{
    const h=PAD[k]; if(h&&h.t==='lead'&&h.f>hz) hz=h.f; });
  VIZ.surge=VIZ.surge.filter(t0=>now-t0<1.6);
  /* The looper's position, for the running light on the line. Reported only
     while the looper is actually engaged: the backing track plays the whole
     time the title is up, and a marker that ran with THAT would put permanent
     motion on a screen whose stillness is the point. */
  let pos=-1, step=-1;
  if(LOOP.state==='armed'||LOOP.state==='rec'||LOOP.state==='play'){
    /* CONTINUOUS, not just the step index: the marker is carried by the
       fluid now, and fluid does not teleport between sixteenths. */
    pos=(((now-LOOP.origin)%CYCLE_SEC+CYCLE_SEC)%CYCLE_SEC)/CYCLE_SEC;
    step=Math.floor(pos*16);
  }
  return {t:now, amp:amp, hz:hz, bands:bands,
          /* 0.30, not 0.22. A snare should be short, but the old window
             was gone before the eye had finished arriving at it. */
          chat:Math.max(0,1-(now-VIZ.chat)/0.30),
          surges:VIZ.surge.map(t0=>(now-t0)/1.6),
          pos:pos, step:step, loopState:LOOP.state,
          /* What the line is being made to do. The art reads these, not the
             audio: 2 chokes the valve, 3 cavitates it. */
          choke:chokeAmount(), cav:chokeAmount()>0.6};
}
const PAD_HTML="<div id=\"pad\">\r <span class=\"tag\">JAM</span>\r <div class=\"grp\"><span class=\"tag\">LEAD</span>\r <span class=\"kc\" data-k=\"7\">7<i>A</i></span><span class=\"kc\" data-k=\"8\">8<i>C</i></span><span class=\"kc\" data-k=\"9\">9<i>E</i></span></div>\r <span class=\"sep\">|</span>\r <div class=\"grp\"><span class=\"tag\">BASS</span>\r <span class=\"kc\" data-k=\"6\">6<i>C</i></span><span class=\"kc\" data-k=\"5\">5<i>A</i></span><span class=\"kc\" data-k=\"4\">4<i>G</i></span><span class=\"kc\" data-k=\"1\">1<i>F</i></span></div>\r <span class=\"sep\">|</span>\r <div class=\"grp\"><span class=\"tag\">KICK</span><span class=\"kc\" data-k=\"0\">0</span></div>\r <div class=\"grp\"><span class=\"tag\">SNARE</span><span class=\"kc\" data-k=\"dot\">.</span></div>\r <span class=\"sep\">|</span>\r <div class=\"grp\"><span class=\"tag\">MOD</span>\r <span class=\"kc\" data-k=\"2\">2<i>LADDER</i></span><span class=\"kc\" data-k=\"3\">3<i>SEQ</i></span></div>\r <span class=\"sep\">|</span>\r <div class=\"grp\"><span class=\"tag\">LOOP</span>\r <span class=\"kc\" data-k=\"rec\">+<i>REC</i></span><span class=\"kc\" data-k=\"clr\">&minus;<i>CLR</i></span></div>";

const BASS=[110,0,0,0, 87.31,0,0,0, 130.81,0,0,0, 98.00,0,0,0];
const ARP =[220,261.63,329.63,261.63, 174.61,220,261.63,220,
            261.63,329.63,392.00,329.63, 196.00,246.94,293.66,246.94];
const MUS={timer:null,step:0,gain:null};

function musNote(freq,dur,vol,type){
  if(!A.ready||!A.on||!freq) return;
  const c=A.ctx,o=c.createOscillator(),g=c.createGain();
  o.type=type; o.frequency.value=freq;
  g.gain.setValueAtTime(0.0001,c.currentTime);
  g.gain.exponentialRampToValueAtTime(vol,c.currentTime+0.02);
  g.gain.exponentialRampToValueAtTime(0.0001,c.currentTime+dur);
  o.connect(g); g.connect(MUS.gain||A.ctx.destination); o.start(); o.stop(c.currentTime+dur+0.03);
}
function startMusic(){
  if(!A.ready||MUS.timer) return;
  MUS.gain=A.ctx.createGain(); MUS.gain.gain.value=0.5; MUS.gain.connect(A.ctx.destination);
  MUS.step=0;
  MUS.timer=setInterval(()=>{
    const s=MUS.step%16;
    if(s===0) loopBoundary();      // the music owns the grid the looper rides on
    musNote(BASS[s],0.85,0.10,'triangle');
    musNote(ARP[s],0.42,0.045,'square');
    MUS.step++;
  },380);
  LOOP.origin=A.ctx.currentTime;
  if(!LOOP.timer) LOOP.timer=setInterval(loopTick,15);
}
function stopMusic(){
  if(!MUS.timer) return;
  clearInterval(MUS.timer); MUS.timer=null;
  if(LOOP.timer){ clearInterval(LOOP.timer); LOOP.timer=null; }
  loopReleaseAll();
  if(MUS.gain){ const c=A.ctx; MUS.gain.gain.setTargetAtTime(0,c.currentTime,0.35); }
}

/* ============================================================
   PLAYABLE NUMPAD INSTRUMENT
   The loop stays simple on purpose so there is room to play over it.
   Everything here is pitched to sit inside A minor (Am F C G), so any
   combination lands in key \u2014 the lead notes are the tonic triad up high,
   which stay consonant across all four chords of the loop.
   ============================================================ */
/* Percussion is one-shot; lead and bass are held voices that sustain until
   the key comes up. Attacks are short LINEAR ramps from true zero \u2014 the old
   exponential ramps started at 0.0001 and spend most of their rise inaudibly
   quiet, which is what made the instrument feel laggy to play. */
/* 808-style drums, synthesised rather than sampled.
   The perceived-lateness fix is the CLICK: an onset is located by its high
   frequency content, and a pure sine sweeping down from 150Hz has none, so the
   ear registers it late no matter how fast the gain envelope is. A couple of
   milliseconds of high-passed noise on top puts the transient where the key
   press was. Both voices attack in ~1ms from true zero. */
function kick(){
  if(!A.ready||!A.on) return;
  const c=A.ctx,t=c.currentTime;
  // body: fast pitch drop into a long sine tail
  const o=c.createOscillator(), g=c.createGain();
  o.type='sine';
  o.frequency.setValueAtTime(132,t);
  o.frequency.exponentialRampToValueAtTime(46,t+0.045);
  g.gain.setValueAtTime(0,t);
  g.gain.linearRampToValueAtTime(0.50,t+0.0015);
  g.gain.exponentialRampToValueAtTime(0.0001,t+0.78);
  o.connect(g); g.connect(jamOut()); o.start(t); o.stop(t+0.82);
  // click transient
  const cl=c.createBufferSource(); cl.buffer=A.noise; cl.loop=true;
  const hp=c.createBiquadFilter(); hp.type='highpass'; hp.frequency.value=2400;
  const cg=c.createGain();
  cg.gain.setValueAtTime(0.20,t);
  cg.gain.exponentialRampToValueAtTime(0.0001,t+0.016);
  cl.connect(hp); hp.connect(cg); cg.connect(jamOut());
  cl.start(t); cl.stop(t+0.03);
  VIZ.surge.push(t);                        // and it sets off down the line
}
function snare(){
  if(!A.ready||!A.on) return;
  const c=A.ctx,t=c.currentTime;
  // bright noise \u2014 the snares
  const n=c.createBufferSource(); n.buffer=A.noise; n.loop=true; n.playbackRate.value=1.9;
  const hp=c.createBiquadFilter(); hp.type='highpass'; hp.frequency.value=1800;
  const ng=c.createGain();
  ng.gain.setValueAtTime(0,t);
  ng.gain.linearRampToValueAtTime(0.26,t+0.001);
  ng.gain.exponentialRampToValueAtTime(0.0001,t+0.15);
  n.connect(hp); hp.connect(ng); ng.connect(jamOut()); n.start(t); n.stop(t+0.19);
  VIZ.chat=t;                               // and the bore chatters
  // two tuned shells, the 808 snare's characteristic body
  [[182,0.11],[331,0.07]].forEach(([f,v])=>{
    const o=c.createOscillator(), g=c.createGain();
    o.type='triangle'; o.frequency.setValueAtTime(f,t);
    g.gain.setValueAtTime(0,t);
    g.gain.linearRampToValueAtTime(v,t+0.001);
    g.gain.exponentialRampToValueAtTime(0.0001,t+0.095);
    o.connect(g); g.connect(jamOut()); o.start(t); o.stop(t+0.11);
  });
}
// Warble is a bandpass swept by an LFO (the vowel-ish, vocoder-leaning part)
// plus slow vibrato on two detuned saws. Runs until released.
function startLead(f){
  const c=A.ctx,t=c.currentTime,nodes=[];
  const out=c.createGain();
  out.gain.setValueAtTime(0,t);
  out.gain.linearRampToValueAtTime(0.085,t+0.006);
  out.connect(jamOut());
  const bp=c.createBiquadFilter(); bp.type='bandpass'; bp.frequency.value=f*2.6; bp.Q.value=5;
  bp.connect(out);
  const lfo=c.createOscillator(), lg=c.createGain();
  lfo.frequency.value=6.2; lg.gain.value=f*1.7;
  lfo.connect(lg); lg.connect(bp.frequency); lfo.start(t); nodes.push(lfo);
  [-6,6].forEach(cents=>{
    const o=c.createOscillator();
    o.type='sawtooth'; o.frequency.value=f*Math.pow(2,cents/1200);
    const vib=c.createOscillator(), vg=c.createGain();
    vib.frequency.value=5.4; vg.gain.value=f*0.014;
    vib.connect(vg); vg.connect(o.frequency); vib.start(t); nodes.push(vib);
    o.connect(bp); o.start(t); nodes.push(o);
  });
  return {out,nodes};
}
/* Same voice as the lead, an octave-plus down: detuned saws through an
   LFO-swept bandpass. The bandpass strips the fundamental, which is fine for a
   lead but guts a bass, so a clean sine at the fundamental runs alongside it
   for weight. Both land on `out`, so one release fades the whole voice.

   Both numbers below were measured, not guessed, by rendering the voice in an
   OfflineAudioContext and comparing RMS against the lead:
     - sub at 0.30 leaves the saws carrying 65% of the voice's energy, so the
       warble stays the thing you hear. At 0.45 the sine took over (49%) and it
       stopped sounding like the lead at all.
     - peak 0.065 puts the bass ~1dB under the lead. Two earlier settings
       bracket it: the original square-wave version measured +8.8dB OVER the
       lead and swamped everything, and 0.045 then landed 4.4dB under, which
       was too shy \u2014 low frequencies read quieter than mids at equal RMS, so
       near-parity on the meter is about right in the ear. */
function startBass(f){
  /* A trombone with some air in it.
     The first version was one static sawtooth and it sat dead next to the
     lead, which is two detuned saws with a swept filter and vibrato. What
     was missing was movement and bite:
       - two saws 7 cents apart, so the partials beat against each other
       - a breath transient: the air column starting, not a clean switch-on
       - the filter opens to ~2.6 kHz, not f*9 (785 Hz at F2 - all body, no
         presence), so the harmonics that carry energy actually get through
       - three formants, not two: 520 body, 1150 nasal, 2300 bite
       - a slow gain shimmer, because a blown note is never perfectly steady
     Attack is 45ms - quick enough to have edge, slow enough to be blown.
     Levelled by measurement: the brighter voice came out +2 to +3 dB over
     the lead, so this sits it a touch ABOVE instead - the old one was a
     shade under and that is part of why it read as having no energy. */
  const c=A.ctx, t=c.currentTime, nodes=[];
  const out=c.createGain();
  out.gain.setValueAtTime(0,t);
  out.gain.linearRampToValueAtTime(0.023,t+0.045);
  out.gain.linearRampToValueAtTime(0.0185,t+0.30);
  out.connect(jamOut());

  const lp=c.createBiquadFilter(); lp.type='lowpass'; lp.Q.value=2.1;
  lp.frequency.setValueAtTime(Math.max(180,f*1.5),t);
  lp.frequency.linearRampToValueAtTime(2600,t+0.07);     // the blow
  lp.frequency.linearRampToValueAtTime(1500,t+0.55);     // and it backs off
  const f1=c.createBiquadFilter(); f1.type='peaking'; f1.frequency.value=520;  f1.Q.value=1.2; f1.gain.value=11;
  const f2=c.createBiquadFilter(); f2.type='peaking'; f2.frequency.value=1150; f2.Q.value=1.5; f2.gain.value=7;
  const f3=c.createBiquadFilter(); f3.type='peaking'; f3.frequency.value=2300; f3.Q.value=1.8; f3.gain.value=5;
  lp.connect(f1); f1.connect(f2); f2.connect(f3); f3.connect(out);

  const oscs=[];
  [-7,7].forEach(cents=>{                                 // two, so they beat
    const o=c.createOscillator(); o.type='sawtooth';
    o.frequency.value=f*Math.pow(2,cents/1200);
    o.connect(lp); o.start(t); nodes.push(o); oscs.push({o,cents});
  });

  const vib=c.createOscillator(), vg=c.createGain();      // arrives late
  vib.frequency.value=5.4;
  vg.gain.setValueAtTime(0,t); vg.gain.setValueAtTime(0,t+0.26);
  vg.gain.linearRampToValueAtTime(f*0.006,t+0.65);
  vib.connect(vg); vib.start(t); nodes.push(vib);

  const shim=c.createOscillator(), sg=c.createGain();     // never perfectly steady
  shim.frequency.value=4.3; sg.gain.value=0.0012;
  shim.connect(sg); sg.connect(out.gain); shim.start(t); nodes.push(shim);

  if(A.noise){                                            // breath on the attack
    const n=c.createBufferSource(); n.buffer=A.noise; n.loop=true;
    const bp=c.createBiquadFilter(); bp.type='bandpass'; bp.frequency.value=1700; bp.Q.value=0.9;
    const ng=c.createGain();
    ng.gain.setValueAtTime(0,t);
    ng.gain.linearRampToValueAtTime(0.010,t+0.03);
    ng.gain.exponentialRampToValueAtTime(0.0012,t+0.34);  // settles to a trace
    n.connect(bp); bp.connect(ng); ng.connect(out);
    n.start(t); nodes.push(n);
  }
  return {out,nodes,oscs,lp,vg,f};
}
function releaseVoice(v){
  if(!v||!A.ready) return;
  const c=A.ctx, r=c.currentTime;
  try{
    const now=v.out.gain.value;
    v.out.gain.cancelScheduledValues(r);
    v.out.gain.setValueAtTime(now,r);
    v.out.gain.linearRampToValueAtTime(0,r+0.09);
  }catch(_){}
  v.nodes.forEach(n=>{ try{ n.stop(r+0.12); }catch(_){} });
}

/* The loop is Am - F - C - G, so the bass gives exactly those four roots:
   F1 G1 A1 C2. An earlier mapping used A C E G, which had no F at all \u2014 the
   moment the loop reached the F chord there was nothing to land on.
   Laid out so pitch falls as you move left, and falls again dropping to the
   row below, which makes a descending run 6-5-4-1 (C A G F) a natural motion. */
const PAD={
  '7':{t:'lead',f:440,   n:'A'},   // A4  \
  '8':{t:'lead',f:523.25,n:'C'},   // C5   > A-minor triad, sits over all 4 chords
  '9':{t:'lead',f:659.25,n:'E'},   // E5  /
  '1':{t:'bass',f:87.31, n:'F'},   // F2  lowest
  '4':{t:'bass',f:98.00, n:'G'},   // G2
  '5':{t:'bass',f:110.0, n:'A'},   // A2
  '6':{t:'bass',f:130.81,n:'C'},   // C3
  '0':{t:'kick'},        '.':{t:'snare'},
  /* Not notes. Held like a pedal; see modOn. */
  '2':{t:'mod',m:'ladder'},   '3':{t:'mod',m:'grit'},
};

const voices={};
function capOf(k){ return document.querySelector('.kc[data-k="'+(k==='.'?'dot':k)+'"]'); }
function padKeyFrom(e){
  if(e.code && e.code.startsWith('Numpad')){
    const tail=e.code.slice(6);
    if(tail==='Decimal') return '.';
    if(/^\d$/.test(tail)) return tail;
  }
  return /^[0-9.]$/.test(e.key) ? e.key : null;
}
function padDown(k){
  const hit=PAD[k]; if(!hit) return false;
  const el=capOf(k);
  if(hit.t==='kick'||hit.t==='snare'){
    (hit.t==='kick'?kick:snare)();
    recEv(k,true);
    if(el){ el.classList.add('lit'); setTimeout(()=>el.classList.remove('lit'),110); }
    return true;
  }
  if(hit.t==='mod'){
    modOn(hit.m); recEv(k,true);
    if(el) el.classList.add('lit');
    return true;
  }
  if(voices[k] || TROMB_LIVE.has(k)) return true;   // already being held
  if(A.ready&&A.on){
    if(hit.t==='bass') TROMB_LIVE.down(k,hit.f);      // one slide, one note
    else voices[k]=startLead(hit.f);
  }
  recEv(k,true);
  if(el) el.classList.add('lit');
  return true;
}
function padUp(k){
  const hit=PAD[k];
  if(hit && hit.t==='mod'){ modOff(hit.m); recEv(k,false); }
  else if(hit && hit.t==='bass'){ TROMB_LIVE.up(k); recEv(k,false); }
  else if(voices[k]){ releaseVoice(voices[k]); delete voices[k]; recEv(k,false); }
  const el=capOf(k); if(el) el.classList.remove('lit');
}
function releaseAllPad(){
  /* Modulators are reference counted, so a blanket release has to zero the
     count rather than decrement it - otherwise a loop still holding one
     would leave the ladder shut with nothing playing through it. */
  Object.keys(PAD).forEach(k=>{ const h=PAD[k];
    if(h.t==='mod' && MOD.n[h.m]){ MOD.n[h.m]=1; modOff(h.m); } });
  TROMB_LIVE.allUp();
  Object.keys(voices).forEach(padUp);
  document.querySelectorAll('.kc.lit').forEach(e=>e.classList.remove('lit'));
}

/* ============================================================
   LOOPER
   One loop is exactly one pass of the chord progression (16 steps), so a
   recorded part can never drift out of phase with the backing loop no matter
   how sloppily it was played in. Recording therefore does not begin the
   instant you hit REC \u2014 it arms, and starts on the next downbeat. That is the
   whole trick: you get a free count-in, and the loop seams line up by
   construction rather than by you being precise.

   Loop playback keeps its OWN voice registry. Sharing `voices` with the live
   keys would mean a recorded note and your finger on the same key fighting
   over one slot, and whichever released first would cut the other off.
   ============================================================ */
const CYCLE_SEC = 16 * 0.380;
const LOOP = {
  state:'empty',   // empty -> armed -> rec -> play
  ev:[],           // committed events: {t seconds into cycle, k, down}
  pend:[],         // events captured during the current recording pass
  origin:0,        // ctx time the current cycle began
  cursor:0,        // index into ev of the next event due
  voices:{},
  timer:null
};
function loopDown(k){
  const hit=PAD[k]; if(!hit) return;
  if(hit.t==='mod'){ modOn(hit.m); return; }   // a recorded sweep plays back
  if(hit.t==='kick'||hit.t==='snare'){
    (hit.t==='kick'?kick:snare)();
    const el=capOf(k);
    if(el){ el.classList.add('loop'); setTimeout(()=>el.classList.remove('loop'),110); }
    return;
  }
  if(LOOP.voices[k] || TROMB_LOOP.has(k)) return;
  if(A.ready&&A.on){
    if(hit.t==='bass') TROMB_LOOP.down(k,hit.f);
    else LOOP.voices[k]=startLead(hit.f);
  }
  const el=capOf(k); if(el) el.classList.add('loop');
}
function loopUp(k){
  const hit=PAD[k];
  if(hit && hit.t==='mod') modOff(hit.m);
  else if(hit && hit.t==='bass') TROMB_LOOP.up(k);
  else if(LOOP.voices[k]){ releaseVoice(LOOP.voices[k]); delete LOOP.voices[k]; }
  const el=capOf(k); if(el) el.classList.remove('loop');
}
function loopReleaseAll(){
  TROMB_LOOP.allUp();
  /* LOOP.voices only holds LEAD voices, so modulators the loop is holding
     are not in it and have to be released by name or they stay latched. */
  Object.keys(PAD).forEach(k=>{ if(PAD[k].t==='mod') loopUp(k); });
  Object.keys(LOOP.voices).forEach(loopUp);
  document.querySelectorAll('.kc.loop').forEach(e=>e.classList.remove('loop'));
}

/* Called by the music clock on every downbeat \u2014 the music owns the grid, so
   the looper cannot drift away from it. */
function commitTake(){
  if(!LOOP.pend.length) return;
  LOOP.ev=LOOP.ev.concat(LOOP.pend).sort((a,b)=>a.t-b.t);
  LOOP.pend=[];
}
function loopBoundary(){
  if(LOOP.state==='armed'){ LOOP.state='rec'; LOOP.pend=[]; }
  else if(LOOP.state==='rec'){
    commitTake();
    LOOP.state=LOOP.ev.length?'play':'empty';
  }
  LOOP.origin=A.ready?A.ctx.currentTime:0;
  LOOP.cursor=0;
  loopReleaseAll();      // also cleans up any note still held across the seam
  updateLoopUI();
}
function loopTick(){
  if(!A.ready||!A.on) return;
  if(LOOP.state!=='play'&&LOOP.state!=='rec') return;
  const pos=A.ctx.currentTime-LOOP.origin;
  while(LOOP.cursor<LOOP.ev.length && LOOP.ev[LOOP.cursor].t<=pos){
    const e=LOOP.ev[LOOP.cursor++];
    if(e.down) loopDown(e.k); else loopUp(e.k);
  }
}
/* Capture a live key press into the take. A note still held when the cycle
   ends simply has no matching release \u2014 loopBoundary clears it, which is the
   musically sensible outcome anyway. */
function recEv(k,down){
  if(LOOP.state!=='rec'||!A.ready) return;
  const t=A.ctx.currentTime-LOOP.origin;
  if(t>=0 && t<CYCLE_SEC) LOOP.pend.push({t,k,down});
}
function loopRec(){
  if(!A.ready) return;
  if(LOOP.state==='empty'||LOOP.state==='play'){
    // An overdub arms exactly like the first take. Dropping straight into 'rec'
    // here looks right but isn't: the take would open mid-bar and then close at
    // the very next downbeat, so the pass is over before you can play into it.
    LOOP.state='armed';
  } else if(LOOP.state==='armed'){
    LOOP.state=LOOP.ev.length?'play':'empty';      // tapped twice: stand down
  } else if(LOOP.state==='rec'){
    commitTake();                                  // bail early, but keep the take
    LOOP.state=LOOP.ev.length?'play':'empty';
  }
  updateLoopUI();
}
function loopClear(){
  LOOP.ev=[]; LOOP.pend=[]; LOOP.cursor=0; LOOP.state='empty';
  loopReleaseAll(); updateLoopUI();
}
function updateLoopUI(){
  const rec=document.querySelector('.kc[data-k="rec"]');
  if(rec){
    rec.classList.toggle('armed',   LOOP.state==='armed');
    rec.classList.toggle('recording',LOOP.state==='rec');
    rec.classList.toggle('lit',     LOOP.state==='play');
  }
  const h=document.getElementById('loopHint');
  if(h) h.textContent =
    LOOP.state==='armed' ? 'ARMED \u2014 recording starts on the next downbeat' :
    LOOP.state==='rec'   ? 'RECORDING \u2014 play; it captures one pass of the progression' :
    LOOP.state==='play'  ? 'LOOPING '+LOOP.ev.length+' notes \u2014 + to overdub \u00b7 \u2212 to erase' :
    '+ to record a 4-bar loop (starts on the downbeat) \u00b7 + again to overdub \u00b7 \u2212 to erase';
}
function loopKeyFrom(e){
  if(e.code==='NumpadAdd'||e.key==='+') return 'rec';
  if(e.code==='NumpadSubtract'||e.key==='-') return 'clr';
  return null;
}
// used by the clickable keycaps: press, then let go shortly after
function padFire(k){
  if(!padDown(k)) return false;
  if(PAD[k] && (PAD[k].t==='lead'||PAD[k].t==='bass')) setTimeout(()=>padUp(k),280);
  return true;
}


/* ---------- THE SLIDE ----------
   A trombone has one slide, so it plays one note and GLIDES between them.
   Giving every key its own voice made it a brass-ish organ; this makes it an
   instrument. Hold a bass key and press another and the pitch slides rather
   than retriggering - release the second and it slides back to the one still
   held. The glide is a touch longer for a wider interval, because a longer
   throw of the slide takes longer.                                         */
function Tromb(){
  let v=null, held=[];
  const glideTo=(f,from)=>{
    const c=A.ctx, t=c.currentTime;
    const jump=Math.abs(Math.log2(f/from));            // in octaves
    const gl=Math.min(0.26, 0.07+jump*0.30);
    v.oscs.forEach(({o,cents})=>{
      const target=f*Math.pow(2,cents/1200);
      o.frequency.cancelScheduledValues(t);
      o.frequency.setValueAtTime(o.frequency.value,t);
      o.frequency.exponentialRampToValueAtTime(target,t+gl);
    });
    v.lp.frequency.cancelScheduledValues(t);           // the horn re-blows a little
    v.lp.frequency.setValueAtTime(v.lp.frequency.value,t);
    v.lp.frequency.linearRampToValueAtTime(2200,t+gl*0.6);
    v.lp.frequency.linearRampToValueAtTime(1500,t+gl+0.35);
    v.f=f;
  };
  return {
    down(k,f){
      held=held.filter(h=>h.k!==k); held.push({k,f});
      if(v) glideTo(f, v.f); else v=startBass(f);
    },
    up(k){
      held=held.filter(h=>h.k!==k);
      if(!v) return;
      if(held.length) glideTo(held[held.length-1].f, v.f);
      else { releaseVoice(v); v=null; }
    },
    allUp(){ held=[]; if(v){ releaseVoice(v); v=null; } },
    has(k){ return held.some(h=>h.k===k); },
    get sounding(){ return !!v; },
    get pitch(){ return v ? v.oscs[0].o.frequency.value : 0; },   // read the slide
  };
}
const TROMB_LIVE=Tromb(), TROMB_LOOP=Tromb();

/* A bench tap. Script-scope consts are invisible to an injected test context,
   so audio behaviour could only ever be asserted by ear - which is how the
   bass got shipped 8.8 dB hot once already. This lets the slide, the levels
   and the voice count be measured from outside. */
window.JAM_BENCH={ A, TROMB_LIVE, TROMB_LOOP, startBass, startLead, releaseVoice,
                   get liveVoices(){ return Object.keys(voices); } };

/* ---- wiring ---- */
/* The lamp is a toggle: click it again and the strip goes away. */
function reveal(host){
  if(JAM.host){
    JAM.armed=false; releaseAllPad();
    JAM.host.remove(); JAM.host=null;
    return;
  }
  JAM.host=document.createElement('div'); JAM.host.id='jamHost';
  /* PAD_HTML deliberately leaves #pad open so the hint lands INSIDE the row
     with the caps, which is where it has always sat. The step strip wants
     its own line underneath, so the row has to be closed first - appended
     without that it became one more flex item in the row and squeezed the
     hint into a four-line column at the edge. */
  JAM.host.innerHTML=PAD_HTML+
    '<div class="hint" id="loopHint" style="margin-top:4px"></div></div>'+
    '<div id="steps">'+new Array(16).fill('<span class="st"></span>').join('')+'</div>';
  host.appendChild(JAM.host);
  /* Open the bus NOW rather than on the first note. The looper can be armed
     before anything has been played, and the count-in is drawn off viz() -
     which reports nothing until the analyser exists. */
  if(A.ready) jamOut();
  JAM.host.addEventListener('click',e=>{
    e.stopPropagation();
    const cap=e.target.closest('.kc'); if(!cap) return;
    const d=cap.dataset.k;
    if(d==='rec') return loopRec();
    if(d==='clr') return loopClear();
    padFire(d==='dot'?'.':d);
  });
  JAM.armed=true;
  updateLoopUI();
}
window.addEventListener('keydown',e=>{
  if(!JAM.armed) return;
  const k=padKeyFrom(e);
  if(k){ e.preventDefault(); if(!e.repeat) padDown(k); return; }
  const lk=loopKeyFrom(e);
  if(lk){ e.preventDefault(); if(!e.repeat){ lk==='rec'?loopRec():loopClear(); } }
});
window.addEventListener('keyup',e=>{
  if(!JAM.armed) return;
  const k=padKeyFrom(e); if(k){ e.preventDefault(); padUp(k); }
});
window.addEventListener('blur',()=>{ if(JAM.armed) releaseAllPad(); });

function closePad(){ if(JAM.host){ JAM.armed=false; releaseAllPad();
  JAM.host.remove(); JAM.host=null; } }
return {reveal, closePad, startMusic, stopMusic, releaseAllPad,
        viz:vizState, live(){ return JAM.armed; }, glow:padGlow,
        /* One pass of the progression, in seconds. The title art sets the
           line's bulk velocity from this so that one transit of the pipe is
           exactly one loop - see LPE_TRACERS. */
        get cycle(){ return CYCLE_SEC; },
        teardown(){ JAM.armed=false; releaseAllPad(); stopMusic();
                    if(JAM.host){ JAM.host.remove(); JAM.host=null; } }};
})();
