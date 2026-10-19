/* PLAYBACK CORE -- copied from the Fisher 657 Working Model.
 *
 * Franz, 2026-10-18: "So why can't you extract or copy the calibration
 * and setup so that we have it for the 667 and the rest of them when we
 * need it?"
 *
 * No reason, and an earlier note here said otherwise. It claimed the
 * shell could not be reused because lifting it as a SHARED MODULE would
 * mean refactoring the 657, which is published. True -- and beside the
 * point. Copying it and binding it to another model needs no change to
 * the 657 at all. That is what partlib already does for parts: the
 * 657's construction, rebuilt against another model's numbers.
 *
 * The 657 is untouched. Its build, its file and its artifacts are as
 * they were.
 *
 * ------------------------------------------------------------------
 * THE SEAM. Five model functions, supplied by whoever uses this:
 *
 *   reset()        the model's neutral state   (657: benchReset)
 *   focus(...ids)  light these, dim the rest
 *   hl(...)        highlight/annotation layer, or a no-op
 *   setInput(v)    the model's driven input    (657: setPress)
 *   update()       re-render from current state
 *
 * plus the data:
 *
 *   SECTIONS  [{name, startIdx, endIdx, audioSrc}]
 *   CHOREO    [{enter(), cues:[[frac, fn]], tick(p)}]
 *   TIMING    [{start, end}]  narration timing, or null
 *
 * CUES ARE WHY THIS IS WORTH COPYING RATHER THAN REWRITING. A step can
 * shift focus at a FRACTION through its own narration line, not only at
 * the line boundary -- which is what Franz's rhythm rule needs, since a
 * spoken line often names two things in sequence and the picture should
 * follow the words, not jump ahead of them.
 * ------------------------------------------------------------------
 */

function pauseLabel(){ return paused ? 'Resume' : 'Pause'; }

function setControlsFrozen(frozen){
  document.body.classList.toggle('lesson-playing', frozen);
  const valveEl = document.getElementById('valve');
  if(valveEl) valveEl.disabled = frozen;
}

function updateTopicButtons(){
  document.querySelectorAll('.sop-topic').forEach(btn=>{
    const isActive = playing && +btn.dataset.section === activeSection;
    btn.classList.toggle('playing', isActive);
    btn.classList.toggle('paused', isActive && paused);
    btn.querySelector('.label').textContent = isActive ? pauseLabel() : btn.dataset.label;
  });
  // Each row's own "X" stop button (2026-10-05): a sibling of the row's
  // main button, not nested inside it (a button can't contain another) --
  // shown only on the one row that's actually active, same idx match the
  // row itself uses.
  document.querySelectorAll('.row-stop[data-section]').forEach(btn=>{
    btn.hidden = !(playing && +btn.dataset.section === activeSection);
  });
  // Stage 1 (2026-09-28): the collapsed rail strip's numbered circles are a
  // separate, simpler set of elements (no room for a "Pause"/"Resume" text
  // swap) -- painted alongside the row list above, from the same playing/
  // activeSection state, rather than folded into the .sop-topic loop.
  // Clicking the active dot now pauses/resumes (see rowAction) rather than
  // stopping -- stopping from the collapsed strip means opening the panel
  // for its X button, a deliberate tradeoff: there's no room in a 32px
  // circle for a second control without widening the rail, which Franz
  // asked not to do for the lesson-discoverability label added earlier.
  // The circle's own digit swaps for a pause/play glyph while active so
  // the dot still communicates its own state at a glance.
  document.querySelectorAll('.num-btn').forEach(btn=>{
    const isActive = playing && +btn.dataset.section === activeSection;
    btn.classList.toggle('playing', isActive);
    btn.classList.toggle('paused', isActive && paused);
    btn.querySelector('span').textContent = isActive ? (paused ? '▶' : '❙❙') : (+btn.dataset.section+1);
  });
  // Mobile's own lesson list (2026-10-03) -- same playing/activeSection
  // state, same Pause/Resume label swap and X stop button as the desktop
  // rail rows above.
  document.querySelectorAll('.mobile-lesson-row').forEach(btn=>{
    const isActive = playing && +btn.dataset.section === activeSection;
    btn.classList.toggle('playing', isActive);
    btn.classList.toggle('paused', isActive && paused);
    btn.querySelector('.label').textContent = isActive ? pauseLabel() : btn.dataset.label;
  });
  // Play All buttons (desktop + mobile): active specifically on playAllMode,
  // not just "something is playing" -- a single lesson played directly
  // shouldn't make this button look like a run is in progress.
  document.querySelectorAll('.play-all-btn').forEach(btn=>{
    btn.classList.toggle('playing', playAllMode);
    btn.classList.toggle('paused', playAllMode && paused);
    btn.querySelector('.label').textContent = playAllMode ? pauseLabel() : btn.dataset.label;
  });
  document.querySelectorAll('.row-stop:not([data-section])').forEach(btn=>{ btn.hidden = !playAllMode; });
}

function showLessonTransition(idx){
  const card = document.getElementById('lessonTransition');
  if(idx === -1){
    card.querySelector('.lt-num').textContent = 'Play All';
    card.querySelector('.lt-title').textContent = 'Lessons Complete';
  } else {
    const sec = SECTIONS[idx];
    card.querySelector('.lt-num').textContent = 'Lesson ' + (idx+1) + ' of ' + SECTIONS.length;
    card.querySelector('.lt-title').textContent = sec.name;
  }
  card.classList.add('visible');
}

