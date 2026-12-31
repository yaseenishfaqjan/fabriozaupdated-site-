/* Behaviour for the STATIC homepage.
 *
 * Replaces the parts of the 624 KB React bundle that actually did something.
 * Everything else on that page was markup, and markup now lives in the HTML.
 *
 * The prices and the canned chat replies are NOT in this file - they are in
 * home-static-data.js, generated straight out of the bundle by
 * tools/build-static-homepage.py. A price or a customer-facing sentence
 * retyped by hand would ship a silent error, so neither is retyped.
 *
 * FORMS: THIS FILE DOES NOT HANDLE CONSENT OR CSRF, ON PURPOSE. The inline
 * "FABRIOZA CRM form guard" in index.html has wrapped window.fetch since
 * 27 Jul 2026 and, for any /api/send-email call, collects GDPR consent,
 * injects the CSRF token, adds source_page and the utm_* values, fills the
 * honeypot and fires GA4 generate_lead. It matches on the URL and does not
 * care which code called it, so the plain fetch below gets all of that.
 * An earlier version of this file carried its own CSRF layer and a comment
 * claiming both homepage forms had been 403-ing since July. That was wrong:
 * the guard was added by the same commit as the requirement, and the contact
 * form has been taking enquiries throughout. Two consent gates on one page
 * is the bug that change would have introduced.
 *
 * WHAT IT DOES DO, where the React version did it and the markup cannot:
 * the cost calculator, the two forms (including their file attachments),
 * the chat panel and its lead capture, the cookie banner, the scroll
 * progress bar, the sticky bottom bar and anchor scrolling.
 */
