/* Writes the product grids into the HTML of the category pages, so search engines and
   AI crawlers that do not run JavaScript still see every product and its link.
   In the browser each page's own script redraws the grid from live CMS data, so
   visitors see exactly what they saw before.

   Run after adding, renaming or removing products in the CMS:
     node tools/prerender-grids.js
   It reads the live CMS (Supabase) when it can, otherwise assets/data/catalog.js. */
const fs = require('fs');
const path = require('path');
const vm = require('vm');
const { productHref } = require('../assets/product-url.js');

const ROOT = path.join(__dirname, '..');
const read = rel => fs.readFileSync(path.join(ROOT, rel), 'utf8');
const esc = s => String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');

function loadFile(rel) {
  const ctx = { window: {} };
  vm.runInNewContext(read(rel), ctx, { timeout: 500 });
  return ctx.window;
}

/* HQ brand rule: ESTHEMAX in full caps (or all lowercase), never "Esthemax".
   Fixes any CMS text typed the old way; URLs, emails and file names are left alone. */
function brand(v) {
  if (typeof v === 'string') return v.replace(/%20Esthemax/g, '%20ESTHEMAX').replace(/(^|[^\w\/.@-])Esthemax(?![\w\/@-])/g, '$1ESTHEMAX');
  if (Array.isArray(v)) return v.map(brand);
  if (v && typeof v === 'object') { var o = {}; for (var k in v) o[k] = brand(v[k]); return o; }
  return v;
}

async function loadCatalog() {
  try {
    const cfg = loadFile('assets/data/supabase-config.js').EM_SB;
    const r = await fetch(cfg.url + '/rest/v1/content?select=kind,data&kind=in.(mask,skincare)&order=ord.asc,id.asc', {
      headers: { apikey: cfg.key, Authorization: 'Bearer ' + cfg.key }
    });
    if (r.ok) {
      const rows = await r.json();
      const masks = rows.filter(x => x.kind === 'mask').map(x => brand(x.data));
      const skincare = rows.filter(x => x.kind === 'skincare').map(x => brand(x.data));
      if (masks.length && skincare.length) { console.log('Using live CMS data'); return { masks, skincare }; }
    }
  } catch (e) { /* fall back to the shipped file */ }
  console.log('CMS not reachable, using assets/data/catalog.js');
  const EM = loadFile('assets/data/catalog.js').EM;
  return { masks: EM.masks || [], skincare: EM.skincare || [] };
}

// Same card markup as each page's own script, so nothing shifts when it redraws.
const skincareCard = i => `
    <article class="pcard">
      <a class="media" href="${productHref(i)}"><img src="${esc(i.img)}" alt="ESTHEMAX ${esc(i.name)}" loading="lazy"></a>
      <div class="body">
        <h3><a href="${productHref(i)}">${esc(i.name)}</a></h3>
        <div class="code">${esc(i.category)} · No. ${esc(i.code)}</div>
        <div class="concerns">${esc(i.concerns)}</div>
        <p class="desc">${esc(i.desc)}</p>
        <div class="meta"><span>${esc(i.size)}</span><em>Professional Use</em></div>
        <a class="view" href="${productHref(i)}">View Product &rarr;</a>
      </div>
    </article>`;

const maskCard = p => `
    <article class="prod" data-cats="${esc((p.cats || []).join(' '))}">
      <div class="prod-media-wrap" style="position:relative">
        <a class="prod-media${String(p.img).includes('/us/') ? ' is-pack' : ''}" href="${productHref(p)}" aria-label="${esc(p.name)}">
          <img src="${esc(p.img)}" alt="${esc(p.name)} Hydrojelly mask jar" loading="lazy">
        </a>
      </div>
      <div class="prod-meta">
        <h3><a href="${productHref(p)}">${esc(p.name)}</a></h3>
        <p class="prod-tags">${esc(p.tags)}</p>
        <a class="prod-link" href="${productHref(p)}">View Formula</a>
      </div>
    </article>`;

const PAGES = [
  { file: 'hydrojelly-collection.html', pick: c => c.masks, card: maskCard },
  { file: 'serums.html', pick: c => c.skincare.filter(i => ['Serum'].includes(i.category)), card: skincareCard },
  { file: 'innovation-creams.html', pick: c => c.skincare.filter(i => ['Innovation Cream'].includes(i.category)), card: skincareCard },
  { file: 'cleansers.html', pick: c => c.skincare.filter(i => ['Cleanser', 'Enzyme Powder', 'Toner & Emulsion'].includes(i.category)), card: skincareCard },
  { file: 'massage-body.html', pick: c => c.skincare.filter(i => ['Massage Cream', 'Body Cream & Gel', 'Sun'].includes(i.category)), card: skincareCard }
];

const START = '<!-- prerendered products: tools/prerender-grids.js -->';
const END = '<!-- /prerendered products -->';

(async () => {
  const cat = await loadCatalog();
  for (const pg of PAGES) {
    let html = read(pg.file);
    const items = pg.pick(cat);
    const block = START + items.map(pg.card).join('') + '\n  ' + END;
    const marked = new RegExp(START.replace(/[.*+?^${}()|[\]\\/]/g, '\\$&') + '[\\s\\S]*?' + END.replace(/[.*+?^${}()|[\]\\/]/g, '\\$&'));
    if (marked.test(html)) html = html.replace(marked, () => block);
    else {
      const empty = /(<(div|section)\b[^>]*\bid="grid"[^>]*>)(<\/\2>)/;
      if (!empty.test(html)) throw new Error('No empty #grid found in ' + pg.file);
      html = html.replace(empty, (m, open, tag, close) => open + block + close);
    }
    fs.writeFileSync(path.join(ROOT, pg.file), html);
    console.log(pg.file + ': ' + items.length + ' products');
  }
})().catch(e => { console.error(e); process.exit(1); });
