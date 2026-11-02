/* ============================================================
   THE CARD LAYER -- four roles on one full-window surface.

   See cards.css for why this exists. In short: the 657's
   #lessonTransition was the right mechanism (a fixed layer that
   covers the model, fades, and holds for a beat) scoped to one
   job (a between-lessons title). A lesson SET also needs an
   opening, an ending, and somewhere to report a result, and
   those are the same surface wearing different clothes.

   HOW A CARD IS DESCRIBED. One object, every field optional
   except role:

     Cards.show({
       role:    'intro' | 'step' | 'outro' | 'result',
       kicker:  small uppercase line above the title,
       title:   the one big line,
       body:    a string, or an array of strings -> paragraphs,
       score:   {value, units, verdict, band, target, attempts, code},
       actions: [{label, primary, onClick}],
       dwellMs: auto-advance after this long,
       onDwell: what to call when it elapses
     })

   DWELL AND ACTIONS ARE EXCLUSIVE BY DESIGN. A card that both
   auto-advances and offers a button races itself: the viewer
   reaches for "Begin" while a timer is already starting the
   lesson, and whichever wins is arbitrary. So Play All (a
   continuous watch) uses dwell with no actions, and the Course
   (a stepped flow) uses actions with no dwell. show() throws if
   given both, because the failure is otherwise invisible until
   someone is mid-click.

   THE TIMER IS OWNED HERE. The 657 kept pendingAdvanceTimer in
   page scope and cancelled it from three places (a row click,
   the stop button, playSection). Every one of those is really
   "a card is no longer the thing in front of the viewer", which
   is hide(). So hide() cancels, and callers stop having to
   remember -- a stale timer firing LESSON_TRANSITION_MS later
   with the ORIGINAL chain's intent is the exact bug the old
   comment describes.
   ============================================================ */
