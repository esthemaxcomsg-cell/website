/* GET /products/:slug  (rewritten here by vercel.json)
   Serves product.html with the product's title, description, canonical, structured data
   and main text already in the HTML, so search engines and AI crawlers see the full page
   without running JavaScript. Content comes from the CMS (Supabase), with
   assets/data/catalog.js as the fallback, exactly like the browser version. */
const vm = require('vm');
const fs = require('fs');
const path = require('path');
const { productSlug, productHref } = require('../assets/product-url.js');
const maskFocus = require('../assets/data/mask-focus.js');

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

/* HQ brand rule: ESTHEMAX in full caps (or all lowercase), never "Esthemax".
   Fixes any CMS text typed the old way; URLs, emails and file names are left alone. */
function brand(v) {
  if (typeof v === 'string') return v.replace(/%20Esthemax/g, '%20ESTHEMAX').replace(/(^|[^\w\/.@-])Esthemax(?![\w\/@-])/g, '$1ESTHEMAX');
  if (Array.isArray(v)) return v.map(brand);
  if (v && typeof v === 'object') { var o = {}; for (var k in v) o[k] = brand(v[k]); return o; }
  return v;
}

// Withdrawn products (by code): never served, even if a copy is still in the CMS. Their old URLs return 404.
const GONE = ['791'];

async function loadCatalog() {
  try {
    const key = await sbKey();
    const r = await fetch(SB_URL + '/rest/v1/content?select=kind,data&kind=in.(mask,skincare)&order=ord.asc,id.asc', {
      headers: { apikey: key, Authorization: 'Bearer ' + key }
    });
    if (r.ok) {
      const rows = await r.json();
      const masks = rows.filter(x => x.kind === 'mask' && !GONE.includes(String(x.data && x.data.code))).map(x => brand(x.data));
      const skincare = rows.filter(x => x.kind === 'skincare').map(x => brand(x.data));
      if (masks.length || skincare.length) return { masks, skincare };
    }
  } catch (e) { /* fall back to the shipped file */ }
  const js = read('assets/data/catalog.js');
  const ctx = { window: {} };
  vm.runInNewContext(js, ctx, { timeout: 500 });
  return { masks: ctx.window.EM.masks || [], skincare: ctx.window.EM.skincare || [] };
}

