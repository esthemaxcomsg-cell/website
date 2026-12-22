/* The facial each mask page is written for (search and AI answers).
   Used twice: api/product-page.js puts it in the HTML for crawlers, product.html shows the same section.
   Keyed by product code. tone = the mask's colour after mixing with water (catalog Dec 2026).
   Wording: cosmetic claims only, masks on intact skin, "Hydrojelly Mask", mixed with "water". */
(function (root) {
  var MTS = 'https://www.aad.org/public/cosmetic/scars-stretch-marks/microneedling-fade-scars';
  var EP = 'https://pmc.ncbi.nlm.nih.gov/articles/PMC4810085';
  var CC = 'https://health.clevelandclinic.org/what-is-a-facial';
  var ext = function (u, t) { return '<a href="' + u + '" target="_blank" rel="noopener">' + t + '</a>'; };
  var FOCUS = {
    '782': {
      tone: '#A7C6DB', keyword: 'Hydrating facial',
      title: 'Hydrating Facial Mask Singapore: Hyaluronic Acid | ESTHEMAX',
      desc: 'Hyaluronic Acid Hydrojelly Mask for a hydrating facial in Singapore: how spas use it, who it suits, and how to order from the official distributor.',
      h2: 'The mask for a hydrating facial',
      text: ['A <strong>hydrating facial</strong> layers water-binding serum on clean skin, then seals it under a cool mask. The Hyaluronic Acid Hydrojelly Mask is made for that last step. It suits skin that feels tight, dry or dull, including oily skin that is dehydrated.',
        'In Singapore, skin moves between humid streets and dry, air-conditioned rooms all day. That makes hydration an easy facial to offer all year. See <a href="/skin-concerns/hydrating-facial/">how a hydrating facial is done, step by step</a>.'],
      menu: ['The Aircon Antidote', 'A cool, water-drenched facial for skin that lives indoors.', ['Hyaluronic Acid 100 serum', 'Hyaluronic Acid Hydrojelly Mask', 'Shoulder massage while the mask sets']],
      faqs: [['Which mask is best for a hydrating facial?', 'Choose a mask that sits over the serum and holds moisture against the skin. The Hyaluronic Acid Hydrojelly Mask is the usual ESTHEMAX choice for hydrating facials.'],
        ['How often should I have a hydrating facial?', 'Every four to six weeks suits most people. Your therapist may suggest a different rhythm.']]
    },
    '773': {
      tone: '#F1ED82', keyword: 'Brightening facial',
      title: 'Brightening Facial Mask Singapore: Brightening Complex | ESTHEMAX',
      desc: 'Brightening Complex Hydrojelly Mask for a brightening facial in Singapore: what it does for dull-looking skin, how spas use it and how to order.',
      h2: 'The mask for a brightening facial',
      text: ['A <strong>brightening facial</strong> helps dull skin look fresher and more even. The therapist smooths the surface with a gentle peel, applies a serum, then finishes with the Brightening Complex Hydrojelly Mask. It contains lemon fruit extract and glutathione.',
        'Brightening here means more radiant-looking skin. It does not change your natural skin colour. See <a href="/skin-concerns/brightening-facial/">how a brightening facial is done</a>, or compare the <a href="/products/antioxidant-goji-hydrojelly-mask">Antioxidant Goji Hydrojelly Mask</a>.'],
      menu: ['Golden Hour', 'A smoothing, light-catching facial to book a few days before the photos.', ['Lemon Soft Peeling Gel', 'Hyaluronic Acid 100 serum', 'Brightening Complex Hydrojelly Mask']],
      faqs: [['What is a brightening facial?', 'It is a professional facial for dull or uneven-looking skin. It combines gentle exfoliation, serum and a mask so skin looks smoother and more radiant.'],
        ['Is a brightening facial the same as a whitening facial?', 'No. A brightening facial helps skin look more radiant and even. It does not change your natural skin colour.']]
    },
    '771': {
      tone: '#D3ADB7', keyword: 'Brightening facial with antioxidants',
      title: 'Antioxidant Brightening Facial Mask Singapore: Goji | ESTHEMAX',
      desc: 'Antioxidant Goji Hydrojelly Mask for brightening facials on tired, dull-looking skin in Singapore: how spas use it and how to order.',
      h2: 'For a brightening facial on tired-looking skin',
      text: ['Goji berry and pomegranate extracts make this the antioxidant choice for a <strong>brightening facial</strong>. Therapists pick it for skin that looks tired as well as dull, when the goal is a fresh, rested glow.',
        'If uneven-looking tone is the main concern, look at the <a href="/products/brightening-complex-hydrojelly-mask">Brightening Complex Hydrojelly Mask</a> instead. Our guide shows <a href="/skin-concerns/brightening-facial/">what happens in a brightening facial</a>.'],
      menu: ['Berry Bright', 'A pink, berry-rich facial for skin that has been working late.', ['Enzyme Powder', 'Hydro Serum', 'Antioxidant Goji Hydrojelly Mask']],
      faqs: [['Goji or Brightening Complex: which mask should I choose?', 'Choose Antioxidant Goji for tired, dull-looking skin. Choose Brightening Complex when an even-looking tone is the main goal.'],
        ['How soon does skin look brighter after a facial?', 'Most people notice a fresher look straight after the facial. Daily sunscreen helps keep it.']]
    },
    '775': {
      tone: '#CEC3BB', keyword: 'Anti-aging facial',
      title: 'Anti-Aging Facial Mask Singapore: Egyptian Rose | ESTHEMAX',
      desc: 'Egyptian Rose Hydrojelly Mask for an anti-aging facial in Singapore: softens the look of fine, dry lines. How spas use it and how to order.',
      h2: 'The mask for an anti-aging facial',
      text: ['An <strong>anti-aging facial</strong> (or anti-ageing facial) helps mature or tired skin look smoother, softer and better rested. It combines gentle exfoliation, massage, serum and a comforting mask. The Egyptian Rose Hydrojelly Mask, made with real rose flower, hydrates skin and helps reduce the look of fine lines caused by dryness.',
        'The effect is on how skin looks and feels. No facial can stop ageing, and daily sunscreen matters most. If firmness is the main goal, see the <a href="/products/skin-warrior-ageless-hydrojelly-mask">Skin Warrior Ageless Hydrojelly Mask</a>.'],
      menu: ['The Long Game', 'A slow, rose-petal facial for skin with stories. Best booked monthly.', ['Collagen Massage Cream', 'Nano EGF Serum', 'Egyptian Rose Hydrojelly Mask']],
      faqs: [['What is the best facial for anti-aging?', 'The one that matches what you see: hydration for fine dry lines, upward massage for a firmer look, gentle exfoliation for rough texture. Your therapist can suggest one after looking at your skin.'],
        ['Do anti-aging facials really work?', 'They help skin look smoother, plumper and fresher. The effect is cosmetic and temporary, so regular care and sunscreen matter.']]
    },
    '787': {
      tone: '#B8B7A9', keyword: 'Lifting facial',
      title: 'Lifting Facial Mask Singapore: Skin Warrior | ESTHEMAX',
      desc: 'Skin Warrior Ageless Hydrojelly Mask for a lifting facial in Singapore: a firmer-looking finish with ginseng. How spas use it and how to order.',
      h2: 'The mask for a lifting facial',
      text: ['A <strong>lifting facial</strong> uses upward massage, serum and a close-fitting mask so skin looks firmer and fresher. The Skin Warrior Ageless Hydrojelly Mask is made with ginseng root extract and coenzyme Q10, for skin that looks tired or less firm. Spread it upward with a spatula. It starts to set in five to six minutes into one snug, flexible layer.',
        'It is non-surgical and the look is temporary. It does not tighten deeper tissue the way a medical procedure aims to. For softness and fine dry lines, see the <a href="/products/egyptian-rose-hydrojelly-mask">Egyptian Rose Hydrojelly Mask</a>.'],
      menu: ['Up, Please', 'A sculpting facial where every stroke travels in one direction.', ['Collagen Massage Cream, upward massage', 'Nano EGF Serum on face and neck', 'Skin Warrior Ageless Hydrojelly Mask']],
      faqs: [['Does a lifting facial really work?', 'It works for appearance. Skin can look firmer and less puffy straight afterwards. The effect is temporary and does not replace a medical procedure.'],
        ['When should I book a lifting facial before an event?', 'One to three days before suits a massage-and-mask facial. Leave longer if it is your first visit or includes extractions.']]
    },
    '781': {
      tone: '#CAC4C2', keyword: 'Acne facial',
      title: 'Acne Facial Mask Singapore: Intensive Aftercare | ESTHEMAX',
      desc: 'Intensive Aftercare Hydrojelly Mask for the calming step of an acne facial in Singapore: for acne-prone skin after cleansing and extractions.',
      h2: 'The calming step in an acne facial',
      text: ['An <strong>acne facial</strong> is a deep-cleansing facial for oily, congested or acne-prone skin. Skin can feel warm and tender after cleansing and extractions. The Intensive Aftercare Hydrojelly Mask, with lavender and grape seed extract, gives it a cool, comfortable finish and lifts off without rubbing.',
        'Use it on intact skin. A facial is not a medical treatment, so painful, deep or persistent acne needs a doctor. See <a href="/skin-concerns/acne-prone-skin-facial/">what happens in an acne facial and which type suits you</a>.'],
      menu: ['The Humidity Reset', 'A deep-clean, no-drama facial for oily and acne-prone skin.', ['Double cleanse and Enzyme Powder', 'Light extractions where suitable', 'Intensive Aftercare Hydrojelly Mask']],
      faqs: [['What type of facial is best for acne-prone skin?', 'A deep-cleansing facial with mild exfoliation and a calming or purifying mask suits most acne-prone skin. See a doctor for deep or painful acne.'],
        ['Can I use this mask straight after extractions?', 'Therapists use it as the comfort step when the skin surface is intact. Do not apply it over open or bleeding spots.']]
    },
    '776': {
      tone: '#E7594B', keyword: 'MTS and electroporation skin booster',
      title: 'MTS &amp; Electroporation Skin Booster Mask Singapore | ESTHEMAX',
      desc: 'Pure Himalayan White Tea Hydrojelly Mask as a finishing mask for electroporation skin booster facials in Singapore, and for later visits after MTS.',
      h2: 'The finishing mask for skin booster facials',
      text: ['An <strong>electroporation skin booster</strong> uses short electrical pulses, not needles, to help serum pass the outer skin layer (' + ext(EP, 'scientific review, 2016') + '). An <strong>MTS skin booster</strong> uses tiny needles. MTS stands for Microneedle Therapy System, and dermatologists class microneedling as a medical treatment (' + ext(MTS, 'American Academy of Dermatology') + ').',
        'The Pure Himalayan White Tea Hydrojelly Mask is a cosmetic mask for the skin surface. White tea leaf extract and sodium hyaluronate give a cool, comfortable, hydrating finish. <strong>After electroporation</strong>, use it only when skin is calm and intact and the device protocol allows a mask. <strong>After MTS</strong>, keep it for a later visit, once the skin has settled and the practitioner agrees.',
        'It is not a needling solution, and ESTHEMAX does not sell MTS or electroporation devices or serums. Salon owners should check the Ministry of Health\'s current position before offering MTS.'],
      menu: ['No Needles, Please', 'A needle-free facial for clients who love a glow and hate syringes.', ['Gentle cleanse', 'Electroporation with the serum approved for your device', 'Pure Himalayan White Tea Hydrojelly Mask on calm skin']],
      faqs: [['What is the difference between MTS and electroporation skin boosters?', 'MTS makes tiny channels with needles, so skin can stay pink for days. Electroporation uses electrical pulses without needles and often leaves little to see.'],
        ['Which mask should you use after electroporation?', 'A cool mask that holds moisture and lifts off without rubbing. Hydrojelly is alginate based, which suits that step on calm, intact skin.'],
        ['Can I put a mask on straight after MTS?', 'Not unless your practitioner says so and the product is made for that use. A Hydrojelly Mask is for intact skin only.']]
    },
    '772': {
      tone: '#99C3A2', keyword: 'Facial treatment Singapore',
      title: 'Facial Treatment Mask Singapore: Super Greens | ESTHEMAX',
      desc: 'Super Greens Strength Hydrojelly Mask, an all-round finish for a facial treatment in Singapore. How spas use it, and which mask suits which facial.',
      h2: 'An all-round mask for any facial treatment',
      text: ['A <strong>facial treatment</strong> usually includes cleansing, exfoliation, serum, massage and a mask (' + ext(CC, 'Cleveland Clinic') + '). Super Greens Strength is the all-rounder for that mask step, with kale, spinach and spirulina for skin that looks dull, dry or tired.',
        'Not sure which facial treatment in Singapore suits your skin? Match the mask to the goal: <a href="/products/hyaluronic-acid-hydrojelly-mask">hydrating</a>, <a href="/products/brightening-complex-hydrojelly-mask">brightening</a>, <a href="/products/egyptian-rose-hydrojelly-mask">anti-aging</a>, <a href="/products/skin-warrior-ageless-hydrojelly-mask">lifting</a>, <a href="/products/intensive-aftercare-hydrojelly-mask">acne-prone skin</a> or <a href="/products/pure-himalayan-white-tea-hydrojelly-mask">after a skin booster</a>.'],
      menu: ['The Green Room', 'The house facial. A fresh start for skin that has had a long week.', ['Double cleanse and Enzyme Powder', 'Hydro Serum', 'Super Greens Strength Hydrojelly Mask']],
      faqs: [['Which facial treatment is best for my skin?', 'Choose hydrating for tight skin, deep-cleansing for oily or acne-prone skin, brightening for dullness, and anti-aging or lifting for a firmer look.'],
        ['How often should I get a facial?', 'About every four to six weeks suits most people. Ask your doctor first if you are under medical care for your skin.']]
    }
  };
  function get(p) { return (p && p.code && FOCUS[String(p.code)]) || null; }
  function section(f, name) {
    var msg = encodeURIComponent("Hi ESTHEMAX, I'd like trade pricing for the " + name + ' Hydrojelly Mask.');
    return '<section class="fx mf" id="facial" style="--tone:' + f.tone + '"><div class="mf-top"><div><h2 data-keep-case>' + f.h2 + '</h2>' +
      f.text.map(function (t) { return '<p>' + t + '</p>'; }).join('') +
      '<div class="fx-btns"><a class="fx-btn" href="https://wa.me/6596938980?text=' + msg + '" target="_blank" rel="noopener" data-lead-label="mask facial section">Get trade pricing on WhatsApp</a>' +
      '<a class="fx-btn alt" href="/find-an-esthemax-facial/">Find a facial near me</a></div></div>' +
      '<div class="mf-pool"><div class="fx-menu"><small>A menu idea for your spa</small><b>' + f.menu[0] + '</b><p>' + f.menu[1] + '</p><ul>' +
      f.menu[2].map(function (l) { return '<li>' + l + '</li>'; }).join('') + '</ul></div></div></div>' +
      '<div class="mf-faq">' + f.faqs.map(function (q) { return '<div><h3 data-keep-case>' + q[0] + '</h3><p>' + q[1] + '</p></div>'; }).join('') + '</div></section>';
  }
  var api = { get: get, section: section, all: FOCUS };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else root.EMFOCUS = api;
})(this);
