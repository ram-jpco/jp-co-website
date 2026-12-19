/* Homepage "Our vision": fade the section in once as it scrolls into view.
   The two statements around the JP monogram are static. */
(function () {
  var root = document.getElementById('vision');
  if (!root) return;
  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches || !('IntersectionObserver' in window)) return;
  root.classList.add('is-armed');
  var rio = new IntersectionObserver(function (entries) {
    entries.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('is-in'); rio.unobserve(e.target); } });
  }, { threshold: 0.2, rootMargin: '0px 0px -8% 0px' });
  Array.prototype.forEach.call(root.querySelectorAll('[data-reveal]'), function (el) { rio.observe(el); });
})();
