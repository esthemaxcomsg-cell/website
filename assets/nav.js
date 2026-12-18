/* Phone menu: adds a menu button to the header that shows and hides the main navigation
   (the drop-down links are plain HTML in every page, so crawlers see them without this).
   On phones the Facials and Pro Knowledge lists fold away behind an arrow button. */
(function () {
  var header = document.querySelector('.site-header, .site-head');
  var nav = header && header.querySelector('.main-nav');
  if (!nav) return;
  var root = document.documentElement;
  var ICON_OPEN = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg>';
  var ICON_CLOSE = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg>';
  var btn = document.createElement('button');
  btn.className = 'nav-toggle';
  btn.type = 'button';
  btn.setAttribute('aria-label', 'Menu');
  btn.setAttribute('aria-expanded', 'false');
  btn.innerHTML = ICON_OPEN;
  nav.parentNode.appendChild(btn);

  function setOpen(open) {
    header.classList.toggle('nav-open', open);
    root.classList.toggle('nav-lock', open);
    btn.setAttribute('aria-expanded', open ? 'true' : 'false');
    btn.setAttribute('aria-label', open ? 'Close menu' : 'Menu');
    btn.innerHTML = open ? ICON_CLOSE : ICON_OPEN;
  }
  btn.addEventListener('click', function () { setOpen(!header.classList.contains('nav-open')); });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape') setOpen(false); });
  // a tap on a link (or a same-page anchor) closes the menu
  nav.addEventListener('click', function (e) { if (e.target.closest('a')) setOpen(false); });
  // back to a wide screen: drop the open state so the page can scroll
  window.addEventListener('resize', function () { if (window.innerWidth > 1180) setOpen(false); });

  // drop-down groups: an arrow button beside the link opens and closes the list on phones
  Array.prototype.forEach.call(nav.querySelectorAll('.nav-dd'), function (dd, i) {
    var link = dd.querySelector(':scope > a');
    var menu = dd.querySelector('.nav-dd-menu');
    if (!link || !menu) return;
    if (!menu.id) menu.id = 'nav-dd-' + i;
    var b = document.createElement('button');
    b.type = 'button';
    b.className = 'nav-dd-btn';
    b.setAttribute('aria-expanded', 'false');
    b.setAttribute('aria-controls', menu.id);
    b.setAttribute('aria-label', 'Show ' + link.textContent.trim() + ' pages');
    link.insertAdjacentElement('afterend', b);
    b.addEventListener('click', function (e) {
      e.stopPropagation();
      var open = dd.classList.toggle('open');
      b.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
  });
})();
