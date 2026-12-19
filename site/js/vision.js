/* Homepage "Our vision": reveal the section, then play the two statements once
   ("You're stuck → We fix", then "You start → We run"). A Replay link appears at the end.
   With reduced motion, both lines show at once and nothing moves. */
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

  /* ---------- the two statements ---------- */
  var box = root.querySelector('.tvx-wrap');
  var replay = root.querySelector('.tv-replay');
  if (!box) return;
  var timers = [];
  function later(fn, ms) { timers.push(setTimeout(fn, ms)); }

  function play() {
    timers.forEach(clearTimeout); timers = [];
    if (replay) replay.hidden = true;
    box.classList.add('rs');
    box.classList.remove('p0', 'p1');
    void box.offsetWidth;
    box.classList.remove('rs');
    later(function () { box.classList.add('p0'); }, 150);
    later(function () { box.classList.add('p1'); }, 1900);
    later(function () { if (replay) replay.hidden = false; }, 3700);
  }

  box.classList.add('mo');
  var pio = new IntersectionObserver(function (entries) {
    entries.forEach(function (e) { if (e.isIntersecting) { pio.disconnect(); play(); } });
  }, { threshold: 0.4 });
  pio.observe(box);
  if (replay) replay.addEventListener('click', play);
})();
