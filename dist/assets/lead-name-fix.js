/* The homepage "Send Me the Pricing Guide" form never sent a name, so it
 * never produced a lead.
 *
 * WHAT IS WRONG. LeadMagnetCTA.tsx renders
 *     <input type="text" required placeholder="Your name">
 * with no value, no onChange and no name attribute - the field is painted but
 * bound to nothing - and its submit handler posts only
 *     { form_type: "Free Pricing Guide Download", email, source }
 * send-email.php requires a name (line 70), so every submission answered
 *     400 {"success":false,"message":"Your name is required"}
 * and the component acts only on success, so the visitor saw the button settle
 * back to its label and nothing else at all. Measured against the real PHP
 * image on 2 Dec 2026: 400 before this file, 200 and a stored lead after.
 *
 * It is NOT a CSRF failure. The inline "FABRIOZA CRM form guard" in index.html
 * fetches /api/csrf.php and injects the token on every /api/send-email call,
 * and has done since be7fe85 (27 Jul 2026) - the same commit that added the
 * requirement. The contact form on the same page works and stores leads.
 *
 * WHY IT IS FIXED HERE. dist/ is a built payload and this project has no React
 * source, so LeadMagnetCTA cannot be corrected at source; the minified bundle
 * is never hand-edited. This wraps fetch OUTSIDE the form guard, so the order
 * is   this file -> form guard (consent + CSRF + UTM) -> the real fetch.
 *
 * It only fills a name that is MISSING. If the form is ever rebuilt to send one
 * the condition stops matching and this file does nothing, so it is safe to
 * leave in place and safe to delete.
 */
(function () {
  'use strict';

  var inner = window.fetch;
  if (typeof inner !== 'function' || window.__fabLeadNameFix) { return; }
  window.__fabLeadNameFix = true;

  /* The name is taken from the form that holds the email being sent, never
   * from "the first text input on the page" - the homepage has several forms
   * and a loose lookup could attach one visitor's name to another's enquiry. */
  function nameBesideEmail(email) {
    var fields = document.querySelectorAll('input[type="email"]');
    for (var i = 0; i < fields.length; i++) {
      if (String(fields[i].value).trim() !== String(email).trim()) { continue; }
      var form = fields[i].form || (fields[i].closest && fields[i].closest('form'));
      if (!form) { continue; }
      var text = form.querySelector('input[type="text"]');
      if (text && String(text.value).trim()) { return String(text.value).trim(); }
    }
    return '';
  }

  window.fetch = function (u, o) {
    var url = (typeof u === 'string') ? u : (u && u.url) || '';
    // Anything that is not a lead POST with a plain JSON string body is passed
    // straight through untouched: a shape this does not understand must never
    // be rewritten, and must never be blocked by a failure in here.
    if (url.indexOf('/api/send-email') > -1 && o && typeof o.body === 'string') {
      try {
        var body = JSON.parse(o.body);
        if (body && body.email && !(body.name && String(body.name).trim())) {
          var found = nameBesideEmail(body.email);
          if (found) {
            body.name = found;
            o = Object.assign({}, o, { body: JSON.stringify(body) });
          }
        }
      } catch (e) { /* leave the request exactly as it was */ }
    }
    // .call with the rebuilt o - .apply(this, arguments) would resend the
    // ORIGINAL options object and silently undo the whole file.
    return inner.call(this, u, o);
  };
})();
