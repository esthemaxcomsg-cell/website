/* Lead capture and tracking, loaded on every public page.
   1. Google Analytics 4: paste the Measurement ID (G-XXXXXXX) below to switch it on.
   2. Product pages pre-fill the existing WhatsApp button with the product name.
   3. Every lead action (WhatsApp, call, email, contact form) is sent to GA4 as a
      "generate_lead" event with a lead_type, so you can count leads per channel. */
(function () {
  var GA_ID = 'G-4D59FMWTMH'; // ESTHEMAX Singapore - GA4
  var WHATSAPP = '6596938980';

  window.dataLayer = window.dataLayer || [];
  window.gtag = window.gtag || function () { window.dataLayer.push(arguments); };
  if (GA_ID) {
    var s = document.createElement('script');
    s.async = true;
    s.src = 'https://www.googletagmanager.com/gtag/js?id=' + GA_ID;
    document.head.appendChild(s);
    gtag('js', new Date());
    gtag('config', GA_ID);
  }

  function lead(type, label) {
    gtag('event', 'generate_lead', { lead_type: type, lead_label: label || '', page_path: location.pathname });
  }
  window.emLead = lead;

  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('a[href]');
    if (!a) return;
    var h = a.getAttribute('href') || '';
    if (/wa\.me|whatsapp\.com/i.test(h)) lead('whatsapp', a.dataset.leadLabel || 'link');
    else if (h.indexOf('tel:') === 0) lead('call', h.slice(4));
    else if (h.indexOf('mailto:') === 0) lead('email', 'link');
  }, true);

  document.addEventListener('submit', function (e) {
    if (e.target && e.target.id === 'contactForm') lead('contact_form', 'contact page');
  }, true);

  /* The WhatsApp button itself is added by reveal.js. On product pages, pre-fill its
     message with the product name so the enquiry arrives with context. */
  function personaliseWhatsApp() {
    var btn = document.querySelector('.wa-btn');
    if (!btn) return;
    btn.dataset.leadLabel = 'floating button';
    var h1 = document.querySelector('h1');
    if (/product\.html|\/products\//.test(location.pathname) && h1 && h1.textContent.trim()) {
      btn.href = 'https://wa.me/' + WHATSAPP + '?text=' + encodeURIComponent('Hi ESTHEMAX, I would like trade pricing for ' + h1.textContent.trim() + '.');
    }
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', function () { setTimeout(personaliseWhatsApp, 300); });
  else setTimeout(personaliseWhatsApp, 300);
})();
