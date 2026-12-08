/* Homepage vision section: existing systems stay put, friction shows,
   the intelligence layer connects, outcomes light up. */
(function () {
  var root = document.getElementById('vz');
  if (!root) return;

  var SVGNS = 'http://www.w3.org/2000/svg';
  var calm = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var stage = root.querySelector('.vz-stage');
  var svg = root.querySelector('.vz-wires');
  var eco = root.querySelector('[data-eco]');
  var layer = root.querySelector('[data-layer]');
  var outs = root.querySelectorAll('[data-out] > li');
  var tiles = root.querySelectorAll('.vz-tile');
  var steps = root.querySelectorAll('.vz-step');
  var caption = root.querySelector('p.vz-caption');
  var playBtn = root.querySelector('[data-play]');
  var DWELL = { 1: 3400, 2: 4400, 3: 3600, 4: 7000 };

  var phase = 4, playing = false, visible = false, inView = false, timer = null, raf = null;
  var wires = { i: [], o: [], f: [] };
  var packets = [], lastSpawn = 0;

  function el(name, attrs) {
    var n = document.createElementNS(SVGNS, name);
    for (var k in attrs) n.setAttribute(k, attrs[k]);
    return n;
  }

  /* ---- geometry ---- */
  function box(node, base) {
    var r = node.getBoundingClientRect();
    return { l: r.left - base.left, t: r.top - base.top, r: r.right - base.left, b: r.bottom - base.top, w: r.width, h: r.height };
  }
  function vcurve(x1, y1, x2, y2) {
    var m = (y2 - y1) / 2;
    return 'M' + x1 + ' ' + y1 + ' C' + x1 + ' ' + (y1 + m) + ' ' + x2 + ' ' + (y2 - m) + ' ' + x2 + ' ' + y2;
  }

  function layout() {
    var base = stage.getBoundingClientRect();
    var E = box(eco, base), L = box(layer, base);
    svg.setAttribute('viewBox', '0 0 ' + base.width + ' ' + base.height);
    while (svg.firstChild) svg.removeChild(svg.firstChild);
    wires = { i: [], o: [], f: [] };

    var xs = Array.prototype.map.call(tiles, function (t) { var b = box(t, base); return b.l + b.w / 2; });
    var inner = L.w - 32;

    // Ghost drops (where the layer will plug in) and integration wires
    xs.forEach(function (x, i) {
      var lx = L.l + 16 + inner * ((x - E.l) / E.w);
      var d = vcurve(x, E.b, lx, L.t);
      svg.appendChild(el('path', { d: d, class: 'w-ghost' }));
      var p = el('path', { d: d, class: 'w-i' });
      svg.appendChild(p);
      wires.i.push(p);
    });

    // Friction: arcs between neighbouring systems, each broken in the middle
    var gap = L.t - E.b;
    var dip = Math.max(18, Math.min(52, gap * 0.55));
    [[0, 1], [1, 2], [3, 4], [4, 5]].forEach(function (pair) {
      var a = xs[pair[0]], b = xs[pair[1]];
      if (Math.abs(a - b) < 8) return;
      var mx = (a + b) / 2, my = E.b + dip;
      var p = el('path', { d: 'M' + a + ' ' + E.b + ' Q' + mx + ' ' + (E.b + dip * 2) + ' ' + b + ' ' + E.b, class: 'w-f' });
      svg.appendChild(p);
      wires.f.push(p);
      svg.appendChild(el('circle', { cx: mx, cy: my, r: 7, class: 'w-break' }));
      svg.appendChild(el('path', { d: 'M' + (mx - 3) + ' ' + (my - 3) + 'L' + (mx + 3) + ' ' + (my + 3) + 'M' + (mx + 3) + ' ' + (my - 3) + 'L' + (mx - 3) + ' ' + (my + 3), class: 'w-break-x' }));
    });

    // Outcomes: one wire per outcome, or one into the stack on narrow screens
    var ob = Array.prototype.map.call(outs, function (o) { return box(o, base); });
    var stacked = ob.length > 1 && Math.abs(ob[0].t - ob[1].t) > 4;
    (stacked ? ob.slice(0, 1) : ob).forEach(function (o) {
      var x = o.l + o.w / 2;
      var p = el('path', { d: vcurve(x, L.b, x, o.t), class: 'w-o' });
      svg.appendChild(p);
      wires.o.push(p);
    });

    packets.forEach(function (k) { if (k.node.parentNode) k.node.parentNode.removeChild(k.node); });
    packets = [];
  }

  /* ---- packets ---- */
  function spawn(path, opts) {
    var len = path.getTotalLength(), start = path.getPointAtLength(len * opts.from);
    var c = el('circle', { r: opts.r || 3, class: opts.cls || 'pk', cx: start.x, cy: start.y });
    svg.appendChild(c);
    if (opts.onStart) opts.onStart();
    packets.push({ node: c, path: path, len: len, t0: performance.now(), dur: opts.dur, from: opts.from, to: opts.to, hold: opts.hold || 0, next: opts.next });
  }
  function ping(node) {
    if (!node) return;
    node.classList.remove('is-ping'); void node.offsetWidth; node.classList.add('is-ping');
    clearTimeout(node._ping);
    node._ping = setTimeout(function () { node.classList.remove('is-ping'); }, 650);
  }
  function pick(list) { return list[Math.floor(Math.random() * list.length)]; }

  function tick(now) {
    raf = null;
    if (!playing || !visible) return;
    if (now - lastSpawn > (phase === 4 ? 260 : 900)) {
      lastSpawn = now;
      if (phase === 4 && wires.i.length && packets.length < 18) {
        var down = Math.random() < 0.55;
        var wi = Math.floor(Math.random() * wires.i.length);
        var o = wires.o.length ? Math.floor(Math.random() * wires.o.length) : -1;
        spawn(wires.i[wi], {
          dur: 1100, from: down ? 0 : 1, to: down ? 1 : 0,
          onStart: down ? function () { ping(tiles[wi]); } : null,
          next: down ? (o >= 0 && Math.random() < 0.5 ? function () { spawn(wires.o[o], { dur: 700, from: 0, to: 1, next: function () { ping(outs[o]); } }); } : null)
                     : function () { ping(tiles[wi]); }
        });
      } else if (phase === 2 && wires.f.length && packets.length < 4) {
        var back = Math.random() < 0.5;
        spawn(pick(wires.f), { cls: 'pk pk-f', dur: 1500, from: back ? 1 : 0, to: 0.5, hold: 900 });
      }
    }
    packets = packets.filter(function (k) {
      var u = Math.min(1, (now - k.t0) / k.dur);
      var e = 1 - Math.pow(1 - u, 3);
      var pt = k.path.getPointAtLength(k.len * (k.from + (k.to - k.from) * e));
      k.node.setAttribute('cx', pt.x);
      k.node.setAttribute('cy', pt.y);
      var held = now - k.t0 - k.dur;
      if (u >= 1 && held >= k.hold) {
        k.node.parentNode && k.node.parentNode.removeChild(k.node);
        if (k.next) k.next();
        return false;
      }
      if (k.hold && held > 0) k.node.style.opacity = String(Math.max(0, 1 - held / k.hold));
      return true;
    });
    raf = requestAnimationFrame(tick);
  }
  function clearPackets() {
    packets.forEach(function (k) { k.node.parentNode && k.node.parentNode.removeChild(k.node); });
    packets = [];
  }

  /* ---- story ---- */
  function setPhase(n, animate) {
    phase = n;
    root.setAttribute('data-phase', String(n));
    root.style.setProperty('--vz-dwell', DWELL[n] + 'ms');
    Array.prototype.forEach.call(steps, function (b) {
      var on = Number(b.getAttribute('data-step')) === n;
      b.setAttribute('aria-pressed', on ? 'true' : 'false');
      if (on) {
        caption.innerHTML = b.getAttribute('data-caption');
        if (window.innerWidth < 600) b.scrollIntoView({ block: 'nearest', inline: 'nearest' });
        // restart the progress underline
        b.style.animation = 'none'; void b.offsetWidth; b.style.animation = '';
      }
    });
    clearPackets();
    if (n === 3 && animate && !calm) {
      wires.i.forEach(function (p) { p.style.setProperty('--len', p.getTotalLength()); });
      root.classList.add('is-drawing');
      setTimeout(function () { root.classList.remove('is-drawing'); }, 1000);
    }
  }

  function schedule() {
    clearTimeout(timer);
    if (!playing || !visible) return;
    timer = setTimeout(function () {
      setPhase(phase === 4 ? 1 : phase + 1, true);
      schedule();
    }, DWELL[phase]);
    if (!raf) raf = requestAnimationFrame(tick);
  }

  function setPlaying(on) {
    playing = on;
    root.classList.toggle('is-playing', on && visible);
    if (playBtn) {
      playBtn.setAttribute('aria-label', on ? 'Pause the animation' : 'Play the animation');
      playBtn.setAttribute('aria-pressed', on ? 'false' : 'true');
    }
    if (!on) { clearTimeout(timer); clearPackets(); }
    schedule();
  }

  /* ---- wiring ---- */
  Array.prototype.forEach.call(steps, function (b) {
    b.addEventListener('click', function () {
      setPhase(Number(b.getAttribute('data-step')), true);
      if (!calm) setPlaying(false);
    });
  });

  layout();
  if ('ResizeObserver' in window) {
    var pending = null;
    new ResizeObserver(function () {
      cancelAnimationFrame(pending);
      pending = requestAnimationFrame(layout);
    }).observe(stage);
  } else {
    window.addEventListener('resize', layout);
  }
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(layout);

  if (calm) {
    // Reduced motion: show the finished picture; the step buttons still switch states.
    setPhase(4, false);
    return;
  }

  if (playBtn) {
    playBtn.hidden = false;
    playBtn.addEventListener('click', function () { setPlaying(!playing); });
  }
  setPhase(1, false);
  playing = true;

  if ('IntersectionObserver' in window) {
    new IntersectionObserver(function (entries) {
      inView = entries[0].isIntersecting;
      visible = inView && !document.hidden;
      root.classList.toggle('is-playing', playing && visible);
      if (!visible) { clearTimeout(timer); clearPackets(); }
      schedule();
    }, { threshold: 0.25 }).observe(root);
  } else {
    inView = visible = true;
    setPlaying(true);
  }
  document.addEventListener('visibilitychange', function () {
    visible = inView && !document.hidden;
    root.classList.toggle('is-playing', playing && visible);
    if (document.hidden) { clearTimeout(timer); clearPackets(); } else schedule();
  });
})();
