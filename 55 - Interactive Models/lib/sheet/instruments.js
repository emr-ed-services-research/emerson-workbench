/* INSTRUMENTS -- the 657's gauge and dial, copied verbatim.
 *
 * Franz, 2026-10-18: "The gauges are not the same, did you try remaking
 * them or something and not actually go back when we got the copy of
 * the calibration and setup?"
 *
 * That is exactly what happened. These were hand-written early, before
 * the shell was copied properly, and when instruments.css finally came
 * across the hand-written BUILDERS were left in place -- so the look
 * was the 657's and the geometry was mine. This is the real thing.
 *
 * The scale needs no adjustment: the 657's gauge is 0-18 psig and the
 * 667's nameplate reads OPER RANGE 0-18 PSI. Same instrument, because
 * it is the same measurement.
 *
 * SEAM: an element #gaugeSvg and #adjDial to draw into, plus BENCH_SPAN
 * for the band. Needle/band/thumb updates live in the host.
 */

const GSWEEP = 135;   // total needle sweep is 2*GSWEEP degrees
function polarPt(cx, cy, r, deg){
  const rad = deg*Math.PI/180;
  return [cx + r*Math.sin(rad), cy - r*Math.cos(rad)];
}
function describeArc(cx, cy, r, deg0, deg1){
  const [x0,y0] = polarPt(cx,cy,r,deg0);
  const [x1,y1] = polarPt(cx,cy,r,deg1);
  const large = Math.abs(deg1-deg0) > 180 ? 1 : 0;
  return `M ${x0.toFixed(2)},${y0.toFixed(2)} A ${r},${r} 0 ${large} 1 ${x1.toFixed(2)},${y1.toFixed(2)}`;
}
function valueToAngle(v, vMin, vMax){
  const t = (v-vMin)/(vMax-vMin);
  return -GSWEEP + t*(2*GSWEEP);
}
function pct(v, vMin, vMax){ return (v-vMin)/(vMax-vMin); }
const GCX=110, GCY=120, GR1=92, GR2=78;
(function(){
  // gauge face: built once, the needle/band are the only parts update() touches
  const svg = document.getElementById('gaugeSvg');
  let s = `<path class="gaugearc" d="${describeArc(GCX,GCY,GR1,-GSWEEP,GSWEEP)}"/>`;
  s += `<circle class="gaugeface" cx="${GCX}" cy="${GCY}" r="${GR2-4}"/>`;
  for(let v=0; v<=18; v++){
    const deg = valueToAngle(v,0,18);
    const major = v%3===0;
    const [x0,y0] = polarPt(GCX,GCY,GR2, deg);
    const [x1,y1] = polarPt(GCX,GCY,GR2-(major?12:7), deg);
    s += `<line class="${major?'gaugetickmaj':'gaugetick'}" x1="${x0.toFixed(1)}" y1="${y0.toFixed(1)}" x2="${x1.toFixed(1)}" y2="${y1.toFixed(1)}"/>`;
    if(major){
      const [tx,ty] = polarPt(GCX,GCY,GR2-22,deg);
      s += `<text class="gaugenum" x="${tx.toFixed(1)}" y="${(ty+4).toFixed(1)}">${v}</text>`;
    }
  }
  s += `<path class="gaugeband" id="gaugeBand" d=""/>`;
  s += `<line class="needle" id="gaugeNeedle" x1="${GCX}" y1="${GCY}" x2="${GCX}" y2="${GCY-GR2+18}"/>`;
  s += `<circle class="needlehub" id="gaugeHub" cx="${GCX}" cy="${GCY}" r="7"/>`;
  svg.innerHTML = s;
})();
// Rotary spring-adjustor dial (Stage 2, 2026-09-28): built once like the
// gauge face -- ticks, a clockwise-tighten arrow, and a hex nut group
// (still the same top-down hex genuinely rotating, no faked perspective).
// Only the nut group's rotation changes per frame, in updateDesktopGauge().
// Canvas/center/radii deliberately mirror the pressure gauge's own
// (GCX/GCY/GR1/GR2) so the two controls read as a matched instrument pair.
const DCX=110, DCY=104, DR1=90, DR2=74;
// Bounded, non-wrapping sweep (correction, 2026-09-29): +-150deg, not a full
// +-360deg -- see the ROT_RANGE comment inside updateDesktopGauge for why.
// Shared at module scope so both updateDesktopGauge() (sets the TARGET) and
// animateDial() (eases the DISPLAYED angle toward it every frame) agree on
// the same mapping.
const DIAL_ROT_RANGE = 150;
let dialTargetDeg = 0, dialDisplayDeg = 0;
(function(){
  const svg = document.getElementById('adjDial');
  let s = `<circle class="dialface" cx="${DCX}" cy="${DCY}" r="${DR2}"/>`;
  for(let i=0;i<24;i++){
    const deg = i*15, major = i%6===0;
    const [x0,y0] = polarPt(DCX,DCY,DR1, deg);
    const [x1,y1] = polarPt(DCX,DCY,DR1-(major?12:7), deg);
    s += `<line class="${major?'dialtickmaj':'dialtick'}" x1="${x0.toFixed(1)}" y1="${y0.toFixed(1)}" x2="${x1.toFixed(1)}" y2="${y1.toFixed(1)}"/>`;
  }
  // hex nut: same top-down hex + off-center dot as the original traveling
  // thumb (the dot is what makes a 6-fold-symmetric hex's rotation visible
  // at all through a full 360deg turn) -- grouped so it rotates as one unit.
  let pts=[];
  for(let i=0;i<6;i++) pts.push(polarPt(DCX,DCY,32,-90+i*60).map(n=>n.toFixed(1)).join(','));
  const [dotx,doty] = polarPt(DCX,DCY,19,0);
  s += `<g class="dialnut" id="adjDialNut"><polygon id="adjHexPoly" points="${pts.join(' ')}"/>` +
       `<circle class="hexmark" cx="${dotx.toFixed(1)}" cy="${doty.toFixed(1)}" r="5"/></g>`;
  svg.innerHTML = s;
})();