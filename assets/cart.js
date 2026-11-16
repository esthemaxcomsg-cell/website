/* Header cart, on every page: a bag icon with a count beside the main navigation and a
   drop-down mini cart. Products and prices come from Stripe through /api/products,
   payment goes through Stripe Checkout via /api/checkout. The cart itself is kept in
   this browser (localStorage), so it follows the visitor from page to page. */
(function () {
  if (window.EMCart) return;
  var KEY = 'em_cart', PKEY = 'em_shop_products', FRESH = 2 * 60 * 1000;
  var esc = function (s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); };
  var money = function (c) { return 'S$' + (c / 100).toFixed(2); };
  var PRODUCTS = null, loading = null, failed = false, wrap = null;

  function read() { try { var c = JSON.parse(localStorage.getItem(KEY)); return c && typeof c === 'object' ? c : {}; } catch (e) { return {}; } }
  var cart = read();
  function store() { try { localStorage.setItem(KEY, JSON.stringify(cart)); } catch (e) {} }
  function count() { return Object.keys(cart).reduce(function (s, k) { return s + (+cart[k] || 0); }, 0); }
  function find(id) { return (PRODUCTS || []).filter(function (p) { return p.price === id; })[0]; }

  function prune() {
    if (!PRODUCTS) return;
    var changed = false;
    Object.keys(cart).forEach(function (id) { if (!find(id)) { delete cart[id]; changed = true; } });
    if (changed) store();
  }

  function load(force) {
    if (PRODUCTS && !force) return Promise.resolve(PRODUCTS);
    if (loading) return loading;
    if (!force) {
      try {
        var c = JSON.parse(sessionStorage.getItem(PKEY));
        if (c && Date.now() - c.t < FRESH) { PRODUCTS = c.list; prune(); render(); return Promise.resolve(PRODUCTS); }
      } catch (e) {}
    }
    loading = fetch('/api/products').then(function (r) { return r.ok ? r.json() : Promise.reject(r); }).then(function (d) {
      PRODUCTS = d.products || []; failed = false; loading = null;
      try { sessionStorage.setItem(PKEY, JSON.stringify({ t: Date.now(), list: PRODUCTS })); } catch (e) {}
      prune(); render();
      return PRODUCTS;
    }, function (e) { loading = null; failed = true; render(); throw e; });
    return loading;
  }

  /* ---------- header button and drop-down ---------- */
  var BAG = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 8h14l-1.2 12H6.2z"/><path d="M9 8V6.5a3 3 0 0 1 6 0V8"/></svg>';
  var LOCK = '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="4" y="11" width="16" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/></svg>';

  function mount() {
    var nav = document.querySelector('header .main-nav');
    if (!nav) return;
    wrap = document.createElement('div');
    wrap.className = 'em-cart';
    wrap.innerHTML =
      '<button class="em-cart-btn" type="button" aria-label="Cart" aria-haspopup="dialog" aria-expanded="false">' + BAG + '<span class="em-cart-n" hidden>0</span></button>' +
      '<div class="em-cart-pop" role="dialog" aria-label="Your cart">' +
        '<div class="em-cart-head"><b>Your cart</b><button class="em-cart-x" type="button" aria-label="Close cart">&times;</button></div>' +
        '<div class="em-cart-lines"></div>' +
        '<div class="em-cart-foot">' +
          '<div class="em-cart-sub"><span>Subtotal</span><b>S$0.00</b></div>' +
          '<button class="em-cart-go" type="button">Checkout</button>' +
          '<div class="em-cart-err"></div>' +
          '<a class="em-cart-shop" href="/shops/">Continue shopping</a>' +
          '<div class="em-cart-secure">' + LOCK + 'Secure checkout by Stripe</div>' +
        '</div>' +
      '</div>';
    nav.insertAdjacentElement('afterend', wrap);
    wrap.querySelector('.em-cart-btn').addEventListener('click', function () { wrap.classList.contains('open') ? close() : open(); });
    wrap.querySelector('.em-cart-x').addEventListener('click', close);
    wrap.querySelector('.em-cart-go').addEventListener('click', function (e) {
      checkout(Object.keys(cart).map(function (id) { return { price: id, quantity: cart[id] }; }), e.currentTarget, wrap.querySelector('.em-cart-err'));
    });
    wrap.querySelector('.em-cart-lines').addEventListener('click', function (e) {
      var b = e.target.closest('button[data-id]'); if (!b) return;
      var id = b.getAttribute('data-id');
      if (b.hasAttribute('data-rm')) delete cart[id];
      else { cart[id] = Math.min(99, (cart[id] || 0) + Number(b.getAttribute('data-d'))); if (cart[id] <= 0) delete cart[id]; }
      store(); render();
    });
    document.addEventListener('click', function (e) {
      if (!wrap.classList.contains('open')) return;
      if (e.composedPath && e.composedPath().indexOf(wrap) > -1) return;
      close();
    });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape') close(); });
    render();
  }

  function open() {
    if (!wrap) return;
    setTimeout(function () {                       // after the click that opened it has finished
      wrap.classList.add('open');
      wrap.querySelector('.em-cart-btn').setAttribute('aria-expanded', 'true');
    }, 0);
    if (count()) load().catch(function () {});
    render();
  }
  function close() {
    if (!wrap) return;
    wrap.classList.remove('open');
    wrap.querySelector('.em-cart-btn').setAttribute('aria-expanded', 'false');
  }

  function render() {
    var n = count();
    document.querySelectorAll('[data-cart-count]').forEach(function (el) { el.textContent = n; });
    if (!wrap) return;
    var badge = wrap.querySelector('.em-cart-n');
    badge.textContent = n; badge.hidden = !n;
    var lines = wrap.querySelector('.em-cart-lines'), go = wrap.querySelector('.em-cart-go'), sub = wrap.querySelector('.em-cart-sub b');
    if (!n) {
      lines.innerHTML = '<p class="em-cart-empty">Your cart is empty.</p>';
      sub.textContent = money(0); go.disabled = true; return;
    }
    if (!PRODUCTS) {
      lines.innerHTML = '<p class="em-cart-empty">' + (failed ? 'Your cart could not load right now. Please try again shortly.' : 'Loading your cart...') + '</p>';
      go.disabled = true; return;
    }
    var ids = Object.keys(cart).filter(find), total = 0;
    lines.innerHTML = ids.map(function (id) {
      var p = find(id), url = '/shops/product.html?id=' + encodeURIComponent(p.id);
      total += p.amount * cart[id];
      return '<div class="em-line">' +
        '<a class="em-line-img" href="' + url + '">' + (p.image ? '<img src="' + esc(p.image) + '" alt="">' : '') + '</a>' +
        '<div class="em-line-mid"><a class="em-line-name" href="' + url + '">' + esc(p.name) + '</a>' +
          '<div class="em-qty"><button type="button" data-id="' + esc(id) + '" data-d="-1" aria-label="One less">&minus;</button><span>' + cart[id] + '</span><button type="button" data-id="' + esc(id) + '" data-d="1" aria-label="One more">+</button></div></div>' +
        '<div class="em-line-end"><b>' + money(p.amount * cart[id]) + '</b><button type="button" class="em-line-rm" data-id="' + esc(id) + '" data-rm>Remove</button></div>' +
      '</div>';
    }).join('') || '<p class="em-cart-empty">Your cart is empty.</p>';
    sub.textContent = money(total);
    go.disabled = !ids.length;
  }

  function add(price, qty) {
    cart[price] = Math.min(99, (cart[price] || 0) + (qty || 1));
    store(); render();
    if (wrap) { var b = wrap.querySelector('.em-cart-n'); b.classList.remove('bump'); void b.offsetWidth; b.classList.add('bump'); }
  }

  function checkout(items, btn, errEl) {
    var label = btn.textContent; errEl.textContent = '';
    btn.disabled = true; btn.textContent = 'Opening secure checkout...';
    return fetch('/api/checkout', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ items: items }) })
      .then(function (res) { return res.json().catch(function () { return {}; }).then(function (data) {
        if (!res.ok || !data.url) throw new Error(data.error || 'Checkout is not available right now.');
        location.href = data.url;
      }); })
      .catch(function (e) { errEl.textContent = e.message; btn.disabled = false; btn.textContent = label; });
  }

  // keep several open tabs in step
  window.addEventListener('storage', function (e) { if (e.key === KEY) { cart = read(); render(); } });

  window.EMCart = { load: load, add: add, open: open, close: close, count: count, checkout: checkout, money: money, esc: esc, products: function () { return PRODUCTS || []; } };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', mount); else mount();
})();