(function () {
  'use strict';
  var D = window.FAB_HOME || {};

  function $(s, r) { return (r || document).querySelector(s); }
  function $$(s, r) { return [].slice.call((r || document).querySelectorAll(s)); }
  function drop(el) { if (el && el.parentNode) { el.parentNode.removeChild(el); } }

  /* ------------------------------------------------------------ lead POST */
  // The guard (see the header) rejects the promise when a visitor declines
  // consent, carrying its own wording. That is not a network failure and
  // must not read like one, so its message is shown as given; anything else
  // falls back to the generic retry line.
  function postLead(payload) {
    return fetch('/api/send-email.php', {
      method: 'POST',
      credentials: 'same-origin',
      headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
      body: JSON.stringify(payload)
    })
      .then(function (r) { return r.json(); })
      .then(function (j) {
        return (j && j.success)
          ? { ok: true, msg: j.message || 'Thank you! We will get back to you within 24 hours.' }
          : { ok: false, msg: (j && j.message) || 'Something went wrong. Please try again or contact us at info@fabrioza.com.' };
      })
      .catch(function (e) {
        var m = (e && e.message) || '';
        return { ok: false, msg: /consent/i.test(m) ? m
          : 'Network error. Please check your connection and try again.' };
      });
  }

  /* Attachments. The contact form's file input is name="design", and the API
   * takes files base64-encoded in `files` (see api/uploads.php) because the
   * form posts JSON. The 5-file / 10 MB limits and both error messages are
   * the bundle's own, kept so a customer sees what they saw before.
   *
   * This exists because the form loop below copies only STRING values out of
   * FormData - a File would otherwise be skipped in silence, which is the
   * exact failure uploads.php was written to end: customers attached tech
   * packs, saw "thank you", and we received nothing. */
  function readFiles(files) {
    if (!files.length) { return Promise.resolve(null); }
    var tooBig = null;
    files.forEach(function (f) { if (!tooBig && f.size > 10485760) { tooBig = f; } });
    if (tooBig) {
      return Promise.reject(new Error(tooBig.name + ' is larger than 10 MB. '
        + 'Please send a smaller file or email it to info@fabrioza.com.'));
    }
    return Promise.all(files.slice(0, 5).map(function (f) {
      return new Promise(function (ok, no) {
        var r = new FileReader();
        r.onload = function () { ok({ name: f.name, data: String(r.result).split(',')[1] }); };
        r.onerror = function () { no(new Error('Could not read ' + f.name)); };
        r.readAsDataURL(f);
      });
    }));
  }

  /* --------------------------------------------- nav over the hero */
  // The bar is transparent over the hero and solid once you are past it.
  // 100px is the bundle's own threshold (window.scrollY > 100), not a
  // number chosen here. CSS does the colour; this only sets the class.
  var nav = $('header.fz-nav');
  if (nav) {
    var navState = function () {
      nav.classList.toggle('fz-nav--solid', window.scrollY > 100);
    };
    addEventListener('scroll', navState, { passive: true });
    navState();   // a reload halfway down the page must not start clear
  }

  /* ------------------------------------------------------ scroll progress */
  var bar = $('[data-fab="progress"]');
  if (bar) {
    var tick = function () {
      var h = document.documentElement.scrollHeight - window.innerHeight;
      bar.style.width = (h > 0 ? (window.scrollY / h) * 100 : 0) + '%';
    };
    addEventListener('scroll', tick, { passive: true });
    addEventListener('resize', tick);
    tick();
  }

  /* --------------------------------------------------- cookie banner */
  var cookie = $('[data-fab="cookie"]');
  if (cookie) {
    // Same storage key the bundle used, so a visitor who already chose is
    // not asked again by the new page.
    var KEY = 'fabrioza_cookie_consent';
    var seen = null;
    try { seen = localStorage.getItem(KEY); } catch (e) { seen = null; }
    if (seen) {
      drop(cookie);
    } else {
      $$('button', cookie).forEach(function (b) {
        b.addEventListener('click', function () {
          var t = (b.textContent || '').trim().toLowerCase();
          var v = (t.indexOf('decline') > -1 || t.indexOf('reject') > -1)
            ? 'declined' : 'accepted';
          try { localStorage.setItem(KEY, v); } catch (e) {}
          drop(cookie);
        });
      });
    }
  }

  /* ------------------------------------------------ sticky bottom bar */
  var sticky = $('[data-fab="stickybar"]');
  if (sticky) {
    sticky.style.transition = 'transform .25s ease';
    var stick = function () {
      sticky.style.transform = window.scrollY > 600 ? 'none' : 'translateY(110%)';
    };
    addEventListener('scroll', stick, { passive: true });
    stick();
  }

  /* ------------------------------------------------- anchor scrolling */
  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('a[href^="#"]');
    if (!a) { return; }
    var id = a.getAttribute('href').slice(1);
    if (!id) { return; }
    var t = document.getElementById(id);
    if (!t) { return; }
    e.preventDefault();
    t.scrollIntoView({ behavior: 'smooth', block: 'start' });
  });

  /* ---------------------------------------------------- calculator */
  // Reads its tables from home-static-data.js. If that file failed to load
  // the calculator is left exactly as the HTML rendered it rather than
  // showing a wrong price - a wrong price is worse than a static one.
  (function () {
    var sec = $('[data-fab="calc"]');
    if (!sec || !D.base) { return; }

    var selects = $$('select', sec);
    var range = $('input[type="range"]', sec);
    if (selects.length < 3 || !range) { return; }

    // The three selects are Product, Fabric, Method in document order -
    // matched by their OPTION VALUES against the extracted tables, not by
    // position, so a reordered markup cannot silently price a hoodie as a cap.
    function pick(tbl) {
      for (var i = 0; i < selects.length; i++) {
        var opts = $$('option', selects[i]).map(function (o) { return o.value || o.textContent.trim(); });
        if (opts.length && opts.every(function (v) { return Object.prototype.hasOwnProperty.call(tbl, v); })) {
          return selects[i];
        }
      }
      return null;
    }
    var selProduct = pick(D.base), selFabric = pick(D.fabric), selMethod = pick(D.method);
    if (!selProduct || !selFabric || !selMethod) { return; }

    var out = {};
    $$('[data-fab-out]', sec).forEach(function (e) { out[e.getAttribute('data-fab-out')] = e; });

    // Formatting copied from the bundle exactly, because the rendered page
    // is the reference: unit is toFixed(2) ("$15.84"), total is grouped with
    // NO decimals ("$3,960"), discount is a whole percent plus " off", and
    // quantity is the raw number with no separators. Guessing any of these
    // changes what a buyer reads.
    function recalc() {
      var p = selProduct.value, f = selFabric.value, m = selMethod.value;
      var q = parseInt(range.value, 10) || 0;
      var disc = D.disc(q);
      var unit = (D.base[p] || 15) * (D.fabric[f] || 1) * (D.method[m] || 1) * (1 - disc);
      var weeks = q < 250 ? 2 : (q < 1000 ? 3 : 4);
      if (out.qty) { out.qty.textContent = String(q); }
      if (out.unit) { out.unit.textContent = '$' + unit.toFixed(2); }
      if (out.total) {
        out.total.textContent = '$' + (unit * q).toLocaleString(undefined, { maximumFractionDigits: 0 });
      }
      if (out.disc) { out.disc.textContent = (disc * 100).toFixed(0) + '% off'; }
      if (out.weeks) { out.weeks.textContent = weeks + ' weeks'; }
    }

    selects.forEach(function (s) { s.addEventListener('change', recalc); });
    range.addEventListener('input', recalc);
    recalc();
  })();

  /* --------------------------------------------------------- forms */
  $$('form').forEach(function (form) {
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var btn = $('button[type="submit"], button:not([type])', form);
      // The original label is stored on the element the FIRST time only.
      // Reading it fresh on every submit captures "Sending..." from the
      // previous attempt and the button never gets its real label back -
      // observed while testing a resubmit.
      if (btn && !btn.hasAttribute('data-fab-label')) {
        btn.setAttribute('data-fab-label', btn.innerHTML);
      }
      var label = btn ? btn.getAttribute('data-fab-label') : '';
      var note = $('[data-fab-formnote]', form);
      if (!note) {
        note = document.createElement('p');
        note.setAttribute('data-fab-formnote', '');
        note.className = 'text-sm mt-3';
        form.appendChild(note);
      }
      note.textContent = '';

      var fd = new FormData(form);
      // form_type is what the CRM files this lead under: admin/leads.php
      // groups by it, reports.php charts it, and crm_lead_score() awards
      // +10 for "Contact Form". The builder puts the bundle's own string on
      // each form; the fallback is only for a form it did not tag.
      var payload = { form_type: form.getAttribute('data-fab-form') || 'contact' };
      fd.forEach(function (v, k) {
        if (typeof v === 'string') { payload[k] = v; }
      });

      // The lead-magnet form's inputs carry no name attribute (React held
      // them in state), so they are read by type instead of being skipped.
      if (!payload.email) {
        var em = $('input[type="email"]', form);
        if (em) { payload.email = em.value; }
      }
      if (!payload.name) {
        var nm = $('input[type="text"]', form);
        if (nm) { payload.name = nm.value; }
      }
      // gdpr_consent is deliberately NOT set here. The guard sets it after
      // the visitor has actually agreed; asserting it from this side would
      // claim a consent nobody gave, and would let the form through if the
      // guard were ever removed.

      if (!payload.email) {
        note.textContent = 'Please enter your email address.';
        note.style.color = '#b42318';
        return;
      }

      var picked = fd.getAll('design').filter(function (f) {
        return f && typeof f.size === 'number' && f.size > 0;
      });

      if (btn) { btn.disabled = true; btn.innerHTML = 'Sending...'; }
      readFiles(picked)
        .then(function (files) {
          if (files) { payload.files = files; }
          return postLead(payload);
        })
        .catch(function (err) {
          // Only readFiles can land here - postLead resolves its own errors.
          return { ok: false, msg: (err && err.message) || 'That file could not be attached.' };
        })
        .then(function (res) {
          note.textContent = res.msg;
          note.style.color = res.ok ? '#2f6f3e' : '#b42318';
          if (btn) { btn.disabled = false; btn.innerHTML = label; }
          if (res.ok) { form.reset(); }
        });
    });
  });

  /* ---------------------------------------------------------- chat */
  // A keyword lookup, not an assistant - that is what the bundle shipped and
  // this reproduces it exactly, replies and fallback included.
  //
  // It also reproduces the LEAD CAPTURE: after four messages the bot asks for
  // an email and the transcript is posted as "Chat Lead Capture". That path
  // has 2 real leads on file (last 1 Sep 2026); leaving it out would have
  // quietly removed a working one.
  (function () {
    var panel = $('[data-fab="chatpanel"]');
    var openBtn = $('[data-fab="chat-open"]');
    if (!panel || !openBtn) { return; }
    panel.hidden = true;

    function toggle(show) {
      panel.hidden = !show;
      openBtn.setAttribute('aria-expanded', show ? 'true' : 'false');
    }
    openBtn.addEventListener('click', function () { toggle(panel.hidden); });
    $$('[data-fab="chat-close"]', panel).forEach(function (b) {
      b.addEventListener('click', function () { toggle(false); });
    });

    var log = $('[data-fab="chat-log"]', panel);
    var input = $('input[type="text"], textarea', panel);

    // The transcript starts with the greeting the HTML already renders, so
    // what is emailed to us matches what the visitor saw on screen.
    //
    // It is read from the element the BUILDER marked, not found by shape.
    // Walking the log for leaf <div>s - the obvious version - also collects
    // the timestamp, the "Get a Human Quote" buttons and the quick-reply
    // row, which then arrive in the CRM as things the bot said, and start
    // the four-message counter at five. Measured in a browser, 2 Dec 2026.
    var transcript = [];
    var greet = $('[data-fab="chat-greeting"]', panel);
    if (greet && (greet.textContent || '').trim()) {
      transcript.push({ from: 'bot', text: greet.textContent.trim() });
    }
    var asked = false, captured = false;

    function bubble(text, mine) {
      transcript.push({ from: mine ? 'user' : 'bot', text: text });
      if (!log) { return; }
      var d = document.createElement('div');
      d.className = mine
        ? 'flex justify-end gap-2'
        : 'flex justify-start gap-2';
      var i = document.createElement('div');
      i.className = 'max-w-[75%] p-3 text-sm leading-relaxed rounded-2xl '
        + (mine ? 'bg-fabrioza-green text-white rounded-br-md'
                : 'bg-white border border-gray-200 text-gray-800 rounded-bl-md shadow-sm');
      i.textContent = text;
      d.appendChild(i);
      log.appendChild(d);
      // Keep the email box last. It is a plain child of the log, so a reply
      // arriving after it was shown would otherwise appear BELOW it and the
      // visitor would be typing their address into the middle of the
      // conversation. React re-rendered it pinned to the bottom; this does
      // the same by moving it.
      var box = $('[data-fab="chat-email"]', panel);
      if (box) { log.appendChild(box); }
      log.scrollTop = log.scrollHeight;
    }

    function reply(q) {
      var a = (q || '').toLowerCase();
      for (var k in D.chat) {
        if (Object.prototype.hasOwnProperty.call(D.chat, k) && a.indexOf(k) > -1) {
          return D.chat[k];
        }
      }
      return D.chatFallback;
    }

    /* The email box is built here rather than sitting in the markup: on the
     * React page it did not exist until the bot asked, and a stray email
     * field inside the chat from the first second reads as a gate on
     * talking to us. */
    function showEmailBox() {
      if (!log || $('[data-fab="chat-email"]', panel)) { return; }
      var wrap = document.createElement('div');
      wrap.setAttribute('data-fab', 'chat-email');
      wrap.className = 'flex gap-2 mt-2';
      var field = document.createElement('input');
      field.type = 'email';
      field.placeholder = 'you@company.com';
      field.className = 'flex-1 px-3 py-2 text-sm border border-gray-200 rounded-lg '
        + 'focus:outline-none focus:border-fabrioza-green';
      var go = document.createElement('button');
      go.type = 'button';
      go.textContent = 'Send';
      go.className = 'px-3 py-2 text-xs font-bold uppercase tracking-wider '
        + 'bg-fabrioza-green text-white rounded-lg';
      var send = function () {
        var v = field.value.trim();
        if (!v || v.indexOf('@') === -1) { return; }
        go.disabled = true;
        field.disabled = true;
        // Same shape the bundle posted: the whole transcript as the message,
        // a fixed name because the chat never asks for one, and the
        // form_type the 2 existing rows are already filed under.
        postLead({
          form_type: 'Chat Lead Capture',
          email: v,
          name: 'Chat Visitor',
          message: transcript.map(function (m) { return m.from + ': ' + m.text; }).join('\n'),
          source: 'Live Chat Widget'
        }).then(function (res) {
          drop(wrap);
          if (res.ok) {
            captured = true;
            bubble(D.chatEmailThanks || res.msg, false);
          } else {
            bubble(res.msg, false);
            asked = false;   // let it ask again rather than losing the lead
          }
        });
      };
      go.addEventListener('click', send);
      field.addEventListener('keydown', function (e) {
        if (e.key === 'Enter') { e.preventDefault(); send(); }
      });
      wrap.appendChild(field);
      wrap.appendChild(go);
      log.appendChild(wrap);
      log.scrollTop = log.scrollHeight;
      field.focus();
    }

    function maybeAskEmail() {
      if (captured || asked || transcript.length < 4 || !D.chatEmailAsk) { return; }
      asked = true;
      setTimeout(function () { bubble(D.chatEmailAsk, false); showEmailBox(); }, 1000);
    }

    function ask(text) {
      if (!text) { return; }
      bubble(text, true);
      setTimeout(function () { bubble(reply(text), false); maybeAskEmail(); }, 400);
    }

    if (input) {
      input.addEventListener('keydown', function (e) {
        if (e.key === 'Enter') { e.preventDefault(); ask(input.value.trim()); input.value = ''; }
      });
    }
    $$('[data-fab="chat-send"]', panel).forEach(function (b) {
      b.addEventListener('click', function (e) {
        e.preventDefault();
        if (input) { ask(input.value.trim()); input.value = ''; }
      });
    });
    $$('[data-fab="chat-quick"]', panel).forEach(function (b) {
      b.addEventListener('click', function (e) { e.preventDefault(); ask(b.textContent.trim()); });
    });
  })();

  /* --------------------------------------------------- video
   *
   * Two videos live on this page and they want OPPOSITE behaviour, which one
   * blanket play() could never give them:
   *
   *   vid-1.mp4         the hero. Above the fold, autoplays muted on load.
   *   factory-overview  1.2 MB, sits about 11,700px down - fourteen phone
   *                     screens. It carries preload="none" in the HTML and
   *                     the old play() OVERRODE that, so every mobile visit
   *                     fetched 1.2 MB for a video almost nobody scrolls to.
   *                     Measured 26 Dec 2026: 1,667 KB of the homepage's
   *                     1,839 KB on a 390px viewport was video.
   *
   * So preload="none" is now honoured as the signal it is: that video starts
   * when it actually reaches the screen, and pauses when it leaves.
   *
   * It also carries cursor-pointer and had NO click handler anywhere in the
   * codebase - clicking it did nothing, and only the blanket play() ever
   * started it. The click toggles it now, so the pointer cursor finally means
   * something. The toggle is deliberately NOT given to the hero: that one is
   * an absolute inset-0 background, and a stray click on it would pause the
   * page's backdrop.
   */
  $$('video').forEach(function (v) {
    v.muted = true;
    v.setAttribute('playsinline', '');

    var start = function () {
      var p = v.play();
      if (p && p.catch) { p.catch(function () {}); }
    };

    if (v.getAttribute('preload') !== 'none') { start(); return; }

    if (typeof IntersectionObserver === 'function') {
      new IntersectionObserver(function (entries) {
        entries.forEach(function (e) {
          if (e.isIntersecting) { start(); }
          else if (!v.paused) { v.pause(); }
        });
      }, { threshold: 0.25 }).observe(v);
    } else {
      /* No observer: fall back to the old behaviour rather than leaving a
       * poster that never plays. Costs the 1.2 MB on that browser only. */
      start();
    }

    v.addEventListener('click', function () {
      if (v.paused) { start(); } else { v.pause(); }
    });
  });
})();
