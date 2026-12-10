/* ============================================================
   DESKTOP INSTRUMENT PLACEMENT -- the 657's, verbatim.

   This is the part of the 657 that took the most rounds to get right,
   and it is not reproducible by eye. The shape of the answer:

     * the real estate is the page margin OUTSIDE the SVG's rendered
       box, not a sliver inside the drawing;
     * the canvas is defined SYMMETRICALLY -- sheet inset on the left,
       the rail's reserved strip on the right -- or the actuator stops
       looking centred in it;
     * `inset*2` in leftW/rightW makes the breathing room cancel out
       instead of biasing one side;
     * both controls take ONE shared scale, floored, so they stay the
       same size as each other;
     * placeAt scales a whole control as one unit, label included;
     * a second pass levels the two <label> centres, because the cards
       are different heights and centring their boxes does not centre
       their text.

   Two numbers are the model's own and are read from the page:
   ADJ_CENTER_Y (the spring adjuster part's centre in SVG space) and
   NP_ANCHOR (the nameplate card's anchor point, optional). Everything
   else is the 657's. Do not re-derive any of it.
   ============================================================ */

function svgToScreen(x, y){
  const svg = document.getElementById('asm');
  const pt = svg.createSVGPoint();
  pt.x = x; pt.y = y;
  return pt.matrixTransform(svg.getScreenCTM());
}
function placeAt(id, cx, cy, scale){
  const el = document.getElementById(id);
  if (!el) return;
  el.style.left = cx+'px';
  el.style.top = cy+'px';
  el.style.transform = `translate(-50%,-50%) scale(${scale})`;
}
// Anchors a single point (not a centered rectangle) with the element's LEFT
// edge pinned there -- for the nameplate tab, which should read as attached
// to that point on the actuator and growing rightward from it, not centered
// on top of it.
function placeAnchor(id, x, y, pxOffset){
  const el = document.getElementById(id);
  if (!el) return;
  const p = svgToScreen(x, y);
  // pxOffset is real screen pixels, applied AFTER the svg->screen
  // conversion -- unlike shifting x in SVG-space, this stays a constant
  // on-screen amount no matter how large the SVG renders (see the call
  // site's note on why an SVG-space inset isn't scale-invariant here).
  el.style.left = (p.x + (pxOffset||0)) + 'px';
  el.style.top = p.y + 'px';
  el.style.transform = 'translate(0,-50%)';
}
// narrow, height-constrained to fit the drawing) doesn't come close to
// filling the viewport width. The real open space Franz pointed out is
// OUTSIDE the SVG's own rendered box entirely: page margin, not SVG margin.
// Positioning instruments there instead structurally cannot overlap the
// actuator (they're not even inside the SVG's bounding box) and uses the
// actual available room instead of a hand-verified sliver of it -- no more
// wall-coordinate bookkeeping needed at all for this.
/* Lifted out of layoutDesktopControls() verbatim on 2026-12-01 so a page
   with no instrument cards still gets its title centred on the drawing.
   The arithmetic is unchanged -- see the correction note it carries. */
function positionTitle(svgRect){
  // Correction (2026-09-29): center the title on the actuator's real
  // horizontal center (the same svgRect the instruments use), not on
  // whatever space happens to be left between #tb-brand and
  // #tb-provenance -- see the .tb-title CSS comment for why that
  // flex-centering was wrong. #titleblock is position:fixed, so it's the
  // containing block .tb-title's `left` resolves against.
  const tb = document.getElementById('titleblock');
  const tbTitle = document.querySelector('.tb-title');
  if (tb && tbTitle){
    const tbRect = tb.getBoundingClientRect();
    const figCenterX = (svgRect.left + svgRect.right) / 2;
    tbTitle.style.left = (figCenterX - tbRect.left) + 'px';
  }
}

