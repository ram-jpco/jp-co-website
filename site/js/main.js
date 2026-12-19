/*!
 * JP & Co. Technologies — site behaviour (vanilla JavaScript, no framework).
 *
 * Every page is complete HTML; this file adds progressive enhancements only:
 *   Header        hairline once the page scrolls
 *   MobileNav     accessible full-screen menu
 *   HeroMedia     original wave video over the static poster, when motion is allowed
 *   MotionControl visible pause/play button for the hero video
 *   ContactForm   validation and submission (Google Apps Script)
 *   Footer        current year
 *
 * Without JavaScript the pages still work: content and links are in the HTML,
 * the hero shows the static poster, and the form posts straight to the Apps Script endpoint.
 */
(function () {
  'use strict';

  var reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)');

  /* ---------------------------------------------------------------- Header */
  var header = document.querySelector('.site-header');
  /* The header is glass, so it takes the tone of whatever sits behind its
     middle: dark glass over the hero, dark bands, the vision stage and the
     footer; light glass everywhere else. */
  var DARK = '.on-dark, .hero, .page-hero, .jr';
  function behindHeader() {
    if (!header) return null;
    var y = Math.round(header.getBoundingClientRect().top + header.offsetHeight / 2);
    var stack = document.elementsFromPoint(Math.round(window.innerWidth / 2), Math.max(0, y));
    for (var i = 0; i < stack.length; i++) {
      if (!header.contains(stack[i]) && !(panel && panel.contains(stack[i]))) return stack[i];
    }
    return null;
  }
  var toneQueued = false;
  function updateHeader() {
    if (!header) return;
    var open = isMenuOpen();
    header.classList.toggle('is-scrolled', window.scrollY > 8 || open);
    header.classList.toggle('menu-open', open);
    var el = open ? null : behindHeader();
    header.classList.toggle('is-on-dark', !!(el && el.closest(DARK)));
  }
  function queueHeader() {
    if (toneQueued) return;
    toneQueued = true;
    requestAnimationFrame(function () { toneQueued = false; updateHeader(); });
  }
  window.addEventListener('scroll', queueHeader, { passive: true });
  window.addEventListener('resize', queueHeader);

  /* ------------------------------------------------------------- MobileNav */
  var menuBtn = document.querySelector('.menu-toggle');
  var panel = document.getElementById('mobile-navigation');
  function isMenuOpen() { return !!panel && !panel.hidden; }
  function background() {
    return [document.getElementById('main'), document.querySelector('.site-footer')].filter(Boolean);
  }
  function openMenu() {
    panel.hidden = false;
    menuBtn.setAttribute('aria-expanded', 'true');
    menuBtn.setAttribute('aria-label', 'Close menu');
    document.body.style.overflow = 'hidden';
    background().forEach(function (el) { el.setAttribute('inert', ''); });
    var first = panel.querySelector('a, button');
    if (first) first.focus();
    updateHeader();
  }
  function closeMenu(returnFocus) {
    if (!isMenuOpen()) return;
    panel.hidden = true;
    menuBtn.setAttribute('aria-expanded', 'false');
    menuBtn.setAttribute('aria-label', 'Open menu');
    document.body.style.overflow = '';
    background().forEach(function (el) { el.removeAttribute('inert'); });
    if (returnFocus) menuBtn.focus();
    updateHeader();
  }
  if (menuBtn && panel) {
    menuBtn.addEventListener('click', function () { if (isMenuOpen()) closeMenu(true); else openMenu(); });
    panel.addEventListener('click', function (e) { if (e.target.closest('a')) closeMenu(false); });
    document.addEventListener('keydown', function (e) {
      if (!isMenuOpen()) return;
      if (e.key === 'Escape') { e.preventDefault(); closeMenu(true); return; }
      if (e.key !== 'Tab') return;
      var items = [menuBtn].concat(Array.prototype.slice.call(panel.querySelectorAll('a[href], button:not([disabled])')));
      var first = items[0];
      var last = items[items.length - 1];
      if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
      else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
    });
    window.matchMedia('(min-width: 1024px)').addEventListener('change', function (e) { if (e.matches) closeMenu(false); });
  }

  /* ---------------------------------------------- HeroMedia + MotionControl */
  var video = document.getElementById('hero-video');
  var motionBtn = document.getElementById('motion-toggle');
  if (video) {
    var desktop = window.matchMedia('(min-width: 768px)');
    var state = { userPaused: false, onScreen: true, loaded: false };

    var saveData = function () { return !!(navigator.connection && navigator.connection.saveData); };
    var eligible = function () { return !reduceMotion.matches && desktop.matches && !saveData(); };

    var showVideo = function (on) { video.hidden = !on; };
    var updateButton = function () {
      if (!motionBtn) return;
      motionBtn.hidden = !eligible() || !state.loaded;
      var paused = state.userPaused;
      motionBtn.setAttribute('aria-pressed', paused ? 'true' : 'false');
      motionBtn.querySelector('.label').textContent = paused ? 'Play background animation' : 'Pause background animation';
    };
    var pause = function () { if (!video.paused) video.pause(); };
    var play = function () {
      if (!video.src) { video.src = video.dataset.src; state.loaded = true; }
      video.muted = true;
      var p = video.play();
      if (p && p.catch) p.catch(function () { showVideo(false); });
    };
    var sync = function () {
      if (eligible() && !state.userPaused && state.onScreen && !document.hidden) play();
      else {
        pause();
        if (!eligible() || state.userPaused) showVideo(false);
      }
      updateButton();
    };

    video.addEventListener('playing', function () { showVideo(true); });
    video.addEventListener('error', function () { showVideo(false); if (motionBtn) motionBtn.hidden = true; });

    if (motionBtn) {
      motionBtn.addEventListener('click', function () {
        state.userPaused = !state.userPaused;
        sync();
      });
    }
    if ('IntersectionObserver' in window) {
      new IntersectionObserver(function (entries) {
        state.onScreen = entries[0].isIntersecting;
        sync();
      }, { threshold: 0.05 }).observe(video.parentElement);
    }
    document.addEventListener('visibilitychange', sync);
    reduceMotion.addEventListener('change', sync);
    desktop.addEventListener('change', sync);
    if (navigator.connection && navigator.connection.addEventListener) navigator.connection.addEventListener('change', sync);
    sync();
  }

  /* ----------------------------------------------------------- ContactForm */
  var form = document.querySelector('form[data-contact-form]');
  if (form) setUpForm(form);

  function setUpForm(form) {
    var EMAIL = 'info@jpandcotech.com';
    var endpoint = (form.getAttribute('data-endpoint') || '').trim();
    var SERVICES = {
      'ai-workflow-automation': 'AI & Workflow Automation',
      'product-design-ux': 'Product Design & UX',
      'saas-software-engineering': 'SaaS & Software Engineering',
      'product-strategy': 'Product Strategy',
    };
    var PACKAGES = {
      'ai-workflow-pilot': 'AI Workflow Pilot',
      'ai-knowledge-assistant': 'AI Knowledge Assistant',
      'ai-feature-sprint': 'AI Feature Sprint',
      'ux-audit': 'UX Audit',
      'discovery-sprint': 'Product Discovery Sprint',
      'mvp-build': 'MVP Build',
    };
    var ORDER = ['name', 'email', 'business', 'projectType', 'details'];
    var EXTRA = ['region', 'timeline'];
    var field = function (n) { return document.getElementById('contact-' + n); };
    var status = form.querySelector('.status');
    var submit = form.querySelector('button[type="submit"]');
    var submitLabel = submit.querySelector('.label');
    var submitText = submitLabel.textContent;
    var hasType = !!field('projectType');

    var qs = new URLSearchParams(location.search);
    var DESKS = { lead: 'Lead desk', collections: 'Collections desk', customer: 'Customer desk' };
    var preset = DESKS[qs.get('desk')] || SERVICES[qs.get('service')] || PACKAGES[qs.get('package')];
    if (preset && hasType) field('projectType').value = preset;

    var values = function () {
      var v = {};
      ORDER.concat(EXTRA, 'hpField').forEach(function (n) { v[n] = (form.elements[n] && form.elements[n].value) || ''; });
      if (!hasType) v.projectType = form.getAttribute('data-project-type') || 'General enquiry';
      return v;
    };

    var validate = function (v) {
      var e = {};
      if (!v.name.trim()) e.name = 'Please enter your name.';
      if (!v.email.trim()) e.email = 'Please enter your email address.';
      else if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(v.email.trim())) e.email = 'Please enter a valid email address, for example name@company.com.';
      if (hasType && !v.projectType) e.projectType = 'Please choose the type of project.';
      if (v.details.trim().length < 20) e.details = 'Please add a few sentences about your project (at least 20 characters).';
      if (v.details.length > 5000) e.details = 'Please keep project details under 5,000 characters.';
      return e;
    };

    var setFieldError = function (n, msg) {
      var input = field(n);
      if (!input) return;
      var errId = 'contact-' + n + '-error';
      var existing = document.getElementById(errId);
      if (existing) existing.remove();
      var described = (input.getAttribute('aria-describedby') || '').split(' ').filter(function (id) { return id && id !== errId; });
      if (msg) {
        input.setAttribute('aria-invalid', 'true');
        var p = document.createElement('p');
        p.id = errId;
        p.className = 'field-error';
        p.textContent = msg;
        input.insertAdjacentElement('afterend', p);
        described.push(errId);
      } else {
        input.setAttribute('aria-invalid', 'false');
      }
      if (described.length) input.setAttribute('aria-describedby', described.join(' '));
      else input.removeAttribute('aria-describedby');
    };

    var renderSummary = function (errors) {
      var old = document.getElementById('contact-error-summary');
      if (old) old.remove();
      var keys = ORDER.filter(function (n) { return errors[n]; });
      if (!keys.length) return null;
      var box = document.createElement('div');
      box.id = 'contact-error-summary';
      box.className = 'error-summary';
      box.tabIndex = -1;
      box.setAttribute('role', 'alert');
      var title = document.createElement('p');
      title.textContent = 'Please fix ' + (keys.length === 1 ? 'the following' : 'these ' + keys.length) + ' before continuing:';
      var ul = document.createElement('ul');
      keys.forEach(function (n) {
        var li = document.createElement('li');
        var a = document.createElement('a');
        a.href = '#contact-' + n;
        a.textContent = errors[n];
        a.addEventListener('click', function (e) { e.preventDefault(); field(n).focus(); });
        li.appendChild(a);
        ul.appendChild(li);
      });
      box.appendChild(title);
      box.appendChild(ul);
      form.insertBefore(box, form.querySelector('[data-required-note]'));
      return box;
    };

    var emailLink = '<a href="mailto:' + EMAIL + '">' + EMAIL + '</a>';
    var showStatus = function (html, isError) {
      status.innerHTML = html ? '<p class="status-box' + (isError ? ' is-error' : '') + '"' + (isError ? ' role="alert"' : '') + '>' + html + '</p>' : '';
      if (html) status.focus();
    };

    ORDER.forEach(function (n) {
      var input = field(n);
      if (!input) return;
      input.addEventListener('input', function () {
        if (input.getAttribute('aria-invalid') !== 'true') return;
        setFieldError(n, '');
        var errs = {};
        ORDER.forEach(function (k) {
          var el = document.getElementById('contact-' + k + '-error');
          if (el) errs[k] = el.textContent;
        });
        renderSummary(errs);
      });
    });

    var mailtoHref = function (v) {
      var details = v.details.trim();
      if (details.length > 1500) details = details.slice(0, 1500) + '… (truncated, please paste the rest of your message here)';
      var lines = ['Name: ' + v.name.trim(), 'Email: ' + v.email.trim()];
      if (v.business.trim()) lines.push('Business: ' + v.business.trim());
      lines.push('Project type: ' + v.projectType);
      EXTRA.forEach(function (n) { if (v[n]) lines.push(n.charAt(0).toUpperCase() + n.slice(1) + ': ' + v[n]); });
      lines.push('', details);
      return 'mailto:' + EMAIL + '?subject=' + encodeURIComponent('Project enquiry: ' + (v.projectType || 'General')) +
        '&body=' + encodeURIComponent(lines.join('\n'));
    };

    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var v = values();
      var errors = validate(v);
      ORDER.forEach(function (n) { setFieldError(n, errors[n] || ''); });
      var summary = renderSummary(errors);
      if (summary) { showStatus(''); summary.focus(); return; }

      if (!endpoint) {
        window.location.href = mailtoHref(v);
        showStatus('Your email app should now open with your message ready to send. If nothing happened, please email ' + emailLink + ' directly.');
        return;
      }

      submit.disabled = true;
      submitLabel.textContent = 'Sending…';
      var controller = 'AbortController' in window ? new AbortController() : null;
      var timer = setTimeout(function () { if (controller) controller.abort(); }, 15000);
      fetch(endpoint, {
        method: 'POST',
        signal: controller ? controller.signal : undefined,
        // Google Apps Script needs a simple (text/plain) request so the browser skips the CORS preflight.
        headers: /script\.google\.com/.test(endpoint) ? { 'Content-Type': 'text/plain;charset=utf-8' } : { 'Content-Type': 'application/json', Accept: 'application/json' },
        redirect: 'follow',
        body: JSON.stringify({
          name: v.name.trim(),
          email: v.email.trim(),
          business: v.business.trim(),
          projectType: v.projectType,
          details: v.details.trim(),
          region: v.region,
          timeline: v.timeline,
          _subject: 'New enquiry via website: ' + v.projectType,
          _gotcha: v.hpField,
        }),
      })
        .then(function (res) {
          clearTimeout(timer);
          if (!res.ok) throw new Error('HTTP ' + res.status);
          return res.json().catch(function () { return { ok: true }; });
        })
        .then(function (out) {
          if (out && out.ok === false) throw new Error(out.error || 'rejected');
          var done = document.createElement('div');
          done.className = 'form-done';
          done.tabIndex = -1;
          done.setAttribute('role', 'status');
          done.innerHTML = '<h2>Thank you. Your enquiry has been received.</h2>' +
            '<p>We will reply to the email address you provided. If it is urgent, you can also email ' + emailLink + '.</p>';
          form.replaceWith(done);
          done.focus();
        })
        .catch(function () {
          clearTimeout(timer);
          submit.disabled = false;
          submitLabel.textContent = submitText;
          showStatus('Sorry, your enquiry could not be sent. Please try again, or email ' + emailLink + ' directly.', true);
        });
    });
  }

  /* ------------------------------------------------------------ Craft layer */
  var fine = window.matchMedia && window.matchMedia('(hover: hover) and (pointer: fine)').matches;
  var calm = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  if (fine && !calm) {
    // Pointer light on linked cards.
    document.addEventListener('pointermove', function (e) {
      var card = e.target.closest && e.target.closest('.card-linked');
      if (!card) return;
      var r = card.getBoundingClientRect();
      card.style.setProperty('--mx', (e.clientX - r.left) + 'px');
      card.style.setProperty('--my', (e.clientY - r.top) + 'px');
    }, { passive: true });

    // Primary buttons lean a few pixels toward the pointer.
    Array.prototype.forEach.call(document.querySelectorAll('.hero .btn-primary, .header-cta, .quick-cta .btn-primary'), function (b) {
      b.classList.add('is-magnetic');
      b.addEventListener('pointermove', function (e) {
        var r = b.getBoundingClientRect();
        var tx = ((e.clientX - r.left) / r.width - .5) * 8, ty = ((e.clientY - r.top) / r.height - .5) * 6;
        b.style.setProperty('--tx', tx.toFixed(1) + 'px'); b.style.setProperty('--ty', ty.toFixed(1) + 'px');
        b.style.transform = 'translate(' + tx.toFixed(1) + 'px,' + ty.toFixed(1) + 'px)';
      });
      b.addEventListener('pointerleave', function () { b.style.transform = ''; });
    });
  }

  // Local time in Hyderabad, for visitors working across time zones.
  var clocks = document.querySelectorAll('[data-local-time]');
  if (clocks.length && window.Intl) {
    var fmt = new Intl.DateTimeFormat('en-IN', { timeZone: 'Asia/Kolkata', hour: 'numeric', minute: '2-digit', hour12: true });
    var tick = function () {
      var t = fmt.format(new Date()).toUpperCase();
      Array.prototype.forEach.call(clocks, function (c) { c.textContent = 'It\u2019s ' + t + ' in Hyderabad'; });
    };
    tick(); setInterval(tick, 30000);
  }

  /* ---------------------------------------------------------------- Footer */
  var year = document.querySelector('[data-year]');
  if (year) year.textContent = String(new Date().getFullYear());


  /* -------------------------------------------------------- Nav lens
     A glass highlight that rests on the current page and slides to
     whichever link is hovered or focused. */
  var navEl = document.querySelector('.primary-nav');
  var lensEl = navEl && navEl.querySelector('.nav-lens');
  if (navEl && lensEl) {
    var home = navEl.querySelector('a[aria-current="page"]');
    var moveLens = function (a, instant) {
      if (!a) { lensEl.classList.remove('is-on'); return; }
      var nb = navEl.getBoundingClientRect(), ab = a.getBoundingClientRect();
      if (instant) lensEl.style.transition = 'none';
      lensEl.style.width = ab.width + 'px';
      lensEl.style.transform = 'translateX(' + (ab.left - nb.left) + 'px)';
      lensEl.classList.add('is-on');
      if (instant) { void lensEl.offsetWidth; lensEl.style.transition = ''; }
    };
    var links = navEl.querySelectorAll('a');
    Array.prototype.forEach.call(links, function (a) {
      a.addEventListener('pointerenter', function () { moveLens(a); });
      a.addEventListener('focus', function () { moveLens(a); });
    });
    navEl.addEventListener('pointerleave', function () { moveLens(home); });
    navEl.addEventListener('focusout', function (e) { if (!navEl.contains(e.relatedTarget)) moveLens(home); });
    var settle = function () { moveLens(home, true); };
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(settle); else settle();
    window.addEventListener('resize', settle);
    if (header) header.addEventListener('transitionend', function (e) { if (e.target === header.querySelector('.header-inner')) settle(); });
  }

  updateHeader();
})();

/* Desk buttons: carry the chosen desk into the enquiry box */
(function () {
  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('[data-desk]');
    if (!a) return;
    var box = document.getElementById('contact-details');
    if (box && !box.value.trim()) {
      var d = a.getAttribute('data-desk');
      box.value = /^a new/.test(d) ? 'I would like to talk about ' + d + '. ' : 'I am interested in the ' + d + '. ';
    }
  });
})();

/* Client logo strip: let anyone pause the scrolling logos (WCAG 2.2.2). */
(function () {
  var btn = document.querySelector('[data-proof-toggle]');
  if (!btn) return;
  var strip = btn.closest('.proof-strip');
  btn.addEventListener('click', function () {
    var paused = strip.classList.toggle('is-paused');
    btn.setAttribute('aria-pressed', paused ? 'true' : 'false');
    btn.querySelector('.label').textContent = paused ? 'Play logos' : 'Pause logos';
  });
})();
