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