// Same wording as the browser version in product.html.
const HOW_TO = {
  mask: 'Mix 1\u00bd scoops of powder with 1 scoop of water, adjust the water amount to get your desired consistency. Mix quickly and spread evenly over the face and neck. After 15\u201320 minutes, peel off in one piece to remove.',
  'Serum': 'Apply a few drops to cleansed skin and pat gently until fully absorbed. Follow with your treatment or moisturizer.',
  'Innovation Cream': 'Apply evenly to cleansed skin, morning and evening, massaging gently until absorbed.',
  'Cleanser': 'Massage onto damp skin in circular motions, then rinse thoroughly with warm water.',
  'Enzyme Powder': 'Dispense a small amount into wet hands, work into a soft foam, massage over the face and rinse thoroughly.',
  'Toner & Emulsion': 'After cleansing, apply to the skin with a cotton pad or fingertips and pat gently until absorbed.',
  'Sun': 'Apply generously as the final step of your morning routine. Reapply as needed throughout the day.',
  'Massage Cream': 'Massage for 15 to 20 minutes, then remove with wet towels.',
  'Body Cream & Gel': 'Apply generously wherever the skin needs soothing and massage in until absorbed.'
};
const CATPAGE = { 'Serum': '/serums.html', 'Innovation Cream': '/innovation-creams.html', 'Cleanser': '/cleansers.html', 'Enzyme Powder': '/cleansers.html', 'Toner & Emulsion': '/cleansers.html', 'Massage Cream': '/massage-body.html', 'Body Cream & Gel': '/massage-body.html', 'Sun': '/massage-body.html' };
const SUPPLY = 'ESTHEMAX Singapore Pte Ltd is the official distributor of ESTHEMAX professional skincare in Singapore, supplying aesthetic clinics, medispas, hotel spas, beauty centres and salons island-wide from IMM Building, Jurong East. We also supply both West and East Malaysia, including Sabah and Sarawak. This is a professional range for licensed professionals. For trade pricing or samples, WhatsApp +65 9693 8980 or use the contact form.';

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
      return res.end('<!doctype html><meta charset="utf-8"><meta name="robots" content="noindex"><title>Product not found | ESTHEMAX</title><p>Product not found. <a href="/hydrojelly-collection.html">See the collection</a>.</p>');
    }

    const id = kind === 'mask' ? p.code : p.slug;
    const name = String(p.name).replace('[Set] ', '');
    const kindLabel = kind === 'mask' ? 'Hydrojelly Mask' : (p.category || 'Professional Skincare');
    const pts = points(p.desc);
    const plain = pts.join(' ');
    let desc = `ESTHEMAX ${name} ${kindLabel.toLowerCase()} for professional treatments. ${plain}`;
    if (desc.length > 155) desc = desc.slice(0, 152).replace(/\s+\S*$/, '') + '...';
    const url = SITE + '/products/' + slug;
    const focus = kind === 'mask' ? maskFocus.get(p) : null; // the facial this mask page is written for
    if (focus) desc = focus.desc;
    const title = focus ? focus.title.replace('&amp;', '&') : kind === 'mask' ? `${name} Hydrojelly Mask | ESTHEMAX Singapore` : `${name} | ESTHEMAX Singapore Professional Skincare`;
    const img = p.img ? SITE + '/' + String(p.img).replace(/^\//, '') : '';
    const catPage = kind === 'mask' ? '/hydrojelly-collection.html' : (CATPAGE[p.category] || '/shop.html');
    const fullName = kind === 'mask' ? `${name} Hydrojelly Mask` : name;
    const size = kind === 'mask' ? '30 FL.OZ jar' : (p.size || '');
    const howTo = kind === 'mask' ? HOW_TO.mask : (HOW_TO[p.category] || '');
    const related = (kind === 'mask'
      ? masks.filter(m => m.code !== p.code && (m.cats || []).some(c => (p.cats || []).includes(c)))
      : skincare.filter(x => x.slug !== p.slug && x.category === p.category)
    ).slice(0, 4);
    const relFill = (kind === 'mask' ? masks.filter(m => m.code !== p.code) : skincare.filter(x => x.slug !== p.slug)).filter(x => !related.includes(x));
    while (related.length < 4 && relFill.length) related.push(relFill.shift());

    const ld = [{
      '@context': 'https://schema.org', '@type': 'BreadcrumbList',
      itemListElement: [
        { '@type': 'ListItem', position: 1, name: 'Collection', item: SITE + '/shop.html' },
        { '@type': 'ListItem', position: 2, name: kind === 'mask' ? 'Hydrojelly' : 'Skincare', item: SITE + catPage },
        { '@type': 'ListItem', position: 3, name, item: url }
      ]
    }, {
      '@context': 'https://schema.org', '@type': 'Product',
      name: fullName,
      url,
      sku: String(p.code || p.slug || ''),
      ...(img ? { image: img } : {}),
      description: plain.length > 500 ? plain.slice(0, 497).replace(/\s+\S*$/, '') + '...' : plain,
      category: kind === 'mask' ? 'Professional Hydrojelly peel-off mask' : `Professional ${String(p.category || 'skincare').toLowerCase()}`,
      brand: { '@type': 'Brand', name: 'ESTHEMAX' },
      audience: { '@type': 'BusinessAudience', name: 'Aesthetic clinics, medispas, spas and salons' },
      ...(size ? { size } : {}),
      seller: { '@type': 'Organization', name: 'ESTHEMAX Singapore Pte Ltd', url: SITE + '/' }
    }];

    if (focus) ld.push({
      '@context': 'https://schema.org', '@type': 'FAQPage',
      mainEntity: focus.faqs.map(([q, a]) => ({ '@type': 'Question', name: q, acceptedAnswer: { '@type': 'Answer', text: a } }))
    });

    const head = [
      `<title>${esc(title)}</title>`,
      `<meta name="description" content="${esc(desc)}">`,
      `<link rel="canonical" href="${esc(url)}">`,
      `<meta property="og:locale" content="en_SG">`,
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
      ${img ? `<img src="${esc(img)}" alt="ESTHEMAX ${esc(name)} ${esc(kindLabel.toLowerCase())}" width="600" height="600">` : ''}
      <h1>${esc(name)}${kind === 'mask' ? ' <span class="h1-kind">Hydrojelly Mask</span>' : ''}</h1>
      <p>${esc(kindLabel)} by ESTHEMAX, supplied to aesthetic clinics, spas and salons in Singapore, and in Malaysia, by ESTHEMAX Singapore, the official distributor.</p>
      ${focus ? maskFocus.section(focus, name) : ''}
      <h2>Full description</h2>
      ${pts.length > 1 ? '<ul>' + pts.map(s => '<li>' + esc(s) + '</li>').join('') + '</ul>' : '<p>' + esc(pts[0] || '') + '</p>'}
      ${p.concerns ? `<h2>Skin concerns</h2><p>${esc(p.concerns)}</p>` : ''}
      ${howTo ? `<h2>How to use</h2><p>${esc(howTo)}</p>` : ''}
      ${size ? `<h2>Size</h2><p>${esc(size)}</p>` : ''}
      ${p.ingredients ? `<h2>Full ingredient list</h2><p>${esc(p.ingredients)}</p>` : ''}
      <h2>Supply in Singapore (and Malaysia)</h2>
      <p>${esc(SUPPLY)}</p>
      <p><a href="/contact.html?product=${encodeURIComponent(name)}">Enquire about ${esc(name)}</a> or WhatsApp +65 9693 8980 for trade pricing.</p>
      ${related.length ? `<h2>Related products</h2><ul>${related.map(r => `<li><a href="${productHref(r)}">${esc(String(r.name).replace('[Set] ', ''))}${r.code && !r.slug ? ' Hydrojelly Mask' : ''}</a></li>`).join('')}</ul>` : ''}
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
