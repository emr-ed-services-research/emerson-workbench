/* The 657's slider binding, copied. Pointer capture, keyboard arrows,
 * shift for coarse steps -- and it refuses input while `playing`, so a
 * lesson cannot be fought with the controls mid-playback. That last
 * part is easy to miss and annoying to rediscover. */

function bindHSlider(hitId, vMin, vMax, step, setFn, getFn){
  const hit = document.getElementById(hitId);
  let dragging=false;
  function move(e){
    // Frozen during a lesson (2026-10-05, Franz) -- see bindMobileVSlider's
    // own comment on this same guard for why.
    if(!dragging || playing) return;
    const rect = hit.getBoundingClientRect();
    const t = Math.min(1, Math.max(0, (e.clientX-rect.left)/rect.width));
    setFn(vMin + t*(vMax-vMin));
    update();
  }
  function endDrag(e){ dragging=false; try{ hit.releasePointerCapture(e.pointerId); }catch(err){} }
  hit.addEventListener('pointerdown', e=>{
    if(playing) return;
    // Without this, the browser's own default mousedown handling (focusing
    // a tabindex element, starting a text-selection drag) races with our
    // imperative hit.focus() + setPointerCapture() below -- on a focusable
    // element that race is exactly what makes a slider "stick" after one
    // successful drag: the next pointerdown gets eaten by native handling
    // instead of reaching this listener, until focus/selection gets reset
    // by clicking something else. Mobile's rail sliders never hit this
    // because they aren't focusable (no tabindex), only these are.
    e.preventDefault();
    // dragging set before setPointerCapture, wrapped in try/catch (correction
    // 2026-09-29, same fix already applied to the old dial's own binding):
    // an untrusted/synthetic pointerId with no browser-tracked active
    // pointer throws NotFoundError here, which would otherwise abort this
    // handler before `dragging` gets set.
    dragging=true; hit.focus();
    try{ hit.setPointerCapture(e.pointerId); }catch(err){}
    move(e);
  });
  hit.addEventListener('pointermove', move);
  hit.addEventListener('pointerup', endDrag);
  hit.addEventListener('pointercancel', endDrag);
  hit.addEventListener('lostpointercapture', ()=> dragging=false);
  // keyboard: coarse drag can be imprecise at small step sizes; arrow keys
  // nudge to an exact value without ever hinting what that value should be
  hit.addEventListener('keydown', e=>{
    if(playing) return;
    const big = e.shiftKey ? step*10 : step;
    if(e.key==='ArrowRight' || e.key==='ArrowUp'){ setFn(getFn()+big); update(); e.preventDefault(); }
    else if(e.key==='ArrowLeft' || e.key==='ArrowDown'){ setFn(getFn()-big); update(); e.preventDefault(); }
  });
}
/* ============================================================
   DRAGGING A PART OF THE DRAWING ITSELF.

   The sliders above are page furniture that stands for a
   control. This is different: it moves a piece of the model's
   own geometry -- the travel indicator's disc and its scale
   plate -- because on a real 657 those are things a technician
   physically slides into position. Lesson 04 asks the learner
   to do exactly that, and there was nothing bound to them
   (2026-10-21).

   SCREEN TO SVG VIA getScreenCTM. The drawing is scaled to fit
   the window and the scale changes with the viewBox (the valve
   coming into view changes it), so a pointer delta in CSS
   pixels is not a delta in drawing units. The CTM is the
   browser's own answer to that and it is correct at whatever
   zoom, scale or viewBox is current -- computing a factor by
   hand from the layout would be a second source of truth that
   goes stale the moment the viewBox switches.

   Frozen during playback, like every other control: a lesson
   animates these exact values, and a learner fighting the
   choreography mid-sentence produces a mess neither of them
   intended.
   ============================================================ */
function bindSvgVDrag(id, getFn, setFn, vMin, vMax, afterFn){
  const el = document.getElementById(id);
  if (!el) return;
  const svg = el.ownerSVGElement;
  let dragging = false, startY = 0, startVal = 0;

  function svgY(e){
    const pt = svg.createSVGPoint();
    pt.x = e.clientX; pt.y = e.clientY;
    const m = svg.getScreenCTM();
    return m ? pt.matrixTransform(m.inverse()).y : e.clientY;
  }
  function move(e){
    if (!dragging || playing) return;
    const v = startVal + (svgY(e) - startY);
    setFn(Math.min(vMax, Math.max(vMin, v)));
    if (afterFn) afterFn();
    e.preventDefault();
  }
  function end(e){
    dragging = false;
    el.classList.remove('dragging');
    try { el.releasePointerCapture(e.pointerId); } catch(err){}
  }
  el.addEventListener('pointerdown', e => {
    if (playing || el.classList.contains('drag-off')) return;
    dragging = true; startY = svgY(e); startVal = getFn();
    el.classList.add('dragging');
    try { el.setPointerCapture(e.pointerId); } catch(err){}
    e.preventDefault();
  });
  el.addEventListener('pointermove', move);
  el.addEventListener('pointerup', end);
  el.addEventListener('pointercancel', end);
}
