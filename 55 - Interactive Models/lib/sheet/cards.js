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
      stage.appendChild(box);
      cardVideo = v;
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
    var finish = function(){ n.classList.remove('playing'); setActions(after); };
    cardVideo.addEventListener('ended', finish, {once:true});
    cardVideo.addEventListener('error', function(){
      /* A missing or unplayable file must not strand the learner on a
         card with no way forward. */
      n.classList.remove('playing');
      setActions(after);
    }, {once:true});
    var p = cardVideo.play();
    if (p && p.catch) p.catch(function(){ finish(); });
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
