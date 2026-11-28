/* GET /products/:slug  (rewritten here by vercel.json)
   Serves product.html with the product's title, description, canonical, structured data
   and main text already in the HTML, so search engines and AI crawlers see the full page
   without running JavaScript. Content comes from the CMS (Supabase), with
   assets/data/catalog.js as the fallback, exactly like the browser version. */
const vm = require('vm');
const fs = require('fs');
const path = require('path');
const { productSlug } = require('../assets/product-url.js');

const SITE = 'https://www.esthemax.com.sg';
const SB_URL = 'https://lusklnqutnqeuudtetep.supabase.co';

const esc = s => String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');

// Read from the deployment's own files (not over HTTP, which preview protection would block).
const read = rel => fs.readFileSync(path.join(__dirname, '..', rel), 'utf8');

async function sbKey() {
  const js = read('assets/data/supabase-config.js');
  const ctx = { window: {} };
  vm.runInNewContext(js, ctx, { timeout: 500 });
  return ctx.window.EM_SB && ctx.window.EM_SB.key;
}

async function loadCatalog() {
  try {
    const key = await sbKey();
    const r = await fetch(SB_URL + '/rest/v1/content?select=kind,data&kind=in.(mask,skincare)&order=ord.asc,id.asc', {
      headers: { apikey: key, Authorization: 'Bearer ' + key }
    });
    if (r.ok) {
      const rows = await r.json();
      const masks = rows.filter(x => x.kind === 'mask').map(x => x.data);
      const skincare = rows.filter(x => x.kind === 'skincare').map(x => x.data);
      if (masks.length || skincare.length) return { masks, skincare };
    }
  } catch (e) { /* fall back to the shipped file */ }
  const js = read('assets/data/catalog.js');
  const ctx = { window: {} };
  vm.runInNewContext(js, ctx, { timeout: 500 });
  return { masks: ctx.window.EM.masks || [], skincare: ctx.window.EM.skincare || [] };
}

function points(desc) {
  return String(desc || '').replace(/^\s*BENEFITS?\s*[\u2013\u2014-]?\s*/i, '').split(/\s+[\u2013\u2014]\s+/).map(s => s.trim()).filter(Boolean);
}

module.exports = async (req, res) => {
  const slug = String((req.query && req.query.slug) || '').toLowerCase();
  try {
    const { masks, skincare } = await loadCatalog();
    let p = masks.find(m => productSlug(m) === slug), kind = 'mask';
    if (!p) { p = skincare.find(s => productSlug(s) === slug); kind = 'skincare'; }
    if (!p) {
      res.statusCode = 404;
      res.setHeader('Content-Type', 'text/html; charset=utf-8');
      return res.end('<!doctype html><meta charset="utf-8"><meta name="robots" content="noindex"><title>Product not found | Esthemax</title><p>Product not found. <a href="/hydrojelly-collection.html">See the collection</a>.</p>');
    }

    const id = kind === 'mask' ? p.code : p.slug;
    const name = String(p.name).replace('[Set] ', '');
    const kindLabel = kind === 'mask' ? 'Hydrojelly Mask' : (p.category || 'Professional Skincare');
    const pts = points(p.desc);
    const plain = pts.join(' ');
    let desc = `Esthemax ${name} ${kindLabel.toLowerCase()} for professional treatments. ${plain}`;
    if (desc.length > 155) desc = desc.slice(0, 152).replace(/\s+\S*$/, '') + '...';
    const url = SITE + '/products/' + slug;
    const title = kind === 'mask' ? `${name} Hydrojelly Mask | Esthemax Professional` : `${name} | Esthemax Professional Skincare`;
    const img = p.img ? SITE + '/' + String(p.img).replace(/^\//, '') : '';
    const catPage = kind === 'mask' ? '/hydrojelly-collection.html' : '/shop.html';

    const ld = [{
      '@context': 'https://schema.org', '@type': 'BreadcrumbList',
      itemListElement: [
        { '@type': 'ListItem', position: 1, name: 'Collection', item: SITE + '/shop.html' },
        { '@type': 'ListItem', position: 2, name: kind === 'mask' ? 'Hydrojelly' : 'Skincare', item: SITE + catPage },
        { '@type': 'ListItem', position: 3, name, item: url }
      ]
    }];

    const head = [
      `<title>${esc(title)}</title>`,
      `<meta name="description" content="${esc(desc)}">`,
      `<link rel="canonical" href="${esc(url)}">`,
      `<meta property="og:title" content="${esc(title)}">`,
      `<meta property="og:description" content="${esc(desc)}">`,
      `<meta property="og:url" content="${esc(url)}">`,
      img ? `<meta property="og:image" content="${esc(img)}">` : '',
      `<script type="application/ld+json">${JSON.stringify(ld).replace(/</g, '\\u003c')}</script>`,
      `<script>window.EM_PRODUCT_ID=${JSON.stringify(id).replace(/</g, '\\u003c')};</script>`
    ].join('\n');

    const body = `
    <nav class="crumbs" aria-label="Breadcrumb"><a href="/shop.html">Collection</a> / <a href="${catPage}">${kind === 'mask' ? 'Hydrojelly' : 'Skincare'}</a> / ${esc(name)}</nav>
    <article>
      ${img ? `<img src="${esc(img)}" alt="Esthemax ${esc(name)} ${esc(kindLabel.toLowerCase())}" width="600" height="600">` : ''}
      <h1>${esc(name)}</h1>
      <p>${esc(kindLabel)} by Esthemax, supplied to aesthetic clinics, spas and salons in Singapore and Malaysia by Esthemax Singapore, the official distributor.</p>
      <h2>Full description</h2>
      ${pts.length > 1 ? '<ul>' + pts.map(s => '<li>' + esc(s) + '</li>').join('') + '</ul>' : '<p>' + esc(pts[0] || '') + '</p>'}
      ${p.concerns ? `<h2>Skin concerns</h2><p>${esc(p.concerns)}</p>` : ''}
      ${p.size ? `<h2>Size</h2><p>${esc(p.size)}</p>` : ''}
      ${p.ingredients ? `<h2>Full ingredient list</h2><p>${esc(p.ingredients)}</p>` : ''}
      <p><a href="/contact.html?product=${encodeURIComponent(name)}">Enquire about ${esc(name)}</a> or WhatsApp +65 9693 8980 for trade pricing.</p>
    </article>`;

    let html = read('product.html');
    html = html
      .replace(/<head>/i, '<head>\n<base href="/">')
      .replace(/<title>[^<]*<\/title>/i, head)
      .replace('<main id="page" class="wrap"></main>', `<main id="page" class="wrap">${body}</main>`);

    res.statusCode = 200;
    res.setHeader('Content-Type', 'text/html; charset=utf-8');
    res.setHeader('Cache-Control', 'public, s-maxage=600, stale-while-revalidate=86400');
    res.end(html);
  } catch (e) {
    res.statusCode = 500;
    res.setHeader('Content-Type', 'text/plain; charset=utf-8');
    res.end('Temporary error, please refresh.');
  }
};
