/* Private shop pages use the site-wide header cart (assets/cart.js, loaded first).
   This keeps the small Shop API the shop and product pages were written against. */
(function () {
  var C = window.EMCart;
  window.Shop = {
    load: function () { return C.load(); },
    add: function (price, qty) { C.add(price, qty); },
    open: function () { window.scrollTo({ top: 0, behavior: 'smooth' }); C.open(); },
    checkout: C.checkout, money: C.money, esc: C.esc, products: C.products,
    renderCart: function () {}
  };
})();
