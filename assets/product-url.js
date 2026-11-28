/* Clean product page addresses, e.g. /products/salmon-dna-pdrn-hydrojelly-mask
   Hydrojelly masks: name + "-hydrojelly-mask". Skincare: the product's own slug.
   api/product-page.js uses the same rule to find the product for an address. */
(function (root) {
  function slugify(s) {
    return String(s || '').toLowerCase().replace(/\[[^\]]*\]/g, '').replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '');
  }
  function productSlug(p) {
    if (!p) return '';
    if (p.slug) return p.slug;
    return slugify(p.name) + '-hydrojelly-mask';
  }
  function productHref(p) { return '/products/' + productSlug(p); }
  var api = { slugify: slugify, productSlug: productSlug, productHref: productHref };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else root.EMURL = api;
})(this);
