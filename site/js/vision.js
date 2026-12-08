/* Homepage "Our vision": reveal on scroll; pause the light accents when off screen. */
(function () {
  var root = document.getElementById('vision');
  if (!root || !('IntersectionObserver' in window)) return;
  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;

  var items = root.querySelectorAll('[data-reveal]');
  root.classList.add('is-armed');
  var io = new IntersectionObserver(function (entries) {
    entries.forEach(function (e) {
      if (e.isIntersecting) { e.target.classList.add('is-in'); io.unobserve(e.target); }
    });
  }, { threshold: 0.2, rootMargin: '0px 0px -8% 0px' });
  Array.prototype.forEach.call(items, function (el) { io.observe(el); });

  var art = root.querySelector('.vis-art');
  if (art) {
    new IntersectionObserver(function (entries) {
      art.style.setProperty('--play', entries[0].isIntersecting ? 'running' : 'paused');
      Array.prototype.forEach.call(art.querySelectorAll('.vis-glow, .vis-sweep'), function (n) {
        n.style.animationPlayState = entries[0].isIntersecting ? 'running' : 'paused';
      });
    }).observe(art);
  }
})();
