/* Homepage "Our vision": reveal the section, then play the two-lane motion graphic once.
   Lane 1 (automate) plays first, then lane 2 (build). A Replay link appears at the end.
   With reduced motion, everything shows in its finished state and nothing moves. */
(function () {
  var root = document.getElementById('vision');
  if (!root) return;
  var calm = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (calm || !('IntersectionObserver' in window)) return;

  /* ---------- reveal ---------- */
  root.classList.add('is-armed');
  var rio = new IntersectionObserver(function (entries) {
    entries.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('is-in'); rio.unobserve(e.target); } });
  }, { threshold: 0.2, rootMargin: '0px 0px -8% 0px' });
  Array.prototype.forEach.call(root.querySelectorAll('[data-reveal]'), function (el) { rio.observe(el); });

  /* ---------- motion graphic ---------- */
  var tv = root.querySelector('.tv');
  var replay = root.querySelector('.tv-replay');
  if (!tv) return;
  var timers = [];
  function later(fn, ms) { timers.push(setTimeout(fn, ms)); }
  function clear() { timers.forEach(clearTimeout); timers = []; }

  function play() {
    clear();
    if (replay) replay.hidden = true;
    tv.classList.add('rs');
    tv.classList.remove('l1', 'l2');
    lane1Done = false;
    void tv.offsetWidth;               /* apply the start state instantly */
    tv.classList.remove('rs');
    later(function () { tv.classList.add('l1'); }, 150);
    later(function () { lane1Done = true; startLane2(); }, 5000);
  }

  /* Lane 2 starts after lane 1, and only once its card is on screen (matters on phones,
     where the lanes are stacked). */
  var lane1Done = false, launchSeen = false;
  function startLane2() {
    if (!lane1Done || !launchSeen || tv.classList.contains('l2')) return;
    tv.classList.add('l2');
    later(function () { if (replay) replay.hidden = false; }, 3200);
  }
  var launch = tv.querySelector('.tv-launch');
  if (launch) {
    new IntersectionObserver(function (entries) {
      entries.forEach(function (e) { if (e.isIntersecting) { launchSeen = true; startLane2(); } });
    }, { threshold: 0.5 }).observe(launch);
  } else { launchSeen = true; }

  tv.classList.add('mo');
  var pio = new IntersectionObserver(function (entries) {
    entries.forEach(function (e) {
      if (e.isIntersecting) { pio.disconnect(); play(); }
    });
  }, { threshold: 0.35 });
  pio.observe(tv);
  if (replay) replay.addEventListener('click', play);
})();