function hideLessonTransition(){
  document.getElementById('lessonTransition').classList.remove('visible');
}

function pbStop(){
  playing=false; paused=false; audio.pause();
  const finishedIdx = activeSection;
  activeSection = -1;
  document.getElementById('pb-status').textContent='';
  capEl.textContent='';
  // Play All: if this section ended naturally (not a manual stop -- see
  // stopPlayback/playSection, which both clear playAllMode before calling
  // pbStop() for an actual stop), show the interstitial title card instead
  // of resetting to idle -- for the upcoming lesson if there is one, or the
  // closing card (playAllFinish) if this was the last one. Either way the
  // card's own timeout does the actual advance/reset once its pause is up.
  if(playAllMode && finishedIdx>=0){
    if(finishedIdx < SECTIONS.length-1) playAllAdvance(finishedIdx+1);
    else playAllFinish();
    return;
  }
  playAllMode = false;
  setControlsFrozen(false);
  updateTopicButtons();
  setInput(0); focus(); hl(); update();
}

function pbPauseToggle(){
  if(!playing) return;
  paused = !paused;
  if(paused){ audio.pause(); }
  else {
    // Mirrors playSection()'s own AbortError handling: if resuming fails
    // for a real reason (not just a rapid pause/resume race), fall back to
    // the paused state instead of leaving `paused` optimistically false
    // while the audio is actually still sitting there paused -- a silent
    // desync between what the row says and what's really playing.
    audio.play().then(()=>requestAnimationFrame(pbFrame)).catch(e=>{
      if (e.name === 'AbortError') return;
      paused = true;
      updateTopicButtons();
    });
  }
  updateTopicButtons();
}

function pbFrame(){
  if(!playing || paused) return;
  const t = audio.currentTime;
  const sec = SECTIONS[activeSection];
  const secEndT = TIMING[sec.endIdx].start + TIMING[sec.endIdx].duration;
  if (t >= secEndT){ pbStop(); return; }
  let i = sec.startIdx;
  while(i<sec.endIdx && TIMING[i+1].start <= t) i++;
  if(i !== curSeg){ curSeg=i; capEl.textContent = TIMING[i].text;   // captions are off (see #cap's own CSS comment) -- harmless to keep setting on a hidden element
    firedCues = []; if(CHOREO[i] && CHOREO[i].enter) CHOREO[i].enter(); }
  const p = Math.min(1, (t-TIMING[i].start)/TIMING[i].duration);
  if(CHOREO[i] && CHOREO[i].cues){
    CHOREO[i].cues.forEach((c,ci)=>{ if(p>=c[0] && !firedCues.includes(ci)){
      firedCues.push(ci); c[1](); } }); }
  if(CHOREO[i] && CHOREO[i].tick) CHOREO[i].tick(p);
  update();
  requestAnimationFrame(pbFrame);
}

function playSection(idx, continuingAll){
  if(pendingAdvanceTimer){ clearTimeout(pendingAdvanceTimer); pendingAdvanceTimer=null; }
  hideLessonTransition();
  if(!continuingAll) playAllMode = false;
  const sec = SECTIONS[idx];
  reset();
  playing=true; paused=false; curSeg=-1; activeSection=idx;
  setControlsFrozen(true);
  updateTopicButtons();
  if (audio.getAttribute('data-cur-src') !== sec.audioSrc){
    audio.setAttribute('data-cur-src', sec.audioSrc);
    audio.src = sec.audioSrc;
  }
  audio.currentTime = TIMING[sec.startIdx].start;
  audio.play().then(()=>requestAnimationFrame(pbFrame)).catch(e=>{
    // Bug fix (2026-10-05, found while testing Play All's own pause): calling
    // audio.pause() while THIS play() promise is still pending (e.g. pausing
    // a lesson within the first instant of starting it) rejects it with a
    // normal, expected AbortError -- "interrupted by a call to pause()." That
    // isn't a real playback failure; without this check it fell into the
    // same branch as one and stomped the pause that was already correctly in
    // progress (playing/paused/playAllMode all got reset here, after
    // pbPauseToggle() had already set them for the pause), 10-30% of the way
    // into Play All testing. Genuine failures (e.g. NotAllowedError) still
    // reset normally.
    if (e.name === 'AbortError') return;
    playing=false; activeSection=-1; playAllMode=false;
    setControlsFrozen(false);
    updateTopicButtons();
    document.getElementById('pb-status').textContent=' audio failed to load'; });
}

function playAllAdvance(nextIdx){
  showLessonTransition(nextIdx);
  updateTopicButtons();
  pendingAdvanceTimer = setTimeout(()=>{
    pendingAdvanceTimer = null;
    playSection(nextIdx, true);
  }, LESSON_TRANSITION_MS);
}

function playAllFinish(){
  showLessonTransition(-1);
  updateTopicButtons();
  pendingAdvanceTimer = setTimeout(()=>{
    pendingAdvanceTimer = null;
    hideLessonTransition();
    playAllMode = false;
    setControlsFrozen(false);
    updateTopicButtons();
    setInput(0); focus(); hl(); update();
  }, LESSON_TRANSITION_MS);
}

function playAllToggle(){
  if(playAllMode){ pbPauseToggle(); return; }
  playAllMode = true;
  playAllAdvance(0);
}

function stopPlayback(){
  if(pendingAdvanceTimer){ clearTimeout(pendingAdvanceTimer); pendingAdvanceTimer=null; }
  hideLessonTransition();
  playAllMode = false;
  pbStop();
}