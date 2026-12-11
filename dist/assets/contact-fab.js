/* FABRIOZA contact launcher.
 *
 * One floating button that opens the contact channels, replacing the three
 * that used to stack up the right edge of the homepage.
 *
 * The MARKUP lives in index.html, not here, and that is deliberate:
 * home-static.js binds the on-site chat with a single synchronous
 * `$('[data-fab="chat-open"]')` at load and returns early if it finds
 * nothing. A menu built by this script would appear after that query had
 * already run, and the chat button would silently stop working. So the rows
 * are in the HTML and this file only opens and closes them.
 *
 * Adding a channel is therefore one <a> in index.html - no change here.
 */
(function () {
  'use strict';

  var root = document.querySelector('[data-fz-cfab]');
  if (!root) { return; }

  var toggle = root.querySelector('.fz-cfab__toggle');
  var menu = root.querySelector('.fz-cfab__menu');
  if (!toggle || !menu) { return; }

  function isOpen() { return !menu.hidden; }

  function setOpen(open) {
    menu.hidden = !open;
    toggle.setAttribute('aria-expanded', open ? 'true' : 'false');
    toggle.setAttribute('aria-label', open ? 'Close contact options' : 'Contact us');
  }

  setOpen(false);

  toggle.addEventListener('click', function (e) {
    e.stopPropagation();
    setOpen(!isOpen());
    if (isOpen()) {
      var first = menu.querySelector('.fz-cfab__item');
      if (first) { first.focus(); }
    }
  });

  /* Close after a choice. The chat row is NOT special-cased: home-static.js
     has its own listener on it, and both run - ours closes the menu, theirs
     opens the panel. */
  menu.addEventListener('click', function () { setOpen(false); });

  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape' && isOpen()) {
      setOpen(false);
      toggle.focus();
    }
  });

  document.addEventListener('click', function (e) {
    if (isOpen() && !root.contains(e.target)) { setOpen(false); }
  });

  /* Leaving the last row with Tab closes it, so keyboard focus is never
     parked inside an invisible menu further down the page. */
  root.addEventListener('focusout', function (e) {
    if (isOpen() && !root.contains(e.relatedTarget)) { setOpen(false); }
  });
}());
