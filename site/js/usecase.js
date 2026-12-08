/* Homepage: the same job run twice, by hand and with agents, on the same tools.
   Times are in simulated minutes; the morning runs 9:00 to 11:00. */
(function () {
  var root = document.getElementById('uc');
  var src = document.getElementById('uc-data');
  if (!root || !src) return;

  var DATA = JSON.parse(src.textContent);
  var WINDOW = 120;            // simulated minutes
  var SPEED = 5;               // simulated minutes per real second
  var START = 9 * 60;          // 9:00 AM
  var calm = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  var stage = root.querySelector('[data-stage]');
  var clock = root.querySelector('[data-clock]');
  var playBtn = root.querySelector('[data-play]');
  var tabs = root.querySelectorAll('.uc-tab');
  var statSpeed = root.querySelector('[data-stat="speed"]');
  var statMore = root.querySelector('[data-stat="more"]');
  var statNoun = root.querySelector('[data-stat-noun]');
  var statNounOne = root.querySelector('[data-stat-noun-one]');
  var statTime = root.querySelector('[data-stat-time]');

  var uc, plan, lanes = {}, simT = 0, last = 0, raf = null;
  var running = false, inView = false, started = false;

  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function fmt(min) {
    var t = Math.round(START + min), h = Math.floor(t / 60), m = t % 60;
    return ((h + 11) % 12 + 1) + ':' + (m < 10 ? '0' : '') + m + (h < 12 ? ' AM' : ' PM');
  }
  function sum(steps, key) { return steps.reduce(function (a, s) { return a + s[key]; }, 0); }

  /* ---- schedule: who works on which order when ---- */
  function build(u) {
    var arrivals = [];
    for (var t = 0; t < WINDOW; t += u.every) arrivals.push(t);
    var manual = [], prevEnd = 0;
    arrivals.forEach(function (a, k) {
      var start = Math.max(a, prevEnd), b = [start];
      u.steps.forEach(function (s) { b.push(b[b.length - 1] + s.man); });
      prevEnd = b[b.length - 1];
      manual.push({ id: u.first + k, arr: a, bounds: b });
    });
    var ai = arrivals.map(function (a, k) {
      var held = k % 6 === 5, b = [a];
      u.steps.forEach(function (s, j) { b.push(b[b.length - 1] + s.ai + (held && j === 3 ? 3 : 0)); });
      return { id: u.first + k, arr: a, bounds: b, held: held };
    });
    return { manual: manual, ai: ai };
  }
  function stepAt(o, t) {
    for (var j = 0; j < o.bounds.length - 1; j++) if (t >= o.bounds[j] && t < o.bounds[j + 1]) return j;
    return -1;
  }

  /* ---- markup ---- */
  function laneHTML(kind) {
    var ai = kind === 'ai';
    var stations = uc.steps.map(function (s) {
      return '<li class="uc-st"><span class="uc-st-ico">' + s.ico + '</span><span class="uc-st-name">' + esc(s.name) + '</span></li>';
    }).join('');
    return '<div class="uc-lane" data-lane="' + kind + '">' +
      '<div class="uc-who"><span class="uc-who-ico">' + (ai ? DATA.icons.spark : DATA.icons.person) + '</span><div>' +
      '<p class="uc-who-name">' + (ai ? 'With JP &amp; Co. agents' : 'By hand') + '</p>' +
      '<p class="uc-who-sub">' + (ai ? 'Same tools. A person approves exceptions.' : 'Your team, one step at a time') + '</p></div></div>' +
      '<div class="uc-track"><div class="uc-rail"></div><ol class="uc-stations" role="list">' + stations + '</ol><div class="uc-tokens"></div></div>' +
      '<div class="uc-meta"><p><b data-done>0</b>done</p><p><b data-wait>0</b>waiting</p></div>' +
      '<p class="uc-now" data-now aria-hidden="true"></p></div>';
  }
  function mount() {
    stage.innerHTML = laneHTML('manual') + laneHTML('ai') +
      '<p class="visually-hidden">' + esc(uc.tab) + ': by hand each one takes ' + sum(uc.steps, 'man') + ' minutes; with our agents on the same tools it takes about ' +
      Math.round(sum(uc.steps, 'ai') * 10) / 10 + ' minutes.</p>';
    ['manual', 'ai'].forEach(function (k) {
      var l = stage.querySelector('[data-lane="' + k + '"]');
      lanes[k] = { el: l, st: l.querySelectorAll('.uc-st'), tokens: l.querySelector('.uc-tokens'), done: l.querySelector('[data-done]'),
                   wait: l.querySelector('[data-wait]'), now: l.querySelector('[data-now]'), live: {} };
    });
    var x = Math.round(sum(uc.steps, 'man') / sum(uc.steps, 'ai'));
    statSpeed.textContent = x + '×';
    statNoun.textContent = uc.noun;
    statNounOne.textContent = uc.noun.replace(/s$/, '');
  }

  /* ---- drawing ---- */
  function stationX(lane, j) {
    var st = lane.st[j], track = lane.tokens.getBoundingClientRect(), r = st.getBoundingClientRect();
    return r.left - track.left + r.width / 2;
  }
  function token(lane, o, j, held) {
    var t = lane.live[o.id];
    if (!t) {
      t = document.createElement('span');
      t.className = 'uc-token';
      t.textContent = '#' + o.id;
      t.style.left = stationX(lane, Math.max(0, j)) + 'px';
      lane.tokens.appendChild(t);
      lane.live[o.id] = t;
    }
    t.style.left = stationX(lane, j) + 'px';
    t.classList.toggle('is-held', !!held);
    t.seen = true;
  }
  function sweep(lane) {
    Object.keys(lane.live).forEach(function (id) {
      var t = lane.live[id];
      if (!t.seen) {
        t.classList.add('is-out');
        delete lane.live[id];
        setTimeout(function () { t.remove(); }, 320);
      }
      t.seen = false;
    });
  }
  function light(lane, on) {
    Array.prototype.forEach.call(lane.st, function (s, j) { s.classList.toggle('is-on', !!on[j]); });
  }

  function render(t, final) {
    clock.textContent = fmt(t);
    // By hand: one person, one order at a time, the rest queue up
    var L = lanes.manual, doneM = 0, started = 0, cur = null, cj = -1;
    plan.manual.forEach(function (o) {
      if (o.bounds[o.bounds.length - 1] <= t) doneM++;
      if (o.bounds[0] <= t) started++;
      var j = stepAt(o, t);
      if (j >= 0) { cur = o; cj = j; }
    });
    var arrived = plan.manual.filter(function (o) { return o.arr <= t; }).length;
    L.done.textContent = doneM;
    L.wait.textContent = Math.max(0, arrived - started);
    var onM = {};
    if (cur && !final) { onM[cj] = true; token(L, cur, cj); }
    light(L, onM); sweep(L);
    L.now.innerHTML = final
      ? '<b>By ' + fmt(WINDOW) + ':</b> ' + doneM + ' ' + uc.noun + ' done, ' + Math.max(0, arrived - doneM) + ' still waiting.'
      : cur ? '<b>#' + cur.id + '</b> · ' + esc(uc.steps[cj].act) + '…' : 'Waiting for the next one.';

    // With agents: every order starts the moment it arrives
    var A = lanes.ai, doneA = 0, onA = {}, heldNow = null;
    plan.ai.forEach(function (o) {
      if (o.bounds[o.bounds.length - 1] <= t) { doneA++; return; }
      var j = stepAt(o, t);
      if (j < 0 || final) return;
      if (o.held && j === 3) heldNow = o;
      onA[j] = true;
      token(A, o, j, o.held && j === 3);
    });
    A.done.textContent = doneA;
    A.wait.textContent = 0;
    light(A, onA); sweep(A);
    A.now.innerHTML = final
      ? '<b>By ' + fmt(WINDOW) + ':</b> ' + doneA + ' ' + uc.noun + ' done, none waiting.'
      : heldNow ? '<b>#' + heldNow.id + '</b> ' + esc(uc.held) + '. Everything else keeps moving.'
      : 'Agents read, enter, check and send. Each one takes about ' + Math.round(sum(uc.steps, 'ai')) + ' minutes.';

    statMore.textContent = '+' + Math.max(0, doneA - doneM);
    statTime.textContent = fmt(t);
  }

  /* ---- playback ---- */
  function setMode(m) {
    playBtn.setAttribute('data-mode', m);
    playBtn.setAttribute('aria-label', m === 'pause' ? 'Pause' : m === 'play' ? 'Play' : 'Run it again');
  }
  function frame(now) {
    raf = null;
    if (!running) return;
    var dt = Math.min(0.1, (now - last) / 1000);
    last = now;
    simT = Math.min(WINDOW, simT + dt * SPEED);
    var end = simT >= WINDOW;
    render(simT, end);
    if (end) { running = false; setMode('replay'); return; }
    raf = requestAnimationFrame(frame);
  }
  function play() {
    if (simT >= WINDOW) { simT = 0; mount(); }
    running = true; started = true; setMode('pause');
    last = performance.now();
    if (!raf) raf = requestAnimationFrame(frame);
  }
  function pause() { running = false; setMode(simT >= WINDOW ? 'replay' : 'play'); }

  function choose(i) {
    uc = DATA.cases[i];
    plan = build(uc);
    Array.prototype.forEach.call(tabs, function (b, k) { b.setAttribute('aria-pressed', k === i ? 'true' : 'false'); });
    simT = 0;
    mount();
    if (calm) { render(WINDOW, true); return; }
    render(0, false);
    if (inView) play();
  }

  root.classList.add('is-live');
  Array.prototype.forEach.call(tabs, function (b) {
    b.addEventListener('click', function () { choose(Number(b.getAttribute('data-uc'))); });
  });
  choose(0);

  if (calm) return; // reduced motion: finished results only, tabs still switch

  playBtn.hidden = false;
  playBtn.addEventListener('click', function () { running ? pause() : play(); });
  window.addEventListener('resize', function () {
    Object.keys(lanes).forEach(function (k) { Object.keys(lanes[k].live).forEach(function (id) { lanes[k].live[id].remove(); }); lanes[k].live = {}; });
    render(simT, simT >= WINDOW);
  });

  if ('IntersectionObserver' in window) {
    new IntersectionObserver(function (entries) {
      inView = entries[0].isIntersecting;
      if (inView && !started) play();
      else if (!inView && running) { running = false; started = true; setMode('play'); }
      else if (inView && playBtn.getAttribute('data-mode') === 'play' && root.dataset.autoResume !== 'no') play();
    }, { threshold: 0.35 }).observe(root);
    playBtn.addEventListener('click', function () { root.dataset.autoResume = running ? '' : 'no'; });
  } else {
    inView = true; play();
  }
  document.addEventListener('visibilitychange', function () { if (document.hidden && running) pause(); });
})();
