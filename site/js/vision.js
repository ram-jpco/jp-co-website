/* Homepage "Our vision": reveal the two-lane picture once as it scrolls into view. */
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

})();
