/* Lead capture and tracking, loaded on every public page.
   1. Google Analytics 4: paste the Measurement ID (G-XXXXXXX) below to switch it on.
   2. A floating WhatsApp button so trade buyers can message in one tap.
   3. Every lead action (WhatsApp, call, email, contact form) is sent to GA4 as a
      "generate_lead" event with a lead_type, so you can count leads per channel. */
(function () {
  var GA_ID = ''; // e.g. 'G-ABC123XYZ'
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

  function addWhatsAppButton() {
    if (document.getElementById('emWhatsApp')) return;
    var product = document.querySelector('h1') && /product\.html/.test(location.pathname) ? document.querySelector('h1').textContent.trim() : '';
    var text = product ? 'Hi Esthemax, I would like trade pricing for ' + product + '.' : 'Hi Esthemax, I would like to ask about trade pricing.';
    var a = document.createElement('a');
    a.id = 'emWhatsApp';
    a.href = 'https://wa.me/' + WHATSAPP + '?text=' + encodeURIComponent(text);
    a.target = '_blank';
    a.rel = 'noopener';
    a.dataset.leadLabel = 'floating button';
    a.setAttribute('aria-label', 'Chat with Esthemax on WhatsApp');
    a.innerHTML = '<svg viewBox="0 0 32 32" width="28" height="28" aria-hidden="true"><path fill="#fff" d="M16 3C9 3 3.3 8.6 3.3 15.6c0 2.4.7 4.7 1.9 6.7L3 29l6.9-2.2c1.9 1 4 1.6 6.1 1.6 7 0 12.7-5.7 12.7-12.7S23 3 16 3zm0 23.1c-1.9 0-3.8-.5-5.4-1.5l-.4-.2-4.1 1.3 1.3-4-.3-.4c-1.1-1.7-1.7-3.6-1.7-5.6C5.4 9.8 10.2 5 16 5s10.6 4.8 10.6 10.6S21.8 26.1 16 26.1zm5.8-7.9c-.3-.2-1.9-.9-2.2-1-.3-.1-.5-.2-.7.2-.2.3-.8 1-1 1.2-.2.2-.4.2-.7.1-.3-.2-1.3-.5-2.6-1.6-1-.9-1.6-1.9-1.8-2.2-.2-.3 0-.5.1-.7l.5-.6c.2-.2.2-.4.3-.6.1-.2 0-.4 0-.6l-1-2.4c-.3-.6-.5-.5-.7-.5h-.6c-.2 0-.6.1-.9.4-.3.3-1.2 1.1-1.2 2.8s1.2 3.2 1.4 3.5c.2.2 2.4 3.7 5.8 5.1.8.4 1.5.6 2 .7.8.3 1.6.2 2.2.1.7-.1 1.9-.8 2.2-1.5.3-.8.3-1.4.2-1.5-.1-.2-.3-.3-.6-.4z"/></svg>';
    var st = a.style;
    st.position = 'fixed'; st.right = '18px'; st.bottom = '18px'; st.zIndex = '90';
    st.width = '54px'; st.height = '54px'; st.borderRadius = '50%';
    st.background = '#25D366'; st.display = 'flex'; st.alignItems = 'center'; st.justifyContent = 'center';
    st.boxShadow = '0 6px 18px rgba(0,0,0,.18)';
    document.body.appendChild(a);
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', function () { setTimeout(addWhatsAppButton, 300); });
  else setTimeout(addWhatsAppButton, 300);
})();
