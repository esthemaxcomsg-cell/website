/* Phone menu: adds a menu button to the header that shows and hides the main navigation
   (the drop-down links are plain HTML in every page, so crawlers see them without this). */
(function () {
  var header = document.querySelector('.site-header, .site-head');
  var nav = header && header.querySelector('.main-nav');
  if (!nav) return;
  var btn = document.createElement('button');
  btn.className = 'nav-toggle';
  btn.type = 'button';
  btn.setAttribute('aria-label', 'Menu');
  btn.setAttribute('aria-expanded', 'false');
  btn.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg>';
  nav.parentNode.appendChild(btn);
  btn.addEventListener('click', function () {
    var open = header.classList.toggle('nav-open');
    btn.setAttribute('aria-expanded', open ? 'true' : 'false');
  });
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape') { header.classList.remove('nav-open'); btn.setAttribute('aria-expanded', 'false'); }
  });
})();
