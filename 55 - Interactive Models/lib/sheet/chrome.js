/* CHROME -- the 657's presentation shell, copied for reuse.
 *
 * Franz, 2026-10-18: "So when I open the 667, I don't get this shell
 * like I do for the 657."
 *
 * He is right, and an earlier pass here mis-scoped it: the gauge, the
 * rails and the layout were written off as "657 UI to skip" when that
 * UI IS the shell -- the sheet, the title block, the lessons rail, the
 * instrument panels flanking the model. The playback core (playback.js)
 * is what DRIVES a lesson; this is what a lesson is presented IN.
 *
 * Pairs with chrome.css. The 657 is untouched.
 *
 * SEAM: SECTIONS, TIMING, playSection(), stopPlayback(),
 *       updateTopicButtons(), playing, paused, activeSection.
 */

function sectionDuration(sec){
  return TIMING[sec.endIdx].start + TIMING[sec.endIdx].duration - TIMING[sec.startIdx].start;
}

function fmtDur(sec){
  sec = Math.round(sec);
  return Math.floor(sec/60) + ':' + String(sec%60).padStart(2,'0');
}

function rowAction(idx){
  if(playing && activeSection===idx) pbPauseToggle();
  else playSection(idx);
}

function buildTopicList(){
  // Stage 1 (2026-09-28): builds BOTH the index rail's opened panel (a real
  // list, identical markup/behavior to the old #sopTopicList) and its
  // collapsed strip (numbered circles) from the same SECTIONS loop -- one
  // source of content, two renderings of it.
  const list = document.getElementById('railList');
  const nums = document.getElementById('railNums');
  const mobileList = document.getElementById('mobileLessons');
  SECTIONS.forEach((sec,idx)=>{
    const dur = sectionDuration(sec);
    const btn = document.createElement('button');
    btn.className = 'sop-topic';
    btn.type = 'button';
    btn.dataset.section = idx;
    btn.dataset.label = sec.name;
    btn.innerHTML = `<span class="num">${idx+1}</span><span class="label">${sec.name}</span>` +
      `<span class="dur">${fmtDur(dur)}</span>`;
    btn.addEventListener('click', ()=>rowAction(idx));
    // Stop (2026-10-05): a SIBLING of the row button, not nested inside it
    // -- a <button> can't contain another <button>, so the row and its X
    // live side by side in a flex <li> instead (see .row-wrap/li CSS).
    const stopBtn = document.createElement('button');
    stopBtn.className = 'row-stop';
    stopBtn.type = 'button';
    stopBtn.dataset.section = idx;
    stopBtn.setAttribute('aria-label', `Stop ${sec.name}`);
    stopBtn.hidden = true;
    stopBtn.innerHTML = '&#10005;';
    stopBtn.addEventListener('click', stopPlayback);
    const li = document.createElement('li');
    li.appendChild(btn);
    li.appendChild(stopBtn);
    list.appendChild(li);

    const dot = document.createElement('button');
    dot.className = 'num-btn';
    dot.type = 'button';
    dot.dataset.section = idx;
    dot.title = sec.name;
    dot.setAttribute('aria-label', `Play lesson ${idx+1}: ${sec.name}`);
    dot.innerHTML = `<span>${idx+1}</span>`;
    dot.addEventListener('click', ()=>rowAction(idx));
    nums.appendChild(dot);

    // Mobile's own lesson list (2026-10-03) -- same SECTIONS data, same
    // rowAction(idx) dispatch, just a third, touch-sized rendering of it.
    const mbtn = document.createElement('button');
    mbtn.className = 'mobile-lesson-row';
    mbtn.type = 'button';
    mbtn.dataset.section = idx;
    mbtn.dataset.label = sec.name;
    mbtn.innerHTML = `<span class="num">${idx+1}</span><span class="label">${sec.name}</span>` +
      `<span class="dur">${fmtDur(dur)}</span>`;
    mbtn.addEventListener('click', ()=>rowAction(idx));
    const mStopBtn = document.createElement('button');
    mStopBtn.className = 'row-stop';
    mStopBtn.type = 'button';
    mStopBtn.dataset.section = idx;
    mStopBtn.setAttribute('aria-label', `Stop ${sec.name}`);
    mStopBtn.hidden = true;
    mStopBtn.innerHTML = '&#10005;';
    mStopBtn.addEventListener('click', stopPlayback);
    const mli = document.createElement('li');
    mli.appendChild(mbtn);
    mli.appendChild(mStopBtn);
    mobileList.appendChild(mli);
  });
  // Play All (2026-10-05): total duration from the same real TIMING/
  // SECTIONS data every per-lesson duration already comes from, not a
  // separate invented number.
  const totalDur = SECTIONS.reduce((sum,sec)=>sum+sectionDuration(sec), 0);
  document.getElementById('playAllDur').textContent = fmtDur(totalDur);
  document.getElementById('mPlayAllDur').textContent = fmtDur(totalDur);
  document.getElementById('playAllBtn').addEventListener('click', playAllToggle);
  document.getElementById('mPlayAllBtn').addEventListener('click', playAllToggle);
  document.getElementById('playAllStop').addEventListener('click', stopPlayback);
  document.getElementById('mPlayAllStop').addEventListener('click', stopPlayback);
}

function layoutRail(){
  // Verified against real part geometry (check_safe_zones.py): left column
  // clear x0-453, right column clear x1032-1480, for y500 down. Housing
  // wall (not the full yoke -- that includes the legs, which run all the
  // way to the valve mount) is y490-1265, center y877, nudged up ~70 units
  // on Franz's on-device read. Sliders sit below it, matched length.
  placeRail('mobileLegend', 1050, 550, 1465, 1060);
  placeRail('railLeft', 20, 1090, 435, 1720);
  placeRail('railRight', 1050, 1090, 1465, 1720);
}

function placeRail(id, x0, y0, x1, y1){
  /* TOLERATE ABSENCE -- 2026-12-01. placeAt() and placeAnchor() in
     layout.js already return on a missing element; this one did not, so a
     page without the 657's mobile legend rails threw here and took the
     whole boot with it. NOTE: the coordinates layoutRail() passes are the
     657's own part geometry (check_safe_zones.py), so this function is
     657-specific living in a shared file -- guarding it is the minimum
     fix, not the whole answer. */
  const rail = document.getElementById(id);
  if (!rail) return;
  const fig = document.querySelector('.fig');
  if (!fig || !document.getElementById('asm')) return;
  const figRect = fig.getBoundingClientRect();
  const p1 = svgToScreen(x0, y0);
  const p2 = svgToScreen(x1, y1);
  rail.style.left = (p1.x - figRect.left) + 'px';
  rail.style.top = (p1.y - figRect.top) + 'px';
  rail.style.width = (p2.x - p1.x) + 'px';
  rail.style.height = (p2.y - p1.y) + 'px';
}

function railPct(v, vMin, vMax){ return (vMax-v)/(vMax-vMin); }