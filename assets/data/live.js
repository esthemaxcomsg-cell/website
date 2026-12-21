/* Loads the published content from Supabase and swaps it in for the files
   shipped with the site (catalog.js / posts.js), which stay as a fallback.
   Runs before each page's own script. It never blocks: see the note near the bottom.
   A copy is kept in this browser so later pages open instantly; it is refreshed
   in the background and used only while it is fresh. */
(function () {
  var cfg = window.EM_SB; if (!cfg) return;
  var KEY = 'em_live', FRESH = 5 * 60 * 1000;
  var url = cfg.url + '/rest/v1/content?select=kind,id,ord,data&order=ord.asc,id.asc';
  var headers = { apikey: cfg.key, Authorization: 'Bearer ' + cfg.key };

  /* HQ brand rule: ESTHEMAX in full caps (or all lowercase), never "Esthemax".
     Fixes any CMS text typed the old way; URLs, emails and file names are left alone. */
  function brand(v) {
    if (typeof v === 'string') return v.replace(/%20Esthemax/g, '%20ESTHEMAX').replace(/(^|[^\w\/.@-])Esthemax(?![\w\/@-])/g, '$1ESTHEMAX');
    if (Array.isArray(v)) return v.map(brand);
    if (v && typeof v === 'object') { var o = {}; for (var k in v) o[k] = brand(v[k]); return o; }
    return v;
  }
  /* HQ usage rule: Hydrojelly is mixed with water, never "cold water" or "cold distilled water".
     Fixes any CMS text still written the old way. */
  function water(v) {
    if (typeof v === 'string') return v
      .replace(/Cold water only: warm or hot water changes the way the jelly sets\. Do not use any other liquid/g, 'Water only: do not use any other liquid')
      .replace(/, never warm water or any other liquid\./g, ', and no other liquid.')
      .replace(/cold (distilled )?water/g, 'water').replace(/Cold (distilled )?water/g, 'Water');
    if (Array.isArray(v)) return v.map(water);
    if (v && typeof v === 'object') { var o = {}; for (var k in v) o[k] = water(v[k]); return o; }
    return v;
  }
  /* Withdrawn products (by code): kept off every page even if a copy is still in the CMS,
     together with any post links that point to them. */
  var GONE = ['791'];
  function drop(rows) {
    return rows.filter(function (r) {
      return !(r && r.kind === 'mask' && r.data && GONE.indexOf(String(r.data.code)) > -1);
    }).map(function (r) {
      if (!r || r.kind !== 'post' || !r.data || typeof r.data.body !== 'string') return r;
      var body = r.data.body;
      GONE.forEach(function (c) { body = body.replace(new RegExp('<li><a href="(?:/)?product\\.html\\?id=' + c + '">[^<]*</a></li>', 'g'), ''); });
      var d = {}; for (var k in r.data) d[k] = r.data[k]; d.body = body;
      return { kind: r.kind, id: r.id, ord: r.ord, data: d };
    });
  }
  function apply(rows) {
    if (!Array.isArray(rows) || !rows.length) return false;
    rows = drop(rows);
    var by = {};
    rows.forEach(function (r) { (by[r.kind] = by[r.kind] || []).push(water(brand(r.data))); });
    var old = window.EM || {};
    window.EM = {
      masks: by.mask || [], sets: [], skincare: by.skincare || [],
      contact: (by.contact && by.contact[0]) || old.contact || null
    };
    window.EM_POSTS = by.post || [];
    return true;
  }
  function save(rows) { try { localStorage.setItem(KEY, JSON.stringify({ t: Date.now(), rows: rows })); } catch (e) {} }

  var cached = null;
  try { cached = JSON.parse(localStorage.getItem(KEY)); } catch (e) {}
  var AGE = cached && cached.rows ? Date.now() - cached.t : Infinity;
  var fresh = AGE < FRESH;
  var usable = AGE < 30 * 24 * 60 * 60 * 1000;

  /* Nothing here waits on the network any more: the page draws at once from this browser's copy
     (or the files shipped with the site on a first visit), then the live content is fetched in the
     background. If it differs from what was drawn, the page reloads once so it shows the live
     version; the fresh copy then makes every later page instant. */
  /* posts are only compared on pages that load posts.js; on the others a difference there changes nothing on screen */
  var hadPosts = !!window.EM_POSTS;
  var snap = function () { return JSON.stringify([brand(window.EM), hadPosts ? brand(window.EM_POSTS) : 0]); };
  if (usable) apply(cached.rows);

  if (!fresh && window.fetch) {
    var drawn = snap();
    fetch(url, { headers: headers }).then(function (r) { return r.ok ? r.json() : null; })
      .then(function (rows) {
        if (!Array.isArray(rows) || !rows.length) return;
        save(rows);
        apply(rows);
        if (snap() === drawn) return;
        var last = 0; try { last = +sessionStorage.getItem('em_live_reload') || 0; } catch (e) {}
        if (Date.now() - last < 60000) return;            /* never loop */
        try { sessionStorage.setItem('em_live_reload', String(Date.now())); } catch (e) {}
        location.reload();
      }).catch(function () {});
  }
})();
