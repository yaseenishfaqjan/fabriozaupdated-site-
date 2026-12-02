/* Reports client-side JavaScript errors to /api/client-error.php.
 *
 * Pairs with the three-line queue that build-nav.py injects into <head>.
 * That snippet runs BEFORE every other script on the page and only pushes
 * events into window.__fabErrQ; this file, deferred and cached, drains the
 * queue and does the real work. Split that way because an error thrown by
 * an inline script during parsing happens before any deferred file has run
 * - a tracker that only listens from here would miss exactly the faults
 * that break a page hardest.
 *
 * IT MUST NEVER BECOME THE FAULT IT REPORTS:
 *  - every path is wrapped, and a failure here is swallowed, not rethrown
 *  - it does NOT wrap window.fetch. The CRM form guard in index.html wraps
 *    fetch to add consent and the CSRF token; a second wrapper around it is
 *    how a lead gets lost. sendBeacon is used instead, which also survives
 *    the page being closed - the moment a broken page is most likely to be
 *    abandoned.
 *  - it reports at most MAX_PER_PAGE distinct faults per pageview and never
 *    the same one twice, so a throw inside a loop costs one request.
 */
(function () {
  'use strict';

  var ENDPOINT = '/api/client-error.php';
  var MAX_PER_PAGE = 5;
  var sent = {};
  var count = 0;

  /* Noise that is not ours and cannot be acted on. Each line is here
   * because it would otherwise drown the real reports:
   *  - "Script error." is what the browser gives for a cross-origin script
   *    with no CORS headers. It carries no message, file or line, so it is
   *    unactionable by construction - this is GA, the Meta Pixel and so on.
   *  - extension URLs are the visitor's add-ons running in their own world.
   *  - the ResizeObserver lines are a benign spec quirk every browser emits.
   */
  function isNoise(message, source) {
    var m = String(message || '');
    var s = String(source || '');
    if (!m) { return true; }
    if (m === 'Script error.' || m === 'Script error') { return true; }
    if (/^(chrome|moz|safari|webkit|ms-browser)-extension:/.test(s)) { return true; }
    if (s.indexOf('extensions/') === 0) { return true; }
    if (/ResizeObserver loop/.test(m)) { return true; }
    return false;
  }

  function report(rec) {
    try {
      if (count >= MAX_PER_PAGE) { return; }
      var message = String(rec.message || '').slice(0, 500);
      var source = String(rec.source || '').slice(0, 300);
      if (isNoise(message, source)) { return; }

      var key = message + '|' + source + '|' + (rec.line || 0);
      if (sent[key]) { return; }
      sent[key] = true;
      count++;

      var body = JSON.stringify({
        kind: rec.kind || 'error',
        message: message,
        source: source,
        line: rec.line || 0,
        col: rec.col || 0,
        stack: String(rec.stack || '').slice(0, 4000),
        page: String(location.pathname + location.search).slice(0, 300)
      });

      // sendBeacon is fire-and-forget and survives unload. Content-Type is
      // set through a Blob because the two-argument form sends text/plain,
      // which PHP would hand us as an empty $_POST and an unreadable body.
      if (navigator.sendBeacon) {
        var blob = new Blob([body], { type: 'application/json' });
        if (navigator.sendBeacon(ENDPOINT, blob)) { return; }
      }
      // Older browsers only. keepalive so it still goes out during unload.
      fetch(ENDPOINT, {
        method: 'POST',
        body: body,
        keepalive: true,
        headers: { 'Content-Type': 'application/json' }
      }).catch(function () {});
    } catch (e) { /* the reporter stays silent about itself */ }
  }

  function fromErrorEvent(e) {
    return {
      kind: 'error',
      message: e && e.message,
      source: e && e.filename,
      line: e && e.lineno,
      col: e && e.colno,
      stack: e && e.error && e.error.stack
    };
  }

  function fromRejection(e) {
    var r = e && e.reason;
    var msg = (r && r.message) ? r.message : String(r);
    return {
      kind: 'unhandledrejection',
      message: msg,
      // A rejection carries no filename of its own; the first stack frame is
      // the nearest thing, and without it every rejection fingerprints to the
      // same row.
      source: (r && r.stack) ? (String(r.stack).split('\n')[1] || '').trim().slice(0, 300) : '',
      line: 0,
      col: 0,
      stack: r && r.stack
    };
  }

  /* The ONLY listeners are the head snippet's. This file does not add its
   * own: two sets would catch every event twice, and while the dedupe above
   * would hide that, the queue would still grow a duplicate per error. The
   * snippet hands each event here instead, through __fabErrDrain. */
  function handle(type, e) {
    if (type === 'unhandledrejection') {
      report(fromRejection(e));
      return;
    }
    // A failed <img>/<script>/<link> fires an error event on the ELEMENT and
    // reaches the capturing listener with no message. Worth reporting - a
    // dead asset is a real fault - but it has to be read off the element,
    // not off e.message, which is empty.
    if (e && e.target && e.target !== window && e.target.tagName) {
      var el = e.target;
      var url = el.src || el.href || '';
      if (!url) { return; }
      /* FIRST-PARTY ONLY. An ad blocker blocking Google Analytics or the
       * Meta Pixel fires exactly this event, and a large share of visitors
       * run one - reporting those would bury our own broken assets under
       * other people's extensions, every single day. A third-party script
       * failing to load is not a fault we can fix; one of our own files
       * 404ing is. */
      try {
        if (new URL(url, location.href).origin !== location.origin) { return; }
      } catch (err) { return; }
      report({ kind: 'resource',
               message: 'Failed to load ' + el.tagName.toLowerCase(),
               source: String(url).slice(0, 300) });
      return;
    }
    report(fromErrorEvent(e));
  }

  try {
    window.__fabErrDrain = handle;          // live from here on
    var q = window.__fabErrQ;               // and whatever happened before
    if (q && q.length) {
      for (var i = 0; i < q.length; i++) {
        if (q[i]) { handle(q[i].type, q[i].e); }
      }
      q.length = 0;
    }
  } catch (e) { /* never break the page */ }
})();
