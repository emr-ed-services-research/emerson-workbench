/* The 657's slider binding, copied. Pointer capture, keyboard arrows,
 * shift for coarse steps -- and it refuses input while `playing`, so a
 * lesson cannot be fought with the controls mid-playback. That last
 * part is easy to miss and annoying to rediscover. */

/* GRAB THE THUMB, DO NOT TELEPORT IT. The first version set the value
   from the pointer's position on every pointerdown, so pressing ON the
   thumb snapped it to wherever inside the thumb the cursor had landed --
   up to half a thumb-width of unasked-for movement before the drag even
   started (Franz, 2026-10-23: "using the mouse to grab the slider jumps
   the sliders location easily"). Pressing the thumb now grabs it and
   moves it relative; pressing the bare track still jumps there, which is
   what a track click is for.

   SHIFT IS A FINE DRAG. The spring adjuster's assessment band is 0.72
   adjuster units out of 48 -- about three pixels on a 200px track. That
   is not a control, it is a dexterity test. Holding shift scales pointer
   movement down by FINE_FACTOR, turning those three pixels into twenty.
   Arrow keys remain the exact route; shift there means coarser, which is
   the opposite sense but the long-standing one for keyboards. */
const THUMB_GRAB_PX = 16;
const FINE_FACTOR = 8;

function bindHSlider(hitId, vMin, vMax, step, setFn, getFn){
  const hit = document.getElementById(hitId);
  let dragging = false, grabDx = 0, fineAnchorX = 0, fineAnchorV = 0;

  const valueAtX = x => {
    const rect = hit.getBoundingClientRect();
    const t = Math.min(1, Math.max(0, (x - rect.left) / rect.width));
    return vMin + t * (vMax - vMin);
  };
  const xOfValue = v => {
    const rect = hit.getBoundingClientRect();
    return rect.left + ((v - vMin) / (vMax - vMin)) * rect.width;
  };

  function move(e){
    // Frozen during a lesson (2026-10-05, Franz) -- see bindMobileVSlider's
    // own comment on this same guard for why.
    if(!dragging || playing) return;
    if (e.shiftKey){
      const rect = hit.getBoundingClientRect();
      const perPx = (vMax - vMin) / rect.width;
      setFn(fineAnchorV + (e.clientX - fineAnchorX) * perPx / FINE_FACTOR);
    } else {
      setFn(valueAtX(e.clientX - grabDx));
      // re-anchor so letting go of shift mid-drag does not lurch
      fineAnchorX = e.clientX; fineAnchorV = getFn();
    }
    update();
  }
  function endDrag(e){ dragging=false; try{ hit.releasePointerCapture(e.pointerId); }catch(err){} }

  hit.addEventListener('pointerdown', e=>{
    if(playing) return;
    dragging = true;
    const onThumb = Math.abs(e.clientX - xOfValue(getFn())) <= THUMB_GRAB_PX;
    grabDx = onThumb ? (e.clientX - xOfValue(getFn())) : 0;
    if (!onThumb) setFn(valueAtX(e.clientX));
    fineAnchorX = e.clientX; fineAnchorV = getFn();
    try{ hit.setPointerCapture(e.pointerId); }catch(err){}
    update();
    e.preventDefault();
  });
  hit.addEventListener('pointermove', move);
  hit.addEventListener('pointerup', endDrag);
  hit.addEventListener('pointercancel', endDrag);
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
