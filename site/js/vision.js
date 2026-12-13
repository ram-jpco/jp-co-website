/* Homepage "Our vision": scroll reveal, plus the transformation journey.
   Five panels light up in order; light ribbons and data particles flow through them.
   Before the intelligence layer switches on, flow stalls at the friction panel and stops
   at the core. After it, everything moves through and turns gold. */
(function () {
  var root = document.getElementById('vision');
  if (!root) return;
  var calm = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* ---------- reveal ---------- */
  if (!calm && 'IntersectionObserver' in window) {
    root.classList.add('is-armed');
    var rio = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('is-in'); rio.unobserve(e.target); } });
    }, { threshold: 0.2, rootMargin: '0px 0px -8% 0px' });
    Array.prototype.forEach.call(root.querySelectorAll('[data-reveal]'), function (el) { rio.observe(el); });
  }

  /* outcome lines draw in as the cards arrive */
  var outs = document.querySelectorAll('[data-out]');
  if (outs.length) {
    if (calm || !('IntersectionObserver' in window)) Array.prototype.forEach.call(outs, function (o) { o.classList.add('is-in'); });
    else {
      var oio = new IntersectionObserver(function (entries) {
        entries.forEach(function (e, i) { if (e.isIntersecting) { var el = e.target; setTimeout(function () { el.classList.add('is-in'); }, 120 * Array.prototype.indexOf.call(outs, el)); oio.unobserve(el); } });
      }, { threshold: 0.4 });
      Array.prototype.forEach.call(outs, function (o) { oio.observe(o); });
    }
  }


  /* ---------- two paths: tabs ---------- */
  (function () {
    var list = root.querySelector('.vis-tabs');
    if (!list) return;
    var tabs = list.querySelectorAll('[role="tab"]');
    function pick(t, focus) {
      Array.prototype.forEach.call(tabs, function (x) {
        var on = x === t;
        x.setAttribute('aria-selected', String(on));
        x.tabIndex = on ? 0 : -1;
        var panel = document.getElementById(x.getAttribute('aria-controls'));
        if (panel) panel.hidden = !on;
      });
      if (focus) t.focus();
      window.dispatchEvent(new Event('resize'));
    }
    Array.prototype.forEach.call(tabs, function (t, i) {
      t.addEventListener('click', function () { pick(t); });
      t.addEventListener('keydown', function (e) {
        var k = e.key, n = tabs.length, j = -1;
        if (k === 'ArrowRight') j = (i + 1) % n; else if (k === 'ArrowLeft') j = (i - 1 + n) % n;
        else if (k === 'Home') j = 0; else if (k === 'End') j = n - 1;
        if (j >= 0) { e.preventDefault(); pick(tabs[j], true); }
      });
    });
  })();

  /* ---------- journey ---------- */
  var jr = document.getElementById('jr');
  if (!jr) return;
  var canvas = jr.querySelector('.jr-canvas');
  var ctx = canvas.getContext && canvas.getContext('2d');
  var cards = jr.querySelectorAll('.jr-card');
  var playBtn = jr.querySelector('[data-play]');
  var DWELL = [900, 1700, 2000, 2400, 1900, 2000, 4800]; // step 0..5, then hold
  var step = 5, timer = null, raf = null, playing = false, inView = false, t0 = performance.now();
  var W = 0, H = 0, dpr = 1, vertical = false, axis = {}, particles = [];

  var LOG = [
    ['09:41:02', 'inbox', '12 new items \u00b7 3 tools \u00b7 4 people'],
    ['09:41:02', 'systems', 'gmail, tally, sheets, whatsapp \u00b7 all unchanged'],
    ['09:41:05', 'friction', 'invoice waiting 2 days \u00b7 retyped by hand into tally'],
    ['09:41:08', 'agent', 'connected to existing tools \u00b7 no migration'],
    ['09:41:11', 'workflow', 'invoice \u2192 read \u2192 checked \u2192 entered \u2192 team notified'],
    ['09:41:14', 'outcome', 'done in minutes \u00b7 1 exception sent to a person']
  ];
  var logEl = jr.querySelector('[data-log]'), hudStage = jr.querySelector('[data-hud-stage]'), hudClock = jr.querySelector('[data-hud-clock]');
  var runStart = performance.now(), logIdx = 0;
  function setLog(n) {
    if (!logEl) return;
    var l = LOG[Math.max(0, Math.min(LOG.length - 1, n))];
    logEl.querySelector('time').textContent = l[0];
    logEl.querySelector('.k').textContent = l[1];
    logEl.querySelector('.v').textContent = l[2];
    logEl.classList.remove('is-swap'); void logEl.offsetWidth; logEl.classList.add('is-swap');
  }
  function tickClock(now) {
    if (hudClock) hudClock.textContent = 't+' + ((now - runStart) / 1000).toFixed(1).padStart(4, '0') + 's';
  }

  function setStep(n) {
    step = n;
    jr.setAttribute('data-step', String(n));
    Array.prototype.forEach.call(cards, function (c, i) {
      var k = i + 1;
      c.classList.toggle('is-on', k <= n);
      c.classList.remove('is-now');
    });
    cards[1] && cards[1].classList.toggle('is-fixed', n >= 3);
    jr.classList.toggle('is-live', n >= 3);
    logIdx = n >= 3 ? 3 : 0;
    setLog(logIdx);
  }

  /* geometry: one axis the light travels along, with marks at each panel */
  function measure() {
    var r = jr.getBoundingClientRect();
    if (!r.width || !r.height) return; // panel hidden (other tab): keep the last good geometry
    W = r.width; H = r.height;
    vertical = window.innerWidth < 900;
    dpr = Math.min(vertical ? 1 : 1.5, window.devicePixelRatio || 1);
    canvas.width = Math.round(W * dpr); canvas.height = Math.round(H * dpr);
    ctx && ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    vertical = window.innerWidth < 900;
    var marks = Array.prototype.map.call(cards, function (c) {
      var g = c.querySelector('.jr-glass').getBoundingClientRect();
      return vertical ? (g.top - r.top + g.height / 2) : (g.left - r.left + g.width / 2);
    });
    var first = cards[0].querySelector('.jr-glass').getBoundingClientRect();
    var len = vertical ? H : W;
    axis = {
      len: len,
      base: vertical ? 17 : (first.bottom - r.top + 34),
      marks: marks.map(function (m) { return m / len; }),
      span: (vertical ? first.height : first.width) / len
    };
    buildCache();
  }

  function pt(u, k, t) {
    // position on strand k at u (0..1 along the axis), time t (s)
    var core = axis.marks[2];
    var near = Math.exp(-Math.pow((u - core) / 0.16, 2));          // ribbons gather into the core
    var amp = (vertical ? 6 : 14) * (1 - 0.65 * near) + (vertical ? 2 : 4);
    var fr = axis.marks[1], tangle = 0;
    if (step < 3 && step >= 2) tangle = Math.exp(-Math.pow((u - fr) / 0.07, 2)) * (vertical ? 5 : 9) * Math.sin(u * 140 + t * 9 + k);
    var off = Math.sin(u * (vertical ? 9 : 7) + t * (0.7 + k * 0.13) + k * 1.7) * amp * (0.5 + k * 0.14) + tangle;
    var a = u * axis.len;
    return vertical ? { x: axis.base + off, y: a } : { x: a, y: axis.base + off };
  }

  var cache = null;
  function buildCache() {
    if (!ctx) return;
    var core = axis.marks[2];
    function grad(pass, lit) {
      var g = vertical ? ctx.createLinearGradient(0, 0, 0, H) : ctx.createLinearGradient(0, 0, W, 0);
      var left = 0.5 * (pass ? 1 : 0.18), right = (lit ? 0.6 : 0.08) * (pass ? 1 : 0.18);
      g.addColorStop(0, 'rgba(' + BLUE + ',0)');
      g.addColorStop(0.08, 'rgba(' + BLUE + ',' + left + ')');
      g.addColorStop(Math.max(0.1, core - 0.08), 'rgba(' + SILVER + ',' + left + ')');
      g.addColorStop(core, 'rgba(' + GOLD + ',' + Math.max(left, right) + ')');
      g.addColorStop(0.92, 'rgba(' + GOLD + ',' + right + ')');
      g.addColorStop(1, 'rgba(' + GOLD + ',0)');
      return g;
    }
    var grads = [[grad(0, false), grad(1, false)], [grad(0, true), grad(1, true)]];
    var floorCols = [];
    for (var x = 8; x < W; x += 15) {
      var c = mix(BLUE, GOLD, Math.min(1, Math.max(0, (x / W - 0.3) * 1.6)));
      floorCols.push([x, 'rgb(' + c.map(Math.round) + ')']);
    }
    var pc = mix(SILVER, BLUE, 0.4).map(Math.round);
    cache = { grads: grads, floor: floorCols, gold: 'rgb(' + GOLD + ')', blue: 'rgb(' + pc + ')' };
  }

  function mix(a, b, f) { return [a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, a[2] + (b[2] - a[2]) * f]; }
  var BLUE = [57, 125, 186], SILVER = [173, 197, 222], GOLD = [212, 180, 131];

  function drawRibbons(t) {
    var core = axis.marks[2], lit = step >= 3, live = step >= 1;
    var N = 5, steps = vertical ? 40 : 64;
    ctx.globalCompositeOperation = 'lighter';
    for (var k = 0; k < N; k++) {
      for (var pass = vertical ? 1 : 0; pass < 2; pass++) {
        ctx.beginPath();
        for (var i = 0; i <= steps; i++) {
          var u = i / steps, p = pt(u, k, t);
          i ? ctx.lineTo(p.x, p.y) : ctx.moveTo(p.x, p.y);
        }
        ctx.strokeStyle = cache.grads[lit ? 1 : 0][pass];
        ctx.lineWidth = pass ? 1.1 : 7;
        ctx.stroke();
      }
    }
    ctx.globalCompositeOperation = 'source-over';
  }

  function drawFloor(t) {
    if (vertical) return;
    var rows = 7, y0 = H - 92, cols = cache.floor;
    for (var r = 0; r < rows; r++) {
      ctx.globalAlpha = 0.06 + r * 0.035;
      for (var i = 0; i < cols.length; i++) {
        var x = cols[i][0];
        var y = y0 + r * 10 + Math.sin(x * 0.011 + t * 0.55 + r * 0.5) * 14 + Math.sin(x * 0.004 - t * 0.3) * 10;
        ctx.fillStyle = cols[i][1];
        ctx.fillRect(x, y, 1.8, 1.8);
      }
    }
    ctx.globalAlpha = 1;
  }

  function spawn() {
    particles.push({ u: 0.02, k: Math.floor(Math.random() * 5), v: 0.07 + Math.random() * 0.05, s: 1.4 + Math.random() * 1.4, life: 1 });
  }

  function drawParticles(t, dt) {
    var core = axis.marks[2], fr = axis.marks[1], open = step >= 3;
    var cap = vertical ? 12 : (open ? 40 : 22);
    if (step >= 1 && particles.length < cap && Math.random() < (open ? 0.5 : 0.18)) spawn();
    ctx.globalCompositeOperation = 'lighter';
    particles = particles.filter(function (p) {
      var speed = p.v;
      if (!open) {
        var d = Math.abs(p.u - fr);
        if (step >= 2 && d < 0.06) speed *= 0.12;                   // jams at the friction panel
        if (p.u > core - 0.05) { speed = 0; p.life -= dt * 1.2; }    // nowhere to go yet
      } else if (Math.abs(p.u - core) < 0.04) speed *= 0.6;          // brief pass through the core
      p.u += speed * dt;
      if (p.u >= 0.99 || p.life <= 0) return false;
      var q = pt(p.u, p.k, t);
      var gold = p.u > core - 0.02 && open;
      var a = Math.min(1, p.life) * (gold ? 0.95 : 0.8);
      ctx.fillStyle = gold ? cache.gold : cache.blue;
      ctx.globalAlpha = a * 0.18;
      ctx.beginPath(); ctx.arc(q.x, q.y, p.s * 3.2, 0, 6.283); ctx.fill();
      ctx.globalAlpha = a;
      ctx.beginPath(); ctx.arc(q.x, q.y, p.s, 0, 6.283); ctx.fill();
      return true;
    });
    ctx.globalAlpha = 1;
    ctx.globalCompositeOperation = 'source-over';
  }

  var last = performance.now();
  function frame(now) {
    raf = null;
    if (vertical && now - last < 30) { if (playing && inView) raf = requestAnimationFrame(frame); return; } // steady 30 fps on phones
    var t = (now - t0) / 1000, dt = Math.min(0.05, (now - last) / 1000);
    last = now;
    render(t, dt);
    tickClock(now);
    if (playing && inView) raf = requestAnimationFrame(frame);
  }
  function render(t, dt) {
    if (!ctx || !W || !cache) return;
    ctx.clearRect(0, 0, W, H);
    drawFloor(t);
    drawRibbons(t);
    if (dt) drawParticles(t, dt);
  }

  function next() {
    clearTimeout(timer);
    if (!playing || !inView) return;
    timer = setTimeout(function () {
      logIdx = step >= 3 ? 3 + ((logIdx - 3 + 1) % 3) : (logIdx + 1) % 3;
      setLog(logIdx);
      next();
    }, 2600);
  }
  function start() {
    if (!raf && playing && inView) { last = performance.now(); raf = requestAnimationFrame(frame); }
    next();
  }
  function stop() { clearTimeout(timer); if (raf) cancelAnimationFrame(raf); raf = null; }

  measure();
  if ('ResizeObserver' in window) {
    var rq = null;
    new ResizeObserver(function () { cancelAnimationFrame(rq); rq = requestAnimationFrame(function () { measure(); if (!playing || !inView) render((performance.now() - t0) / 1000, 0); }); }).observe(jr);
  }
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(function () { measure(); render(0, 0); });

  var sw = jr.querySelector('[data-switch]'), touched = false, autoT = null;
  function flip(on) {
    setStep(on ? 5 : 2);
    if (sw) sw.setAttribute('aria-pressed', String(on));
    particles = [];
  }
  if (sw) sw.addEventListener('click', function () { touched = true; clearTimeout(autoT); flip(step < 3); });

  if (calm || !('IntersectionObserver' in window)) {
    flip(true);
    if (hudClock) hudClock.textContent = 't+08.9s';
    render(1.2, 0);
    return;
  }

  flip(false);
  playing = true;
  playBtn.hidden = false;
  playBtn.addEventListener('click', function () {
    playing = !playing;
    jr.classList.toggle('is-paused', !playing);
    playBtn.setAttribute('aria-label', playing ? 'Pause the animation' : 'Play the animation');
    playing ? start() : stop();
    jr.classList.toggle('is-frozen', !playing);
  });
  new IntersectionObserver(function (entries) {
    inView = entries[0].isIntersecting;
    if (inView) {
      start();
      // nobody has pressed it yet: switch it on for them after a short look at the "before"
      if (!touched && step < 3 && !autoT) autoT = setTimeout(function () { autoT = null; if (!touched && inView) flip(true); }, 6500);
    } else { stop(); clearTimeout(autoT); autoT = null; }
  }, { threshold: 0.35 }).observe(jr);
  document.addEventListener('visibilitychange', function () {
    if (document.hidden) stop(); else if (inView) start();
  });
})();
