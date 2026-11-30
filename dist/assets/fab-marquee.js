/* Put the capability marquee where it belongs: directly under the hero.
 *
 * WHY THIS FILE HAS TO EXIST. The homepage is a React app in <div id="root">
 * that owns NAV -> MAIN -> FOOTER, and there is no React source for this site
 * anywhere on disk or in the repo - dist/ is a built payload, 0 .tsx files are
 * tracked. So a static block injected by build-marquee.py can only land
 * OUTSIDE the root, which in practice means underneath the app's own footer.
 * Measured: that is exactly where it rendered, below the footer and above the
 * custom-fabric section, which is not a capability bar, it is a basement.
 *
 * So the markup ships in its correct place in the document for anyone without
 * JavaScript (still visible, still twelve internal links), and this file moves
 * it under the hero once React has mounted.
 *
 * WHY A MUTATION OBSERVER AND NOT A ONE-SHOT MOVE. Tested by hand first: the
 * node survived scrolling and a resize. That is not proof. React reconciles
 * its own children and generally leaves a foreign node alone, but if <main>
 * ever re-renders its child list the strip can be stranded or dropped, and the
 * failure would be silent and intermittent - the worst kind to debug later.
 * place() is idempotent and returns early when the strip is already correct,
 * so the observer firing on our own insertion is a no-op rather than a loop.
 */
(function () {
  'use strict';

  function place() {
    var mq = document.querySelector('.fab-mq');
    if (!mq) return false;
    var main = document.querySelector('#root main');
    if (!main) return false;
    var hero = main.firstElementChild;
    if (!hero) return false;
    // Already in the right place - do nothing. This early return is what
    // makes the observer below safe to leave running.
    if (mq.previousElementSibling === hero && mq.parentElement === main) {
      return true;
    }
    hero.insertAdjacentElement('afterend', mq);
    return true;
  }

  function start() {
    place();

    // React may not have mounted yet. Poll briefly rather than guess a delay;
    // stop once <main> exists and the strip is seated, and give up after 10s
    // so a failed hydration does not leave a timer running forever.
    var tries = 0;
    var iv = setInterval(function () {
      var ok = place();
      if ((ok && ++tries > 4) || ++tries > 40) clearInterval(iv);
    }, 250);

    // Keep it seated for the life of the page.
    var main = document.querySelector('#root main');
    if (main && window.MutationObserver) {
      new MutationObserver(function () { place(); })
        .observe(main, { childList: true });
    } else if (window.MutationObserver) {
      // <main> is not there yet; watch the root until it is, then re-run.
      var root = document.getElementById('root');
      if (!root) return;
      var mo = new MutationObserver(function () {
        var m = document.querySelector('#root main');
        if (m) {
          mo.disconnect();
          place();
          new MutationObserver(function () { place(); })
            .observe(m, { childList: true });
        }
      });
      mo.observe(root, { childList: true, subtree: true });
    }
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', start);
  } else {
    start();
  }
})();
