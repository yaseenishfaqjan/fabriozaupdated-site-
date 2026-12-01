/* Mobile drawer for the shared site nav. One file for every page.
   Kept dependency-free and deferred: this runs on 160 pages and the
   complaint that started this work was that the site is slow. */
(function () {
  var nav = document.querySelector('.fz-nav');
  if (!nav) return;
  var btn = nav.querySelector('.fz-nav__toggle');
  var menu = nav.querySelector('.fz-nav__menu');
  if (!btn || !menu) return;

  function setOpen(open) {
    menu.classList.toggle('is-open', open);
    btn.setAttribute('aria-expanded', open ? 'true' : 'false');
  }
  btn.addEventListener('click', function () {
    setOpen(btn.getAttribute('aria-expanded') !== 'true');
  });
  // Escape closes and returns focus to the control that opened it
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape' && btn.getAttribute('aria-expanded') === 'true') {
      setOpen(false); btn.focus();
    }
  });
  // a tap outside the drawer closes it
  document.addEventListener('click', function (e) {
    if (btn.getAttribute('aria-expanded') === 'true' && !nav.contains(e.target)) setOpen(false);
  });
  // reset when resizing back to desktop, or the drawer stays latched open
  var t;
  window.addEventListener('resize', function () {
    clearTimeout(t);
    t = setTimeout(function () { if (window.innerWidth > 900) setOpen(false); }, 120);
  });
})();

/* Category mega-menu. Appended rather than merged into the drawer module
   above on purpose: that module works on 154 pages and has nothing to do
   with these panels, so it is left byte-identical and reviewable.

   ONE BEHAVIOUR PER BREAKPOINT, decided by matchMedia and not by a resize
   handler: above 900px a panel opens on hover AND on click (hover alone is
   unusable with a keyboard, click alone is unusual on a desktop bar); at or
   below 900px the panels are accordions inside the drawer and hover must do
   nothing at all, because on a touch screen the first tap would otherwise
   register as a hover and the second as a close. */
(function () {
  var nav = document.querySelector('.fz-nav');
  if (!nav) return;
  var drops = [].slice.call(nav.querySelectorAll('.fz-nav__drop'));
  if (!drops.length) return;

  var MOBILE = window.matchMedia('(max-width:900px)');
  var hoverTimer;

  function isMobile() {
    return MOBILE.matches;
  }

  function setOpen(drop, open) {
    var btn = drop.querySelector('.fz-nav__droptog');
    if (open) drop.setAttribute('data-open', '');
    else drop.removeAttribute('data-open');
    if (btn) btn.setAttribute('aria-expanded', open ? 'true' : 'false');
  }

  function closeAll(except) {
    drops.forEach(function (d) { if (d !== except) setOpen(d, false); });
  }

  drops.forEach(function (drop) {
    var btn = drop.querySelector('.fz-nav__droptog');
    if (!btn) return;

    btn.addEventListener('click', function (e) {
      e.preventDefault();
      e.stopPropagation();
      var open = btn.getAttribute('aria-expanded') === 'true';
      closeAll(drop);
      setOpen(drop, !open);
    });

    // Desktop hover. The close is delayed because the gap between the
    // trigger and the panel is crossed by the pointer, and an instant
    // close there makes the menu impossible to reach.
    drop.addEventListener('mouseenter', function () {
      if (isMobile()) return;
      clearTimeout(hoverTimer);
      closeAll(drop);
      setOpen(drop, true);
    });
    drop.addEventListener('mouseleave', function () {
      if (isMobile()) return;
      clearTimeout(hoverTimer);
      hoverTimer = setTimeout(function () { setOpen(drop, false); }, 180);
    });

    // Tabbing out of the last link in a panel closes it. Without this a
    // keyboard user leaves an open panel covering the page behind them.
    drop.addEventListener('focusout', function (e) {
      if (isMobile()) return;
      if (!drop.contains(e.relatedTarget)) setOpen(drop, false);
    });
  });

  document.addEventListener('keydown', function (e) {
    if (e.key !== 'Escape') return;
    var open = nav.querySelector('.fz-nav__drop[data-open]');
    if (!open) return;
    var btn = open.querySelector('.fz-nav__droptog');
    setOpen(open, false);
    if (btn) btn.focus();
  });

  document.addEventListener('click', function (e) {
    if (!nav.contains(e.target)) closeAll(null);
  });

  // Crossing the breakpoint leaves a panel latched in the wrong mode - an
  // accordion left open becomes a desktop panel pinned over the page.
  (MOBILE.addEventListener ? MOBILE.addEventListener.bind(MOBILE, 'change')
                           : MOBILE.addListener.bind(MOBILE))(function () {
    closeAll(null);
  });
})();