function layoutDesktopControls(){
  if (window.innerWidth <= 700) return;
  /* TOLERATE ABSENCE -- added 2026-12-01, and it is NOT a re-derivation of
     any of the geometry below. A lesson that is not a drawing has no #asm,
     and a lesson that is a drawing still need not carry the 657's two
     instruments. Both were dereferenced unguarded, so the first page to
     ship an #asm without them would have thrown here and taken the rest of
     the layout pass with it. The 657 has all three and is unaffected. */
  const svgEl = document.getElementById('asm');
  if (!svgEl) return;
  const svgRect = svgEl.getBoundingClientRect();
  const inset = 28;   // breathing room from the canvas edge
  // Stage 1 (2026-09-28): the index rail eats real width from the right
  // margin when open (58px collapsed vs 330px open) -- subtracting it here
  // is what keeps the pressure gauge clear of it instead of being covered
  // when the rail opens. Reading the target CSS custom property (gated on
  // the body class) rather than #indexRail's live offsetWidth is
  // deliberate: offsetWidth mid-transition reflects whatever the rail's
  // width happens to be AT THAT INSTANT (still close to its old value
  // right when the toggle fires, since layoutAll() runs synchronously
  // before the 0.3s transition has progressed), which raced the gauge's
  // reposition against the rail's own animation and left it overlapped
  // once the transition finished widening past where the gauge had
  // already settled. The end-state constant is knowable up front, so read
  // that directly instead of a value that's still mid-flight.
  const rootCS = getComputedStyle(document.documentElement);
  const railW = parseFloat(document.body.classList.contains('rail-open')
    ? rootCS.getPropertyValue('--railw-open')
    : rootCS.getPropertyValue('--railw-collapsed'));
  // Round 7 (2026-10-01, Franz: "the space on the outside of the gauges is
  // less wide than the space between them and the actuator... the spring
  // adjuster is farther away than the pressure gauge... the actuator is
  // also not actually in the center of the canvas it is in"). Root cause,
  // confirmed by direct measurement: the right edge of "canvas" already
  // excluded the rail's reserved strip (window.innerWidth - railW), but the
  // left edge used the raw viewport edge (0) -- it never excluded its own
  // matching reserved strip, the --sheet-inset margin the bordered sheet
  // sits inside of (#sheetBorder). That inconsistency is also why the
  // actuator itself (centered by #sheetBorder's own CSS panel against
  // [sheet-inset, 1478]-equivalent bounds) didn't look centered against
  // naive left/right viewport edges -- both the actuator's centering and
  // the gauges' margins needed the SAME canvas definition, symmetric on
  // both sides, not raw-edge on the left and reserved-strip-excluded on
  // the right.
  const sheetInset = parseFloat(rootCS.getPropertyValue('--sheet-inset'));
  const canvasLeft = sheetInset, canvasRight = window.innerWidth - railW;
  // inset*2 (not inset) is deliberate: cx below is canvasLeft + inset +
  // leftW/2, which algebraically simplifies to the exact midpoint of
  // (canvasLeft, svgRect.left) only when leftW subtracts inset TWICE here --
  // inset is pure breathing-room styling, not a real deduction from the
  // centered position, and must cancel out completely rather than biasing
  // the result toward one side (same reasoning mirrored on the right).
  const leftW = Math.max(0, svgRect.left - canvasLeft - inset*2);
  const rightW = Math.max(0, canvasRight - svgRect.right - inset*2);
  const marginH = svgRect.height * 0.85;   // leave headroom top/bottom of the drawing's own height
  const adjEl = document.getElementById('adjCtl'), pressEl = document.getElementById('pressrow');
  /* The instrument placement below is the 657's two controls by id. A page
     without them keeps everything above (sheet metrics) and skips this. */
  if (!adjEl || !pressEl) { positionTitle(svgRect); return; }
  const adjScale = Math.min(1, leftW/adjEl.offsetWidth, marginH/adjEl.offsetHeight);
  const pressScale = Math.min(1, rightW/pressEl.offsetWidth, marginH/pressEl.offsetHeight);
  // Floor (2026-10-05, Franz: on a narrowed browser window -- well above the
  // 700px mobile breakpoint, e.g. a half-width monitor -- these "scale to
  // whatever margin is left" controls shrink toward 0 and can become
  // genuinely illegible or invisible, a real problem for an external
  // reviewer whose window size this page has no control over). leftW/rightW
  // are the ONLY things that shrink as the window narrows -- adjEl/pressEl's
  // own offsetWidth/offsetHeight are the controls' fixed natural CSS size,
  // unaffected by viewport width -- so a floor on the resulting fraction is
  // a real, constant minimum pixel size, not a guess. Below this floor the
  // controls stay legible by overlapping their margin (and, at extreme
  // widths, the drawing itself) rather than continuing to shrink to nothing
  // -- a readable control slightly crowding its neighbor beats an invisible
  // one every time.
  const MIN_CONTROL_SCALE = 0.6;
  const sharedScale = Math.max(MIN_CONTROL_SCALE, Math.min(adjScale, pressScale));
  // Vertically, still centered on the real adjuster part (sp-adj-g,
  // y1068-1386, center ~1227) -- that part of round 6 still holds. Pressure
  // matches the same height for a clean, symmetric, drafting-sheet-style
  // composition, since it has no equivalent single part to align to.
  const cy = svgToScreen(0, ADJ_CENTER_Y).y;
  placeAt('adjCtl', canvasLeft + inset + leftW/2, cy, sharedScale);
  placeAt('pressrow', svgRect.right + inset + rightW/2, cy, sharedScale);
  // Correction (2026-09-29): placeAt centers each .ctl's whole box at the
  // same cy, but adjCtl and pressrow aren't the same total height (pressrow
  // has a digital-readout line between its gauge and its slider that adjCtl
  // has no counterpart for) -- so centering both boxes at the same cy lands
  // their <label> text at different Y coordinates even though the boxes
  // themselves are level. Franz: "the vertical location of where it says
  // diaphragm pressure and where it says spring adjuster are not the same."
  // Fixed with a corrective second pass on the real rendered label
  // positions rather than trying to match the two cards' total heights --
  // robust to any future content difference between them.
  const adjLabelR = adjEl.querySelector('label').getBoundingClientRect();
  const pressLabelR = pressEl.querySelector('label').getBoundingClientRect();
  const labelDelta = (pressLabelR.top + pressLabelR.height/2) - (adjLabelR.top + adjLabelR.height/2);
  if (Math.abs(labelDelta) > 0.5) {
    adjEl.style.top = (cy + labelDelta/2) + 'px';
    pressEl.style.top = (cy - labelDelta/2) + 'px';
  }
  // The nameplate tab itself is drawn natively into #asm (see <g
  // id="npTab">), so it can't misalign with the wall next to it -- only the
  // pop-out CARD is an HTML overlay needing placement, anchored just past
  // the tab's own right edge.
  // Optional: a model with no nameplate card simply has no #npCard,
  // and placeAnchor already returns on a missing element.
  if (typeof NP_ANCHOR !== 'undefined')
    placeAnchor('npCard', NP_ANCHOR[0], NP_ANCHOR[1], NP_ANCHOR[2]||0);
  positionTitle(svgRect);
}
// #valveRow stays a DOM child of #ctrlbar/#panel (mobile needs it there,