var Cards = (function(){
  var el = null;          // #cardLayer, resolved lazily
  var timer = null;       // the dwell timer, if a card set one
  var lastFocus = null;   // what had focus before an interactive card
  var cardVideo = null;   // the presenter <video> on the current card, if any
  /* Height of the browser's own control bar along the bottom of a
     <video controls>. Taps inside it belong to that bar. */
  var NATIVE_CONTROLS_PX = 44;
  /* A phone held sideways. Matches the stylesheet's own landscape rule
     so the two cannot drift apart. */
  var PHONE_LANDSCAPE = '(max-height:540px) and (orientation:landscape)';

  /* REAL FULLSCREEN, NOT A BIGGER BOX. Filling the viewport is not the
     same as filling the screen: on an iPhone held sideways the browser
     keeps its own chrome, so the 390px-tall viewport the page is handed
     is really about 330px of an 844x390 screen, and a 16:9 frame fitted
     to it covers 69% of what the viewer is looking at. No amount of CSS
     reaches the other 31% -- that space belongs to the browser, and only
     the Fullscreen API asks for it.
     (Even then a 16:9 frame in a 2.16:1 screen tops out near 82%. The
     rest is the aspect ratio, and closing it means cropping the
     presenter's head, so it stays.)
     The whole card layer goes fullscreen, not just the frame, so Skip
     stays reachable inside it. iOS Safari refuses element fullscreen
     and gets its native video player instead -- which is the thing iOS
     users expect anyway, and it brings its own Done button. */
  function fullscreenOn(){
    return document.fullscreenElement || document.webkitFullscreenElement ||
           /* iOS puts the VIDEO in its native player and never sets
              document.fullscreenElement, so asking that alone reports
              "not fullscreen" while the viewer is watching fullscreen. */
           (cardVideo && cardVideo.webkitDisplayingFullscreen ? cardVideo : null) ||
           null;
  }

  /* CAN THIS PAGE GO FULLSCREEN AT ALL? Not a style question -- a
     permission one. document.fullscreenEnabled is false inside an iframe
     that was not granted the fullscreen permission, and an artifact is
     served to the viewer inside exactly such a frame. Asking anyway
     gets a rejected promise and leaves a control on the screen that
     does nothing, which is worse than no control at all (Franz,
     2026-10-27: "There is just a full screen button in the screen that
     doesn't even work").
     iOS is the exception that has to be asked separately: iPhone Safari
     supports no element fullscreen whatsoever, so fullscreenEnabled is
     meaningless there, and the native video player is the real answer. */
  function fullscreenAvailable(){
    if (document.fullscreenEnabled === true) return true;
    if (document.webkitFullscreenEnabled === true) return true;
    if (cardVideo && typeof cardVideo.webkitEnterFullscreen === 'function') return true;
    return false;
  }
  /* The control only exists where it does something. Called once the
     video is built, and again after a press that turned out to be
     refused -- a permission can be denied at the moment of use even
     when the flag above said yes. */
  function markFullscreenReady(){
    var n = node(); if (!n) return;
    var box = n.querySelector('.card-video');
    if (box) box.classList.toggle('fs-ready', fullscreenAvailable());
  }
  function nativeVideoFullscreen(){
    if (cardVideo && cardVideo.webkitEnterFullscreen){
      try { cardVideo.webkitEnterFullscreen(); return true; } catch(e){}
    }
    return false;
  }
  function toggleFullscreen(){
    if (fullscreenOn()){
      var exit = document.exitFullscreen || document.webkitExitFullscreen;
      if (exit) try { exit.call(document); } catch(e){}
      return;
    }
    var n = node();
    /* Every refusal falls through to the next route, and a refusal that
       runs out of routes RETIRES the control instead of leaving it on
       screen to be pressed again. */
    var giveUp = function(){
      if (!nativeVideoFullscreen()) {
        var box = n.querySelector('.card-video');
        if (box) box.classList.remove('fs-ready');
      }
    };
    if (n.requestFullscreen){
      var p;
      try { p = n.requestFullscreen(); } catch(e){ giveUp(); return; }
      if (p && p.catch) p.catch(giveUp);
    } else if (n.webkitRequestFullscreen){
      try { n.webkitRequestFullscreen(); } catch(e){ giveUp(); return; }
    } else {
      giveUp(); return;
    }
    /* A promise that resolves is not proof the viewer is in fullscreen;
       check the document a moment later and retire the control if
       nothing happened. */
    setTimeout(function(){ if (!fullscreenOn()) giveUp(); }, 900);
  }

  function media0(spec){ return spec.media || {}; }

  function node(){
    if (!el) el = document.getElementById('cardLayer');
    if (!el) throw new Error('cards.js: no #cardLayer in the page');
    return el;
  }

  function clearTimer(){
    if (timer !== null){ clearTimeout(timer); timer = null; }
  }

  /* Paragraphs, not innerHTML. Card copy is authored in the
     model file and is therefore ours, but it is still CONTENT,
     and content that reaches the DOM as markup is a habit that
     only has to be wrong once. */
  function paragraphs(into, body){
    into.textContent = '';
    if (!body) return;
    var lines = (typeof body === 'string') ? [body] : body;
    for (var i = 0; i < lines.length; i++){
      var p = document.createElement('p');
      p.textContent = lines[i];
      into.appendChild(p);
    }
  }

  function meta(into, score){
    into.textContent = '';
    var rows = [];
    if (score.target !== undefined && score.band !== undefined){
      /* Print the target to the band's own precision. A target of 3
         beside a band of 0.1 read as "3 +/- 0.1 psig", which quietly
         claims less precision than the task actually demands. */
      var dp = (String(score.band).split('.')[1] || '').length;
      rows.push(['Target', Number(score.target).toFixed(dp) + ' +/- ' + score.band +
                           (score.units ? ' ' + score.units : '')]);
    }
    if (score.attempts !== undefined)
      rows.push(['Attempts', String(score.attempts)]);
    for (var i = 0; i < rows.length; i++){
      var d = document.createElement('div');
      var k = document.createElement('span'); k.className = 'k'; k.textContent = rows[i][0];
      var v = document.createElement('span'); v.className = 'v'; v.textContent = rows[i][1];
      d.appendChild(k); d.appendChild(v); into.appendChild(d);
    }
  }

  /* One action row, built the same way wherever it is needed --
     show() puts it on a fresh card, setActions() swaps it in place
     when a card changes state. */
  function buildActions(acts){
    var row = document.createElement('div');
    row.className = 'card-actions';
    for (var i = 0; i < acts.length; i++){
      (function(a){
        var btn = document.createElement('button');
        btn.type = 'button';
        btn.className = 'card-btn' + (a.primary ? ' primary' : '')
                      + (a.brand ? ' brand' : '');
        btn.textContent = a.label;
        btn.addEventListener('click', function(){
          /* play:true keeps the card up and runs its presenter instead
             of dismissing. Everything else hides FIRST, because every
             other action either starts a lesson or resets the model,
             and both want the card gone before they run -- covering
             benchReset()'s snap is the whole reason this layer exists. */
          if (a.play){ playCard(a); return; }
          hide();
          if (a.onClick) a.onClick();
        });
        row.appendChild(btn);
      })(acts[i]);
    }
    return row;
  }

  function show(spec){
    if (!spec || !spec.role) throw new Error('cards.js: show() needs a role');
    if (spec.actions && spec.actions.length && spec.dwellMs)
      throw new Error('cards.js: a card cannot have both actions and dwellMs -- ' +
                      'the timer and the click race each other (role: ' + spec.role + ')');

    var n = node();
    clearTimer();
    n.className = '';                       // drop any previous role/state
    n.classList.add('role-' + spec.role);
    /* ground:"white" tells the card to meet a white-background
       recording halfway -- see cards.css. */
    if (media0(spec).ground) n.classList.add('ground-' + media0(spec).ground);

    /* The media stage sits BEHIND the text column and is rebuilt per
       card. It holds a hero still and, optionally, a presenter video
       that replaces it when the card starts playing. */
    var stage = n.querySelector('.card-stage');
    if (!stage){
      stage = document.createElement('div');
      stage.className = 'card-stage';
      n.insertBefore(stage, n.firstChild);
    }
    stage.textContent = '';
    cardVideo = null;
    var media = spec.media || {};
    if (media.hero){
      var img = document.createElement('img');
      img.className = 'card-hero';
      img.src = media.hero;
      img.alt = media.heroAlt || '';
      stage.appendChild(img);
    }
    if (media.video){
      var box = document.createElement('div');
      box.className = 'card-video';
      var v = document.createElement('video');
      v.src = media.video;
      v.preload = 'auto';
      v.playsInline = true;
      v.setAttribute('playsinline', '');
      /* Cues, not a file. A <track src> is a fetch, and over file:// the
         browser blocks it -- so captions handed to this card arrive as an
         array of [start, end, text], already parsed by the page. */
      if (media.cues && media.cues.length){
        var Cue = window.VTTCue || window.TextTrackCue;
        var tt = v.addTextTrack('captions', 'English', 'en');
        for (var ci = 0; ci < media.cues.length; ci++){
          /* Same hand-wrapping as the model's setCaptions -- see the
             note there. A renderer that clips instead of wrapping is not
             worth arguing with. */
          var txt = media.cues[ci][2];
          if (typeof wrapCueText === 'function') txt = wrapCueText(txt, 38);
          var cu = new Cue(media.cues[ci][0], media.cues[ci][1], txt);
          /* Clear of the Emerson mark burned into the bottom of the
             frame -- see the same lift in the model's setCaptions(). */
          try {
            cu.snapToLines = false; cu.line = 86; cu.align = 'center';
            cu.size = 96; cu.position = 50;
          }
          catch(e){}
          tt.addCue(cu);
        }
        /* Off until asked for. The native controls carry a captions
           button, so there is a way to turn them on without the card
           growing one of its own. */
        tt.mode = 'hidden';
      }
      v.controls = true;          /* so the viewer can turn captions on */
      box.appendChild(v);
      /* The control is a child of the FRAME, so it travels with it --
         into fullscreen and back out -- instead of being positioned
         against a page that is no longer the thing on screen. */
      var fs = document.createElement('button');
      fs.type = 'button';
      fs.className = 'card-fs';
      fs.setAttribute('aria-label', 'Full screen');
      fs.addEventListener('click', function(e){ e.stopPropagation(); toggleFullscreen(); });
      box.appendChild(fs);
      stage.appendChild(box);
      cardVideo = v;
      /* After cardVideo is set: the iOS test needs the element. */
      markFullscreenReady();
    }

    var inner = n.querySelector('.card-inner');
    inner.textContent = '';

    if (spec.logo){
      var lg = document.createElement('img');
      lg.className = 'card-logo';
      lg.src = spec.logo;
      lg.alt = spec.logoAlt || '';
      inner.appendChild(lg);
    }
    /* THE SAME MARK IN TWO COLOURWAYS. The cover is white and takes the
       2-colour corporate logo; playback runs on the themed ground, which
       in dark mode is near-black, and the dark wordmark disappeared into
       it (Franz, 2026-10-23: "dark logo on dark background"). Both are
       rendered and the CSS shows whichever the state calls for --
       swapping an <img> src from a stylesheet is not a thing, and a
       filter would fake a colourway Emerson already publishes. */
    if (spec.logoLight){
      var lgl = document.createElement('img');
      lgl.className = 'card-logo card-logo-light';
      lgl.src = spec.logoLight;
      lgl.alt = '';
      lgl.setAttribute('aria-hidden', 'true');
      inner.appendChild(lgl);
    }
    if (spec.kicker){
      var k = document.createElement('div');
      k.className = 'card-kicker'; k.textContent = spec.kicker;
      inner.appendChild(k);
    }
    if (spec.title){
      var t = document.createElement('div');
      t.className = 'card-title'; t.textContent = spec.title;
      inner.appendChild(t);
    }
    if (spec.score){
      var s = spec.score;
      if (s.value !== undefined){
        var sc = document.createElement('div');
        sc.className = 'card-score';
        var val = document.createElement('span'); val.className = 'val';
        val.textContent = s.value;
        sc.appendChild(val);
        if (s.units){
          var u = document.createElement('span'); u.className = 'unit';
          u.textContent = s.units; sc.appendChild(u);
        }
        inner.appendChild(sc);
      }
      if (s.verdict){
        var vd = document.createElement('div');
        vd.className = 'card-verdict ' + (s.passed ? 'pass' : 'fail');
        vd.textContent = s.verdict;
        inner.appendChild(vd);
      }
      var m = document.createElement('div');
      m.className = 'card-meta'; meta(m, s);
      if (m.childNodes.length) inner.appendChild(m);
    }
    if (spec.body){
      var b = document.createElement('div');
      b.className = 'card-body'; paragraphs(b, spec.body);
      inner.appendChild(b);
    }
    /* A numbered contents list -- what this thing actually holds.
       Authored by the model, because the names are its SECTIONS. */
    if (spec.list && spec.list.length){
      var ul = document.createElement('ul');
      ul.className = 'card-list';
      for (var li = 0; li < spec.list.length; li++){
        var row = document.createElement('li');
        var item = spec.list[li];
        /* An item may be a plain string, which numbers itself in order, or
           {n, text} when the caller's numbering is not 1..N -- the course
           outro lists lessons 2, 3 and 4, and counting them 01-03 renamed
           the learner's own lessons under them. */
        var num = document.createElement('span');
        num.className = 'n';
        num.textContent = (item && item.n !== undefined)
          ? ('0' + item.n).slice(-2) : ('0' + (li + 1)).slice(-2);
        var lab = document.createElement('span');
        lab.textContent = (item && item.text !== undefined) ? item.text : item;
        row.appendChild(num); row.appendChild(lab); ul.appendChild(row);
      }
      inner.appendChild(ul);
    }
    if (spec.metaline){
      var ml = document.createElement('div');
      ml.className = 'card-metaline'; ml.textContent = spec.metaline;
      inner.appendChild(ml);
    }
    if (spec.score && spec.score.code){
      var c = document.createElement('div');
      c.className = 'card-code'; c.textContent = spec.score.code;
      inner.appendChild(c);
    }

    var acts = spec.actions || [];
    if (acts.length){
      inner.appendChild(buildActions(acts));
      n.classList.add('interactive');
    }

    n.classList.add('visible');
    /* aria-hidden tracks whether the card is the thing in front
       of the viewer. An interactive card must NOT be hidden from
       assistive tech -- it owns the only way forward. */
    n.setAttribute('aria-hidden', acts.length ? 'false' : 'true');
    if (acts.length){
      lastFocus = document.activeElement;
      var first = n.querySelector('.card-btn');
      if (first) first.focus();
    }

    if (spec.dwellMs){
      timer = setTimeout(function(){
        timer = null;
        if (spec.onDwell) spec.onDwell();
      }, spec.dwellMs);
    }
    return n;
  }

  /* Start the card's presenter and swap the actions for whatever
     follows it. If there is no video -- which is the state the page
     is in before a render has been paid for -- this goes straight to
     the finished actions, so the whole flow is testable with nothing
     rendered yet. That is deliberate: a page that cannot be finished
     without spending credits cannot be reviewed before spending them. */
  function playCard(action){
    var n = node();
    var after = action.then || [];
    if (!cardVideo){ setActions(after); return; }
    n.classList.add('playing');
    setActions(action.whilePlaying || []);
    var finish = function(){
      n.classList.remove('playing');
      n.classList.remove('vpaused');
      /* Never strand the viewer in a fullscreen layer with no video in
         it -- the card has moved on and the frame is gone. */
      if (fullscreenOn()){
        var exit = document.exitFullscreen || document.webkitExitFullscreen;
        if (exit) try { exit.call(document); } catch(e){}
      }
      setActions(after);
    };

    /* TAP THE PICTURE TO PAUSE. Everyone tries it first, and on the
       intro card nothing happened at all (Franz, 2026-10-26: "The video
       cannot be paused by tapping the video either"). Two faults, not
       one: the stylesheet left pointer-events:none on the frame -- which
       killed the NATIVE control bar along with the tap -- and no handler
       was ever bound here. The lesson player has had one since the 23rd;
       this card never got it.

       The bottom strip is deliberately exempt. That is where the native
       controls live, and toggling there as well would race that bar's
       own play button -- press once, pause and resume in the same tick,
       picture never stops. */
    if (!cardVideo.__tapToPause){
      cardVideo.__tapToPause = true;
      /* STAND DOWN IF THE BROWSER ALREADY DID IT. Desktop Chrome toggles
         play/pause itself when the picture of a <video controls> is
         clicked; a phone does not -- it shows and hides the control bar
         instead. Toggling unconditionally therefore worked on a phone
         and did exactly nothing on a PC, because two toggles in one
         click cancel out (Franz, 2026-10-28: "The play button on the
         intro does not work in the browser, but the play controls for
         the video work").
         So the state is sampled before the press and read back after
         the browser has had its turn: if it changed, the browser
         handled it; if it did not, we do. No browser sniffing -- the
         question asked is what actually happened. */
      cardVideo.addEventListener('click', function(e){
        var r = cardVideo.getBoundingClientRect();
        if (e.clientY > r.bottom - NATIVE_CONTROLS_PX) return;
        /* Sampled HERE, inside the listener. The browser's own toggle is
           the click's default action, which runs after dispatch, so this
           reads the state before the browser has touched it. Sampling on
           pointerdown instead looked equivalent and was not: a synthetic
           click -- a test, a keyboard activation -- has no pointerdown,
           so the sample came back undefined and the guard below bailed
           every time, which silently disabled the tap on phones. */
        var before = cardVideo.paused;
        /* After the click's default action, not during it. */
        setTimeout(function(){
          if (cardVideo.paused !== before) return;   /* the browser took it */
          if (cardVideo.paused) {
            var q = cardVideo.play(); if (q && q.catch) q.catch(function(){});
          } else cardVideo.pause();
        }, 0);
      });
      /* Driven by the media element, not by the handler, so the glyph is
         right no matter what paused it -- a tap, the control bar, or the
         phone taking a call. */
      cardVideo.addEventListener('play',  function(){ node().classList.remove('vpaused'); });
      cardVideo.addEventListener('pause', function(){ node().classList.add('vpaused'); });
    }
    cardVideo.addEventListener('ended', finish, {once:true});
    cardVideo.addEventListener('error', function(){
      /* A missing or unplayable file must not strand the learner on a
         card with no way forward. */
      n.classList.remove('playing');
      setActions(after);
    }, {once:true});
    var p = cardVideo.play();
    if (p && p.catch) p.catch(function(){ finish(); });
    /* Started from a phone already sideways, take the screen now. The
       press that got here IS the user gesture the API requires -- and a
       later rotation is not one, so a viewer who turns the phone
       mid-sentence has to use the control. Nothing can be done about
       that; browsers will not grant fullscreen to an orientation
       change, and should not. */
    try {
      if (window.matchMedia && window.matchMedia(PHONE_LANDSCAPE).matches && !fullscreenOn())
        toggleFullscreen();
    } catch(e){}
  }

  /* Replace the action row in place. Used by playCard so the card
     changes state without being torn down and rebuilt under the
     viewer's cursor. */
  function setActions(acts){
    var n = node();
    var inner = n.querySelector('.card-inner');
    var row = inner.querySelector('.card-actions');
    if (row) row.parentNode.removeChild(row);
    if (!acts || !acts.length){ n.classList.remove('interactive'); return; }
    inner.appendChild(buildActions(acts));
    n.classList.add('interactive');
    n.setAttribute('aria-hidden', 'false');
    var first = n.querySelector('.card-btn');
    if (first) first.focus();
  }

  function hide(){
    clearTimer();
    var n = node();
    /* Stop the presenter. A card dismissed mid-sentence must not keep
       talking from behind the model. */
    if (cardVideo){ try { cardVideo.pause(); } catch(e){} }
    n.classList.remove('playing');
    n.classList.remove('visible');
    n.classList.remove('interactive');
    n.setAttribute('aria-hidden', 'true');
    if (lastFocus && lastFocus.focus){
      try { lastFocus.focus(); } catch(e){ /* element may be gone */ }
    }
    lastFocus = null;
  }

  function visible(){
    return !!el && el.classList.contains('visible');
  }

  /* The original interstitial, preserved exactly: "Lesson N of
     M" over the name, no actions, auto-advance. Kept as a named
     helper because it is the one role with a fixed shape -- the
     other three are authored per model. */
  function step(idx, total, name, dwellMs, onDwell){
    return show({
      role: 'step',
      kicker: 'Lesson ' + (idx + 1) + ' of ' + total,
      title: name,
      dwellMs: dwellMs,
      onDwell: onDwell
    });
  }

  return { show: show, hide: hide, visible: visible, step: step };
})();
