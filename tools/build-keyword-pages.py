#!/usr/bin/env python3
"""Builds the keyword-plan content pages (peels, guides, partner finder, skin concerns,
training) from the shared page shell in best-hydrojelly-masks/index.html.

Run from the repository root after editing the PAGES content below:
    python3 tools/build-keyword-pages.py

Every guides/ page is an article: the script also lists it on the Articles hub
(beauty-resource.html), and adds it to sitemap.xml and llms.txt.

Upgrading an existing article: keep its 'date' (first published) and add
'updated': 'YYYY-MM-DD'. That date becomes the Article schema's dateModified; the
hub order and datePublished stay the same.

Each page is written to <path>/index.html. The header, footer, styles and scripts come
from the buyer's guide, so the pages match the rest of the site.

Wording rules (HSA/ASAS in Singapore, NPRA/MDA in Malaysia): cosmetic language only.
Say "brightening", "for acne-prone skin", "even-looking tone", "firmer-looking",
"soothing comfort once the skin is intact". Never "treats", "cures", "heals",
"removes pigmentation" or "whitening". Never publish a minimum order figure.
"""
import html
import json
import os
import re

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
SITE = 'https://www.esthemax.com.sg'
TODAY = '2026-11-29'
WA = 'https://wa.me/6596938980?text='
ADDRESS = 'ESTHEMAX Singapore Pte Ltd, 2 Jurong East Street 21, #04-13A IMM Building, Singapore 609601'


def mask(name):
    slug = re.sub(r'[^a-z0-9]+', '-', name.lower()).strip('-')
    return f'<a href="/products/{slug}-hydrojelly-mask">{html.escape(name)}</a>'


def item(slug, name):
    return f'<a href="/products/{slug}">{html.escape(name)}</a>'


def wa(text):
    return WA + re.sub(r'[^A-Za-z0-9]', lambda m: '%%%02X' % ord(m.group()), text)


def ul(items):
    return '<ul>' + ''.join(f'<li>{i}</li>' for i in items) + '</ul>'


def ol(items):
    return '<ol class="my-steps">' + ''.join(f'<li>{i}</li>' for i in items) + '</ol>'


def sec(title, body):
    return f'  <section class="my-sec">\n    <h2 data-keep-case>{title}</h2>\n    {body}\n  </section>\n'


def cta(title, text, wa_text, label, button='WhatsApp +65 9693 8980'):
    return sec(title, f'<p>{text}</p>\n    <a class="my-cta" href="{wa(wa_text)}" target="_blank" rel="noopener" data-lead-label="{label}">{button}</a>')


def faq_block(faqs):
    dl = ''.join(f'<dt>{q}</dt><dd>{a}</dd>' for q, a in faqs)
    return f'<dl class="my-faq">{dl}</dl>'


def strip_tags(s):
    return html.unescape(re.sub(r'<[^>]+>', '', s))


RELATED = {
    'salon': ('guides/salon-supplies-singapore/', 'Salon supplies in Singapore: the skincare you need to add facials'),
    'aftercare': ('guides/what-to-do-after-a-facial/', 'What to do after a facial in Singapore'),
    'cleanse': ('guides/double-cleansing/', 'Double cleansing: what it is and how to do it'),
    'peels': ('professional-peels/', 'Professional peels'),
    'laser': ('guides/post-laser-skin-comfort/', 'Soothing masks after laser: a guide for clinics'),
    'peelcare': ('guides/after-chemical-peel-care/', 'After a chemical peel: how spas care for the skin'),
    'partners': ('find-an-esthemax-facial/', 'Where to get a facial treatment with ESTHEMAX hydrojelly mask'),
    'hydrating': ('skin-concerns/hydrating-facial/', 'Hydrating facial'),
    'brightening': ('skin-concerns/brightening-facial/', 'Brightening facial'),
    'acne': ('skin-concerns/acne-prone-skin-facial/', 'Acne facial for oily, acne-prone skin'),
    'tone': ('skin-concerns/uneven-skin-tone-facial/', 'Facial for an even-looking skin tone'),
    'sensitive': ('skin-concerns/sensitive-skin-facial/', 'Facial for sensitive skin'),
    'training': ('training/', 'Professional facial training'),
    'guide': ('best-hydrojelly-masks/', 'Best Hydrojelly masks in Singapore (and Malaysia)'),
    'howto': ('guides/how-to-use-hydrojelly-mask/', 'How to use a Hydrojelly Mask: step by step'),
    'whymask': ('guides/why-mask-after-facial/', 'Why a mask after a facial matters'),
    'supplier': ('guides/hydrojelly-mask-supplier-singapore/', 'How to choose a Hydrojelly mask supplier in Singapore'),
    'korean': ('guides/korean-facial-singapore/', 'Korean facial in Singapore'),
    'spa': ('guides/spa-supplies-singapore/', 'Spa supplies in Singapore: a facial treatment-room checklist'),
    'pdrn': ('guides/pdrn-facial-singapore/', 'What is PDRN? A guide to the PDRN facial in Singapore'),
    'ampoule': ('guides/ampoule-vs-serum/', 'Ampoule vs serum: what is the difference?'),
    'antiaging': ('skin-concerns/anti-aging-facial/', 'Anti-aging facial'),
    'lifting': ('skin-concerns/lifting-facial/', 'Lifting facial'),
    'facialsg': ('guides/facial-treatment-singapore/', 'Facial treatment in Singapore: which one suits your skin?'),
    'mts': ('guides/mts-skin-booster/', 'MTS skin booster'),
    'electro': ('guides/electroporation-skin-booster/', 'Electroporation skin booster'),
    'glass': ('guides/glass-skin-facial-singapore/', 'Glass skin facial in Singapore'),
}


def related(keys):
    links = ''.join(f'<li><a href="{RELATED[k][0]}">{RELATED[k][1]}</a></li>' for k in keys)
    return sec('Related guides', f'<ul>{links}</ul>')


# ---------------------------------------------------------------------------
# Helpers (added week of 14 Dec 2026) for the claude-blog article format
# (key takeaways, comparison tables, cited external sources).
# ---------------------------------------------------------------------------

def takeaways(items):
    return sec('Key takeaways', ul(items))


def table(headers, rows):
    th = ''.join(f'<th style="text-align:left;padding:10px 12px;border-bottom:2px solid #d9cfc2">{h}</th>' for h in headers)
    trs = ''.join('<tr>' + ''.join(f'<td style="padding:10px 12px;border-bottom:1px solid #ece4d9;vertical-align:top">{c}</td>' for c in r) + '</tr>' for r in rows)
    return f'<div style="overflow-x:auto;margin-top:12px"><table style="width:100%;border-collapse:collapse;font-size:15px;line-height:1.6">{"<thead><tr>" + th + "</tr></thead>"}<tbody>{trs}</tbody></table></div>'


def ext(url, text):
    return f'<a href="{url}" target="_blank" rel="noopener">{text}</a>'


HSA_OVERVIEW = 'https://www.hsa.gov.sg/cosmetic-products/overview/'
ASEAN_CLAIMS = 'https://hsa.gov.sg/docs/default-source/hprg-cosmetics/appendix-iii-asean-cosmetic-claims-guidelines.pdf'
HSA_SUPPLIER_ADVISORY = 'https://hsa.gov.sg/docs/default-source/hprg-cosmetics/advisory-for-suppliers-of-cosmetic-products_30jul2024.pdf'
AAD_FACE_WASH = 'https://www.aad.org/public/everyday-care/skin-care-basics/care/face-washing-101'
AAD_SUNSCREEN = 'https://www.aad.org/sun-protection/how-to-apply-sunscreen'
NEA_UV = 'https://www.nea.gov.sg/corporate-functions/weather/ultraviolet-index/uv-radiation-uv-index'
CC_DOUBLE = 'https://health.clevelandclinic.org/double-cleansing-explained'
PMC_CLEANSING = 'https://pmc.ncbi.nlm.nih.gov/articles/PMC8954092/'


FIND_FACIAL = ('<p>ESTHEMAX facials are offered by partner clinics, spas and salons island-wide in Singapore, with partners across Malaysia too. '
               '<a href="find-an-esthemax-facial/">Ask us for a partner near you</a>.</p>')
FOR_SPAS = ('<p>Run a clinic, spa or salon in Singapore? <a href="trade/">Open a Singapore trade account</a> for trade pricing and samples. '
            'In Malaysia, see <a href="my/">how to order from Malaysia</a>.</p>')

# ---------------------------------------------------------------------------
# Facial and skin-booster pages (22 Dec 2026). Meng's 8 target keywords for Google and AI answers:
# acne / hydrating / anti aging / lifting / brightening facial, MTS skin booster,
# electroporation skin booster, facial treatment singapore. One canonical page per keyword.
# They use the richer layout in assets/facial.css: a hero with its own signature mask, mask cards in
# the real mixed colour (catalog Dec 2026), and a menu-card panel for spa and clinic owners.
# ESTHEMAX has no MTS or electroporation product: those guides describe the mask step only.
# ---------------------------------------------------------------------------
FACIAL_DATE = '2026-12-22'
CC_FACIAL = 'https://health.clevelandclinic.org/what-is-a-facial'
AAD_ACNE = 'https://www.aad.org/public/diseases/acne/skin-care/tips'
AAD_DRY = 'https://www.aad.org/public/everyday-care/skin-care-basics/dry/dermatologists-tips-relieve-dry-skin'
AAD_AGING = 'https://www.aad.org/public/everyday-care/skin-care-secrets/anti-aging/reduce-premature-aging-skin'
AAD_MICRONEEDLING = 'https://www.aad.org/public/cosmetic/scars-stretch-marks/microneedling-fade-scars'
HSA_COSMETIC_CONTROL = 'https://hsa.gov.sg/docs/default-source/hprg-cosmetics/guidelines-on-the-control-of-cosmetic-products_jul21.pdf'
MOH_AESTHETIC = 'https://www.moh.gov.sg/newsroom/regulation-of-unlicensed-aesthetic-treatments/'
PMC_ELECTRO_2016 = 'https://pmc.ncbi.nlm.nih.gov/articles/PMC4810085'
PMC_ELECTRO_2021 = 'https://pmc.ncbi.nlm.nih.gov/articles/PMC8317283'
MTS_STUDY = 'https://e-ajbc.org/journal/view.php?number=120'
HERWORLD_FACIALS = 'https://www.herworld.com/style/rebecca-lims-glow-facial-plus-more-singapores-best-brightening-treatments'
ELLE_FACIALS = 'https://elle.com.sg/beauty/best-facial-treatments-singapore-2026/'

# Mask name: (product code for the jar photo, colour after mixing with water).
# Colours are sampled from ESTHEMAX_Pro_Catalog_2026_Dec.pdf. Never invent one.
MASKS = {
    'Hyaluronic Acid': ('782', '#A7C6DB'), 'Egyptian Rose': ('775', '#CEC3BB'), 'Wildcrafted Sea Moss': ('802', '#21AC82'),
    'Belgium Cacao': ('774', '#635346'), 'Brightening Complex': ('773', '#F1ED82'), 'Illuminating Orange': ('785', '#E5D2B9'),
    'Glutathione': ('800', '#58208B'), 'Radiance Biotin': ('780', '#53AB7B'), 'Purifying Activated Charcoal': ('788', '#252525'),
    'Green Tea Tree': ('799', '#788D24'), 'AHA BHA': ('798', '#FF9002'), 'Pure Himalayan White Tea': ('776', '#E7594B'),
    'Resilience Caviar': ('777', '#7D8184'), 'Retinol Alternative': ('801', '#5FD948'), 'Silk Cocoon Peptide': ('804', '#E2E2E2'),
    'NAD+ Longevity': ('803', '#E34D01'), 'Youthful Elixir': ('792', '#EEC540'), 'Vampire PLLA Infusion': ('789', '#EB2022'),
    'Skin Warrior Ageless': ('787', '#B8B7A9'), 'Intensive Aftercare': ('781', '#CAC4C2'), 'Cica Complexion Care': ('784', '#D4D8C2'),
    'Blue Glacier Cryo': ('796', '#3453F5'), 'Salmon DNA PDRN': ('805', '#DFB5CD'),
}


def trade_link(slug, text, medium='page'):
    return f'<a href="trade/?utm_source=website&amp;utm_medium={medium}&amp;utm_campaign={slug}">{text}</a>'


def fx_take(items):
    return sec('Key takeaways', '<ul class="fx-take">' + ''.join(f'<li>{i}</li>' for i in items) + '</ul>')


def fx_steps(items):
    return '<ol class="fx-steps">' + ''.join(f'<li><strong>{t}</strong> {d}</li>' for t, d in items) + '</ol>'


def fx_table(headers, rows):
    th = ''.join(f'<th scope="col">{h}</th>' for h in headers)
    trs = ''.join('<tr>' + ''.join(f'<td>{c}</td>' for c in r) + '</tr>' for r in rows)
    return f'<div class="fx-table" tabindex="0" role="region" aria-label="Comparison table"><table><thead><tr>{th}</tr></thead><tbody>{trs}</tbody></table></div>'


def fx_masks(picks):
    cards = ''
    for name, line in picks:
        code, colour = MASKS[name]
        slug = re.sub(r'[^a-z0-9]+', '-', name.lower()).strip('-')
        cards += (f'<a class="fx-mask" href="/products/{slug}-hydrojelly-mask"><span class="fx-pour">'
                  f'<img src="assets/products/us/{code}.jpg" alt="ESTHEMAX {html.escape(name)} Hydrojelly Mask jar" width="640" height="640" loading="lazy">'
                  f'<svg viewBox="0 0 300 150" preserveAspectRatio="none" aria-hidden="true"><path fill="{colour}" d="M0 46C46 12 88 8 132 34s96 30 168-12v128H0z"/>'
                  f'<path fill="#fff" opacity=".3" d="M14 58c38-26 72-30 112-8 34 19 74 24 118 8-40 24-84 24-122 6-36-18-70-18-108-6z"/></svg></span>'
                  f'<b>{html.escape(name)}</b><em>{line}</em></a>')
    return (f'<div class="fx-masks">{cards}</div><p class="fx-note">The colour under each jar shows the mask after it is mixed with water. '
            '<a href="best-hydrojelly-masks/">Compare formulas in the Hydrojelly buyer\'s guide</a> or <a href="hydrojelly-collection.html">see the full collection</a>.</p>')


def fx_owner(slug, title, paras, menu_name, menu_text, menu_lines, wa_text, medium='page'):
    lines = ''.join(f'<li>{l}</li>' for l in menu_lines)
    body = ''.join(f'<p>{p}</p>' for p in paras)
    return (f'  <section class="fx-pro"><div class="fx-pro-in"><div><h2 data-keep-case>{title}</h2>{body}'
            f'<div class="fx-btns"><a class="fx-btn" href="{wa(wa_text)}" target="_blank" rel="noopener" data-lead-label="{slug} owner panel">Get trade pricing on WhatsApp</a>'
            f'<a class="fx-btn alt" href="trade/?utm_source=website&amp;utm_medium={medium}&amp;utm_campaign={slug}">Open a trade account</a></div></div>'
            f'<div class="fx-menu"><small>A menu idea for your spa</small><b>{menu_name}</b><p>{menu_text}</p><ul>{lines}</ul></div></div></section>\n')


def fx_find(facial, slug):
    return (f'  <section class="fx-find"><div class="fx-find-in"><div><h2 data-keep-case>Where to get {facial} in Singapore</h2>'
            '<p>We supply the products; our partner clinics, spas and salons give the facials. They are island-wide in Singapore, with partners across Malaysia too. '
            'Tell us your area or nearest MRT station, or read <a href="find-an-esthemax-facial/">how the partner finder works</a>.</p></div>'
            f'<a class="fx-btn" href="{wa(f"Hi ESTHEMAX, I am looking for {facial} near me. My area is: ")}" target="_blank" rel="noopener" data-lead-label="{slug} find a facial">Find one near me</a></div></section>\n')


def fx_hero(tone, eyebrow, h1, intro, art, slug, consumer=True):
    first = (f'<a class="fx-btn" href="{wa("Hi ESTHEMAX, where can I get this facial near me? I was reading: " + strip_tags(h1) + ". My area is: ")}" target="_blank" rel="noopener" data-lead-label="{slug} hero">Find a facial near me</a>'
             if consumer else f'<a class="fx-btn" href="{wa("Hi ESTHEMAX, I would like samples of finishing Hydrojelly Masks. I was reading: " + strip_tags(h1))}" target="_blank" rel="noopener" data-lead-label="{slug} hero">Ask for mask samples</a>')
    return (f'<div class="fx" style="--tone:{tone}">\n<section class="fx-hero"><div class="fx-hero-in"><div>'
            f'<div class="eyebrow">{eyebrow}</div><h1 data-keep-case>{h1}</h1><p class="fx-lead">{intro}</p>'
            f'<div class="fx-btns">{first}<a class="fx-btn alt" href="trade/?utm_source=website&amp;utm_medium=hero&amp;utm_campaign={slug}">I run a spa or clinic</a></div>'
            f'</div>{art}</div></section>\n\n<main>\n')


def fx_face(img, alt, name, text):
    return (f'<div class="fx-art"><img class="fx-face" src="assets/faces/{img}" alt="{alt}" width="900" height="1124" fetchpriority="high">'
            f'<div class="fx-tag"><b>{name}</b><span>{text}</span></div></div>')


def skin_diagram(kind):
    """Simple, labelled side view of the skin. kind: 'mts' or 'electro'."""
    dermis = ''.join(f'<path d="M{x} 372q18 -16 36 0t36 0" fill="none" stroke="#D98CA2" stroke-width="3" opacity=".6"/>' for x in range(30, 560, 88))
    dermis += ''.join(f'<path d="M{x} 424q18 -16 36 0t36 0" fill="none" stroke="#D98CA2" stroke-width="3" opacity=".45"/>' for x in range(70, 540, 88))
    skin = ('<rect width="600" height="480" fill="#FFF9FB"/>'
            '<path d="M0 232q75 -12 150 0t150 0t150 0t150 0V480H0z" fill="#F6C9D3"/>'
            '<path d="M0 262q75 -12 150 0t150 0t150 0t150 0V330q-75 14 -150 0t-150 0t-150 0t-150 0z" fill="#F9DCD9"/>'
            '<path d="M0 232q75 -12 150 0t150 0t150 0t150 0V262q-75 -12 -150 0t-150 0t-150 0t-150 0z" fill="#E9AE9E"/>' + dermis)
    label = 'font-family="Inter, sans-serif" font-size="17" fill="#2A1220"'
    common = (f'<text x="24" y="296" {label} font-weight="600">Epidermis</text><text x="24" y="456" {label} font-weight="600">Dermis</text>'
              f'<text x="576" y="218" {label} text-anchor="end">Outer skin barrier</text>')
    if kind == 'mts':
        needles = ''.join(f'<path d="M{x} 150h12l-6 {158}z" fill="#8C97A6"/>' for x in range(196, 392, 32))
        top = ('<rect x="176" y="64" width="236" height="66" rx="16" fill="#2A1220"/><rect x="188" y="126" width="212" height="26" rx="6" fill="#C5CCD6"/>' + needles
               + f'<text x="294" y="104" {label.replace("#2A1220", "#fff")} text-anchor="middle" font-weight="600">Microneedle tip</text>'
               + f'<text x="24" y="40" {label} font-size="20" font-weight="700">MTS: tiny needles make channels</text>')
        title = 'Side view of the skin during MTS: a row of tiny needles passes through the outer skin barrier'
    else:
        drops = ''.join(f'<circle cx="{x}" cy="{y}" r="8" fill="#2E8FC9"/>' for x, y in [(212, 190), (258, 198), (300, 188), (344, 198), (388, 190), (236, 250), (322, 252), (278, 290), (362, 286)])
        top = ('<rect x="222" y="60" width="156" height="60" rx="16" fill="#2A1220"/><rect x="184" y="116" width="232" height="34" rx="12" fill="#C5CCD6"/>'
               '<rect x="172" y="154" width="256" height="70" rx="18" fill="#A7C6DB" opacity=".55"/>'
               '<path d="M196 133h26v-9h16v18h16v-18h16v18h16v-18h16v18h16v-18h16v18h16v-9h30" fill="none" stroke="#E2007E" stroke-width="3.5" stroke-linejoin="round"/>' + drops
               + f'<text x="300" y="96" {label.replace("#2A1220", "#fff")} text-anchor="middle" font-weight="600">Handpiece</text>'
               + f'<text x="24" y="40" {label} font-size="20" font-weight="700">Electroporation: short pulses, no needles</text>'
               + f'<text x="24" y="194" {label}>Serum layer</text>')
        title = 'Side view of the skin during electroporation: a handpiece sends short electrical pulses through a serum layer on the skin surface'
    return (f'<svg class="fx-diagram" viewBox="0 0 600 480" role="img" aria-label="{title}">{skin}{top}{common}</svg>')


def fx_diagram(kind, name, text):
    return f'<div class="fx-art wide">{skin_diagram(kind)}<div class="fx-tag"><b>{name}</b><span>{text}</span></div></div>'


def rich_page(slug, path, title, desc, h1, intro, tone, eyebrow, art, image, alt, crumb, body, faqs, rel, consumer=True, **extra):
    page = dict(path=path, title=title, desc=desc, eyebrow=eyebrow, h1=h1, intro=intro, image=image, alt=alt, crumb=crumb, kind='Article',
                faqs=faqs, hero=fx_hero(tone, eyebrow, h1, intro, art, slug, consumer),
                body=body + sec('Questions people ask', faq_block(faqs)) + related(rel))
    page.update(extra)
    return page


# ---------------------------------------------------------------------------
# Page content
# ---------------------------------------------------------------------------

def concern_page(key, path, title, desc, eyebrow, h1, intro, image, alt, what, steps, picks, serums, faqs, rel):
    body = sec(what[0], what[1])
    body += sec('How a professional facial is built', ol(steps))
    body += sec('Hydrojelly masks therapists choose', ul(picks))
    if serums:
        body += sec('Serums and prep to pair with it', ul(serums))
    body += sec('Where to get this facial', FIND_FACIAL + FOR_SPAS)
    body += sec('Questions clients ask', faq_block(faqs))
    body += related(rel)
    body += cta('Stock it in your treatment room', 'Tell us which facials you offer and we will suggest formulas and send trade pricing. Samples are available on request.',
                f"Hi ESTHEMAX, I'd like trade pricing for a {h1.lower()}.", f'{key} page')
    return dict(path=path, title=title, desc=desc, eyebrow=eyebrow, h1=h1, intro=intro, image=image, alt=alt,
                body=body, faqs=faqs, crumb=h1, kind='Article')


PAGES = []

# 4b. Professional peels (Meng's USP wording kept as approved on 29 Nov 2026)
peel_faqs = [
    ('Is there downtime after an ESTHEMAX peel?', 'No. ESTHEMAX peels are designed for no downtime, so clients can go straight back to their day with an instant glow.'),
    ('Which skin types can have an ESTHEMAX peel?', 'ESTHEMAX peels are suitable for all skin types and conditions. As with any professional treatment, the therapist checks the skin first and follows the product directions.'),
    ('What results can clients expect?', 'An instant glow and radiance, with lightening and brightening of the look of the skin, and skin that feels hydrated.'),
    ('Can individuals buy ESTHEMAX peels?', 'ESTHEMAX is a professional range labelled for use by licensed professionals, so we supply clinics, spas, salons and training academies rather than individual shoppers.'),
    ('Do you supply Malaysia?', 'Yes. ESTHEMAX Singapore is the official distributor for Singapore and for both West and East Malaysia, including Sabah and Sarawak.'),
]
PEEL_PAGE = dict(  # On hold (KIV) per Meng, 29 Nov 2026. Not built; add to PAGES to publish.
    path='professional-peels/',
    title='Professional Peels for Spas &amp; Clinics | No Downtime, Instant Glow | ESTHEMAX',
    desc='ESTHEMAX professional peels for clinics, spas and salons in Singapore and Malaysia: no downtime, an instant glow, radiance, lightening and hydration, for all skin types and conditions.',
    eyebrow='Professional peels · Singapore &amp; Malaysia',
    h1='Professional peels with no downtime and an instant glow',
    intro='ESTHEMAX peels give clients an instant glow, radiance, lightening and hydration, with no downtime. Suitable for all skin types and conditions. For professional use only.',
    image='assets/banners/menu-jars.jpg', alt='ESTHEMAX professional products laid out for a treatment room',
    crumb='Professional peels', kind='Article', faqs=peel_faqs,
    body=sec('Why spas choose ESTHEMAX peels', ul([
        '<strong>No downtime.</strong> Clients leave with a fresh glow and go straight back to their day.',
        '<strong>Instant glow and radiance.</strong> A visible result the client sees in the mirror before they leave.',
        '<strong>Lightening, brightening and hydration.</strong> A brighter-looking complexion with skin that feels hydrated.',
        '<strong>Suitable for all skin types and conditions.</strong> One peel step that fits almost every facial on your menu.',
    ])) + sec('The ESTHEMAX peel range', ul([
        item('lemon-soft-peeling-gel', 'Lemon Soft Peeling Gel') + ' (1000 ml): a gentle peeling gel with papaya and lemon extracts and niacinamide that exfoliates and deep cleans.',
        item('enzyme-powder', 'Enzyme Powder') + ' (225 ml): an enzyme peel and cleansing mask with papain that gently buffs away dead skin cells.',
        mask('AHA BHA') + ' Hydrojelly mask: exfoliate and smooth, as the mask step after the peel.',
    ]) + '<p>See all cleansers and prep on the <a href="cleansers.html">Cleansers, Peels &amp; Toners</a> page.</p>'
    ) + sec('Where the peel sits in a facial', ol([
        'Cleanse.',
        'Peel with Lemon Soft Peeling Gel or Enzyme Powder, following the product directions.',
        'Apply a serum or ampoule chosen for the client\'s skin.',
        'Seal it in with a Hydrojelly mask. After a peel, therapists often choose ' + mask('Intensive Aftercare') + ', ' + mask('Cica Complexion Care') + ' or ' + mask('Hyaluronic Acid') + ' for comfort.',
        'Finish with cream and ' + item('sun-spf50', 'SPF 50+') + '.',
    ])) + sec('A gentle alternative to strong chemical peels', '<p>Many treatment rooms want a peel step they can offer every day without asking clients to plan around recovery. ESTHEMAX peels are made for that: a cosmetic exfoliation for professional use, with no downtime. Clinics that also perform medical-grade chemical peels can use our <a href="guides/after-chemical-peel-care/">after-peel guide</a> for the comfort steps that follow.</p>'
    ) + sec('Questions buyers ask', faq_block(peel_faqs)) + related(['peelcare', 'laser', 'training', 'guide']) + cta(
        'Get trade pricing for peels', 'Tell us your business name and the facials you offer, and we will send trade pricing. Samples are available on request.',
        "Hi ESTHEMAX, I'd like trade pricing for your professional peels.", 'peels page'),
)

# 5. Post-laser guide
laser_faqs = [
    ('When can a Hydrojelly mask be used after laser?', 'Only once the skin surface is intact and the practitioner\'s protocol allows a mask. Hydrojelly is a cosmetic mask for comfort and hydration. It is not a wound dressing and is not for broken or freshly resurfaced skin.'),
    ('Which Hydrojelly masks feel most soothing after a laser session?', 'Clinics often choose Intensive Aftercare, Cica Complexion Care, Blue Glacier Cryo for a cooling feel, or Hyaluronic Acid for hydration.'),
    ('Do Hydrojelly masks need an activator?', 'No. Hydrojelly is a dry powder activated with water alone, so there are no gel or liquid activators and none of the preservatives that come with them.'),
    ('Can clinics in Malaysia order these masks?', 'Yes. ESTHEMAX Singapore supplies clinics in both West and East Malaysia, including Sabah and Sarawak.'),
]
PAGES.append(dict(
    path='guides/post-laser-skin-comfort/',
    title='Soothing Masks After Laser: A Guide for Singapore Clinics | ESTHEMAX',
    desc='How aesthetic clinics in Singapore (and Malaysia) use soothing Hydrojelly masks for comfort after laser, once the skin is intact. Timing, mask picks and what to avoid.',
    eyebrow='Guide for Singapore clinics · also Malaysia',
    h1='Soothing skin comfort after laser treatments: a guide for clinics',
    intro='When and how clinics add a cooling, hydrating Hydrojelly mask to the laser follow-up, and the wording rules to keep it cosmetic.',
    image='assets/banners/hero-jelly.jpg', alt='Soft blue Hydrojelly mask texture',
    crumb='Soothing masks after laser', kind='Article', faqs=laser_faqs,
    body=sec('Timing comes first', '<p>A Hydrojelly mask belongs in the laser journey only once the skin surface is intact and your practitioner\'s protocol allows it. For freshly resurfaced or broken skin, follow your medical aftercare protocol. Hydrojelly is a cosmetic mask for comfort and hydration, not a wound dressing or medical aftercare product.</p>'
    ) + sec('Why clinics add a mask at the follow-up visit', ul([
        '<strong>A cooling, calming feel</strong> that clients notice straight away.',
        '<strong>Hydration</strong> for skin that feels tight or dry after treatment.',
        '<strong>A premium finish</strong> that turns a review visit into a comfortable treatment.',
        '<strong>No activator.</strong> Hydrojelly mixes with water alone and lifts off in one piece.',
    ])) + sec('Masks clinics choose for comfort', ul([
        mask('Intensive Aftercare') + ': soothe and comfort',
        mask('Cica Complexion Care') + ': calm and balance',
        mask('Blue Glacier Cryo') + ': a cooling, de-puffing feel',
        mask('Hyaluronic Acid') + ': plump and replenish hydration',
    ])) + sec('A simple comfort protocol', ol([
        'Confirm with the practitioner that the skin is intact and a mask is allowed.',
        'Cleanse very gently.',
        'Apply a light hydrating serum such as ' + item('hyaluronic-acid-100', 'Hyaluronic Acid 100') + '.',
        'Mix the Hydrojelly mask with water and apply a thick, even layer. Leave for 15 to 20 minutes, then lift off in one piece.',
        'Finish with a gentle moisturiser and ' + item('sun-spf50', 'SPF 50+') + '.',
    ])) + sec('Words to use with clients', '<p>Describe the mask as "soothing", "cooling" and "hydrating", and the result as "comfortable, hydrated-feeling skin". Avoid "heals", "repairs damaged skin" or "wound care". Those are medical claims, and in Malaysia some post-procedure products are regulated as medical devices.</p>'
    ) + sec('Questions clinics ask', faq_block(laser_faqs)) + related(['peelcare', 'sensitive', 'guide', 'training']) + cta(
        'Samples for your clinic', 'Tell us your clinic name and the treatments you offer, and we will suggest formulas and send trade pricing.',
        "Hi ESTHEMAX, I'd like samples of soothing Hydrojelly masks for after laser.", 'post laser guide'),
))

# 6. After-peel guide. First published 29 Nov 2026; upgraded 26 Dec 2026 (article-qa.md gate).
# Google SG, 20 Dec 2026: "after chemical peel care", "chemical peel aftercare", "after peel care",
# "what to do after chemical peel" about 10/mo each; esthemax.com.sg not ranking. SERP: AI Overview, Glowday,
# sk:n, CareCredit, a US dermatology clinic, doctorbermejo.com, Dermalogica, drplus.asia. PAA: what not to do after
# a chemical peel; the worst days after a peel; how long until skin looks better; what to put on the skin.
AAD_PEELS = 'https://www.aad.org/public/cosmetic/younger-looking/chemical-peels-faqs'
peel_utm = 'trade/?utm_source=website&amp;utm_medium=blog&amp;utm_campaign=after-chemical-peel-care'
peelcare_faqs = [
    ('What should you not do after a chemical peel?', 'Do not pick or pull at flaking skin. Skip scrubs, retinoids and other strong actives until the practitioner says the skin has settled. Avoid saunas, steam, hot showers on the face and long hours in the sun.'),
    ('What are the worst days after a chemical peel?', 'For a light peel, skin often feels tightest and looks pinkest in the first one to three days. Any flaking usually follows over the next few days. Deeper peels take longer, so follow the timeline your practitioner gives you.'),
    ('What should you put on your skin after a chemical peel?', 'A mild, soap-free cleanser, a plain moisturiser and a broad-spectrum sunscreen of SPF 30 or higher every day. Add other products only when the practitioner says it is time.'),
    ('Can you use a mask after a chemical peel?', 'Yes, a soothing, hydrating mask can be part of the follow-up once the skin surface is intact and the practitioner allows it. For a gentle ESTHEMAX peel, a Hydrojelly Mask is a normal next step in the same facial.'),
    ('How long after a chemical peel does skin look better?', 'After a light peel, many people find their skin looks fresher within about a week, once any redness and flaking have passed. Results and timing vary with the peel and the skin.'),
]
PAGES.append(dict(
    path='guides/after-chemical-peel-care/', updated='2026-12-26',
    title='After a Chemical Peel: Skin Comfort Guide for Singapore Spas | ESTHEMAX',
    desc='How spas and clinics in Singapore (and Malaysia) care for the skin after a chemical peel: the first days, hydration, sun care and soothing Hydrojelly masks.',
    eyebrow='Guide for spas and clinics · Singapore',
    h1='After a chemical peel: how spas care for the skin',
    intro='After a chemical peel, keep skin care simple: a mild cleanser with cool water, a plain moisturiser and sunscreen every day. Leave flaking skin alone, and skip scrubs, strong actives and heat until the practitioner says the skin has settled. In a spa, a soothing Hydrojelly Mask fits in once the skin surface is intact.',
    image='assets/banners/hero-jelly.jpg', alt='ESTHEMAX Hydrojelly Mask texture for comfort after a peel',
    crumb='After a chemical peel', kind='Article', faqs=peelcare_faqs,
    body=takeaways([
        'The first days are about comfort: cleanse gently, moisturise and use sunscreen daily.',
        'Light peels usually settle within about a week; deeper peels take longer.',
        'Never pick at flaking skin, and pause strong actives until the practitioner says so.',
        'A Hydrojelly Mask adds cool comfort and hydration once the skin surface is intact.',
    ]) + sec('What is after-peel care?', '<p><strong>After-peel care</strong> is the gentle routine that follows a chemical peel, from the first hours to the follow-up facial. A <strong>chemical peel</strong> is a treatment that uses an acid solution to exfoliate the outer layers of the skin. Peels range from light "lunchtime" peels to deeper peels that only doctors perform.</p>'
        '<p>The American Academy of Dermatology lists 1 to 7 days of recovery for a light peel, with redness and then possible scaling for 3 to 7 days. It advises moisturiser as directed and sunscreen every day (' + ext(AAD_PEELS, 'AAD: chemical peels FAQs') + '). The practitioner\'s own instructions always come first.</p>'
    ) + sec('After a light peel: a day-by-day guide', '<p>Timing differs with the peel and the skin. This is a typical pattern after a light peel:</p>' + table(
        ['When', 'How skin may feel', 'What to do', 'What to avoid'],
        [
            ['Day 1', 'Warm, tight, slightly pink', 'Cool-water cleanse, plain moisturiser, stay out of strong sun', 'Heat, steam and heavy sweating; make-up until the practitioner says it is fine'],
            ['Days 2 to 4', 'Dry; light flaking may start', 'Moisturise whenever skin feels tight; SPF every morning', 'Picking or peeling flakes, scrubs, retinoids, exfoliating acids'],
            ['Days 5 to 7', 'Calmer, fresher-looking', 'Keep the routine simple; book the follow-up facial', 'Starting new actives before the practitioner agrees'],
            ['Week 2 onward', 'Settled', 'Follow-up facial with a soothing mask; daily SPF continues', 'Skipping sunscreen'],
        ])
    ) + sec('A simple after-peel routine for clients', ol([
        '<strong>Cleanse gently.</strong> Use a mild, soap-free cleanser and cool or lukewarm water, and pat dry.',
        '<strong>Moisturise.</strong> A plain, fragrance-free moisturiser helps skin feel comfortable.',
        '<strong>Protect from the sun.</strong> Apply a broad-spectrum SPF 30+ every morning, such as ' + item('sun-spf50', 'SPF 50+') + ', and reapply when outdoors (' + ext(AAD_SUNSCREEN, 'AAD: how to apply sunscreen') + '). Singapore\'s UV levels are high all year, so check the daily ' + ext(NEA_UV, 'NEA UV index') + ' too.',
        '<strong>Leave flakes alone.</strong> Let them come away on their own.',
        '<strong>Wait for the all-clear.</strong> Bring back exfoliants and retinoids only when the practitioner says so.',
    ])) + sec('Where a Hydrojelly Mask fits', '<p>Once the skin surface is intact and the practitioner allows it, a soothing Hydrojelly Mask adds comfort and hydration. It is mixed with water, feels cool on warm-feeling skin and lifts off in one piece without rubbing. Good choices for after-peel facials:</p>' + ul([
        mask('Intensive Aftercare') + ': for a soothed, comfortable feel',
        mask('Cica Complexion Care') + ': helps skin look calm and balanced',
        mask('Hyaluronic Acid') + ': for plump, replenished-feeling skin',
        mask('Blue Glacier Cryo') + ': for an extra-cool feel',
    ]) + '<p>Compare all 37 formulas in our <a href="best-hydrojelly-masks/">Hydrojelly buyer\'s guide</a>, or see the <a href="hydrojelly-collection.html">Hydrojelly collection</a>.</p>'
    ) + sec('Words to use with clients', '<p>Talk about comfort, hydration and a fresh-looking glow. Avoid saying a mask "heals" or "repairs" the skin: in Singapore and Malaysia, cosmetics may only make cosmetic claims (' + ext(ASEAN_CLAIMS, 'ASEAN Cosmetic Claims Guideline') + '). If a client\'s skin feels sore, hot or blistered, refer them back to the practitioner or a doctor.</p>'
    ) + sec('Questions clients ask', faq_block(peelcare_faqs)) + related(['laser', 'sensitive', 'whymask', 'guide']) + sec(
        'Stock after-peel masks', '<p>ESTHEMAX Singapore Pte Ltd is the official ESTHEMAX distributor for Singapore and Malaysia. <a href="' + peel_utm + '">Open a Singapore trade account</a> for trade pricing and samples, or WhatsApp +65 9693 8980. In Malaysia, see <a href="my/">how to order from Malaysia</a>.</p>'
    ) + cta(
        'Ask for after-peel formulas', 'Tell us your business name and the peels you offer, and we will suggest formulas and send trade pricing.',
        "Hi ESTHEMAX, I'd like trade pricing for after-peel Hydrojelly masks.", 'after peel guide'),
))

# 7. Partner finder
partner_faqs = [
    ('Where can I get an ESTHEMAX facial?', 'ESTHEMAX Hydrojelly facials are offered by partner clinics, spas and salons island-wide in Singapore, and across Malaysia too. WhatsApp +65 9693 8980 with your area and we will suggest a partner near you.'),
    ('Can I buy ESTHEMAX masks for home use?', 'ESTHEMAX is a professional range for licensed professionals, so the best way to enjoy it is as part of a facial at a partner clinic or spa.'),
    ('How does my spa become a partner?', 'Open a trade account with ESTHEMAX Singapore. Partners who offer ESTHEMAX facials can ask to be recommended to clients in their area.'),
]
PAGES.append(dict(
    path='find-an-esthemax-facial/',
    title='Where to Get a Facial Treatment with ESTHEMAX Hydrojelly Mask in Singapore',
    desc='Find a clinic, spa or salon offering ESTHEMAX Hydrojelly facials anywhere in Singapore, island-wide. Partners also in Kuala Lumpur, Penang, Johor Bahru, Kuching and Kota Kinabalu.',
    eyebrow='Singapore, island-wide · also Malaysia',
    h1='Where to get a facial treatment with ESTHEMAX hydrojelly mask',
    intro='ESTHEMAX Hydrojelly facials are offered by partner clinics, spas and salons island-wide in Singapore, and across Malaysia too. Tell us your area and we will point you to one near you.',
    image='assets/banners/hero-lady-bg.jpg', alt='Client relaxing during a professional facial',
    crumb='Where to get a facial treatment with ESTHEMAX hydrojelly mask', kind='WebPage', faqs=partner_faqs,
    body=sec('Find a partner in Singapore', '<p>We work with clinics, medispas, hotel spas, beauty centres and salons island-wide in Singapore: central, east, west, north and north-east. Tell us your area or nearest MRT station and we will suggest a partner close to you.</p>'
    ) + sec('Partners in Malaysia', '<p>We also work with partners across West and East Malaysia, including:</p>' + ul([
        '<strong>Kuala Lumpur and Selangor</strong>',
        '<strong>Penang</strong>',
        '<strong>Johor Bahru</strong>',
        '<strong>Kuching</strong> and the rest of Sarawak',
        '<strong>Kota Kinabalu</strong> and the rest of Sabah',
    ]) + f'<p>Message us with your area and the facial you are looking for, and we will suggest a partner.</p>\n    <a class="my-cta" href="{wa("Hi ESTHEMAX, where can I get an ESTHEMAX facial near me? My area is: ")}" target="_blank" rel="noopener" data-lead-label="find a facial">Ask on WhatsApp</a>'
    ) + sec('Facials to ask for', ul([
        '<a href="skin-concerns/hydrating-facial/">Hydrating facial</a> for dry, dehydrated-looking skin',
        '<a href="skin-concerns/brightening-facial/">Brightening facial</a> for a more radiant-looking complexion',
        '<a href="skin-concerns/acne-prone-skin-facial/">Acne facial</a> for oily, acne-prone skin',
        '<a href="skin-concerns/anti-aging-facial/">Anti-aging facial</a> for a smoother, better-rested look',
        '<a href="skin-concerns/lifting-facial/">Lifting facial</a> for a firmer look',
        '<a href="skin-concerns/uneven-skin-tone-facial/">Facial for an even-looking skin tone</a>',
        '<a href="skin-concerns/sensitive-skin-facial/">Facial for sensitive skin</a>',
    ])) + sec('For clinics, spas and salons', '<p>Want clients to find you here? Partners who offer ESTHEMAX facials can ask to be recommended in their area. <a href="trade/">Open a Singapore trade account</a>, or in Malaysia, <a href="my/">order from Malaysia</a>.</p>'
    ) + sec('Questions', faq_block(partner_faqs)) + related(['facialsg', 'guide', 'hydrating', 'electro']),
))

# 8 to 12. Skin-concern pages
PREP = [item('lemon-soft-peeling-gel', 'Lemon Soft Peeling Gel') + ' or ' + item('enzyme-powder', 'Enzyme Powder') + ' to exfoliate',
        item('moisture-skin-solution', 'Moisture Skin Solution') + ' toner']

# --- Hydrating facial (upgraded 22 Dec 2026). Google SG 110/mo, MY 170/mo. SERP: AI Overview, map pack, HydraFacial pages.
PAGES.append(rich_page(
    'hydrating-facial', 'skin-concerns/hydrating-facial/',
    'Hydrating Facial Singapore: Steps and Masks | ESTHEMAX',
    'What a hydrating facial is, how often to have one, how it compares with HydraFacial, and the Hydrojelly Masks Singapore spas finish it with.',
    'Hydrating facial in Singapore',
    'A hydrating facial cleanses and gently exfoliates the skin, layers on water-binding serums such as hyaluronic acid, then seals them under a cool mask. It suits skin that feels tight, dry or dull, including oily skin that is dehydrated. Most people have one every four to six weeks.',
    '#A7C6DB', 'Facials by skin goal · Singapore',
    fx_face('17-hyaluronic-acid.jpg', 'Client wearing a pale blue Hyaluronic Acid Hydrojelly Mask during a hydrating facial', 'The Aircon Antidote', 'For skin that spends all day in 23-degree offices'),
    'assets/covers/hydrating-facial.jpg', 'Pale blue Hyaluronic Acid Hydrojelly Mask on a client during a hydrating facial', 'Hydrating facial',
    fx_take([
        'The goal is water, not oil: skin should feel plumper, softer and less tight.',
        'Dry skin lacks oil. Dehydrated skin lacks water, and oily skin can be dehydrated too.',
        'The mask is the sealing step. It keeps the serum wet against the skin.',
        'Every four to six weeks suits most people.',
    ]) + sec('What is a hydrating facial?', '<p>A <strong>hydrating facial</strong> is a professional facial that adds water-binding ingredients to the surface of the skin and slows how quickly that moisture evaporates. Cleveland Clinic describes a facial as "a noninvasive skin treatment that includes cleansing, moisturizing, exfoliating and other elements" (' + ext(CC_FACIAL, 'Cleveland Clinic: what is a facial') + '). The hydrating version puts most of the time into serum and mask.</p>'
        '<p>In Singapore the usual culprit is the daily swing between humid streets and dry, air-conditioned rooms. Skin can look shiny at noon and still feel tight by evening.</p>'
    ) + sec('How a hydrating facial works, step by step', fx_steps([
        ('Cleanse gently', 'A mild cleanser lifts sunscreen and sweat without leaving skin squeaky.'),
        ('Exfoliate lightly', item('enzyme-powder', 'Enzyme Powder') + ' or ' + item('lemon-soft-peeling-gel', 'Lemon Soft Peeling Gel') + ' clears dull surface cells.'),
        ('Tone while damp', item('moisture-skin-solution', 'Moisture Skin Solution') + ' leaves a light film of water for the serum to hold.'),
        ('Layer the serum', item('hyaluronic-acid-100', 'Hyaluronic Acid 100') + ' or ' + item('hydro-serum', 'Hydro Serum') + ' goes on in thin layers.'),
        ('Seal with a mask', 'A thick Hydrojelly Mask sits over the serum for 15 to 20 minutes and lifts off in one piece.'),
        ('Lock it in', item('electrolyte-dewy-cream', 'Electrolyte Dewy Cream') + ', then ' + item('sun-spf50', 'SPF 50+') + ' for a daytime visit.'),
    ])) + sec('Four Hydrojelly Masks for a hydrating facial', '<p>Hydrojelly is a powder mask mixed with water. It sets into a soft, flexible layer that feels cool on the skin. These are the formulas therapists reach for when the goal is hydration.</p>' + fx_masks([
        ('Hyaluronic Acid', 'The classic choice for plump, replenished-feeling skin'), ('Egyptian Rose', 'A floral comfort mask for dry, delicate skin'),
        ('Wildcrafted Sea Moss', 'Mineral-rich, for skin that feels tired and dull'), ('Belgium Cacao', 'The indulgent one, for a treat facial'),
    ])) + sec('Hydrating facial or HydraFacial?', '<p>They sound alike and are often confused. HydraFacial is a brand of machine treatment. A hydrating facial is a type of facial that any trained therapist can give by hand.</p>' + fx_table(
        ['', 'Hydrating facial', 'HydraFacial'],
        [['What it is', 'A hands-on facial built around serum and mask', 'A branded machine that cleanses, exfoliates and applies serum by suction'],
         ['How it feels', 'Slow, cool and restful, often with massage', 'Quick, with a light suction feel'],
         ['Good for', 'Tight, dry or dull skin, and anyone who wants to relax', 'People who want a fast clean-up of the skin surface'],
         ['Can they be combined?', 'Yes. Some spas finish a machine facial with a cooling mask', 'Ask the provider what their protocol allows']])
    ) + sec('How to keep skin hydrated between facials', '<p>Put moisturiser on while skin is still damp. The American Academy of Dermatology suggests doing it within minutes of washing, and looks for ingredients such as glycerin and hyaluronic acid (' + ext(AAD_DRY, 'AAD: tips for dry skin') + '). Keep showers short and lukewarm, and point the aircon vent away from your face.</p>'
    ) + fx_owner('hydrating-facial', 'Spa and clinic owners: sell the weather', [
        'Everyone in Singapore understands dry office air, so give the facial a name that says it. A named facial is easier to remember and rebook than "Hydrating Facial, 60 min".',
        'One serum and one mask are enough to launch it. Samples are available on request, and we supply Malaysia from the same office.'],
        'The Aircon Antidote', 'A cool, water-drenched facial for skin that lives indoors.', ['Hyaluronic Acid 100 serum, two thin layers', 'Hyaluronic Acid Hydrojelly Mask', 'Neck and shoulder massage while the mask sets', 'Suggested slot: 60 minutes'],
        "Hi ESTHEMAX, I'd like trade pricing for a hydrating facial (serum and Hydrojelly Mask)."
    ) + fx_find('a hydrating facial', 'hydrating-facial'),
    [('Which facial is best for hydration?', 'Look for a facial that spends most of its time on a hydrating serum and a sealing mask, rather than on extractions or strong peels. Hyaluronic acid and glycerin are common ingredients to look for.'),
     ('How often should I have a hydrating facial?', 'Every four to six weeks suits most people, because that is roughly how long the skin surface takes to renew. Your therapist may suggest a different rhythm for your skin.'),
     ('Is a hydrating facial good for oily skin?', 'Yes. Oily skin can still be short of water. Ask for light, water-based serums and a non-greasy finish.'),
     ('Who should wait before having one?', 'Anyone with broken, sunburnt or infected skin, a recent procedure, or a known allergy to an ingredient. Speak to your doctor or therapist first.'),
     ('How long does the result last?', 'Skin usually looks and feels its freshest for the first few days. Daily moisturiser and sunscreen help the feeling last longer.')],
    ['facialsg', 'brightening', 'antiaging', 'whymask'], updated=FACIAL_DATE))

# --- Brightening facial (upgraded 22 Dec 2026). Google SG 30/mo, MY 70/mo.
PAGES.append(rich_page(
    'brightening-facial', 'skin-concerns/brightening-facial/',
    'Brightening Facial Singapore: What It Does | ESTHEMAX',
    'What a brightening facial is, what it can and cannot do, how soon skin looks brighter, and the Hydrojelly Masks Singapore spas use for glow.',
    'Brightening facial in Singapore',
    'A brightening facial helps dull skin look fresher and more even. It pairs gentle exfoliation with ingredients chosen for radiance, then a hydrating mask, because smooth, hydrated skin reflects light better. It does not change your natural skin colour, and daily sunscreen is what keeps the glow.',
    '#E5D2B9', 'Facials by skin goal · Singapore',
    fx_face('19-illuminating-orange.jpg', 'Client wearing an Illuminating Orange Hydrojelly Mask during a brightening facial', 'Golden Hour', 'The six-o\'clock light, at any time of day'),
    'assets/covers/brightening-facial.jpg', 'Illuminating Orange Hydrojelly Mask on a client during a brightening facial', 'Brightening facial',
    fx_take([
        'Brightening means more radiant and more even-looking, not a lighter skin colour.',
        'Exfoliation gives the quickest visible change. Hydration makes it look good.',
        'Most people see a fresher look straight after the facial.',
        'Without daily sunscreen, dullness and uneven tone come back faster.',
    ]) + sec('What is a brightening facial?', '<p>A <strong>brightening facial</strong> is a professional facial for dull or uneven-looking skin. The therapist smooths away the layer of dry surface cells, applies a serum chosen for radiance and seals it with a mask. Skin looks brighter because light bounces off a smoother, better-hydrated surface.</p>'
        '<p>It is a cosmetic service. Dark patches such as melasma, or a spot that changes in size or shape, should be seen by a doctor.</p>'
    ) + sec('What makes skin look dull?', fx_table(
        ['What you see', 'Common reason', 'What the facial does about it'],
        [['Grey, flat look', 'Dry surface cells and lack of water', 'Gentle exfoliation, then hydrating serum and mask'],
         ['Uneven-looking tone', 'Sun exposure over the years', 'A tone-evening serum, plus SPF at the end'],
         ['Tired look', 'Late nights, travel, long workdays', 'Massage and a cool mask for a rested appearance'],
         ['Rough texture', 'Build-up of sunscreen, make-up and oil', 'A proper double cleanse before anything else']])
        + '<p class="fx-note">Singapore\'s UV is strong all year. Check the ' + ext(NEA_UV, 'NEA UV index') + ' before you plan a day outdoors.</p>'
    ) + sec('How a brightening facial is done', fx_steps([
        ('Double cleanse', 'Removes sunscreen and make-up so the next steps work evenly.'),
        ('Exfoliate', item('lemon-soft-peeling-gel', 'Lemon Soft Peeling Gel') + ' or ' + item('enzyme-powder', 'Enzyme Powder') + ' smooths the surface.'),
        ('Apply serum', 'A radiance or hydrating serum, chosen after looking at the skin.'),
        ('Mask', 'A brightening Hydrojelly Mask for 15 to 20 minutes.'),
        ('Protect', item('sun-spf50', 'SPF 50+') + '. Freshly exfoliated skin needs it.'),
    ])) + sec('Four Hydrojelly Masks for glow', fx_masks([
        ('Brightening Complex', 'For a brighter, more even-looking complexion'), ('Illuminating Orange', 'A radiance boost with orange flecks'),
        ('Glutathione', 'For a clear, bright look'), ('Radiance Biotin', 'For a healthy-looking glow'),
    ])) + sec('How to make skin look brighter quickly', '<p>If you have an event, book the facial three to five days ahead rather than the day before. Use a broad-spectrum sunscreen of SPF 30 or higher every morning (' + ext(AAD_SUNSCREEN, 'AAD: how to apply sunscreen') + '), moisturise twice a day, and leave harsh scrubs alone. For stubborn uneven tone, read about our <a href="skin-concerns/uneven-skin-tone-facial/">facial for an even-looking skin tone</a>.</p>'
    ) + fx_owner('brightening-facial', 'Spa and clinic owners: sell the light, not the lightening', [
        '"Golden Hour" tells a client how they will look in photos. It also keeps you on safe ground: brightening and radiance are cosmetic claims, while promises to whiten skin or remove pigmentation are not.',
        'Claims for cosmetics here follow the ' + ext(ASEAN_CLAIMS, 'ASEAN Cosmetic Claims Guideline') + '. We can suggest menu wording along with the formulas.'],
        'Golden Hour', 'A smoothing, light-catching facial to book three days before the photos.', ['Lemon Soft Peeling Gel', 'Hyaluronic Acid 100 serum', 'Illuminating Orange Hydrojelly Mask', 'Suggested slot: 60 minutes'],
        "Hi ESTHEMAX, I'd like trade pricing for a brightening facial (peel, serum and Hydrojelly Mask)."
    ) + fx_find('a brightening facial', 'brightening-facial'),
    [('Which facial is best for brightening?', 'One that combines gentle exfoliation, a serum chosen for your skin, a hydrating mask and sunscreen. If your dullness comes from dryness, a hydrating facial can brighten the look of skin just as well.'),
     ('Is a brightening facial the same as a whitening facial?', 'No. A brightening facial helps skin look more radiant and even. It does not change your natural skin colour.'),
     ('How soon will I see a difference?', 'Most people notice a fresher look straight after the facial. An even-looking tone takes regular facials and daily sunscreen.'),
     ('Can sensitive skin have a brightening facial?', 'Often yes, with a very mild exfoliant or none at all. Tell your therapist about reactions, prescription creams and recent treatments.'),
     ('How much does a brightening facial cost in Singapore?', 'It depends on the length, products and location. See our facial treatment guide for published Singapore price examples, and ask the spa for its full price rather than the trial price.')],
    ['facialsg', 'tone', 'hydrating', 'glass'], updated=FACIAL_DATE))

# --- Acne facial (upgraded 22 Dec 2026). No volume returned; SERP: map pack, Quora, Her World, Daily Vanity.
PAGES.append(rich_page(
    'acne-facial', 'skin-concerns/acne-prone-skin-facial/',
    'Acne Facial Singapore: For Oily, Acne-Prone Skin | ESTHEMAX',
    'What an acne facial includes, which type suits acne-prone skin, when to see a doctor instead, and the Hydrojelly Masks Singapore spas use.',
    'Acne facial in Singapore for oily, acne-prone skin',
    'An acne facial is a deep-cleansing facial for oily, congested or acne-prone skin. It includes a thorough cleanse, mild exfoliation, careful extractions where suitable, and a purifying mask. It helps skin look clearer and feel fresher, but it is not a medical treatment. Painful, deep or persistent acne needs a doctor.',
    '#6B6B6B', 'Facials by skin goal · Singapore',
    fx_face('10-activated-charcoal.jpg', 'Client wearing a black Purifying Activated Charcoal Hydrojelly Mask during an acne facial', 'The Humidity Reset', 'For skin that has had enough of 80 per cent humidity'),
    'assets/covers/acne-facial.jpg', 'Purifying Activated Charcoal Hydrojelly Mask on a client during a facial for acne-prone skin', 'Acne facial',
    fx_take([
        'Best for blackheads, whiteheads, shine and congested-looking skin.',
        'Gentle beats aggressive. Scrubbing and squeezing make skin look worse.',
        'Extractions are optional and should be done by a trained therapist.',
        'Deep, painful or scarring acne is a reason to see a doctor first.',
    ]) + sec('What is an acne facial?', '<p>An <strong>acne facial</strong> is a professional facial adapted for acne-prone skin. It focuses on lifting oil, sweat and dead cells from the surface and finishing with a mask that leaves skin feeling clean and calm. In Singapore\'s humidity, sweat and sunscreen mix with oil all day, so pores can look congested even on people who cleanse well.</p>'
        '<p>What it cannot do is cure acne. Acne is a medical condition, and a facial supports the look and comfort of the skin around that care.</p>'
        '<p>A useful test: put the menu beside the dermatologists\' home advice. The academy says to be gentle, use fingertips and leave spots alone. For example, a facial with a mild enzyme step and a peel-off mask fits that advice. One built on gritty scrubs and hard squeezing does not (' + ext(AAD_ACNE, 'AAD: acne skin care tips') + ').</p>'
    ) + sec('Which type of facial is best for acne-prone skin?', fx_table(
        ['Your skin', 'Facial to ask for', 'Go easy on'],
        [['Blackheads and shine', 'Deep-cleansing facial with enzyme exfoliation and a charcoal mask', 'Heavy massage creams'],
         ['Whiteheads and small bumps', 'Gentle exfoliation, light extractions, a clarifying mask', 'Several strong acids in one visit'],
         ['Red, easily upset skin', 'A <a href="skin-concerns/sensitive-skin-facial/">calming facial</a> without extractions', 'Steam, scrubs and fragrance'],
         ['Painful, deep or scarring acne', 'See a doctor first, then ask when a facial is suitable', 'Extractions of any kind']])
    ) + sec('What happens during an acne facial', fx_steps([
        ('Look and ask', 'The therapist checks the skin and asks about medication. Prescription acne products can make skin fragile.'),
        ('Deep cleanse', 'A double cleanse removes sunscreen, sweat and oil.'),
        ('Exfoliate', item('enzyme-powder', 'Enzyme Powder') + ' loosens dead surface cells without rough scrubbing.'),
        ('Extract, if suitable', 'Only softened blackheads and whiteheads, never deep or sore spots.'),
        ('Mask', 'A purifying Hydrojelly Mask cools the skin and lifts off without rubbing.'),
        ('Finish light', 'A non-greasy moisturiser and sunscreen.'),
    ])) + sec('Four Hydrojelly Masks for acne-prone skin', '<p>Because a Hydrojelly Mask peels away in one piece, there is no wiping or scrubbing on skin that has just been worked on.</p>' + fx_masks([
        ('Purifying Activated Charcoal', 'For oily, congested-looking skin'), ('Green Tea Tree', 'Clarifying, with a fresh, calm feel'),
        ('AHA BHA', 'Smooths the look of rough texture'), ('Pure Himalayan White Tea', 'A lighter choice for easily upset skin'),
    ])) + sec('What to do at home between facials', '<p>The American Academy of Dermatology advises washing gently up to twice a day and after sweating, using your fingertips, and keeping your hands off your face. It also recommends a broad-spectrum sunscreen of SPF 30 or higher (' + ext(AAD_ACNE, 'AAD: acne skin care tips') + '). Look for "non-comedogenic" on the label. For the day after your visit, see <a href="guides/what-to-do-after-a-facial/">what to do after a facial</a>.</p>'
    ) + fx_owner('acne-facial', 'Spa and clinic owners: own the humidity problem', [
        'Clients with oily skin come back when a facial is thorough but does not hurt. Name it after the weather they walked in from, and let a jet-black mask do the talking on camera.',
        'Keep the menu wording to "for acne-prone skin" and "helps skin look clearer". Claims to treat or cure acne are medical claims.'],
        'The Humidity Reset', 'A deep-clean, no-drama facial for oily and acne-prone skin.', ['Double cleanse and Enzyme Powder', 'Light extractions where suitable', 'Purifying Activated Charcoal Hydrojelly Mask', 'Suggested slot: 75 minutes'],
        "Hi ESTHEMAX, I'd like trade pricing for a facial for acne-prone skin (Enzyme Powder and charcoal Hydrojelly Mask)."
    ) + fx_find('an acne facial', 'acne-facial'),
    [('What type of facial is best for acne?', 'A deep-cleansing facial with mild exfoliation and a purifying mask suits most acne-prone skin. Skip strong peels and heavy extractions if your skin is sore, and see a doctor for deep or painful acne.'),
     ('Can a facial make acne worse?', 'It can if the skin is over-scrubbed or inflamed spots are squeezed. A few small spots can also appear in the days after extractions. If skin is sore, hot or getting worse, see a doctor.'),
     ('How often should I have an acne facial?', 'Every four to six weeks is a common rhythm. If you are under a doctor\'s care for acne, ask them first.'),
     ('Can I have a facial while using prescription acne medicine?', 'Check with your doctor. Some prescription products make skin more delicate, and a facial may need to wait or skip exfoliation and extractions.'),
     ('Do extractions hurt?', 'You may feel pressure and brief discomfort. Tell the therapist to stop if it is painful. A facial without extractions is fine.')],
    ['facialsg', 'sensitive', 'hydrating', 'aftercare'], updated=FACIAL_DATE))

# --- Anti-aging facial (new, 22 Dec 2026). No volume returned; SERP: clinics, Women's Weekly, facial chains.
PAGES.append(rich_page(
    'anti-aging-facial', 'skin-concerns/anti-aging-facial/',
    'Anti-Aging Facial Singapore: What Really Helps | ESTHEMAX',
    'What an anti-aging facial does, which ingredients to ask for, how it differs from clinic treatments, and the Hydrojelly Masks Singapore spas use.',
    'Anti-aging facial in Singapore',
    'An anti-aging facial helps mature or tired skin look smoother, firmer and better rested. It combines exfoliation, massage, a peptide or hydrating serum and a rich mask. The effect is on how skin looks and feels: fine lines caused by dryness look softer. It cannot stop ageing, and daily sunscreen matters more than any facial.',
    '#7D8184', 'Facials by skin goal · Singapore',
    fx_face('05-resilience-caviar.jpg', 'Client wearing a silver-grey Resilience Caviar Hydrojelly Mask during an anti-aging facial', 'The Long Game', 'Fewer promises, better habits, a very good mask'),
    'assets/covers/anti-aging-facial.jpg', 'Silver-grey Resilience Caviar Hydrojelly Mask on a client during an anti-aging facial', 'Anti-aging facial',
    fx_take([
        'Expect smoother, plumper, better-rested-looking skin, not a changed face shape.',
        'Hydration softens the look of fine dry lines the same day.',
        'Peptides, bakuchiol and hyaluronic acid are common ingredients to ask for.',
        'Sunscreen every day does more than any monthly facial.',
    ]) + sec('What is an anti-aging facial?', '<p>An <strong>anti-aging facial</strong> (also spelled anti-ageing facial) is a professional facial for skin that looks lined, dull or less firm than it used to. The therapist smooths the surface, massages the face, applies a serum and finishes with a nourishing mask.</p>'
        '<p>Much of early skin ageing comes from habits rather than birthdays. The American Academy of Dermatology puts daily sun protection first, followed by moisturising and not scrubbing the skin (' + ext(AAD_AGING, 'AAD: reduce premature skin aging') + '). Judge a facial by whether it supports those habits. For example, a facial that hydrates and ends with sunscreen works with them, while harsh scrubbing works against them.</p>'
    ) + sec('Which anti-aging facial is right for you?', fx_table(
        ['What you notice', 'What to ask for', 'A mask to match'],
        [['Fine, dry lines', 'Hydrating serum layers and a sealing mask', mask('Silk Cocoon Peptide')],
         ['Skin looks less firm', 'Upward massage and a firming-look mask (see our <a href="skin-concerns/lifting-facial/">lifting facial guide</a>)', mask('Resilience Caviar')],
         ['Rough or uneven texture', 'Gentle exfoliation and a retinol-alternative mask', mask('Retinol Alternative')],
         ['Tired, stressed look', 'Longer massage and a rich mask', mask('Youthful Elixir') + ' or ' + mask('NAD+ Longevity')],
         ['Deep folds or sagging', 'A cosmetic facial will not change these. Speak to a doctor about options', 'A comfort mask, once your doctor agrees']])
    ) + sec('How an anti-aging facial is done', fx_steps([
        ('Cleanse', 'A mild cleanser that does not strip the skin.'),
        ('Smooth', item('enzyme-powder', 'Enzyme Powder') + ' lifts the dull top layer.'),
        ('Massage', 'Slow upward strokes with ' + item('collagen-massage-cream', 'Collagen Massage Cream') + '.'),
        ('Serum', item('nano-egf-serum', 'Nano EGF Serum') + ' or ' + item('hyaluronic-acid-100', 'Hyaluronic Acid 100') + '.'),
        ('Mask', 'A Hydrojelly Mask over the serum, 15 to 20 minutes.'),
        ('Finish', item('24k-gold-flex-cream', '24K Gold Flex Cream') + ' and ' + item('sun-spf50', 'SPF 50+') + '.'),
    ])) + sec('Four Hydrojelly Masks for mature skin', fx_masks([
        ('Resilience Caviar', 'For a firmer, smoother look'), ('Retinol Alternative', 'With bakuchiol, niacinamide and silk peptides'),
        ('Silk Cocoon Peptide', 'Silky comfort for fine, dry lines'), ('NAD+ Longevity', 'For stressed, tired-looking skin'),
    ])) + sec('Facial or clinic treatment?', '<p>A facial works on the surface. Lasers, injectables and medical devices are a different category, done by or under a doctor. Many people do both: the clinic for structural concerns, regular facials for texture, glow and relaxation. If you have had a clinic procedure, ask when a facial is suitable. Our guide to <a href="guides/post-laser-skin-comfort/">skin comfort after laser</a> explains how clinics time a soothing mask.</p>'
    ) + fx_owner('anti-aging-facial', 'Spa and clinic owners: sell the long game', [
        'Clients over 40 have heard every promise. An honest name and a clear routine earn more trust than "10 years younger", which you would also have to prove.',
        'The Singapore Code of Advertising Practice expects claims to be truthful and backed by evidence, and cosmetics may only make cosmetic claims (' + ext(ASEAN_CLAIMS, 'ASEAN Cosmetic Claims Guideline') + ').'],
        'The Long Game', 'A slow, sculpting facial for skin with stories. Best booked monthly.', ['Collagen Massage Cream, 20-minute upward massage', 'Nano EGF Serum', 'Resilience Caviar Hydrojelly Mask', 'Suggested slot: 90 minutes'],
        "Hi ESTHEMAX, I'd like trade pricing for an anti-aging facial (serum, massage cream and Hydrojelly Mask)."
    ) + fx_find('an anti-aging facial', 'anti-aging-facial'),
    [('What is the best facial for anti-aging?', 'The best one matches what you see in the mirror: hydration for fine dry lines, upward massage for a firmer look, gentle exfoliation for rough texture. A good therapist will look at your skin before suggesting one.'),
     ('Do anti-aging facials really work?', 'They help skin look smoother, plumper and fresher, and the look of dry lines often softens the same day. The effect is cosmetic and temporary, so regular care and sunscreen matter.'),
     ('At what age should I start?', 'There is no set age. Many people start in their late 20s or 30s, when skin first looks dull or dry. Daily sunscreen is worth starting at any age.'),
     ('How often should I have an anti-aging facial?', 'Every four to six weeks suits most people. More frequent visits are not always better, especially if each one includes exfoliation.'),
     ('Is bakuchiol the same as retinol?', 'No. Bakuchiol is a plant-derived ingredient often used as an alternative to retinol in cosmetics. ESTHEMAX uses it in the Retinol Alternative Hydrojelly Mask.')],
    ['facialsg', 'lifting', 'hydrating', 'pdrn'], date=FACIAL_DATE))

# --- Lifting facial (new, 22 Dec 2026). Google SG 70/mo, MY 70/mo. SERP: AI Overview, clinics, facial chains.
PAGES.append(rich_page(
    'lifting-facial', 'skin-concerns/lifting-facial/',
    'Lifting Facial Singapore: Does It Work? | ESTHEMAX',
    'What a lifting facial does, what it cannot do, how long the look lasts, and the massage and Hydrojelly Mask steps Singapore spas use.',
    'Lifting facial in Singapore',
    'A lifting facial uses upward massage, a firming-look serum and a mask that sets snugly on the face, so skin looks firmer and features look fresher. It works on the surface and the result is temporary. It does not move or tighten deeper tissue the way a medical procedure aims to.',
    '#EB2022', 'Facials by skin goal · Singapore',
    fx_face('20-vampire-plla-infusion.jpg', 'Client wearing a red Vampire PLLA Infusion Hydrojelly Mask during a lifting facial', 'Up, Please', 'Every stroke, every spatula sweep, in one direction'),
    'assets/covers/lifting-facial.jpg', 'Red Vampire PLLA Infusion Hydrojelly Mask on a client during a lifting facial', 'Lifting facial',
    fx_take([
        'A lifting facial gives a firmer, fresher look without needles or downtime.',
        'Direction matters: massage and mask both go upward and outward.',
        'The look is temporary, so people often book before an event.',
        'For sagging that bothers you, a doctor can explain medical options.',
    ]) + sec('What is a lifting facial?', '<p>A <strong>lifting facial</strong> is a non-surgical facial designed to make the face look firmer and more awake. Some spas do it entirely by hand. Others add a device, such as microcurrent. Either way the core is the same: clean skin, upward massage, serum, and a mask that hugs the contours.</p>'
    ) + sec('Does a lifting facial work?', '<p>Yes, for appearance. Massage can ease a puffy, tense look, and a hydrating mask makes skin look plumper and smoother. You will usually see it as soon as the mask comes off. It fades over the following days, because nothing beneath the surface has been changed.</p>' + fx_table(
        ['', 'Lifting facial', 'Medical lifting procedures'],
        [['Where', 'Spa, salon or facial centre', 'Clinic, by or under a doctor'],
         ['How it works', 'Massage, serum and mask on the skin surface', 'Energy devices, threads or injectables that act below the surface'],
         ['What you notice', 'A fresher, firmer look straight away', 'Results and recovery vary, and carry medical risks to discuss with the doctor'],
         ['How long', 'Temporary, so it is repeated', 'Ask the doctor for the evidence on each option']])
    ) + sec('How therapists give a lifting facial', fx_steps([
        ('Cleanse and smooth', 'Clean, lightly exfoliated skin gives the hands an even surface.'),
        ('Massage upward', item('collagen-massage-cream', 'Collagen Massage Cream') + ' with slow strokes from jaw to ear and brow to hairline.'),
        ('Serum', item('nano-egf-serum', 'Nano EGF Serum') + ' or ' + item('hyaluronic-acid-100', 'Hyaluronic Acid 100') + ' over face and neck.'),
        ('Mask, going up', 'Spread the Hydrojelly Mask upward with a spatula. It starts to set in five to six minutes.'),
        ('Rest', 'Leave it for at least 15 minutes while it firms into one flexible piece.'),
        ('Peel and finish', 'Lift from the jaw, then apply ' + item('24k-gold-flex-cream', '24K Gold Flex Cream') + ' and SPF.'),
    ]) + '<p>New to the method? Our <a href="guides/how-to-use-hydrojelly-mask/">Hydrojelly Mask how-to</a> covers the mixing ratio and timing.</p>'
    ) + sec('Four Hydrojelly Masks for a firmer look', fx_masks([
        ('Vampire PLLA Infusion', 'Plump-looking skin and an unforgettable red'), ('Resilience Caviar', 'For a firm, smooth look'),
        ('Skin Warrior Ageless', 'For skin that looks less springy than before'), ('Youthful Elixir', 'Pearly gold, for a luxury finish'),
    ]) + '<p class="fx-note">Vampire PLLA Infusion is a mask that stays on the skin surface. It is not blood, and it is not the PLLA injectable used by doctors.</p>'
    ) + sec('How to make the look last', '<p>Sleep, water and sunscreen all show on the face. The American Academy of Dermatology recommends daily sun protection and moisturiser to slow early skin ageing (' + ext(AAD_AGING, 'AAD: reduce premature skin aging') + '). Cleveland Clinic suggests a facial about every four to six weeks (' + ext(CC_FACIAL, 'Cleveland Clinic: what is a facial') + ').</p>'
    ) + fx_owner('lifting-facial', 'Spa and clinic owners: give them something to film', [
        'A lifting facial sells on the reveal. The mask sets into one piece, so the peel is a real before-and-after moment that clients enjoy recording.',
        'Say "firmer-looking" and "lifted look". Avoid "face lift without surgery" and any promise about sagging or tissue.'],
        'Up, Please', 'A sculpting facial where everything travels in one direction.', ['Collagen Massage Cream, upward massage', 'Nano EGF Serum on face and neck', 'Vampire PLLA Infusion Hydrojelly Mask', 'Suggested slot: 75 minutes'],
        "Hi ESTHEMAX, I'd like trade pricing for a lifting facial (massage cream, serum and Hydrojelly Mask)."
    ) + fx_find('a lifting facial', 'lifting-facial'),
    [('What is a face lifting facial?', 'It is a non-surgical facial that uses upward massage, serum and a close-fitting mask to make skin look firmer and fresher. Some spas add a device such as microcurrent.'),
     ('Does a lifting facial really work?', 'It works for appearance. Skin can look firmer and less puffy straight afterwards. The effect is temporary and does not replace a medical procedure.'),
     ('How long does a lifting facial last?', 'Usually a few days, though it varies from person to person. Regular facials, sunscreen and moisturiser help skin keep looking its best.'),
     ('When should I book one before an event?', 'One to three days before works well for a massage-and-mask facial. Leave longer if it includes strong exfoliation or extractions, or if it is your first visit.'),
     ('Is a lifting facial painful?', 'It should not be. Massage may feel firm, and the mask feels cool and snug. Tell your therapist if the pressure is too much.')],
    ['antiaging', 'facialsg', 'hydrating', 'howto'], date=FACIAL_DATE))

# --- Facial treatment Singapore (new hub guide, 22 Dec 2026). Google SG 480/mo ("facial treatment" 590, "facial singapore" 2,400).
# SERP: map pack plus list guides. Different job from /find-an-esthemax-facial/, which is the partner finder.
def face_tile(path, img, label, alt):
    return f'<a href="{path}"><img src="assets/faces/{img}" alt="{alt}" width="900" height="1124" fetchpriority="high"><span>{label}</span></a>'


PAGES.append(rich_page(
    'facial-treatment-singapore', 'guides/facial-treatment-singapore/',
    'Facial Treatment Singapore: Types and Prices | ESTHEMAX',
    'A plain guide to facial treatments in Singapore: which type suits your skin, what they cost, what happens in the room and what to ask first.',
    'Facial treatment in Singapore: which one suits your skin?',
    'The right facial treatment depends on what your skin needs today: hydrating for tight skin, deep-cleansing for oily or acne-prone skin, brightening for dullness, and anti-aging or lifting for a firmer look. In Singapore, a 60 to 90 minute facial at a well-known spa is often listed at S$250 to S$500 (about RM800 to RM1,600), with lower first-trial prices.',
    '#DFB5CD', 'Facial guide · Singapore',
    '<div class="fx-art wide plain"><div class="fx-mosaic">'
    + face_tile('skin-concerns/hydrating-facial/', '17-hyaluronic-acid.jpg', 'Hydrating', 'Pale blue Hyaluronic Acid Hydrojelly Mask')
    + face_tile('skin-concerns/acne-prone-skin-facial/', '10-activated-charcoal.jpg', 'Acne-prone', 'Black Purifying Activated Charcoal Hydrojelly Mask')
    + face_tile('skin-concerns/brightening-facial/', '19-illuminating-orange.jpg', 'Brightening', 'Illuminating Orange Hydrojelly Mask')
    + face_tile('skin-concerns/anti-aging-facial/', '05-resilience-caviar.jpg', 'Anti-aging', 'Silver-grey Resilience Caviar Hydrojelly Mask')
    + face_tile('skin-concerns/lifting-facial/', '20-vampire-plla-infusion.jpg', 'Lifting', 'Red Vampire PLLA Infusion Hydrojelly Mask')
    + face_tile('skin-concerns/sensitive-skin-facial/', '04-himalayan-white-tea.jpg', 'Sensitive', 'Coral Pure Himalayan White Tea Hydrojelly Mask')
    + '</div></div>',
    'assets/covers/facial-treatment-singapore.jpg', 'Six faces, each wearing a different coloured Hydrojelly Mask for a different facial', 'Facial treatment in Singapore',
    fx_take([
        'Choose by what your skin needs this month, not by the most expensive name on the menu.',
        'A good facial starts with questions about your skin and medication.',
        'Compare full prices, not only first-trial offers.',
        'Every four to six weeks is a common rhythm.',
    ]) + sec('What is a facial treatment?', '<p>A <strong>facial treatment</strong> is a professional skin-care session that usually includes cleansing, exfoliation, a serum, massage and a mask. Cleveland Clinic calls it "a noninvasive skin treatment that includes cleansing, moisturizing, exfoliating and other elements" (' + ext(CC_FACIAL, 'Cleveland Clinic: what is a facial') + '). Lasers, injections and needling are clinic procedures, although some menus list them next to facials.</p>'
    ) + sec('Which type of facial is best for my skin?', fx_table(
        ['If your skin is', 'Choose', 'What makes it different', 'How it should feel after'],
        [['Tight, dry or dehydrated', '<a href="skin-concerns/hydrating-facial/">Hydrating facial</a>', 'Serum layers sealed under a cool mask', 'Plump and comfortable'],
         ['Oily or acne-prone', '<a href="skin-concerns/acne-prone-skin-facial/">Acne facial</a>', 'Deep cleanse, mild exfoliation, optional extractions', 'Clean, not stripped'],
         ['Dull or uneven-looking', '<a href="skin-concerns/brightening-facial/">Brightening facial</a>', 'Exfoliation plus a radiance serum', 'Smooth and bright-looking'],
         ['Lined or tired-looking', '<a href="skin-concerns/anti-aging-facial/">Anti-aging facial</a>', 'Massage, peptide serum, rich mask', 'Smooth and rested'],
         ['Less firm-looking', '<a href="skin-concerns/lifting-facial/">Lifting facial</a>', 'Upward massage and a close-fitting mask', 'Firmer-looking, less puffy'],
         ['Easily upset', '<a href="skin-concerns/sensitive-skin-facial/">Facial for sensitive skin</a>', 'Fewer steps, no harsh exfoliation', 'Calm and cool']])
        + '<p class="fx-note">Curious about trends? Read our guides to the <a href="guides/korean-facial-singapore/">Korean facial</a>, <a href="guides/glass-skin-facial-singapore/">glass skin facial</a>, <a href="guides/mts-skin-booster/">MTS skin booster</a> and <a href="guides/electroporation-skin-booster/">electroporation skin booster</a>.</p>'
    ) + sec('How much does a facial treatment cost in Singapore?', '<p>Prices vary with time, brand and address. Two published lists give a feel for the well-known end of the market. ELLE Singapore\'s April 2026 selection ran from S$150.42 (about RM483) for a trial to S$480 (about RM1,541), for sessions of 60 to 90 minutes (' + ext(ELLE_FACIALS, 'ELLE Singapore') + '). Her World\'s April 2026 list included 90-minute spa facials at S$252 (about RM809) and S$531 (about RM1,705), alongside trial offers under S$100 (about RM321) (' + ext(HERWORLD_FACIALS, 'Her World') + '). Neighbourhood salons may charge less.</p>'
        '<p><strong>A fairer way to compare: price per minute.</strong> We divided each usual price on the ELLE list by its session length. The results ran from about S$3 to just over S$6 a minute (roughly RM9 to RM20). For example, a S$265 facial of 90 minutes costs less per minute than a S$320 facial of 60 minutes. Do the same sum with any menu you are considering.</p>'
        '<p>Ask for the usual price before you accept a trial, and whether you will be expected to buy a package. These are other businesses\' published prices from that date, so check before you book. Ringgit figures use the 18 December 2026 rate of S$1 to RM3.21.</p>'
    ) + sec('What happens during a facial', fx_steps([
        ('Consultation', 'Skin check, allergies, medication and recent treatments.'),
        ('Cleanse', 'Often twice, to remove sunscreen and make-up.'),
        ('Exfoliate', 'An enzyme or mild peel, matched to your skin.'),
        ('Serum and massage', 'Chosen for your skin goal.'),
        ('Mask', 'About 15 to 20 minutes. Many Singapore spas use a Hydrojelly Mask here.'),
        ('Protect', 'Moisturiser and sunscreen before you leave.'),
    ])) + sec('Six questions to ask before you book', ul([
        'What will you use on my skin, and can I see the ingredient list?',
        'Who gives the facial, and how were they trained?',
        'Are extractions included, and can I skip them?',
        'What is the full price without the trial offer?',
        'Is any part of this a clinic procedure? If it is, a doctor should be involved.',
        'What should I avoid afterwards? (Here is our <a href="guides/what-to-do-after-a-facial/">aftercare guide</a>.)',
    ])) + sec('The step clients remember: the mask', '<p>A <strong>Hydrojelly Mask</strong> is a powder mask that is mixed with water, spread on thickly and lifted off in one flexible piece. ESTHEMAX makes 37 formulas, so a spa can match the mask to each facial. Four that cover most menus:</p>' + fx_masks([
        ('Hyaluronic Acid', 'For hydrating facials'), ('Purifying Activated Charcoal', 'For oily, acne-prone skin'),
        ('Brightening Complex', 'For dull, uneven-looking skin'), ('Resilience Caviar', 'For anti-aging and lifting facials'),
    ])) + fx_owner('facial-treatment-singapore', 'Spa and clinic owners: one base facial, six menu items', [
        'You do not need six separate protocols. Keep the same cleanse, exfoliation and massage, then change the serum and the mask. Your team learns one routine and your client sees a full menu.',
        'ESTHEMAX Singapore is the official distributor for Singapore and Malaysia, with samples and <a href="training/">training on request</a>.'],
        'Choose Your Colour', 'One 60-minute facial. Six masks. The client picks by skin goal.', ['Blue for hydration', 'Black for oily skin', 'Orange flecks for glow', 'Silver for a smoother look', 'Red for a firmer look', 'Coral for easily upset skin'],
        "Hi ESTHEMAX, I'd like trade pricing to build a facial menu with Hydrojelly Masks.", 'blog'
    ) + fx_find('a facial treatment', 'facial-treatment-singapore'),
    [('Which facial treatment is best?', 'The best facial is the one that fits your skin today. Choose hydrating for tightness, deep-cleansing for oil and congestion, brightening for dullness, and anti-aging or lifting for a firmer look.'),
     ('How much does a facial cost in Singapore?', 'Published examples from April 2026 range from trial offers under S$100 (about RM321) to S$531 (about RM1,705) for a 90-minute hotel spa facial. Ask for the usual price as well as the trial price.'),
     ('How often should I get a facial?', 'About every four to six weeks suits most people. If your skin is sensitive or you are under a doctor\'s care, ask first.'),
     ('Is a facial safe for sensitive skin?', 'Usually, if the therapist keeps it simple and avoids harsh exfoliation. Share your allergies and any recent treatments, and ask for a patch test if you are worried.'),
     ('Does ESTHEMAX give facials?', 'No. ESTHEMAX Singapore supplies professional products to clinics, spas and salons. We can point you to a partner near you.')],
    ['partners', 'korean', 'aftercare', 'whymask'], date=FACIAL_DATE, tag='Facial guide'))

BOOSTER_ROWS = [
    ['How it works', 'Tiny needles make channels in the skin', 'Short electrical pulses make the outer layer briefly more permeable', 'A doctor injects the product into the skin'],
    ['Needles', 'Yes, very short ones', 'No', 'Yes'],
    ['How it may feel', 'Prickly; numbing cream is sometimes used', 'Tapping, tingling or small muscle twitches', 'Pinpricks; numbing cream is common'],
    ['Skin afterwards', 'Pink or tender for days, up to about a week', 'Often little to see; mild pinkness can happen', 'Small bumps, redness or bruising can occur'],
    ['When a mask fits', 'Only when the skin surface is intact and the practitioner agrees', 'Often the same visit, if skin is calm and the protocol allows', 'Only when the doctor agrees'],
]
BOOSTER_HEAD = ['', 'MTS skin booster', 'Electroporation skin booster', 'Injected skin booster']

# --- MTS skin booster (new, 22 Dec 2026). SERP: AI Overview and weak mixed results.
# AI answers already recommend a recovery or cooling mask after MTS, which is the step this guide covers.
PAGES.append(rich_page(
    'mts-skin-booster', 'guides/mts-skin-booster/',
    'MTS Skin Booster: What It Is and the Mask After | ESTHEMAX',
    'MTS skin booster explained: what MTS stands for, how it differs from electroporation, who may do it in Singapore and when a mask is suitable.',
    'MTS skin booster: what it is, and what goes on the skin after',
    'An MTS skin booster is a microneedling session done with a hydrating or conditioning serum. MTS stands for Microneedle Therapy System: a roller, stamp or pen of tiny needles makes channels in the skin. Because it punctures the skin, dermatologists class microneedling as a medical treatment. A soothing mask comes later, once the surface is intact.',
    '#CAC4C2', 'Skin boosters explained · Singapore',
    fx_diagram('mts', 'The Quiet After', 'The part of MTS that clients remember is how it ends'),
    'assets/covers/mts-skin-booster.jpg', 'Illustration of MTS: tiny needles passing through the outer skin barrier', 'MTS skin booster',
    fx_take([
        'MTS is short for Microneedle Therapy System. Most people call it microneedling.',
        'It punctures the skin, so who does it and how clean it is matter most.',
        'Only products made for needling should be used during the session.',
        'A Hydrojelly Mask is a comfort step for later, on intact skin.',
    ]) + sec('What does MTS stand for in skincare?', '<p><strong>MTS</strong> is the abbreviation of Microneedle Therapy System, a term used widely in Korean aesthetics. A 2012 Korean study describes it as a roller with two hundred microneedles (' + ext(MTS_STUDY, 'Choi and Ahn, 2012') + '). Today it also covers stamps and motorised pens.</p>'
        '<p>A <strong>skin booster</strong> is a loose marketing name for a treatment meant to leave skin looking hydrated and smooth. It can mean an injection, or a serum used with MTS or electroporation. Always ask which one is being offered.</p>'
    ) + sec('MTS, electroporation or injections: what is the difference?', fx_table(BOOSTER_HEAD, BOOSTER_ROWS)
        + '<p class="fx-note">Read the needle-free version in our <a href="guides/electroporation-skin-booster/">electroporation skin booster guide</a>.</p>'
    ) + sec('Is MTS a medical treatment in Singapore?', '<p>The American Academy of Dermatology says: "Microneedling is a medical treatment that uses tiny needles to puncture the skin" (' + ext(AAD_MICRONEEDLING, 'AAD: microneedling') + '). It recommends seeing a doctor for it.</p>'
        '<p>In Singapore, the Ministry of Health regulates clinical aesthetic procedures, and unauthorised providers can face penalties (' + ext(MOH_AESTHETIC, 'MOH: unlicensed aesthetic treatments') + '). If you own a salon, check MOH\'s current position on needling before you add it to a menu. If you are a client, ask who will hold the device and whether a doctor is involved.</p>'
    ) + sec('What happens before, during and after MTS', fx_steps([
        ('Consultation', 'The practitioner checks for active breakouts, infection, scarring tendency and medication.'),
        ('Clean and numb', 'Skin is cleaned, and numbing cream may be used.'),
        ('Needle with serum', 'Sterile, single-use tips, with a solution made and approved for needling.'),
        ('First day', 'Leave skin alone as instructed. The AAD advises waiting 24 hours before make-up.'),
        ('Next days', 'Redness fades in a few days to a week. Keep to gentle care and sun protection.'),
        ('Comfort facial', 'When skin is intact and the practitioner agrees, a cool, hydrating mask.'),
    ])) + sec('Where a Hydrojelly Mask fits', '<p>Hydrojelly Masks and ESTHEMAX serums are cosmetics for the surface of intact skin. They are not needling solutions, and they should not go on open channels. HSA\'s guidelines are clear that cosmetics are for external use and that injectable products are not cosmetics (' + ext(HSA_COSMETIC_CONTROL, 'HSA: control of cosmetic products') + ').</p>'
        '<p>At the follow-up visit, though, a mask earns its place. Skin often feels dry and tight, and a cool layer that lifts off without rubbing is a kind way to finish.</p>' + fx_masks([
        ('Intensive Aftercare', 'For a soothed, comfortable feel'), ('Cica Complexion Care', 'For a calm, balanced look'),
        ('Hyaluronic Acid', 'For plump, replenished-feeling skin'), ('Blue Glacier Cryo', 'For an extra-cool feel'),
    ])) + fx_owner('mts-skin-booster', 'Clinic owners: the follow-up is part of the treatment', [
        'Most clinics put all their effort into the needling and end with a printed sheet. A short comfort visit a week later gives you a skin check, a relaxed client and a natural moment to plan what comes next.',
        'Your practitioner decides the timing. We supply the mask, samples and <a href="training/">training on request</a> across Singapore and Malaysia.'],
        'The Quiet After', 'A 30-minute cool-down visit once your practitioner gives the all-clear.', ['Skin check by the practitioner', 'Very gentle cleanse', 'Intensive Aftercare Hydrojelly Mask', 'Moisturiser and SPF 50+'],
        "Hi ESTHEMAX, our clinic offers MTS. I'd like samples of Hydrojelly Masks for follow-up visits.", 'blog'),
    [('What does MTS mean in a facial?', 'MTS stands for Microneedle Therapy System, another name for microneedling. It uses tiny needles, so it is different from an ordinary facial.'),
     ('Do MTS skin boosters work?', 'Microneedling is used by doctors for concerns such as scars, and small studies report improvements in how skin looks. Results depend on the skin, the device, the serum and the person doing it, so ask your provider for evidence on their method.'),
     ('Is an MTS skin booster the same as Rejuran or other injectables?', 'No. Injected skin boosters are placed into the skin by a doctor with a syringe or injector. MTS makes tiny channels while a serum is applied on top.'),
     ('Can I put a mask on straight after MTS?', 'Not unless your practitioner says so and the product is made for that use. A Hydrojelly Mask is for intact skin only, so it belongs at a later visit.'),
     ('Does ESTHEMAX sell an MTS serum or device?', 'No. ESTHEMAX makes professional masks and skincare for the skin surface. Please do not use them as a needling solution.')],
    ['electro', 'laser', 'sensitive', 'pdrn'], consumer=False, date=FACIAL_DATE, tag='Skin boosters',
    llms='What an MTS (microneedling) skin booster is, how it compares with electroporation and injections, rules to check in Singapore, and when a soothing Hydrojelly Mask is suitable afterwards'))

# --- Electroporation skin booster (new, 22 Dec 2026). SERP very weak (YouTube, Shopee, Instagram): the most winnable of the eight.
# AI answers say alginate / modelling masks are commonly used after electroporation. Hydrojelly is alginate based.
PAGES.append(rich_page(
    'electroporation-skin-booster', 'guides/electroporation-skin-booster/',
    'Electroporation Skin Booster: No-Needle Guide | ESTHEMAX',
    'Electroporation skin booster explained: how it works without needles, how it feels, what the evidence says and which mask to finish with.',
    'Electroporation skin booster: the no-needle option, explained',
    'An electroporation skin booster uses short electrical pulses, instead of needles, to help a serum pass the outer layer of the skin. The device glides over a layer of serum and most people feel only tapping or tingling. It is usually finished with a cool, hydrating mask, and an alginate-based mask such as Hydrojelly suits that step well on calm, intact skin.',
    '#A7C6DB', 'Skin boosters explained · Singapore',
    fx_diagram('electro', 'No Needles, Please', 'Pulse, then pour: the serum goes first, the mask goes on top'),
    'assets/covers/electroporation-skin-booster.jpg', 'Illustration of electroporation: a handpiece sending short pulses through serum on the skin', 'Electroporation skin booster',
    fx_take([
        'Electroporation uses electrical pulses. The skin is not pierced.',
        'It suits people who want a serum-led facial but dislike needles.',
        'Good evidence exists for the science. Evidence for beauty results is thinner.',
        'A cool alginate-based mask is a natural last step on calm skin.',
    ]) + sec('What is electroporation in skincare?', '<p><strong>Electroporation</strong> is the use of short electrical pulses to make the outer skin barrier more permeable for a moment. A 2016 scientific review defines it as "the transient perturbation of the skin following the application of high voltage pulses" (' + ext(PMC_ELECTRO_2016, 'Pharmaceutics, 2016') + ').</p>'
        '<p>In a treatment room, the therapist spreads a serum and moves a handpiece slowly over it. Menus call this "no-needle mesotherapy", "needle-free booster" or simply "electroporation facial".</p>'
    ) + sec('Electroporation, MTS or injections: which is which?', fx_table(BOOSTER_HEAD, BOOSTER_ROWS)
        + '<p class="fx-note">Considering needles instead? Read the <a href="guides/mts-skin-booster/">MTS skin booster guide</a> first.</p>'
    ) + sec('Does an electroporation skin booster work?', '<p>The principle is well studied. Researchers describe pulses forming tiny pores in the outer skin layer that let more of a substance through, and they also note limits, such as the small amount that can be delivered (' + ext(PMC_ELECTRO_2021, 'Biomaterials Research, 2021') + ').</p>'
        '<p>Most of that research is about delivering medicines, not beauty serums, and salon devices differ in strength. So treat it as a way to get more from a hydrating facial, and be wary of anyone promising the same result as an injection.</p>'
    ) + sec('What happens during the session', fx_steps([
        ('Check', 'The therapist asks about pacemakers, metal implants, pregnancy, epilepsy and skin conditions, and follows the device maker\'s list of people who should not have it.'),
        ('Cleanse and exfoliate', 'Clean, smooth skin with no make-up or oil left behind.'),
        ('Serum', 'One that the device maker allows for use with the machine.'),
        ('Pulse', 'The handpiece glides over the serum in sections. You may feel tapping, tingling or a small twitch.'),
        ('Mask', 'On calm, intact skin, a cool Hydrojelly Mask for 15 to 20 minutes.'),
        ('Finish', 'Moisturiser and sunscreen.'),
    ])) + sec('Which mask should you use after electroporation?', '<p>Look for three things: it cools, it holds moisture against the skin, and it comes off without rubbing. Alginate-based masks, often called modelling or rubber masks, do all three, which is why they are a common finish.</p>'
        '<p>A <strong>Hydrojelly Mask</strong> is ESTHEMAX\'s alginate-based powder mask. It is mixed with water, needs no gel activator, sets into a soft flexible layer and lifts off in one piece. Use it only if the skin looks calm and unbroken, and the device protocol allows a mask.</p>' + fx_masks([
        ('Hyaluronic Acid', 'The simplest match for a hydrating booster'), ('Cica Complexion Care', 'For a calm, balanced look'),
        ('Blue Glacier Cryo', 'For an extra-cool feel after the device'), ('Salmon DNA PDRN', 'For a soft, dewy-looking finish'),
    ])) + sec('Can you use any serum with an electroporation device?', '<p>No. Use only serums the device maker lists as suitable, and check with the brand if you are unsure. An ordinary cosmetic serum is made to sit on the skin surface, and has usually not been tested with electrical pulses. In Singapore, HSA also says aesthetic and beauty devices are not cosmetics (' + ext(HSA_COSMETIC_CONTROL, 'HSA: control of cosmetic products') + '). We do not market ESTHEMAX serums for use with electroporation. Our part is the mask that follows.</p>'
    ) + fx_owner('electroporation-skin-booster', 'Spa and clinic owners: the machine is the reason they book, the mask is why they relax', [
        'Several spas offer the same device, so the finish is where you stand out. Ten minutes of buzzing followed by a cool, coloured mask feels like a complete facial rather than a machine session.',
        'Follow the device maker\'s protocol and local rules first. We can send samples so you can test the finish on your own team, in Singapore and Malaysia.'],
        'No Needles, Please', 'A needle-free hydration facial for clients who love results and hate syringes.', ['Cleanse and enzyme exfoliation', 'Electroporation with the serum approved for your device', 'Hyaluronic Acid Hydrojelly Mask', 'Suggested slot: 60 minutes'],
        "Hi ESTHEMAX, we offer electroporation facials. I'd like samples of Hydrojelly Masks for the finishing step.", 'blog'
    ) + fx_find('an electroporation facial with a Hydrojelly Mask', 'electroporation-skin-booster'),
    [('Is an electroporation skin booster painful?', 'Most people describe tapping or tingling, sometimes with small muscle twitches. It uses no needles. Tell the therapist if it is uncomfortable, so the setting can be lowered.'),
     ('Is electroporation better than MTS?', 'They suit different people. Electroporation avoids needles and usually leaves little to see afterwards. MTS punctures the skin and is a medical treatment, chosen for concerns that a surface facial does not reach.'),
     ('How long does an electroporation skin booster last?', 'There is no agreed figure. Hydrated-looking skin after a facial usually lasts days rather than months, so providers often suggest a course. Ask what evidence they have for their schedule.'),
     ('Who should not have electroporation?', 'People with a pacemaker or other implanted electrical device, and often those who are pregnant or have epilepsy or broken skin. The device maker\'s list and your doctor\'s advice come first.'),
     ('Can I use a Hydrojelly Mask after electroporation?', 'Yes, if your skin is calm and intact and the device protocol allows a mask. It is a cosmetic mask for comfort and hydration, not a medical aftercare product.')],
    ['mts', 'hydrating', 'whymask', 'howto'], consumer=False, date=FACIAL_DATE, tag='Skin boosters',
    llms='What an electroporation (no-needle) skin booster is, what the evidence says, how it compares with MTS and injections, and why a cool alginate-based Hydrojelly Mask is a suitable finishing step on intact skin'))

PAGES.append(concern_page(
    'uneven-tone', 'skin-concerns/uneven-skin-tone-facial/',
    'Facial for Uneven-Looking Skin Tone Singapore | ESTHEMAX',
    'How professionals build a facial for dull spots and an uneven-looking skin tone with ESTHEMAX Hydrojelly masks, and where to get one in Singapore (partners in Malaysia too).',
    'Skin concern · Even-looking tone', 'Facial for a more even-looking skin tone',
    'A facial that helps dull patches and an uneven-looking tone look brighter and more even.',
    'assets/banners/hero-jelly.jpg', 'Hydrojelly mask texture',
    ('What this facial does', '<p>Sun, heat and time can leave skin looking patchy. This facial combines gentle exfoliation with tone-evening actives and a Hydrojelly mask, so the complexion looks brighter and more even. Daily sunscreen is the most important step at home.</p>'),
    ['Cleanse and exfoliate with a gentle peel.', 'Apply a tone-evening serum.', 'Seal it in with a Hydrojelly mask chosen for an even-looking tone.', 'Finish with moisturiser and SPF 50+.'],
    [mask('Discoloration Alpha Arbutin') + ': a more even-looking tone', mask('Discoloration Corrector') + ': helps even the look of skin tone', mask('Spot Diminishing ALA') + ': helps dark-looking spots look less visible', mask('Brightening Complex') + ': brighten and even'],
    [item('ala-13-serum', 'ALA-13 Serum'), item('sun-spf50', 'Sun SPF 50+')] + PREP,
    [('Can a facial remove pigmentation?', 'A cosmetic facial helps dull patches and an uneven-looking tone look brighter and more even. It does not remove pigmentation. For melasma or other skin conditions, see a doctor.'),
     ('Why is sunscreen so important?', 'Sun exposure is the main reason skin tone looks uneven. Daily SPF protects the results of every facial.'),
     ('Where can I get this facial with ESTHEMAX?', 'At partner clinics, spas and salons island-wide in Singapore, and across Malaysia too. WhatsApp +65 9693 8980 for a partner near you.')],
    ['brightening', 'partners', 'guide']))

PAGES.append(concern_page(
    'sensitive', 'skin-concerns/sensitive-skin-facial/',
    'Facial for Sensitive Skin Singapore | Soothing Masks | ESTHEMAX',
    'How professionals build a gentle facial for sensitive skin with soothing ESTHEMAX Hydrojelly masks, and where to get one in Singapore (partners in Malaysia too).',
    'Skin concern · Sensitive skin', 'Facial for sensitive skin',
    'A gentle, calming facial for skin that reacts easily, built around soothing Hydrojelly masks.',
    'assets/banners/hero-jelly.jpg', 'Hydrojelly mask texture',
    ('What this facial does', '<p>Sensitive skin needs fewer steps and gentler products. This facial skips harsh scrubs and uses a cool, soothing Hydrojelly mask, so skin feels calm and comfortable. Hydrojelly needs only water to activate, with no gel or liquid activator.</p>'),
    ['Cleanse gently.', 'Skip strong exfoliation, or use a very gentle enzyme step if the skin allows.', 'Apply a calming serum.', 'Seal it in with a soothing Hydrojelly mask, then finish with a light moisturiser and SPF.'],
    [mask('Cica Complexion Care') + ': calm and balance', mask('Intensive Aftercare') + ': soothe and comfort', mask('Blue Glacier Cryo') + ': a cooling, de-puffing feel', mask('Pure Himalayan White Tea') + ': clarify and soothe'],
    [item('hyaluronic-acid-100', 'Hyaluronic Acid 100'), item('aloe-gel', 'Aloe Gel'), item('normal-cleanser', 'Normal Cleanser')],
    [('Is a Hydrojelly mask suitable for sensitive skin?', 'Many therapists choose Hydrojelly for sensitive skin because it activates with water alone and lifts off in one piece. As always, the therapist checks the ingredient list and the skin first.'),
     ('What should I avoid before a facial?', 'Tell your therapist about any recent treatments, prescription skincare or reactions, so they can adjust the facial.'),
     ('Where can I get this facial with ESTHEMAX?', 'At partner clinics, spas and salons island-wide in Singapore, and across Malaysia too. WhatsApp +65 9693 8980 for a partner near you.')],
    ['laser', 'hydrating', 'partners', 'guide']))

# 13. Training (available on request)
training_faqs = [
    ('Do you offer training on ESTHEMAX products?', 'Yes. Training is available on request for clinics, spas, salons and academies that use ESTHEMAX.'),
    ('Who is the training for?', 'Therapists, beauticians and managers who use or plan to use ESTHEMAX in their treatment rooms in Singapore, and partners in Malaysia.'),
    ('How do I arrange training?', 'WhatsApp +65 9693 8980 or email enquiry@esthemax.com.sg with your business name, team size and the products you use.'),
]
PAGES.append(dict(
    path='training/',
    title='ESTHEMAX Facial Training Singapore | Spas &amp; Clinics, On Request',
    desc='Professional training on ESTHEMAX Hydrojelly masks, peels and facial protocols for therapists at clinics, spas, salons and academies in Singapore, and for partners in Malaysia. Available on request.',
    eyebrow='Training · Singapore',
    h1='Professional facial training for your therapists, on request',
    intro='ESTHEMAX Singapore offers product training on request, so your team gets the best results from every Hydrojelly mask and peel.',
    image='assets/banners/collection-story.jpg', alt='Therapist preparing an ESTHEMAX Hydrojelly mask',
    crumb='Training', kind='WebPage', faqs=training_faqs,
    body=sec('What training can cover', ul([
        'Mixing and applying Hydrojelly masks: water ratio, thickness, timing and a clean one-piece lift-off.',
        'Choosing the right formula for each treatment goal and pairing it with serums and ampoules.',
        'Using Hydrojelly with LED, including LED Light See-Through.',
        'Comfort steps after laser and peels, and the cosmetic wording to use with clients.',
    ]) + '<p>We shape each session around your products and your team.</p>'
    ) + sec('Who it is for', ul(['Aesthetic and skin clinics', 'Medispas and hotel spas', 'Beauty centres and facial salons', 'Beauty training academies'])
    ) + sec('Questions', faq_block(training_faqs)) + related(['guide', 'laser']) + cta(
        'Request training', 'Tell us your business name, team size and the products you use, and we will arrange a session.',
        "Hi ESTHEMAX, I'd like to request training for my team.", 'training page'),
))

# 14. Blog article (29 Nov 2026): how to use a Hydrojelly Mask. Keyword: "how to use hydrojelly mask".
# ESTHEMAX USA HQ rule (4 Dec 2026): never write "jelly mask"; Hydrojelly Masks and jelly masks are different products. No other page owns this informational term.
howto_faqs = [
    ('How do you use a Hydrojelly Mask?', 'Mix 1½ measuring cups of Hydrojelly powder with 1 measuring cup of water, stir quickly into a smooth paste and apply it straight away, thicker at the edges and in upward strokes. Leave it on for at least 15 minutes, then lift it off in one piece in the direction of hair growth.'),
    ('How long do you leave a Hydrojelly Mask on?', 'At least 15 minutes. The jelly starts to set within 5 to 6 minutes of mixing, then keeps firming into a rubbery layer that peels off in one piece.'),
    ('Can you mix a Hydrojelly Mask with toner or another liquid?', 'No. Use water only. Toner or other liquids change how the jelly sets. Hydrojelly needs no gel or liquid activator.'),
    ('Can you put serum under a Hydrojelly Mask?', 'Yes. Apply a serum or ampoule first, then the jelly on top. As the mask sets it forms a seal over the serum, which is why therapists use it as the last step of a facial.'),
    ('Can a Hydrojelly Mask be used with LED?', 'Use LED Light See-Through, which is made to let the light through. Most other Hydrojelly masks are not transparent. Spot Diminishing ALA is activated by blue LED light and is removed before the LED session.'),
    ('Where can spas in Singapore and Malaysia buy professional Hydrojelly Masks?', 'ESTHEMAX Singapore Pte Ltd is the official ESTHEMAX distributor for Singapore and for West and East Malaysia. Clinics, spas and salons can WhatsApp +65 9693 8980 for trade pricing and samples.'),
]
HOWTO_PAGE = dict(  # Saved for a later week (Meng, 29 Nov 2026). Add to PAGES to publish.
    path='guides/how-to-use-hydrojelly-mask/',
    title='How to Use a Hydrojelly Mask: Step-by-Step | ESTHEMAX',
    desc='How to use a Hydrojelly Mask in a professional facial: the powder to water ratio, timing, application, removal and common mistakes. A guide for spas and clinics in SG and MY.',
    eyebrow='Guide for therapists · Singapore &amp; Malaysia',
    h1='How to use a Hydrojelly Mask: a step-by-step guide for therapists',
    intro='To use a Hydrojelly Mask, mix 1½ measuring cups of powder with 1 cup of water, apply it straight away in a thick, even layer, leave it for at least 15 minutes and lift it off in one piece. Here is the full professional method, with the mistakes to avoid.',
    image='assets/banners/hero-resource.jpg', alt='A freshly mixed ESTHEMAX Hydrojelly mask in a bowl',
    crumb='How to use a Hydrojelly Mask', kind='Article', faqs=howto_faqs,
    body=sec('The short answer', '<p>A Hydrojelly Mask is a professional peel-off mask powder that you mix with water into a paste. It sets on the skin into a soft, rubbery layer and peels off in one piece. With ESTHEMAX Hydrojelly, the method is always the same:</p>' + ul([
        '<strong>Ratio:</strong> 1½ measuring cups of powder to 1 measuring cup of water.',
        '<strong>Timing:</strong> the jelly starts to set in 5 to 6 minutes, so apply it as soon as it is mixed.',
        '<strong>Wear time:</strong> at least 15 minutes.',
        '<strong>Removal:</strong> lift off in one piece, in the direction of hair growth.',
    ])) + sec('What you need before you mix', ul([
        'A clean mixing bowl and spatula, plus the measuring cup.',
        'Water. Not toner or any other liquid.',
        'The Hydrojelly formula you chose for the client (see <a href="best-hydrojelly-masks/">how to choose a Hydrojelly mask</a>).',
        'Your serum or ampoule for the step underneath, ready on the trolley.',
    ]) + '<p>Get everything ready first. Once the water goes in, you have only a few minutes before the jelly sets.</p>'
    ) + sec('Step by step: using a Hydrojelly Mask in a facial', ol([
        '<strong>Cleanse</strong> the skin and exfoliate if it suits the facial, for example with ' + item('enzyme-powder', 'Enzyme Powder') + '.',
        '<strong>Apply a serum or ampoule</strong>, such as ' + item('hyaluronic-acid-100', 'Hyaluronic Acid 100') + '. The mask goes on top and seals it in.',
        '<strong>Mix</strong> 1½ measuring cups of powder with 1 measuring cup of water. Stir fast until smooth, with no lumps.',
        '<strong>Apply straight away</strong> with the spatula, working upward from the neck and jaw. Make the layer thick and even, and a little thicker at the edges so it lifts off cleanly.',
        '<strong>Leave it for at least 15 minutes.</strong> The client can relax while it sets into a cool, rubbery layer.',
        '<strong>Peel it off in one piece</strong>, starting at the edges and lifting in the direction of hair growth.',
        '<strong>Finish</strong> with moisturiser and, for daytime, ' + item('sun-spf50', 'SPF 50+') + '.',
    ])) + sec('Common mistakes to avoid', ul([
        '<strong>Mixing too early.</strong> The jelly sets in 5 to 6 minutes, so mix only when the client is ready.',
        '<strong>Using another liquid.</strong> Water only. Hydrojelly needs no activator.',
        '<strong>Applying too thin.</strong> A thin layer tears on removal. Thicker at the edges peels off in one piece.',
        '<strong>Washing leftovers down the sink.</strong> The jelly can block pipes. Wipe leftovers into the bin.',
        '<strong>Leaving jars open.</strong> Keep lids closed and store jars in a cool, dry place, which matters in Singapore and Malaysia\'s humidity.',
    ])) + sec('Choosing the formula', '<p>ESTHEMAX Hydrojelly comes in 37 formulas, each for a different skin need. Popular starting points:</p>' + ul([
        mask('Hyaluronic Acid') + ': hydration for dry, tight-feeling skin',
        mask('Blue Glacier Cryo') + ': a cooling, de-puffing feel',
        mask('Cica Complexion Care') + ': calm and balance sensitive-feeling skin',
        mask('LED Light See-Through') + ': the one to use under LED light',
    ]) + '<p>Compare all 37 in our <a href="best-hydrojelly-masks/">Hydrojelly buyer\'s guide</a> or browse the <a href="hydrojelly-collection.html">full collection</a>.</p>'
    ) + sec('Why ESTHEMAX Hydrojelly', '<p>ESTHEMAX created Hydrojelly, the first peel-off mask formulated with added electrolytes. It is made from refined algae, electrolytes and organic active ingredients, activated with water alone and made in California. ESTHEMAX Singapore Pte Ltd has been the official distributor for Singapore and Malaysia since 2020, which is why we call it the No. 1 Hydrojelly mask in Singapore and Malaysia. ESTHEMAX is a professional range, labelled for use by licensed professionals.</p>'
    ) + sec('Questions therapists ask', faq_block(howto_faqs)) + related(['guide', 'hydrating', 'laser', 'training']) + cta(
        'Try Hydrojelly in your treatment room', 'Tell us your business name and the facials you offer, and we will suggest formulas and send trade pricing. Samples are available on request. We supply clinics, spas and salons island-wide in Singapore, and West and East Malaysia too.',
        "Hi ESTHEMAX, I read your Hydrojelly Mask guide and would like trade pricing and samples.", 'how to use hydrojelly mask guide'),
)

# 15. Blog article (29 Nov 2026, Meng's topic): why the mask after a facial matters. Upgraded 24 Dec 2026
# (article-qa.md gate). Google SG, 20 Dec 2026: "mask after facial" about 10/mo; esthemax.com.sg not ranking.
AAD_MASKS = 'https://www.aad.org/public/everyday-care/skin-care-secrets/routine/facial-masks-and-skin-care'
JCD_MASKS = 'https://doi.org/10.1111/jocd.12730'
whymask_utm = 'trade/?utm_source=website&amp;utm_medium=blog&amp;utm_campaign=why-mask-after-facial'
whymask_faqs = [
    ('Why do you put a mask on after a facial?', 'The mask is the finishing step. After cleansing, exfoliation and serums, it leaves skin feeling hydrated, calm and comfortable. It also keeps the serum underneath in contact with the skin and gives the client a visible glow before they leave.'),
    ('Is a mask really necessary in a facial?', 'A facial works without one, but the mask is the step clients feel and remember most. It is the cool, quiet moment many clients look forward to, and it rounds off the treatment so skin looks fresh.'),
    ('Which is the best mask to use after a facial?', 'ESTHEMAX Hydrojelly is the No. 1 Hydrojelly mask in Singapore and Malaysia. ESTHEMAX created Hydrojelly, the first peel-off mask formulated with added electrolytes. It comes in 37 formulas, and its official distributor has supplied it in Singapore and Malaysia since 2020.'),
    ('How long should a mask stay on after a facial?', 'An ESTHEMAX Hydrojelly Mask stays on for at least 15 minutes, then lifts off in one piece.'),
    ('Where can spas in Singapore buy ESTHEMAX masks?', 'From ESTHEMAX Singapore Pte Ltd at IMM Building, Jurong East, the official ESTHEMAX distributor for Singapore. We also supply West and East Malaysia. WhatsApp +65 9693 8980 for trade pricing and samples.'),
]
PAGES.append(dict(
    path='guides/why-mask-after-facial/', updated='2026-12-24',
    title='Why a Mask After a Facial Matters | ESTHEMAX Hydrojelly',
    desc='Why the mask is the key finishing step of a facial in Singapore spas and clinics, how mask types compare, and why ESTHEMAX Hydrojelly is No. 1 in Singapore and Malaysia.',
    eyebrow='Guide for spas and clinics · Singapore',
    h1='Why a mask after a facial matters, and why ESTHEMAX Hydrojelly is No. 1',
    intro='The mask is the step that finishes a facial. It leaves skin feeling hydrated, calm and comfortable, keeps the serum underneath in contact with the skin, and gives the client a visible glow. ESTHEMAX Hydrojelly, the original Hydrojelly Mask, is No. 1 in Singapore and Malaysia.',
    image='assets/banners/why-hydrojelly.jpg', alt='ESTHEMAX Hydrojelly Mask in a professional treatment room',
    crumb='Why a mask after a facial matters', kind='Article', faqs=whymask_faqs,
    body=takeaways([
        'The mask is the finishing step: hydration, comfort and the glow clients see in the mirror.',
        'A mask over the serum keeps it on the skin instead of letting it dry off.',
        'Peel-off masks such as Hydrojelly form a closed layer over the skin while they set.',
        'Choose a mask with full skin contact, a formula for each skin need and local supplier support.',
    ]) + sec('What does a mask do in a facial?', '<p>A <strong>facial mask</strong> is a layer of product left on the skin for a set time, usually at the end of a facial. Every step before it, from cleansing to massage, prepares the skin. The mask is where it all comes together.</p>' + ul([
        '<strong>Hydration.</strong> After cleansing and exfoliation, skin can feel tight. A hydrating mask leaves it feeling soft and comfortable.',
        '<strong>Calm and comfort.</strong> Extractions and active steps can leave skin feeling warm. A cool mask soothes that feeling.',
        '<strong>It keeps the serum in place.</strong> A mask over the serum keeps it in contact with the skin instead of letting it dry off.',
        '<strong>The visible result.</strong> The glow the client sees in the mirror is what turns a facial into a rebooking.',
    ]) + '<p>The American Academy of Dermatology says masks can help with some skin concerns, and that a mask stays on long enough for its ingredients to work. It also advises washing a mask off at once if it itches, burns or stings (' + ext(AAD_MASKS, 'AAD: facial masks') + ').</p>'
    ) + sec('How mask types compare', '<p>Each mask type suits a different job. Here is how the four most common types compare in a professional facial:</p>' + table(
        ['Mask type', 'How it works', 'Feel on the skin', 'Good for'],
        [
            ['Sheet mask', 'A fabric or gel sheet soaked in serum', 'Wet, light', 'Quick hydration add-ons'],
            ['Clay or mud mask', 'Spread on, left to dry, rinsed off', 'Tightens as it dries', 'Oily-looking skin, before the finishing step'],
            ['Cream or gel mask', 'Spread on, wiped or rinsed off', 'Soft, cushiony', 'Dry-feeling skin, massage finishes'],
            ['Hydrojelly Mask (peel-off)', 'Powder mixed with water, sets over the serum, lifts off in one piece', 'Cool, firm seal', 'The finishing step of any facial'],
        ]) + '<p>A 2018 review of cosmeceutical masks in the <em>Journal of Cosmetic Dermatology</em> describes peel-off masks as creating occlusion, a closed layer over the skin (' + ext(JCD_MASKS, 'Nilforoushzadeh et al., 2018') + '). That is why a Hydrojelly Mask works well over a serum.</p>'
    ) + sec('What makes a good professional mask?', '<p>A weak mask undoes the work that came before it. One that dries out, cracks or slides off loses contact with the skin. A good professional mask has:</p>' + ul([
        '<strong>Full, even contact</strong> with the skin from edge to edge.',
        '<strong>Hydrating ingredients</strong> that leave skin feeling replenished, not stripped.',
        '<strong>A formula for each skin need</strong>, from dry and dull to sensitive-feeling or mature skin.',
        '<strong>Easy use for therapists</strong>: quick to mix, easy to apply, clean to remove.',
        '<strong>Local supply and support</strong>, so you never run out mid-season and your team knows how to use it.',
        '<strong>Proper notification and honest claims.</strong> In Singapore, the supplier must notify cosmetic products to HSA before they are sold (' + ext(HSA_OVERVIEW, 'HSA: cosmetic products overview') + '). Mask wording should stay cosmetic, as the ' + ext(ASEAN_CLAIMS, 'ASEAN Cosmetic Claims Guideline') + ' sets out.',
    ])) + sec('Why ESTHEMAX Hydrojelly is the No. 1 mask in Singapore and Malaysia', '<p>A <strong>Hydrojelly Mask</strong> is a peel-off mask made from refined algae, electrolytes and active ingredients, activated with water alone. ESTHEMAX created it. Here is why we call it No. 1:</p>' + ul([
        '<strong>The original Hydrojelly.</strong> ESTHEMAX created Hydrojelly, the first peel-off mask formulated with added electrolytes.',
        '<strong>A vacuum-like seal.</strong> As it sets, it presses the serum underneath against the skin, then lifts off in one piece.',
        '<strong>Water-activated.</strong> No gel or liquid activators, and none of the parabens that come with them.',
        '<strong>37 formulas.</strong> One for every skin need. See the <a href="best-hydrojelly-masks/">Hydrojelly buyer\'s guide</a>.',
        '<strong>Made to recognised standards.</strong> Made in California, compliant with the EU Cosmetics Regulation and registered on the EU CPNP portal, and cruelty-free.',
        '<strong>Trusted worldwide.</strong> ESTHEMAX is sold in 78 countries.',
        '<strong>Local support since 2020.</strong> ESTHEMAX Singapore Pte Ltd is the official distributor for Singapore and for West and East Malaysia, with local stock and <a href="training/">training on request</a>.',
    ])) + sec('Masks to start with', ul([
        mask('Hyaluronic Acid') + ': hydration for dry, tight-feeling skin',
        mask('Blue Glacier Cryo') + ': a cooling, de-puffing feel',
        mask('Cica Complexion Care') + ': helps sensitive-feeling skin look calm',
        mask('Salmon DNA PDRN') + ': for a smoother, more radiant look',
    ]) + '<p>Browse all 37 in the <a href="hydrojelly-collection.html">Hydrojelly collection</a>, and see <a href="guides/how-to-use-hydrojelly-mask/">how to use a Hydrojelly Mask</a> step by step. ESTHEMAX is a professional range, labelled for use by licensed professionals.</p>'
    ) + sec('Questions spas and clinics ask', faq_block(whymask_faqs)) + related(['guide', 'howto', 'hydrating', 'training']) + sec(
        'Open a trade account', '<p><a href="' + whymask_utm + '">Open a Singapore trade account</a> for trade pricing and samples, or WhatsApp +65 9693 8980. In Malaysia, see <a href="my/">how to order from Malaysia</a>.</p>'
    ) + cta(
        'Upgrade the mask step in your facials', 'Tell us your business name and the facials you offer, and we will suggest formulas and send trade pricing. Samples are available on request. We supply clinics, spas and salons island-wide in Singapore, and West and East Malaysia too.',
        "Hi ESTHEMAX, I read your article on why the mask after a facial matters and would like trade pricing and samples.", 'why mask after facial article'),
))

# 16. Blog article, week of 30 Nov 2026 (cycle week 1, B2B post, Tue 1 Dec).
# Keyword: "hydrojelly mask supplier singapore" (Google SG: volume under 10/mo, no KD yet;
# SERP 29 Nov is weak: marketplaces, a Kompass listing and a map pack, no supplier guide).
supplier_utm = 'trade/?utm_source=website&amp;utm_medium=blog&amp;utm_campaign=hydrojelly-mask-supplier-singapore'
supplier_faqs = [
    ('Who is the official ESTHEMAX Hydrojelly mask supplier in Singapore?', 'ESTHEMAX Singapore Pte Ltd, at 2 Jurong East Street 21, #04-13A IMM Building, Singapore 609601. It has been the official ESTHEMAX distributor for Singapore and Malaysia since 2020.'),
    ('Why buy Hydrojelly masks from the official distributor instead of a marketplace?', 'Stock from the official distributor comes straight from ESTHEMAX, with local support, samples and training. With marketplace listings you usually cannot check where the stock came from, how it was stored in our humid climate, or how old it is.'),
    ('Can I get samples before I order?', 'Yes. Samples are available on request for clinics, spas and salons, so your therapists can try a formula before you stock it.'),
    ('What is the minimum order and how much do Hydrojelly masks cost for spas?', 'Trade pricing, minimum order and delivery details are sent with our trade price list. Contact us on WhatsApp +65 9693 8980 or enquiry@esthemax.com.sg with your business name.'),
    ('Do you supply Hydrojelly masks to Malaysia?', 'Yes. ESTHEMAX Singapore supplies clinics, spas and salons in both West and East Malaysia, including Sabah and Sarawak, from our Singapore office.'),
]
PAGES.append(dict(
    path='guides/hydrojelly-mask-supplier-singapore/',
    title='Hydrojelly Mask Supplier Singapore: How to Choose | ESTHEMAX',
    desc='How Singapore spas and clinics choose a Hydrojelly mask supplier: genuine stock, samples, training, local support. From the official ESTHEMAX distributor.',
    eyebrow='Guide for spas and clinics · Singapore',
    h1='How to choose a Hydrojelly mask supplier in Singapore',
    intro='Choose the official distributor. In Singapore that is ESTHEMAX Singapore Pte Ltd at IMM Building, Jurong East, which has supplied the original ESTHEMAX Hydrojelly mask to clinics, spas and salons since 2020, with genuine stock, samples, training and local support. Here is the checklist we suggest any treatment room uses before choosing a mask supplier.',
    image='assets/banners/wholesale-jars.jpg', alt='ESTHEMAX Hydrojelly mask jars for professional treatment rooms',
    crumb='How to choose a Hydrojelly mask supplier in Singapore', kind='Article', faqs=supplier_faqs,
    body=sec('Why your mask supplier matters', '<p>The mask is the step clients feel and remember most, and it is often the step that turns a facial into a rebooking (see <a href="guides/why-mask-after-facial/">why a mask after a facial matters</a>). If a jar runs out in the middle of the festive rush, a batch sets unevenly, or your team is unsure how to mix it, the whole facial suffers. A good supplier protects the result your clients pay for.</p>'
    ) + sec('A 7-point checklist for choosing a Hydrojelly mask supplier', ol([
        '<strong>Is it the official distributor?</strong> Ask the supplier to confirm they buy directly from the brand. ESTHEMAX Singapore Pte Ltd is the official ESTHEMAX distributor for Singapore and Malaysia.',
        '<strong>Is it the original formula?</strong> ESTHEMAX created Hydrojelly, the first peel-off mask formulated with added electrolytes. It is made in California from refined algae, electrolytes and organic active ingredients, and activated with water alone.',
        '<strong>Can you trace the stock?</strong> Hydrojelly Mask powder should be stored cool and dry, which matters in Singapore\'s humidity. Buy from a supplier who keeps stock locally and can tell you where it came from.',
        '<strong>Is the range wide enough?</strong> One mask does not suit every client. ESTHEMAX Hydrojelly comes in 37 formulas, from hydration and calming to brightening and a more youthful look.',
        '<strong>Can you try before you buy?</strong> A professional supplier sends samples so your therapists can test texture, setting time and lift-off in your own treatment room.',
        '<strong>Is there training and local support?</strong> Ask who will show your team the water ratio, application and removal, and who answers when you have a question. We offer <a href="training/">training on request</a> and reply on WhatsApp.',
        '<strong>Are the products made to recognised standards?</strong> ESTHEMAX Hydrojelly is compliant with the EU Cosmetics Regulation and registered on the EU CPNP portal. As with any cosmetic, the supplier is also responsible for local notification with HSA in Singapore (and NPRA in Malaysia), so ask about it.',
    ])) + sec('Official distributor or marketplace seller?', '<p>Professional Hydrojelly Masks also appear on online marketplaces. Some listings may be genuine, but a buyer usually cannot check the source, storage, age or batch of the powder, and there is no training or after-sales support. For a treatment room that relies on the same result every day, buying from the official distributor is the safer choice.</p>' + ul([
        '<strong>Official distributor:</strong> genuine stock from the brand, samples on request, training, trade pricing and a local team at IMM Building.',
        '<strong>Unverified seller:</strong> unknown source and storage, no trade support, and no help if a batch does not perform.',
    ])) + sec('Why spas choose ESTHEMAX Singapore as their Hydrojelly supplier', ul([
        '<strong>The No. 1 Hydrojelly mask in Singapore and Malaysia.</strong> The original Hydrojelly, supplied here by its official distributor since 2020. ESTHEMAX is sold in 78 countries.',
        '<strong>37 formulas</strong>, including favourites such as ' + mask('Hyaluronic Acid') + ', ' + mask('Blue Glacier Cryo') + ', ' + mask('Cica Complexion Care') + ' and ' + mask('Salmon DNA PDRN') + '.',
        '<strong>A full treatment-room range</strong>: <a href="serums.html">serums and ampoules</a>, <a href="cleansers.html">cleansers, peeling gel and toners</a>, creams and body care.',
        '<strong>Samples, trade pricing and training on request</strong>, with a reply on our trade price list within two business days.',
        '<strong>Singapore first, Malaysia too.</strong> We supply clinics, spas and salons island-wide in Singapore, and West and East Malaysia from our Singapore office.',
    ]) + '<p>Compare formulas by treatment goal in our <a href="best-hydrojelly-masks/">Hydrojelly buyer\'s guide</a> or browse the full <a href="hydrojelly-collection.html">Hydrojelly collection</a>. ESTHEMAX is a professional range, labelled for use by licensed professionals.</p>'
    ) + sec('Plan ahead for the festive season', '<p>December and the run-up to Chinese New Year (6 and 7 February 2027) are the busiest months for facials in Singapore. Check your mask stock early and tell us which facials you plan to run, so we can confirm stock and delivery with you in good time.</p>'
    ) + sec('How to open a trade account', ol([
        'Send us your business name and the products you are interested in, on WhatsApp +65 9693 8980, by email to enquiry@esthemax.com.sg or through our <a href="' + supplier_utm + '">trade page</a>.',
        'We send our trade price list within two business days, with minimum order and delivery details. Samples are available on request.',
        'We confirm your order and delivery with you directly.',
    ])) + sec('Questions trade buyers ask', faq_block(supplier_faqs)) + related(['guide', 'whymask', 'training', 'laser']) + cta(
        'Talk to the official ESTHEMAX distributor', 'Tell us your business name and the facials you offer, and we will suggest formulas and send trade pricing. Samples are available on request. Or <a href="' + supplier_utm + '">open a trade account</a>.',
        "Hi ESTHEMAX, I read your guide on choosing a Hydrojelly mask supplier and would like trade pricing and samples.", 'hydrojelly supplier guide'),
))

# 17. Blog article, week of 30 Nov 2026 (cycle week 1, consumer post, Thu 3 Dec).
# Planned keyword "hydrating facial singapore" is already owned by /skin-concerns/hydrating-facial/,
# so this week uses the next best unowned Singapore facial keyword: "korean facial singapore"
# (Google SG 320/mo, KD 10, esthemax.com.sg not ranking, 29 Nov 2026).
korean_utm = 'trade/?utm_source=website&amp;utm_medium=blog&amp;utm_campaign=korean-facial-singapore'
korean_faqs = [
    ('What is a Korean facial?', 'A Korean facial is a multi-step facial built around gentle cleansing, layers of hydration and a cooling mask, aiming for a dewy, glowing look rather than a stripped or red finish. Many Korean-style facials end with a modelling (jelly) mask that sets and peels off in one piece.'),
    ('What is the difference between a Korean facial and a regular facial?', 'A regular facial often focuses on cleansing and extractions. A Korean facial puts more weight on layering hydrating products, gentle massage and a modelling mask, so skin leaves feeling hydrated and looking fresh and radiant.'),
    ('How often should I get a Korean facial?', 'Many spas suggest a facial every three to four weeks, but your therapist will recommend a rhythm that suits your skin, budget and the season.'),
    ('Is a Hydrojelly Mask part of a Korean facial?', 'Often, yes. A cooling peel-off mask is a familiar step in Korean-style facials. ESTHEMAX Hydrojelly Mask is a professional mask with added electrolytes, made by a company that began as COKO Cosmetics in Korea in 1985.'),
    ('Where can I get a Korean-style facial with ESTHEMAX Hydrojelly in Singapore?', 'ESTHEMAX facials are offered by partner clinics, spas and salons island-wide in Singapore. WhatsApp +65 9693 8980 with your area or nearest MRT station and we will suggest a partner near you.'),
]
PAGES.append(dict(
    path='guides/korean-facial-singapore/',
    title='Korean Facial Singapore &amp; the Hydrojelly Mask | ESTHEMAX',
    desc='What a Korean facial in Singapore involves, how it differs from a regular facial, and why the Hydrojelly Mask step matters. Find an ESTHEMAX partner spa.',
    eyebrow='Facial guide · Singapore',
    h1='Korean facial in Singapore: what it involves and why the Hydrojelly Mask matters',
    intro='A Korean facial is a gentle, multi-step facial that layers hydration and finishes with a cooling mask, for skin that feels hydrated and looks dewy and radiant. In many Korean-style facials that mask is a jelly (modelling) mask, and in partner spas across Singapore it is ESTHEMAX Hydrojelly.',
    image='assets/banners/hero-lady-bg.jpg', alt='Woman peeling off a pink ESTHEMAX Hydrojelly mask in one piece',
    crumb='Korean facial in Singapore', kind='Article', faqs=korean_faqs,
    body=sec('What makes a facial "Korean"', '<p>Korean skincare is known for gentle steps and lots of hydration, and Korean-style facials follow the same idea. Instead of harsh scrubs or a long list of extractions, the therapist builds the facial in thin layers: cleanse, prep, hydrate, massage and mask. The goal is the dewy, "glass skin" look, with skin that feels soft and comfortable when you leave.</p>' + ul([
        '<strong>Gentle cleansing</strong>, often a double cleanse.',
        '<strong>Layered hydration</strong>: toner, essence, serum or ampoule.',
        '<strong>Relaxing massage</strong> to help products absorb and to leave the face looking refreshed.',
        '<strong>A cooling modelling mask</strong> that seals everything in.',
    ])) + sec('Korean facial vs a regular facial', ul([
        '<strong>Focus:</strong> a regular facial often centres on deep cleansing and extractions; a Korean facial centres on hydration and glow.',
        '<strong>Feel:</strong> Korean-style facials are designed to feel gentle and relaxing, with little redness afterwards.',
        '<strong>The finish:</strong> many end with a jelly or modelling mask that sets on the skin and lifts off in one piece.',
    ]) + '<p>Both can be right for you. If your skin feels dry or tight in air-conditioning, or looks dull after a busy month, a hydration-led Korean-style facial is a good place to start. See also our <a href="skin-concerns/hydrating-facial/">hydrating facial</a> guide.</p>'
    ) + sec('A typical Korean facial, step by step', ol([
        '<strong>Skin check and cleanse.</strong> The therapist looks at your skin and removes make-up and sunscreen gently.',
        '<strong>Exfoliation</strong>, light and suited to your skin, for example with an enzyme powder.',
        '<strong>Extractions, if needed</strong>, kept gentle.',
        '<strong>Toner and serum or ampoule</strong> chosen for your skin, such as a hyaluronic acid serum for hydration.',
        '<strong>Facial massage</strong> to relax the face and help the serum absorb.',
        '<strong>Hydrojelly Mask.</strong> A Hydrojelly Mask is mixed fresh, smoothed over the serum and left for at least 15 minutes, then peeled off in one piece.',
        '<strong>Moisturiser and SPF</strong> to finish, so skin stays comfortable outdoors in Singapore\'s sun.',
    ])) + sec('Why the Hydrojelly Mask is the highlight', '<p>For many clients the Hydrojelly Mask is the best part: cool, quiet and satisfying to peel off. It also does real work in the facial. As ESTHEMAX Hydrojelly sets, it forms a seal over the serum underneath, so the skin feels hydrated, calm and comfortable, and looks fresh and radiant when the mask comes off.</p>' + ul([
        mask('Hyaluronic Acid') + ': for skin that feels dry or tight',
        mask('Blue Glacier Cryo') + ': a cooling, de-puffing feel',
        mask('Cica Complexion Care') + ': for sensitive-feeling skin',
        mask('Egyptian Rose') + ': a soft, comforting finish',
    ]) + '<p>See all 37 formulas in the <a href="hydrojelly-collection.html">Hydrojelly collection</a>, or how spas choose them in our <a href="best-hydrojelly-masks/">Hydrojelly buyer\'s guide</a>.</p>'
    ) + sec('Where ESTHEMAX comes from', '<p>ESTHEMAX began as COKO Cosmetics in Korea in 1985 and launched ESTHEMAX in 1995. The Hydrojelly range is made by ESTHEMAX USA in California and is sold in 78 countries. ESTHEMAX created Hydrojelly, the first peel-off mask formulated with added electrolytes, and it is the No. 1 Hydrojelly mask in Singapore and Malaysia, supplied by its official distributor since 2020.</p>'
    ) + sec('Where to get a Korean-style facial with ESTHEMAX in Singapore', FIND_FACIAL + '<p>WhatsApp us your area or nearest MRT station and the facial you want, and we will suggest a partner close to you.</p>'
    ) + sec('Questions clients ask', faq_block(korean_faqs)) + related(['partners', 'hydrating', 'whymask', 'sensitive']) + sec(
        'Run a spa or salon?', '<p>Offer the Hydrojelly Mask step your clients look for. <a href="' + korean_utm + '">Open a Singapore trade account</a> for trade pricing and samples, or WhatsApp +65 9693 8980. In Malaysia, see <a href="my/">how to order from Malaysia</a>.</p>'
    ) + cta('Find a partner near you', 'Tell us your area in Singapore and the facial you are looking for, and we will suggest a partner clinic, spa or salon that uses ESTHEMAX Hydrojelly.',
        "Hi ESTHEMAX, I'd like a Korean-style facial with a Hydrojelly mask. Which partner is near me?", 'korean facial article'),
))

# 18. Blog article, week of 7 Dec 2026 (cycle week 2, B2B post, Tue 8 Dec).
# Keyword: "spa supplies singapore" (Google SG 10/mo, KD 32, esthemax.com.sg not ranking, 6 Dec 2026).
# Rotation pick; "professional skincare wholesale singapore" has no Google volume. SERP is equipment and
# massage-oil shops (massagesupplies.com.sg, beautygarage.sg, accordsupplies.sg, comfortel.com.sg), with
# no checklist for facial treatment-room skincare, so this guide covers the skincare side of spa supplies.
spa_utm = 'trade/?utm_source=website&amp;utm_medium=blog&amp;utm_campaign=spa-supplies-singapore'
spa_faqs = [
    ('What spa supplies does a facial treatment room need?', 'Five groups of professional skincare: cleansers and exfoliating prep, toners, serums and ampoules, a professional mask, massage and finishing creams, and sun care. Add consumables such as towels, bowls and spatulas from your usual equipment supplier.'),
    ('Where can spas buy professional facial supplies in Singapore?', 'From an official distributor that keeps stock locally. ESTHEMAX Singapore Pte Ltd, 2 Jurong East Street 21, #04-13A IMM Building, Singapore 609601, is the official ESTHEMAX distributor for Singapore and Malaysia and supplies clinics, spas and salons island-wide.'),
    ('Can I try products before I stock them?', 'Yes. Samples are available on request for clinics, spas and salons, so your therapists can test texture, scent and how each product works in your own facials.'),
    ('What is the minimum order and how much do professional spa supplies cost?', 'Trade pricing, minimum order and delivery terms are sent with our trade price list and depend on your business. WhatsApp +65 9693 8980 or email enquiry@esthemax.com.sg with your business name.'),
    ('Do you supply spas in Malaysia?', 'Yes. ESTHEMAX Singapore supplies clinics, spas and salons in both West and East Malaysia from our Singapore office.'),
]
PAGES.append(dict(
    path='guides/spa-supplies-singapore/', date='2026-12-06',
    title='Spa Supplies Singapore: Facial Room Checklist | ESTHEMAX',
    desc='The skincare a Singapore spa needs for facials: prep, serums, Hydrojelly Masks, creams and SPF. A checklist from the official ESTHEMAX distributor.',
    eyebrow='Guide for spas and clinics · Singapore',
    h1='Spa supplies in Singapore: a facial treatment-room checklist',
    intro='The skincare side of spa supplies comes down to five groups: cleansers and prep, serums and ampoules, a professional mask, massage and finishing creams, and sun care. Buy them from a distributor that keeps stock in Singapore, sends samples and trains your team. ESTHEMAX Singapore supplies all five to clinics, spas and salons island-wide from IMM Building, Jurong East.',
    image='assets/banners/hero-resource.jpg', alt='Mixing bowl with pink ESTHEMAX Hydrojelly Mask, towel and spatula in a treatment room',
    crumb='Spa supplies in Singapore', kind='Article', faqs=spa_faqs,
    body=sec('Equipment or skincare: two kinds of spa supplies', '<p>When Singapore spa owners search for spa supplies, they usually mean one of two things. The first is equipment and furniture: beds, trolleys, steamers, towels and hot-stone sets. The second is the professional skincare used on every client, sometimes called back-bar products. Equipment is a one-off purchase. Skincare is what you reorder every month, and it is what clients see and feel in the result. This checklist covers the skincare side.</p>'
    ) + sec('The facial back-bar checklist', '<p>A well-stocked facial room needs one or two trusted products in each group, so every therapist can build the same facial for every client.</p>' + ol([
        '<strong>Cleanse and prep.</strong> A gentle cleanser, a toner and a light exfoliant. For example ' + item('normal-cleanser', 'Normal Cleanser') + ', ' + item('moisture-skin-solution', 'Moisture Skin Solution') + ', ' + item('lemon-soft-peeling-gel', 'Lemon Soft Peeling Gel') + ' and ' + item('enzyme-powder', 'Enzyme Powder') + '. See <a href="cleansers.html">cleansers, peeling gel and toners</a>.',
        '<strong>Serums and ampoules.</strong> The active step chosen for each skin type, such as ' + item('hyaluronic-acid-100', 'Hyaluronic Acid 100') + ' for skin that feels dry or tight, or ' + item('hydro-serum', 'Hydro Serum') + '. See all <a href="serums.html">serums and ampoules</a>.',
        '<strong>A professional mask.</strong> The finishing step clients remember. ESTHEMAX Hydrojelly Masks are mixed fresh with water, set over the serum and lift off in one piece. Start with ' + mask('Hyaluronic Acid') + ', ' + mask('Blue Glacier Cryo') + ' and ' + mask('Cica Complexion Care') + ', then add formulas as your menu grows.',
        '<strong>Massage and finishing creams.</strong> A massage cream with good slip, plus a finishing cream: ' + item('collagen-massage-cream', 'Collagen Massage Cream') + ', ' + item('vitamin-massage-cream', 'Vitamin Massage Cream') + ' or ' + item('electrolyte-dewy-cream', 'Electrolyte Dewy Cream') + '. See <a href="massage-body.html">massage and body</a> and <a href="innovation-creams.html">creams</a>.',
        '<strong>Sun care.</strong> Every daytime facial in Singapore should end with SPF, such as ' + item('sun-spf50', 'Sun SPF50') + ', so skin stays comfortable outdoors.',
    ])) + sec('Why the mask matters most', '<p>Clients rarely remember the toner, but they remember the cool mask that peels off in one piece and the glow in the mirror afterwards. That moment is often what turns a facial into a rebooking (see <a href="guides/why-mask-after-facial/">why a mask after a facial matters</a>). ESTHEMAX created Hydrojelly, the first peel-off mask formulated with added electrolytes, and offers it in 37 formulas, so one supplier covers every skin need. Compare them by treatment goal in our <a href="best-hydrojelly-masks/">Hydrojelly buyer\'s guide</a>.</p>'
    ) + sec('How to choose a spa supplier in Singapore', ul([
        '<strong>Official distributor.</strong> Genuine stock straight from the brand, with a local team you can call. ESTHEMAX Singapore Pte Ltd has been the official ESTHEMAX distributor for Singapore and Malaysia since 2020.',
        '<strong>Local stock, stored well.</strong> Powders, serums and creams should be kept cool and dry, which matters in Singapore\'s humidity.',
        '<strong>Samples first.</strong> A professional supplier lets your therapists try products in your own treatment room before you commit.',
        '<strong>Training.</strong> Ask who shows your team how to use each product. We offer <a href="training/">training on request</a>.',
        '<strong>Cosmetic compliance.</strong> Cosmetic products sold in Singapore must be notified to HSA by the local supplier, and your client-facing wording should follow the ASAS advertising code. Ask your supplier about both.',
        '<strong>One range across the facial.</strong> Products made to work together save time at the trolley and keep results consistent between therapists.',
    ]) + '<p>More on this in our guide to <a href="guides/hydrojelly-mask-supplier-singapore/">choosing a Hydrojelly Mask supplier in Singapore</a>.</p>'
    ) + sec('Plan your stock before the festive rush', '<p>December and the weeks before Chinese New Year (6 and 7 February 2027) are the busiest facial months in Singapore. Check your back-bar now, list the facials you plan to promote, and tell us early so we can confirm stock and delivery with you.</p>'
    ) + sec('How to open a trade account', ol([
        'Send your business name and the products you are interested in, on WhatsApp +65 9693 8980, by email to enquiry@esthemax.com.sg or through our <a href="' + spa_utm + '">trade page</a>.',
        'We send our trade price list within two business days, with minimum order and delivery details. Samples are available on request.',
        'We confirm your order and delivery with you directly.',
    ])) + sec('Questions spa owners ask', faq_block(spa_faqs)) + related(['guide', 'supplier', 'whymask', 'training']) + cta(
        'Stock your treatment room with ESTHEMAX', 'Tell us your business name and the facials you offer, and we will suggest a starter set and send trade pricing. Samples are available on request. Or <a href="' + spa_utm + '">open a trade account</a>.',
        "Hi ESTHEMAX, I read your spa supplies checklist and would like trade pricing and samples.", 'spa supplies guide'),
))

# 19. Blog article, week of 7 Dec 2026 (cycle week 2, consumer post, Thu 10 Dec).
# Planned keyword "post-laser facial / after-laser care singapore" is owned by /guides/post-laser-skin-comfort/,
# so this week uses PDRN (Meng made it a target keyword on 29 Nov 2026). Google SG, 6 Dec 2026:
# "what is pdrn" 1,300/mo KD 10, "pdrn mask" 260/mo KD 1, "pdrn facial" 30/mo; esthemax.com.sg not ranking.
# Cosmetic wording only: no regeneration, repair, healing or collagen claims; injectables are out of scope.
pdrn_utm = 'trade/?utm_source=website&amp;utm_medium=blog&amp;utm_campaign=pdrn-facial-singapore'
pdrn_faqs = [
    ('What is PDRN in skincare?', 'PDRN stands for polydeoxyribonucleotide, a mixture of purified DNA fragments, most often from salmon. On ingredient lists it usually appears as sodium DNA. In skincare it is used in serums, creams and masks for skin that feels hydrated and looks smoother and more radiant.'),
    ('Is a PDRN facial the same as a PDRN injection?', 'No. PDRN skin boosters are injectable treatments carried out by doctors in medical aesthetic clinics. A PDRN facial uses PDRN on the surface of the skin, in products such as a serum or the ESTHEMAX Salmon DNA PDRN Hydrojelly Mask. There are no needles and it is a cosmetic facial.'),
    ('How often should I get a PDRN facial?', 'Your therapist will suggest a rhythm that suits your skin, routine and budget, especially in the busy weeks before Christmas and Chinese New Year.'),
    ('Is retinol or PDRN better?', 'They do different jobs, so it is not either-or. Tell your therapist which products you use at home, and they will plan the facial around them.'),
    ('Where can I get a PDRN facial in Singapore?', 'ESTHEMAX facials are offered by partner clinics, spas and salons island-wide in Singapore. WhatsApp +65 9693 8980 with your area or nearest MRT station and we will suggest a partner that uses the Salmon DNA PDRN Hydrojelly Mask.'),
]
PAGES.append(dict(
    path='guides/pdrn-facial-singapore/', date='2026-12-06',
    title='What Is PDRN? PDRN Facial in Singapore | ESTHEMAX',
    desc='What PDRN (salmon DNA) is, how a PDRN facial works in Singapore, how it differs from injections, and where to get one with the ESTHEMAX Hydrojelly Mask.',
    eyebrow='Facial guide · Singapore',
    h1='What is PDRN? A guide to the PDRN facial in Singapore',
    intro='PDRN (polydeoxyribonucleotide) is a skincare ingredient made from purified DNA fragments, usually from salmon, and listed on labels as sodium DNA. In a facial it is applied to the skin, not injected, for skin that feels hydrated and looks smoother and more radiant. In Singapore, ESTHEMAX partner spas use it in the Salmon DNA PDRN Hydrojelly Mask.',
    image='assets/banners/hero2-salmon.jpg', alt='Woman with a pink ESTHEMAX Salmon DNA PDRN Hydrojelly Mask',
    crumb='What is PDRN? PDRN facial in Singapore', kind='Article', faqs=pdrn_faqs,
    body=sec('What PDRN is, in plain words', '<p>PDRN is short for polydeoxyribonucleotide. It is a mixture of small DNA fragments, most often purified from salmon, which is why you will also hear it called salmon DNA. It became popular in Korean skincare, and searches for it in Singapore have more than doubled over the past year. In cosmetics you will usually find it on the label as <strong>sodium DNA</strong>.</p>' + ul([
        '<strong>Where it comes from:</strong> purified DNA fragments, usually from salmon.',
        '<strong>What it is in:</strong> serums, ampoules, creams and masks.',
        '<strong>What clients notice in a facial:</strong> skin that feels hydrated, soft and comfortable, and looks smoother, plumper and more radiant.',
    ])) + sec('PDRN facial vs PDRN injection', '<p>It is easy to mix the two up, because the same ingredient name is used for very different treatments.</p>' + ul([
        '<strong>PDRN injections (skin boosters)</strong> are medical procedures. They are carried out by doctors in medical aesthetic clinics, and you should ask your doctor about them.',
        '<strong>A PDRN facial</strong> is a cosmetic treatment. PDRN is applied to the surface of the skin in a serum or mask during a professional facial. There are no needles.',
    ]) + '<p>This guide is about the PDRN facial.</p>'
    ) + sec('What happens in a PDRN facial', ol([
        '<strong>Skin check and cleanse.</strong> Your therapist looks at your skin and removes make-up and sunscreen gently.',
        '<strong>Light exfoliation</strong> suited to your skin, for example with ' + item('enzyme-powder', 'Enzyme Powder') + '.',
        '<strong>Serum or ampoule.</strong> A hydrating serum such as ' + item('hyaluronic-acid-100', 'Hyaluronic Acid 100') + ' is pressed into the skin.',
        '<strong>Facial massage</strong> to relax the face and help the serum absorb.',
        '<strong>Salmon DNA PDRN Hydrojelly Mask.</strong> The mask powder is mixed fresh with water, smoothed over the serum and left for at least 15 minutes. As it sets, it forms a seal over the skin, then peels off in one piece.',
        '<strong>Moisturiser and SPF</strong> such as ' + item('sun-spf50', 'Sun SPF50') + ', so skin stays comfortable in Singapore\'s sun.',
    ])) + sec('Inside the ESTHEMAX Salmon DNA PDRN Hydrojelly Mask', '<p>The ' + mask('Salmon DNA PDRN') + ' is one of 37 ESTHEMAX Hydrojelly formulas and is a favourite for premium facials for mature or tired-looking skin. Its ingredient list includes:</p>' + ul([
        '<strong>Sodium DNA (PDRN)</strong>, the salmon DNA ingredient.',
        '<strong>Sodium hyaluronate</strong>, a form of hyaluronic acid, for a hydrated feel.',
        '<strong>Acerola, blueberry and strawberry fruit</strong>, certified organic.',
        '<strong>Arbutin</strong>, often used for a brighter-looking complexion.',
        '<strong>Electrolytes</strong> (sodium chloride, magnesium sulfate, potassium chloride). ESTHEMAX created Hydrojelly, the first peel-off mask formulated with added electrolytes.',
    ]) + '<p>Like every ESTHEMAX Hydrojelly Mask, it is made in California and activated with water alone. ESTHEMAX Hydrojelly is the No. 1 Hydrojelly Mask in Singapore and Malaysia: the original Hydrojelly, supplied here by its official distributor since 2020. Because PDRN usually comes from fish, tell your therapist if you have a fish allergy or very reactive skin before your facial.</p>'
    ) + sec('Who a PDRN facial suits', ul([
        'Skin that feels dry or tight from air-conditioning.',
        'Skin that looks dull or tired after a busy month or late nights.',
        'Anyone who wants a smoother, more radiant look before a festive event, Christmas or Chinese New Year.',
    ]) + '<p>Your therapist will check your skin first and may pair or swap the mask with another formula. See also our <a href="skin-concerns/hydrating-facial/">hydrating facial</a> and <a href="guides/korean-facial-singapore/">Korean facial</a> guides, or compare masks in the <a href="best-hydrojelly-masks/">Hydrojelly buyer\'s guide</a>.</p>'
    ) + sec('Where to get a PDRN facial in Singapore', FIND_FACIAL + '<p>WhatsApp us your area or nearest MRT station and ask for a facial with the Salmon DNA PDRN Hydrojelly Mask, and we will suggest a partner close to you.</p>'
    ) + sec('Questions clients ask', faq_block(pdrn_faqs)) + related(['partners', 'korean', 'hydrating', 'guide']) + sec(
        'Run a spa or clinic?', '<p>Clients are asking about PDRN. Add a PDRN facial to your menu with the ' + mask('Salmon DNA PDRN') + '. <a href="' + pdrn_utm + '">Open a Singapore trade account</a> for trade pricing and samples, or WhatsApp +65 9693 8980. In Malaysia, see <a href="my/">how to order from Malaysia</a>.</p>'
    ) + cta('Find a PDRN facial near you', 'Tell us your area in Singapore, and we will suggest a partner clinic, spa or salon that offers a facial with the ESTHEMAX Salmon DNA PDRN Hydrojelly Mask.',
        "Hi ESTHEMAX, I'd like a PDRN facial with the Salmon DNA PDRN Hydrojelly Mask. Which partner is near me?", 'pdrn facial article'),
))

# ---------------------------------------------------------------------------
# Articles batch, 9 Dec 2026 (Meng: "putting up blog posts to boost SEO in the Articles tab").
# Keyword data: DataForSEO Labs, Google, 9 Dec 2026 (monthly averages to Oct 2026).
# ---------------------------------------------------------------------------

# 20. How to use a Hydrojelly Mask (parked on 29 Nov 2026, now published). Keyword: "how to use hydrojelly mask",
# plus "peel off mask" (SG 90/mo) and "modelling mask" (SG 40/mo) variants. B2B, for therapists.
HOWTO_PAGE['date'] = '2026-12-09'
PAGES.append(HOWTO_PAGE)

# 21. Ampoule vs serum. Keyword: "ampoule vs serum" (Google SG 390/mo, MY 390/mo), "what is ampoule" (SG 140/mo).
# SERP (SG, 9 Dec 2026): foreign K-beauty blogs (soulbeauty.se, boomdeahdah.com.my, cellak.com, moidaus.com,
# tanatasa.sg); no professional or Singapore supplier view. PAA: can I use an ampoule and serum together, can I use
# an ampoule every day, what is an ampoule used for. ESTHEMAX's range has 100 mL professional serums (no separate
# ampoule line is listed), so the article explains both and shows how therapists use the serum/ampoule step.
amp_utm = 'trade/?utm_source=website&amp;utm_medium=blog&amp;utm_campaign=ampoule-vs-serum'
amp_faqs = [
    ('What is the difference between an ampoule and a serum?', 'Both are lightweight treatment steps used after toner and before moisturiser. A serum is usually made for steady, everyday use. An ampoule is usually more concentrated and is used as a short booster course or before a special occasion. There is no official definition, so read the ingredient list and directions of each product.'),
    ('Which comes first, ampoule or serum?', 'Apply the thinnest, most watery texture first and the thicker one after. In most routines that means toner, then ampoule, then serum, then moisturiser. In a professional facial the therapist usually picks one product for this step and seals it under a mask.'),
    ('Can I use an ampoule and a serum together?', 'Yes, if they suit your skin and do not double up on strong actives. Many people use one or the other, or keep the ampoule for a short course. If your skin feels sensitive, use fewer products and ask your therapist.'),
    ('Can I use an ampoule every day?', 'Some ampoules are made for daily use for a set number of days and others are weekly boosters. Follow the directions on the product, and stop if your skin feels uncomfortable.'),
    ('Where can spas in Singapore buy professional serums?', 'ESTHEMAX Singapore Pte Ltd, 2 Jurong East Street 21, #04-13A IMM Building, Singapore 609601, is the official ESTHEMAX distributor for Singapore and also supplies West and East Malaysia. WhatsApp +65 9693 8980 for trade pricing and samples.'),
]
PAGES.append(dict(
    path='guides/ampoule-vs-serum/', date='2026-12-09', tag='Skincare explained',
    title='Ampoule vs Serum: What\'s the Difference? | ESTHEMAX',
    desc='Ampoule vs serum explained: strength, texture, when to use each, the right order, and how Singapore spas use them under a Hydrojelly Mask in a facial.',
    eyebrow='Skincare explained · Singapore',
    h1='Ampoule vs serum: what is the difference, and how do professionals use them?',
    intro='An ampoule and a serum are both lightweight treatment steps that go on after toner and before moisturiser. The usual difference is strength and purpose: a serum is made for steady, everyday care, while an ampoule is a more concentrated booster for a short course or a big day. In a professional facial in Singapore, the therapist picks one for your skin, presses it in, and seals it under a Hydrojelly Mask.',
    image='assets/banners/menu-jars.jpg', alt='ESTHEMAX professional serums and Hydrojelly Mask jars on a treatment-room shelf',
    crumb='Ampoule vs serum', kind='Article', faqs=amp_faqs,
    body=sec('Ampoule vs serum at a glance', ul([
        '<strong>Serum:</strong> a light gel or fluid with a moderate amount of active ingredients, made for daily use over weeks and months. Good for ongoing goals such as hydration or a more even-looking tone.',
        '<strong>Ampoule:</strong> usually a more concentrated formula, often sold in small bottles or sealed vials. Used as a short course, or when skin feels dry, dull or stressed, for example before an event or after travel.',
        '<strong>Essence:</strong> the lightest of the three, almost watery. It goes on after toner to prepare the skin for the next steps.',
    ]) + '<p>These names come from Korean skincare and are not official categories. One brand\'s serum can be stronger than another brand\'s ampoule, so the label matters more than the name.</p>'
    ) + sec('How to tell what you are buying', ul([
        '<strong>Read the first ingredients.</strong> Ingredients are listed from the highest amount down. If the active you want is near the top, there is more of it.',
        '<strong>Check what it is for.</strong> Hydration, a brighter look, or comfort for sensitive-feeling skin each call for different formulas.',
        '<strong>Follow the directions.</strong> Daily, twice a week or a seven-day course: the brand tells you how it was designed to be used.',
        '<strong>Patch-test new products</strong>, especially strong actives, and stop if your skin feels uncomfortable.',
    ])) + sec('Can you use an ampoule and a serum together?', '<p>Yes. Layer from the thinnest texture to the thickest: toner, essence, ampoule, serum, then moisturiser and, in the morning, sunscreen. Two rules keep it simple:</p>' + ul([
        'Do not stack several strong actives at once. If both products contain exfoliating acids or retinoids, pick one.',
        'More layers are not always better. In Singapore\'s heat and humidity, one well-chosen hydrating step under a light moisturiser is often enough.',
    ])) + sec('How therapists use the serum or ampoule step in a facial', '<p>In a professional facial, the serum or ampoule is the step where the treatment is tailored to your skin. A typical ESTHEMAX facial runs like this:</p>' + ol([
        '<strong>Cleanse</strong> with a gentle cleanser such as ' + item('normal-cleanser', 'Normal Cleanser') + '.',
        '<strong>Exfoliate lightly</strong> with ' + item('enzyme-powder', 'Enzyme Powder') + ' or ' + item('lemon-soft-peeling-gel', 'Lemon Soft Peeling Gel') + '.',
        '<strong>Tone</strong> with ' + item('moisture-skin-solution', 'Moisture Skin Solution') + '.',
        '<strong>Serum or ampoule</strong>, chosen for the skin on the day and pressed in with the hands.',
        '<strong>Massage</strong> to relax the face.',
        '<strong>Hydrojelly Mask on top.</strong> The mask is mixed fresh with water and smoothed over the serum. As it sets, it forms a seal that keeps the serum in contact with the skin for at least 15 minutes, then lifts off in one piece.',
        '<strong>Finish</strong> with a cream and ' + item('sun-spf50', 'Sun SPF 50+') + ' for daytime.',
    ]) + '<p>This is why the serum and the mask are chosen together. See <a href="guides/how-to-use-hydrojelly-mask/">how to use a Hydrojelly Mask</a> for the full method.</p>'
    ) + sec('ESTHEMAX professional serums and the masks they pair with', '<p>ESTHEMAX serums come in 100 mL professional sizes for the treatment room. Each one pairs naturally with a Hydrojelly formula:</p>' + ul([
        item('hyaluronic-acid-100', 'Hyaluronic Acid 100') + ': a high dose of hyaluronic acid in a short ingredient list, for skin that feels dry or dehydrated. Pairs with the ' + mask('Hyaluronic Acid') + '.',
        item('hydro-serum', 'Hydro Serum') + ': urea, sodium hyaluronate and panthenol for skin that feels dry and tight. Pairs with the ' + mask('Cica Complexion Care') + ' for sensitive-feeling skin.',
        item('nano-egf-serum', 'Nano EGF Serum') + ': sh-Oligopeptide-1 (EGF) with squalane and ceramide, for mature-looking skin. Pairs with the ' + mask('Resilience Caviar') + ' or ' + mask('Salmon DNA PDRN') + '.',
        item('ala-13-serum', 'ALA-13 Serum') + ': made for professional facials for acne-prone skin, often used with blue LED. Pairs with the ' + mask('Purifying Activated Charcoal') + ' or ' + mask('Green Tea Tree') + '.',
    ]) + '<p>See all <a href="serums.html">professional serums</a>, or compare the 37 Hydrojelly formulas in our <a href="best-hydrojelly-masks/">Hydrojelly buyer\'s guide</a>.</p>'
    ) + sec('Want the professional version?', FIND_FACIAL + '<p>WhatsApp us your area or nearest MRT station and we will suggest a partner close to you in Singapore.</p>'
    ) + sec('Questions people ask', faq_block(amp_faqs)) + related(['howto', 'guide', 'spa', 'hydrating']) + sec(
        'Run a spa, clinic or salon?', '<p>Stock professional serums in back-bar sizes and pair them with Hydrojelly Masks for a facial clients remember. <a href="' + amp_utm + '">Open a Singapore trade account</a> for trade pricing and samples, or WhatsApp +65 9693 8980. Training is available on request. In Malaysia, see <a href="my/">how to order from Malaysia</a>.</p>'
    ) + cta('Get trade pricing for serums and masks', 'Tell us your business name and the facials you offer, and we will suggest serum and Hydrojelly pairings and send trade pricing. Samples are available on request.',
        "Hi ESTHEMAX, I read your ampoule vs serum guide and would like trade pricing for serums and Hydrojelly Masks.", 'ampoule vs serum article'),
))

# 22. Glass skin facial. Keywords: "glass skin" (Google SG 390/mo KD 14; MY 880/mo KD 8), "glass skin facial"
# (SG 70/mo, MY 50/mo), "glass skin facial singapore". SERP (SG, 9 Dec 2026): map pack of Korean facial salons,
# Lemon8, a medical clinic, Lifestyle Asia, Facebook (BB Glow), Her World (Rejuran). PAA: "What is a glass skin facial?".
# Cosmetic wording only; medical "glass skin" procedures (skin boosters, BB Glow, lasers) are out of scope.
glass_utm = 'trade/?utm_source=website&amp;utm_medium=blog&amp;utm_campaign=glass-skin-facial-singapore'
glass_faqs = [
    ('What is a glass skin facial?', 'A glass skin facial is a professional facial designed for the Korean "glass skin" look: skin that looks smooth, clear, plump with hydration and naturally luminous. It combines gentle cleansing and exfoliation, layers of hydration, facial massage and a Hydrojelly Mask. It is a cosmetic facial with no needles.'),
    ('How long does the glass skin look last after a facial?', 'Skin usually looks its most radiant straight after the facial and in the days that follow. How long the look lasts depends on your skin and your daily routine, especially gentle cleansing, a moisturiser and daily sunscreen.'),
    ('Is a glass skin facial suitable for sensitive skin?', 'Often, yes, because it is built on hydration rather than strong exfoliation. Tell your therapist if your skin is sensitive or reactive, and they can choose gentler steps and a soothing mask such as the Cica Complexion Care Hydrojelly Mask.'),
    ('Is a glass skin facial the same as BB Glow or a skin booster?', 'No. Skin boosters and similar injectable or needle-based treatments are medical procedures carried out by doctors. A glass skin facial is a cosmetic facial using products on the surface of the skin. Ask a doctor about medical treatments.'),
    ('Where can I get a glass skin facial in Singapore?', 'ESTHEMAX Hydrojelly Masks are used by partner clinics, spas and salons island-wide in Singapore. WhatsApp +65 9693 8980 with your area or nearest MRT station and we will suggest a partner near you.'),
]
PAGES.append(dict(
    path='guides/glass-skin-facial-singapore/', date='2026-12-09', tag='Facial guide',
    title='Glass Skin Facial in Singapore: What to Expect | ESTHEMAX',
    desc='What a glass skin facial is, the steps behind the Korean glass skin look, how to keep the glow, and where to get one with ESTHEMAX Hydrojelly in Singapore.',
    eyebrow='Facial guide · Singapore',
    h1='Glass skin facial in Singapore: what it is and what to expect',
    intro='"Glass skin" is a Korean beauty term for skin that looks so smooth, hydrated and luminous that it seems to reflect light like glass. A glass skin facial is a professional facial built around that look: gentle cleansing and exfoliation, layers of hydration, massage, and a Hydrojelly Mask to finish. It is a cosmetic facial, so it is about how your skin looks and feels, with no needles involved.',
    image='assets/banners/hero-lady-bg.jpg', alt='Woman with glowing, hydrated-looking skin after a facial with an ESTHEMAX Hydrojelly Mask',
    crumb='Glass skin facial in Singapore', kind='Article', faqs=glass_faqs,
    body=sec('What "glass skin" means', '<p>The glass skin look became popular through Korean skincare and is now one of the most requested facial results in Singapore. It describes four things together:</p>' + ul([
        '<strong>Smooth-looking texture</strong>, with fewer visible flakes and rough patches.',
        '<strong>Plump hydration</strong>, so skin looks bouncy rather than tight.',
        '<strong>An even-looking tone</strong>, with a clear, fresh look.',
        '<strong>A natural, dewy glow</strong>: luminous, not oily.',
    ]) + '<p>Nobody has poreless skin, and the glass skin look is a goal rather than a promise. A good facial moves skin towards it by focusing on hydration and gentle care rather than harsh treatments.</p>'
    ) + sec('What happens in a glass skin facial', '<p>Every spa has its own menu, but a glass skin facial with ESTHEMAX products usually follows these steps:</p>' + ol([
        '<strong>Skin check and cleanse.</strong> Your therapist looks at your skin and removes make-up and sunscreen with a gentle cleanser such as ' + item('normal-cleanser', 'Normal Cleanser') + '.',
        '<strong>Gentle exfoliation</strong> to smooth the surface, for example ' + item('enzyme-powder', 'Enzyme Powder') + ' or ' + item('lemon-soft-peeling-gel', 'Lemon Soft Peeling Gel') + '.',
        '<strong>Toner</strong> such as ' + item('moisture-skin-solution', 'Moisture Skin Solution') + ' to prepare the skin.',
        '<strong>Hydration layer.</strong> A hyaluronic acid serum such as ' + item('hyaluronic-acid-100', 'Hyaluronic Acid 100') + ', pressed in with the hands.',
        '<strong>Facial massage</strong> with a cream such as ' + item('collagen-massage-cream', 'Collagen Massage Cream') + ', which relaxes the face and gives a fresh look.',
        '<strong>Hydrojelly Mask.</strong> Mixed fresh with water, smoothed over the serum and left for at least 15 minutes. As it sets it forms a seal over the skin, then peels off in one piece to reveal the glow.',
        '<strong>Dewy finish.</strong> A light cream such as ' + item('electrolyte-dewy-cream', 'Electrolyte Dewy Cream') + ', and ' + item('sun-spf50', 'Sun SPF 50+') + ' for daytime.',
    ])) + sec('The Hydrojelly Masks therapists choose for the glass skin look', '<p>The mask is the step that brings the look together. ESTHEMAX created Hydrojelly, the first peel-off mask formulated with added electrolytes, and these formulas are popular for a glass skin facial:</p>' + ul([
        mask('Hyaluronic Acid') + ': for skin that feels dry or dull.',
        mask('Radiance Biotin') + ': for skin that looks dull, with uneven-looking texture.',
        mask('Illuminating Orange') + ': for a brighter, more radiant-looking complexion.',
        mask('Brightening Complex') + ': for a more even-looking skin tone.',
    ]) + '<p>Your therapist may mix and match by area or choose another of the 37 formulas for your skin. Compare them in our <a href="best-hydrojelly-masks/">Hydrojelly buyer\'s guide</a> or see the <a href="hydrojelly-collection.html">full Hydrojelly collection</a>.</p>'
    ) + sec('Glass skin facial vs medical "glass skin" treatments', '<p>Some clinics in Singapore use the words "glass skin" for medical procedures such as skin boosters, needle-based treatments or lasers. Those are carried out by doctors, and you should ask a doctor about them. This guide is about the cosmetic glass skin facial offered by spas and salons, which uses products on the surface of the skin only.</p>'
    ) + sec('Keeping the glow in Singapore\'s climate', ul([
        '<strong>Cleanse gently</strong> morning and night. Stripping cleansers leave skin tight and dull-looking.',
        '<strong>Hydrate in layers</strong>, especially if you spend long hours in air-conditioning.',
        '<strong>Wear sunscreen every day.</strong> UV exposure is one of the biggest reasons skin looks uneven.',
        '<strong>Do not over-exfoliate.</strong> Exfoliating too often works against the smooth, calm look.',
        '<strong>Plan facials ahead of big days.</strong> Chinese New Year falls on 6 and 7 February 2027, and pre-festive slots fill up early. A facial a few days before an event lets skin settle and glow.',
    ]) + '<p>Your therapist will suggest how often to come back, based on your skin and routine.</p>'
    ) + sec('Where to get a glass skin facial in Singapore', FIND_FACIAL + '<p>WhatsApp us your area or nearest MRT station and ask for a hydrating facial with an ESTHEMAX Hydrojelly Mask, and we will suggest a partner close to you. See also our <a href="guides/korean-facial-singapore/">Korean facial guide</a> and the <a href="skin-concerns/hydrating-facial/">hydrating facial</a>.</p>'
    ) + sec('Questions clients ask', faq_block(glass_faqs)) + related(['korean', 'hydrating', 'brightening', 'pdrn']) + sec(
        'Run a spa or salon?', '<p>Clients are searching for glass skin facials. Build one around ESTHEMAX serums and Hydrojelly Masks. <a href="' + glass_utm + '">Open a Singapore trade account</a> for trade pricing and samples, or WhatsApp +65 9693 8980. In Malaysia, see <a href="my/">how to order from Malaysia</a>.</p>'
    ) + cta('Find a glass skin facial near you', 'Tell us your area in Singapore, and we will suggest a partner clinic, spa or salon that uses ESTHEMAX Hydrojelly Masks.',
        "Hi ESTHEMAX, I'd like a glass skin facial with a Hydrojelly Mask. Which partner is near me?", 'glass skin facial article'),
))


# 23. Salon supplies Singapore (B2B, Tue 15 Dec 2026). Google SG, 13 Dec 2026: "salon supplies singapore" 40/mo,
# KD 49, up 67% month on month; esthemax.com.sg not ranking. SERP: hair-product local pack (Lux Select, Trend Supply,
# Top Secret), singaporeshoppingmall.com directory, Paragon Traders (equipment), Beauty Garage (hair salon), Parlour
# Supply. Nobody covers the skincare a beauty salon needs to offer facials, so this article targets that gap and
# links to the spa supplies checklist (treatment-room angle) to avoid cannibalisation.
salon_utm = 'trade/?utm_source=website&amp;utm_medium=blog&amp;utm_campaign=salon-supplies-singapore'
salon_faqs = [
    ('Where can beauty salons buy professional skincare in Singapore?', 'From an official distributor that keeps stock in Singapore. ESTHEMAX Singapore Pte Ltd, 2 Jurong East Street 21, #04-13A IMM Building, Singapore 609601, is the official ESTHEMAX distributor for Singapore and Malaysia and supplies beauty salons, spas and clinics island-wide.'),
    ('What skincare does a salon need to start offering facials?', 'A gentle cleanser, a toner, a light exfoliant, one or two serums, a professional mask, a massage or finishing cream and sunscreen. Start small with products that suit most skin types, then add formulas as your facial menu grows.'),
    ('Do salons need a licence to sell or use cosmetic products?', 'In Singapore, the company that supplies a cosmetic product must notify HSA before it is sold. Salons should buy from suppliers who have done this, and keep the wording they use with clients cosmetic. Ask your supplier to confirm notification for each product.'),
    ('Can I try products before I stock them?', 'Yes. Samples are available on request for salons, spas and clinics, so your team can test texture, scent and fit with your services first.'),
    ('Do you supply beauty salons in Malaysia?', 'Yes. ESTHEMAX Singapore supplies salons, spas and clinics in both West and East Malaysia from our Singapore office.'),
]
PAGES.append(dict(
    path='guides/salon-supplies-singapore/', date='2026-12-13', tag='For spas &amp; clinics',
    title='Salon Supplies Singapore: Skincare to Add Facials | ESTHEMAX',
    desc='Adding facials to your salon? The skincare a Singapore beauty salon needs, how to buy it safely, and a starter kit from the ESTHEMAX distributor.',
    eyebrow='Guide for salons · Singapore',
    h1='Salon supplies in Singapore: the skincare you need to add facials',
    intro='Most salon supplies in Singapore are hair products, nail tools and equipment. If your salon wants to add facials, you also need professional skincare: a cleanser, toner, exfoliant, serum, mask, finishing cream and sunscreen, in back-bar sizes. Buy it from an official distributor with local stock, samples and training. ESTHEMAX Singapore supplies beauty salons island-wide from IMM Building, Jurong East.',
    image='assets/banners/menu-jars.jpg', alt='ESTHEMAX professional skincare and Hydrojelly Mask jars ready for a salon facial',
    crumb='Salon supplies in Singapore', kind='Article', faqs=salon_faqs,
    body=takeaways([
        'Salon supplies cover hair, nails, equipment and skincare. Facials need the skincare group.',
        'A starter facial kit has seven steps: cleanse, tone, exfoliate, serum, mask, cream and SPF.',
        'Buy from a supplier that has notified each cosmetic product to HSA and gives samples and training.',
        'A Hydrojelly Mask is an easy add-on that turns a short facial into a memorable one.',
    ]) + sec('What counts as salon supplies?', '<p><strong>Salon supplies</strong> are the products and tools a beauty or hair salon uses on clients and sells over the counter. In Singapore searches they fall into four groups:</p>' + ul([
        '<strong>Hair:</strong> colour, treatments, shampoos and styling products.',
        '<strong>Nails and lashes:</strong> gels, polish, tools and disinfectants.',
        '<strong>Equipment and furniture:</strong> beds, trolleys, steamers, towels and lamps.',
        '<strong>Professional skincare:</strong> the products used in facials, also called back-bar products.',
    ]) + '<p>Hair and equipment suppliers are easy to find. In contrast, professional skincare for facials is harder to source, because it should come from a brand\'s official distributor. This guide covers that group. If you run a dedicated facial room, see our <a href="guides/spa-supplies-singapore/">spa supplies checklist</a> as well.</p>'
    ) + sec('A starter facial kit for a beauty salon', '<p>You do not need a full spa range to start. One product per step, in professional sizes, lets every therapist give the same facial:</p>' + table(
        ['Step', 'What it does', 'ESTHEMAX example'],
        [
            ['1. Cleanse', 'Removes make-up, sunscreen and sweat', item('normal-cleanser', 'Normal Cleanser') + ' (1,000 mL, all skin types)'],
            ['2. Tone', 'Refreshes and preps the skin', item('moisture-skin-solution', 'Moisture Skin Solution') + ' (1,000 mL)'],
            ['3. Exfoliate', 'Smooths the surface for a fresh look', item('enzyme-powder', 'Enzyme Powder') + ' or ' + item('lemon-soft-peeling-gel', 'Lemon Soft Peeling Gel')],
            ['4. Serum', 'Tailors the facial to the skin', item('hyaluronic-acid-100', 'Hyaluronic Acid 100') + ' or ' + item('hydro-serum', 'Hydro Serum') + ' (100 mL)'],
            ['5. Mask', 'The step clients remember', mask('Hyaluronic Acid') + ' or ' + mask('Cica Complexion Care') + ' Hydrojelly Mask'],
            ['6. Cream', 'Massage and finish', item('collagen-massage-cream', 'Collagen Massage Cream') + ' or ' + item('electrolyte-dewy-cream', 'Electrolyte Dewy Cream')],
            ['7. Protect', 'Finishes every daytime facial', item('sun-spf50', 'Sun SPF 50+')],
        ]) + '<p>Specifically, start with formulas that suit most skin types, then add masks for specific goals once you know what your clients ask for. Compare all 37 Hydrojelly formulas in our <a href="best-hydrojelly-masks/">Hydrojelly buyer\'s guide</a>.</p>'
    ) + sec('Three easy ways to add facials to a salon menu', ol([
        '<strong>Express facial.</strong> Cleanse, tone, serum and a Hydrojelly Mask. It fits between hair or nail appointments and needs only a reclining chair.',
        '<strong>Mask add-on.</strong> Offer a Hydrojelly Mask as an upgrade to an existing service, for example during hair colour processing time if your set-up allows it.',
        '<strong>Signature facial.</strong> The full seven steps with massage, for salons with a quiet room and a trained therapist.',
    ]) + '<p>However you start, train your team on the same steps. Our <a href="guides/how-to-use-hydrojelly-mask/">Hydrojelly Mask how-to</a> shows the mixing and application method, and we offer <a href="training/">training on request</a>.</p>'
    ) + sec('How to buy salon skincare safely in Singapore', ul([
        '<strong>Check HSA notification.</strong> Cosmetic products must usually be notified to the Health Sciences Authority by the supplier before they are sold in Singapore. Notification is not an approval, and the supplier stays responsible for the product (' + ext(HSA_OVERVIEW, 'HSA: regulatory overview of cosmetic products') + ').',
        '<strong>Keep claims cosmetic.</strong> Salon menus and posts should describe how skin looks and feels, not medical results. Claims for cosmetics follow the ' + ext(ASEAN_CLAIMS, 'ASEAN Cosmetic Claims Guideline') + ' and the Singapore Code of Advertising Practice.',
        '<strong>Buy from the official distributor.</strong> You get genuine stock, correct labels and a local team to call. HSA also reminds suppliers of their duties in its ' + ext(HSA_SUPPLIER_ADVISORY, 'advisory for suppliers of cosmetic products') + '.',
        '<strong>Ask for samples and training</strong> before you commit, so your team is confident on day one.',
        '<strong>Check storage.</strong> Powders, serums and creams should be kept cool and dry, which matters in Singapore\'s humidity.',
    ])) + sec('Plan stock before the festive season', '<p>December and the weeks before Chinese New Year (6 and 7 February 2027) are busy for beauty salons. Therefore, if you plan to launch facials or a festive mask add-on, tell us early so we can confirm stock and delivery with you. Trade pricing and samples are on request; we do not publish a minimum order because it depends on your business.</p>'
    ) + sec('Questions salon owners ask', faq_block(salon_faqs)) + related(['spa', 'supplier', 'guide', 'howto']) + sec(
        'Open a trade account', '<p>ESTHEMAX Singapore Pte Ltd has been the official ESTHEMAX distributor for Singapore and Malaysia since 2020. <a href="' + salon_utm + '">Open a Singapore trade account</a> for trade pricing and samples, or WhatsApp +65 9693 8980. In Malaysia, see <a href="my/">how to order from Malaysia</a>.</p>'
    ) + cta('Get a salon starter kit quote', 'Tell us your salon name and the services you offer, and we will suggest a starter facial kit and send trade pricing. Samples are available on request.',
        "Hi ESTHEMAX, I run a beauty salon and would like trade pricing for a starter facial kit.", 'salon supplies guide'),
))

# 24. What to do after a facial (consumer, Thu 17 Dec 2026). Planned week-3 keyword "acne facial singapore" is owned
# by /skin-concerns/acne-prone-skin-facial/, so this week uses facial aftercare. Google SG, 13 Dec 2026:
# "what to do after facial" 20/mo KD 36 (Nov searches up 200% vs Oct), "what to do after a facial" 20/mo;
# esthemax.com.sg not ranking. SERP: AI Overview, beautyaffairs.sg, Pinterest, Mamamia, BodyB Spa, a Facebook post.
# PAA: what to do and not to do after a facial; how many days to get glow after facial; should I break out after a facial.
after_utm = 'trade/?utm_source=website&amp;utm_medium=blog&amp;utm_campaign=what-to-do-after-a-facial'
after_faqs = [
    ('What should you not do after a facial?', 'For the first day or two, avoid strong exfoliants and retinoid products, saunas and hot yoga, long sun exposure, swimming in chlorinated pools and picking at your skin. Your therapist may add advice for the facial you had.'),
    ('Can I wear make-up after a facial?', 'Many therapists suggest waiting until the evening or the next morning, so your skin can settle and keep the serum and mask benefits. If you need make-up the same day, use clean brushes and a light layer.'),
    ('How many days does it take to see the glow after a facial?', 'Skin usually looks fresh and more radiant straight after a facial, especially after a Hydrojelly Mask. Some people find their skin looks its best over the next day or two as it settles. A simple routine at home helps the look last.'),
    ('Is it normal to break out after a facial?', 'A few small spots can sometimes appear after a facial, especially if extractions were done. Keep your routine gentle and avoid picking. If your skin feels sore, hot or uncomfortable, contact your therapist, and see a doctor if it does not settle.'),
    ('Can I exercise after a facial?', 'Light activity is fine for most people. Avoid heavy sweating for the rest of the day if you can, and wash your face gently as soon as possible after a workout.'),
]
PAGES.append(dict(
    path='guides/what-to-do-after-a-facial/', date='2026-12-13', tag='Facial guide',
    title='What to Do After a Facial in Singapore | ESTHEMAX',
    desc='What to do after a facial: the first 48 hours, sunscreen in Singapore, make-up, exercise and a simple routine to keep the Hydrojelly Mask glow for longer.',
    eyebrow='Facial guide · Singapore',
    h1='What to do after a facial: aftercare tips for Singapore skin',
    intro='After a facial, keep your skin clean, hydrated and protected from the sun, and go easy on strong products and heat for the next 24 to 48 hours. In Singapore that means sunscreen every day, a gentle cleanser, a light moisturiser, and no saunas, hot yoga or harsh scrubs for a day or two. These simple steps help the fresh, glowing look from your facial last longer.',
    image='assets/banners/hero-lady-bg.jpg', alt='Woman with fresh, hydrated-looking skin after a facial with an ESTHEMAX Hydrojelly Mask',
    crumb='What to do after a facial', kind='Article', faqs=after_faqs,
    body=takeaways([
        'Keep the next 24 to 48 hours gentle: clean, hydrate, protect.',
        'Wear broad-spectrum sunscreen, SPF 30 or higher, and reapply when outdoors.',
        'Skip strong actives, heat and heavy sweating for a day or two.',
        'Follow any extra advice your therapist gives for your facial.',
    ]) + sec('Why aftercare matters', '<p><strong>Facial aftercare</strong> is the simple routine you follow in the hours and days after a professional facial. During a facial your skin is cleansed, exfoliated, massaged and hydrated, often finished with a mask such as a Hydrojelly Mask. Afterwards, however, your skin can feel more sensitive than usual for a short time. Gentle care keeps it comfortable. In addition, it helps the fresh, hydrated look stay.</p>'
    ) + sec('The first 48 hours: do and avoid', table(
        ['Do', 'Avoid'],
        [
            ['Cleanse gently with lukewarm water and a mild cleanser, then pat dry', 'Scrubs, exfoliating acids and retinoid products'],
            ['Use a light moisturiser or hydrating serum', 'Saunas, steam rooms, hot yoga and very hot showers'],
            ['Wear sunscreen and stay in the shade at midday', 'Long sun exposure, especially between 11 am and 3 pm'],
            ['Drink water and sleep on a clean pillowcase', 'Picking or squeezing spots'],
            ['Ask your therapist if anything feels uncomfortable', 'Trying several new products at once'],
        ]) + '<p>The American Academy of Dermatology recommends washing with lukewarm water, using your fingertips rather than a washcloth, and patting dry with a soft towel (' + ext(AAD_FACE_WASH, 'AAD: face washing 101') + '). Likewise, that gentle approach suits the days after a facial.</p>'
    ) + sec('Sunscreen after a facial in Singapore', '<p>Freshly exfoliated skin needs good sun protection. Moreover, Singapore\'s UV levels are high all year. The National Environment Agency notes that UV levels typically reach Very High and Extreme in the four hours between 11 am and 3 pm on days with little cloud (' + ext(NEA_UV, 'NEA: UV index') + ').</p>' + ul([
        'Use a broad-spectrum sunscreen with SPF 30 or higher (' + ext(AAD_SUNSCREEN, 'AAD: how to apply sunscreen') + ').',
        'Apply at least a teaspoon for the face and neck.',
        'Reapply every two hours outdoors, and after sweating or swimming.',
    ]) + '<p>For this reason, many ESTHEMAX partner spas finish daytime facials with ' + item('sun-spf50', 'Sun SPF 50+') + '.</p>'
    ) + sec('Your evening routine after a facial', ol([
        '<strong>Cleanse gently</strong> to remove sunscreen and sweat. If you wore make-up, see our guide to <a href="guides/double-cleansing/">double cleansing</a>.',
        '<strong>Hydrate</strong> with a simple serum, for example one with hyaluronic acid.',
        '<strong>Moisturise</strong> with a light cream that suits the humidity.',
        '<strong>Leave out strong actives</strong> such as exfoliating acids and retinoids for a day or two, unless your therapist says otherwise.',
    ])) + sec('Make-up, exercise and swimming', ul([
        '<strong>Make-up:</strong> many therapists suggest waiting until the evening or next morning. Use clean brushes and a light layer if you need it sooner.',
        '<strong>Exercise:</strong> light activity is fine. Wash your face gently as soon as you can after heavy sweating.',
        '<strong>Swimming:</strong> wait a day before chlorinated pools, and wear sunscreen at outdoor pools.',
    ])) + sec('How the Hydrojelly Mask helps your glow', '<p>Many Singapore spas finish a facial with an ESTHEMAX Hydrojelly Mask. It is mixed fresh with water, smoothed over the serum and peels off in one piece after about 15 minutes, leaving skin feeling cool, soft and hydrated. Popular finishing formulas include the ' + mask('Intensive Aftercare') + ', ' + mask('Hyaluronic Acid') + ' and ' + mask('Blue Glacier Cryo') + '. Read <a href="guides/why-mask-after-facial/">why a mask after a facial matters</a>, or compare formulas in our <a href="best-hydrojelly-masks/">Hydrojelly buyer\'s guide</a>.</p>'
    ) + sec('Planning facials before Christmas and Chinese New Year', '<p>If you want fresh-looking skin for a festive event, book your facial a few days before rather than on the day. That way, your skin has time to settle. Chinese New Year falls on 6 and 7 February 2027, and pre-festive slots fill up early.</p>'
    ) + sec('Where to get a facial with ESTHEMAX in Singapore', FIND_FACIAL + '<p>WhatsApp us your area or nearest MRT station and we will suggest a partner near you.</p>'
    ) + sec('Questions clients ask', faq_block(after_faqs)) + related(['whymask', 'glass', 'korean', 'hydrating']) + sec(
        'Run a spa, clinic or salon?', '<p>Give clients an aftercare card and finish every facial with a Hydrojelly Mask and SPF. <a href="' + after_utm + '">Open a Singapore trade account</a> for trade pricing and samples, or WhatsApp +65 9693 8980. In Malaysia, see <a href="my/">how to order from Malaysia</a>.</p>'
    ) + cta('Find a facial near you', 'Tell us your area in Singapore and we will suggest a partner clinic, spa or salon that uses ESTHEMAX Hydrojelly Masks.',
        "Hi ESTHEMAX, I'd like a facial with a Hydrojelly Mask. Which partner is near me?", 'facial aftercare article'),
))

# 25. Double cleansing (skincare explained, Sat 19 Dec 2026). Google SG, 13 Dec 2026: "double cleansing" 170/mo KD 2,
# "double cleanse" 170/mo KD 2; esthemax.com.sg not ranking. SERP: Allure, CeraVe, Skincare.com, Fresh,
# Cleveland Clinic, NYT Wirecutter, Medik8; shopping packs. PAA: what is the double cleanse method, is it good to
# double cleanse every day, can I use micellar water as a double cleanser, who should avoid double cleansing.
# ESTHEMAX has no oil cleanser in its range, so the article does not claim one.
dc_utm = 'trade/?utm_source=website&amp;utm_medium=blog&amp;utm_campaign=double-cleansing'
dc_faqs = [
    ('What is the double cleanse method?', 'Double cleansing means washing your face twice in one routine: first with an oil-based cleanser, balm or make-up remover to lift sunscreen and make-up, then with a water-based cleanser to remove what is left, such as sweat and dirt.'),
    ('Is it good to double cleanse every day?', 'Most people only need to double cleanse in the evening, and only on days they wore sunscreen or make-up. In the morning one gentle cleanse is usually enough. If your skin feels tight or dry, cleanse less.'),
    ('Can I use micellar water as a first cleanse?', 'Yes. Micellar water is a common first step for light make-up and sunscreen. Follow it with a gentle water-based cleanser and rinse.'),
    ('Who should avoid double cleansing?', 'People with dry or sensitive skin, and anyone who does not wear make-up or water-resistant sunscreen, may do better with one gentle cleanse. Washing too much can leave skin dry and irritated.'),
    ('Do therapists double cleanse in a facial?', 'Yes, in most professional facials. The therapist removes make-up and sunscreen first, then cleanses again so the skin is clean before exfoliation, serum and a Hydrojelly Mask.'),
]
PAGES.append(dict(
    path='guides/double-cleansing/', date='2026-12-13', tag='Skincare explained',
    title='Double Cleansing: What It Is and How to Do It | ESTHEMAX',
    desc='Double cleansing explained: what it is, who needs it in Singapore\'s humidity, how to do it step by step, and why therapists double cleanse before a facial.',
    eyebrow='Skincare explained · Singapore',
    h1='Double cleansing: what it is and how to do it',
    intro='Double cleansing means washing your face twice in one routine: first with an oil-based cleanser or make-up remover, then with a gentle water-based cleanser. The first step lifts sunscreen, make-up and oil; the second removes sweat and dirt. In Singapore, where most people wear sunscreen daily, it is most useful in the evening, while dry or sensitive skin may only need one gentle cleanse.',
    image='assets/banners/hero-resource.jpg', alt='Mixing bowl with pink ESTHEMAX Hydrojelly Mask, towel and spatula ready after the cleansing step of a facial',
    crumb='Double cleansing', kind='Article', faqs=dc_faqs,
    body=takeaways([
        'First cleanse: oil, balm or micellar water for sunscreen and make-up.',
        'Second cleanse: a gentle water-based cleanser for sweat and dirt.',
        'Usually an evening step; one gentle cleanse is enough in the morning.',
        'Dry or sensitive skin may do better with one cleanse.',
    ]) + sec('What is double cleansing?', '<p><strong>Double cleansing</strong> is a two-step cleansing method that came from Korean and Japanese skincare. Oil dissolves oil. As a result, an oil-based first cleanse breaks down water-resistant sunscreen, long-wear make-up and excess sebum. A water-based second cleanse then rinses away sweat, dirt and any residue. Cleveland Clinic describes it as "cleansing your face twice, first with an oil-based product" followed by a water-based cleanser (' + ext(CC_DOUBLE, 'Cleveland Clinic: double cleansing explained') + ').</p>'
    ) + sec('First cleanse vs second cleanse', table(
        ['', 'First cleanse', 'Second cleanse'],
        [
            ['Removes', 'Sunscreen, make-up, excess oil', 'Sweat, dirt, leftover residue'],
            ['Typical products', 'Cleansing oil, balm, micellar water or make-up remover', 'Gel, foam, cream or milk cleanser'],
            ['How to use', 'Massage onto dry skin, then emulsify with water and rinse', 'Lather with lukewarm water, rinse and pat dry'],
            ['Time', 'About 60 seconds', 'About 30 to 60 seconds'],
        ])
    ) + sec('Who needs to double cleanse in Singapore?', '<p>Double cleansing is most helpful if you wear make-up or water-resistant sunscreen (' + ext(CC_DOUBLE, 'Cleveland Clinic') + '). In Singapore\'s heat and humidity, that includes many people who reapply sunscreen during the day. However, it is less necessary if:</p>' + ul([
        'you do not wear make-up and use a light, non-water-resistant sunscreen;',
        'your skin is dry or sensitive and feels tight after washing;',
        'you are in the first day or two after a professional facial (see <a href="guides/what-to-do-after-a-facial/">what to do after a facial</a>).',
    ]) + '<p>Cleveland Clinic also warns that over-washing can lead to dryness and irritation. Similarly, a 2022 scientific review of skin cleansers notes that harsh soaps used again and again can leave skin dry, rough and scaly (' + ext(PMC_CLEANSING, 'Molecules, 2022: soaps and syndets') + '). In other words, more cleansing is not always better, and the gentleness of the second cleanser matters.</p>'
    ) + sec('How to double cleanse, step by step', ol([
        '<strong>Start with dry hands and a dry face.</strong> Massage an oil or balm cleanser over the skin. In particular, cover the hairline and jaw, where sunscreen collects.',
        '<strong>Emulsify.</strong> Add a little lukewarm water so the oil turns milky, then rinse.',
        '<strong>Second cleanse.</strong> Use a gentle water-based cleanser with your fingertips, not a rough cloth.',
        '<strong>Rinse and pat dry</strong> with a soft, clean towel. The American Academy of Dermatology recommends lukewarm water and no scrubbing (' + ext(AAD_FACE_WASH, 'AAD: face washing 101') + ').',
        '<strong>Follow with toner, serum and moisturiser</strong> while the skin is still slightly damp.',
    ])) + sec('Double cleansing in a professional facial', '<p>Most professional facials begin with a double cleanse. The therapist removes make-up and sunscreen first. Then they cleanse again so the skin is clean and ready. For example, in an ESTHEMAX facial the second cleanse often uses ' + item('normal-cleanser', 'Normal Cleanser') + ', a 1,000 mL professional cleanser for all skin types, followed by ' + item('moisture-skin-solution', 'Moisture Skin Solution') + ', gentle exfoliation with ' + item('enzyme-powder', 'Enzyme Powder') + ', a serum, and a Hydrojelly Mask. Importantly, clean skin lets the serum sit evenly under the mask. See <a href="guides/how-to-use-hydrojelly-mask/">how to use a Hydrojelly Mask</a> for the full method, or compare formulas such as the ' + mask('Hyaluronic Acid') + ' and ' + mask('Cica Complexion Care') + ' in our <a href="best-hydrojelly-masks/">Hydrojelly buyer\'s guide</a>.</p>'
    ) + sec('Common double cleansing mistakes', ul([
        '<strong>Using hot water.</strong> In fact, it can leave skin feeling tight and dry.',
        '<strong>Scrubbing hard</strong> or using rough cloths every night.',
        '<strong>Double cleansing in the morning</strong> when one gentle cleanse is enough.',
        '<strong>Skipping moisturiser</strong> afterwards, even in humid weather.',
        '<strong>Choosing a harsh second cleanser.</strong> Notably, if skin squeaks or feels tight, switch to a gentler one.',
    ])) + sec('Questions people ask', faq_block(dc_faqs)) + related(['ampoule', 'aftercare', 'howto', 'glass']) + sec(
        'Run a spa, clinic or salon?', '<p>A clean start makes every facial better. Therefore, stock professional cleansers, toners and Hydrojelly Masks in back-bar sizes. <a href="' + dc_utm + '">Open a Singapore trade account</a> for trade pricing and samples, or WhatsApp +65 9693 8980. In Malaysia, see <a href="my/">how to order from Malaysia</a>.</p>'
    ) + cta('Get trade pricing for cleansers and masks', 'Tell us your business name and the facials you offer, and we will suggest a cleansing and Hydrojelly set and send trade pricing. Samples are available on request.',
        "Hi ESTHEMAX, I read your double cleansing guide and would like trade pricing for cleansers and Hydrojelly Masks.", 'double cleansing article'),
))

# 25. Spa supplies Malaysia (B2B, cycle week 4 Malaysia post, Tue 22 Dec 2026). Google MY, 20 Dec 2026:
# "spa supplies malaysia" 10/mo; "spa supplies" / "spa supplier" 20/mo (Nov 50); esthemax.com.sg not ranking.
# SERP: AI Overview, Beauty Garage MY (hair/salon), Cemara Ayu (hotel and spa amenities), a pool-shop local pack,
# The Spa Shop (Langkawi), Hair World, CT Hardware (pool and spa equipment), Mee Teck Beauty, Fabullite (OEM).
# No page covers the professional skincare a Malaysian facial room needs, so this article targets that gap.
# /my/ owns "beauty supplier malaysia"; this guide links to it, and to the Singapore spa supplies checklist.
NPRA_NOTIFICATION = 'https://www.npra.gov.my/index.php/en/component/content/article/147-english/guidelines-cosmetic/1595-2-0-cosmetic-notification.html'
MOH_COSMETICS_DATA = 'https://data.moh.gov.my/data-catalogue/cosmetic_notifications'
spamy_utm = 'trade/?utm_source=website&amp;utm_medium=blog&amp;utm_campaign=spa-supplies-malaysia'
spamy_faqs = [
    ('Where can spas in Malaysia buy professional facial products?', 'From the brand\'s official distributor. ESTHEMAX Singapore Pte Ltd is the official ESTHEMAX distributor for Singapore and Malaysia, and supplies spas, clinics and salons in West and East Malaysia, including Kuala Lumpur, Selangor, Johor Bahru, Penang, Sabah and Sarawak.'),
    ('Do cosmetic products need NPRA notification in Malaysia?', 'Yes. The notification holder must notify each cosmetic product to the Director of Pharmaceutical Services before it is manufactured, sold, supplied or imported, and a notification is valid for two years. Ask your supplier for the notification number of each product you stock.'),
    ('Can a Singapore company supply my spa in Malaysia?', 'Yes. ESTHEMAX Singapore supplies Malaysian spas, clinics and salons from our Singapore office. We confirm each order and its delivery details with you directly.'),
    ('Can I get samples before I order?', 'Yes. Samples are available on request for spas, clinics and salons, so your therapists can try a formula before you stock it.'),
    ('What is the minimum order for Malaysian spas?', 'We do not publish a minimum order, because it depends on your business. Message us on WhatsApp +65 9693 8980 with your business name and we will send our trade price list.'),
]
PAGES.append(dict(
    path='guides/spa-supplies-malaysia/', date='2026-12-20', tag='For spas &amp; clinics',
    title='Spa Supplies Malaysia: Facial Room Checklist | ESTHEMAX',
    desc='The professional skincare a Malaysian spa needs for facials, how to check NPRA notification, and how to order from the official ESTHEMAX distributor.',
    eyebrow='Guide for spas and clinics · Malaysia',
    h1='Spa supplies in Malaysia: a facial treatment-room checklist',
    intro='A spa in Malaysia needs one product for each facial step: a cleanser, toner, exfoliant, serum, mask, massage cream and sunscreen, in professional sizes. Buy them from an official distributor whose products are notified to NPRA, and who offers samples and training. ESTHEMAX Singapore is the official ESTHEMAX distributor for Malaysia and supplies spas in West and East Malaysia.',
    image='assets/banners/wholesale-jars.jpg', alt='ESTHEMAX professional skincare jars for a spa facial room in Malaysia',
    crumb='Spa supplies in Malaysia', kind='Article', faqs=spamy_faqs,
    body=takeaways([
        'Facial spa supplies are the skincare used on clients, not the beds, towels or pool equipment.',
        'A facial room needs seven steps: cleanse, tone, exfoliate, serum, mask, cream and SPF.',
        'In Malaysia, each cosmetic product must be notified to NPRA before it is sold or supplied.',
        'ESTHEMAX Singapore supplies West and East Malaysia, with samples and training on request.',
    ]) + sec('What are spa supplies?', '<p><strong>Spa supplies</strong> are the products, tools and equipment a spa uses to run its treatments. In Malaysian search results they cover four very different groups:</p>' + ul([
        '<strong>Equipment and furniture:</strong> facial beds, steamers, trolleys and lamps.',
        '<strong>Amenities and linen:</strong> towels, robes, slippers and hotel spa amenities.',
        '<strong>Pool and hot-tub supplies:</strong> chemicals and pumps, which share the word "spa".',
        '<strong>Professional skincare:</strong> the back-bar products used in facials.',
    ]) + '<p>Our methodology: we reviewed the top 10 Google Malaysia results for "spa supplies malaysia" on 20 December 2026. Three were pool and hot-tub shops, two were hair and salon suppliers, two sold hotel amenities and spa equipment, and three sold spa or skincare products. None explained what a facial room needs.</p>'
    '<p>Equipment and amenity suppliers are easy to find. Professional skincare is harder, because it should come from a brand\'s official distributor. This guide covers that group, for example the cleanser, serum and mask a therapist uses in every facial. In Singapore, see our <a href="guides/spa-supplies-singapore/">Singapore spa supplies checklist</a>.</p>'
    ) + sec('The facial treatment-room checklist', '<p>One product per step, in professional sizes, lets every therapist give the same facial:</p>' + table(
        ['Step', 'What it does', 'ESTHEMAX example'],
        [
            ['1. Cleanse', 'Removes make-up, sunscreen and sweat', item('normal-cleanser', 'Normal Cleanser') + ' (1,000 mL)'],
            ['2. Tone', 'Refreshes and preps the skin', item('moisture-skin-solution', 'Moisture Skin Solution') + ' (1,000 mL)'],
            ['3. Exfoliate', 'Smooths the surface for a fresh look', item('enzyme-powder', 'Enzyme Powder') + ' or ' + item('lemon-soft-peeling-gel', 'Lemon Soft Peeling Gel')],
            ['4. Serum', 'Tailors the facial to the skin', item('hyaluronic-acid-100', 'Hyaluronic Acid 100') + ' or ' + item('hydro-serum', 'Hydro Serum')],
            ['5. Mask', 'The step clients remember', mask('Hyaluronic Acid') + ' or ' + mask('Cica Complexion Care') + ' Hydrojelly Mask'],
            ['6. Cream', 'Massage and finish', item('collagen-massage-cream', 'Collagen Massage Cream') + ' or ' + item('electrolyte-dewy-cream', 'Electrolyte Dewy Cream')],
            ['7. Protect', 'Finishes every daytime facial', item('sun-spf50', 'Sun SPF 50+')],
        ]) + '<p>Start with formulas that suit most skin types. Then add masks for specific goals once you know what your clients ask for. Compare all 37 Hydrojelly formulas in our <a href="best-hydrojelly-masks/">Hydrojelly buyer\'s guide</a>.</p>'
    ) + sec('How to check a skincare supplier in Malaysia', ul([
        '<strong>Check NPRA notification.</strong> In Malaysia, the notification holder must notify each cosmetic product before it is manufactured, sold, supplied or imported. A notification is valid for two years (' + ext(NPRA_NOTIFICATION, 'NPRA: cosmetic notification') + ').',
        '<strong>Look up the number.</strong> The Ministry of Health publishes the full list of notified cosmetic products as open data, with the notification number, product name and holder (' + ext(MOH_COSMETICS_DATA, 'MOH: notified cosmetic products') + ').',
        '<strong>Keep claims cosmetic.</strong> Menus and posts should describe how skin looks and feels, not medical results. Cosmetic claims follow the ' + ext(ASEAN_CLAIMS, 'ASEAN Cosmetic Claims Guideline') + '.',
        '<strong>Buy from the official distributor.</strong> You get genuine stock, correct labels and a team to call.',
        '<strong>Ask for samples and training</strong> before you commit, so your therapists are confident on day one.',
        '<strong>Check storage.</strong> Powders, serums and creams should be kept cool and dry, which matters in Malaysia\'s humidity.',
    ])) + sec('How Malaysian spas order from ESTHEMAX', ol([
        '<strong>Message us.</strong> WhatsApp +65 9693 8980 with your business name, your city and the facials you offer.',
        '<strong>Get the price list and samples.</strong> We send trade pricing and can arrange samples.',
        '<strong>Confirm your order.</strong> We confirm the order and delivery details with you directly.',
    ]) + '<p>We supply Kuala Lumpur, Selangor, Johor Bahru, Penang and the rest of Peninsular Malaysia, as well as Sabah and Sarawak. More on our <a href="my/">ESTHEMAX Malaysia page</a>.</p>'
    ) + sec('Why the mask matters most', '<p>Clients rarely remember the toner, but they remember a cool mask that lifts off in one piece. That moment often turns a facial into a rebooking (see <a href="guides/why-mask-after-facial/">why a mask after a facial matters</a>). ESTHEMAX Hydrojelly is the No. 1 Hydrojelly Mask in Singapore and Malaysia: ESTHEMAX created Hydrojelly, the first peel-off mask formulated with added electrolytes, and its official distributor has supplied it here since 2020. Train your team with our <a href="guides/how-to-use-hydrojelly-mask/">Hydrojelly Mask how-to</a>.</p>'
    ) + sec('Plan stock for Chinese New Year', '<p>The weeks before Chinese New Year (6 and 7 February 2027) are busy for spas in Malaysia. If you plan festive facials, tell us early so we can confirm stock and delivery with you.</p>'
    ) + sec('Questions Malaysian spa owners ask', faq_block(spamy_faqs)) + related(['spa', 'supplier', 'guide', 'howto']) + sec(
        'Open a trade account', '<p>ESTHEMAX Singapore Pte Ltd has been the official ESTHEMAX distributor for Singapore and Malaysia since 2020. <a href="' + spamy_utm + '">Ask for a trade account</a> for trade pricing and samples, or WhatsApp +65 9693 8980.</p>'
    ) + cta('Get a facial room quote', 'Tell us your spa name, city and the facials you offer, and we will suggest a starter facial kit and send trade pricing. Samples are available on request.',
        "Hi ESTHEMAX, I run a spa in Malaysia and would like trade pricing for a facial room starter kit.", 'spa supplies malaysia guide'),
))

# ---------------------------------------------------------------------------
# Articles hub (/beauty-resource.html), sitemap.xml and llms.txt
# Every page under guides/ is an article. Running this script lists it on the Articles hub
# (static HTML, crawlable), adds it to sitemap.xml and adds it to llms.txt, so a new weekly
# article only needs a PAGES entry. Give new articles a `date` and a `tag`.
# ---------------------------------------------------------------------------

ARTICLE_TAGS = {  # tags for articles written before `tag` existed
    'guides/post-laser-skin-comfort/': 'For spas &amp; clinics',
    'guides/after-chemical-peel-care/': 'For spas &amp; clinics',
    'guides/why-mask-after-facial/': 'For spas &amp; clinics',
    'guides/hydrojelly-mask-supplier-singapore/': 'For spas &amp; clinics',
    'guides/korean-facial-singapore/': 'Facial guide',
    'guides/spa-supplies-singapore/': 'For spas &amp; clinics',
    'guides/pdrn-facial-singapore/': 'Facial guide',
    'guides/how-to-use-hydrojelly-mask/': 'For spas &amp; clinics',
}
EXTRA_ARTICLES = [  # articles not built by this script
    dict(path='best-hydrojelly-masks/', date='2026-11-29', tag='Buyer\'s guide',
         h1='Best Hydrojelly masks in Singapore',
         desc='How clinics, spas and salons in Singapore and Malaysia choose the best Hydrojelly Mask, with picks by treatment goal.',
         image='assets/banners/why-hydrojelly.jpg'),
]
HUB = 'beauty-resource.html'


def articles():
    arts = [p for p in PAGES if p['path'].startswith('guides/')] + EXTRA_ARTICLES
    return sorted(arts, key=lambda p: (p.get('date', TODAY), p['path']), reverse=True)


def fmt_date(d):
    y, m, dd = d.split('-')
    months = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
    return f'{int(dd)} {months[int(m) - 1]} {y}'


def replace_between(s, start, end, new):
    a, b = s.index(start) + len(start), s.index(end)
    return s[:a] + new + s[b:]


def build_hub():
    arts = articles()
    cards = ''.join(
        f'\n      <a class="post-card" href="/{p["path"]}">'
        f'<div class="pc-media"><img src="{p["image"]}" alt="{html.escape(strip_tags(p["h1"]))}" loading="lazy"></div>'
        f'<div class="pc-body"><div class="pc-meta"><span class="pc-tag">{p.get("tag") or ARTICLE_TAGS.get(p["path"], "Article")}</span>'
        f'<span class="pc-date">{fmt_date(p.get("date", TODAY))}</span></div>'
        f'<h3>{p["h1"]}</h3><p>{p["desc"]}</p><span class="pc-more">Read article &rarr;</span></div></a>'
        for p in arts)
    grid = f'\n    <div class="post-grid">{cards}\n    </div>\n    '
    hub_url = f'{SITE}/{HUB}'
    ld = [
        {"@context": "https://schema.org", "@type": "CollectionPage", "name": "ESTHEMAX articles", "url": hub_url,
         "inLanguage": "en-SG", "description": "Articles and guides for spas, clinics and salons in Singapore and Malaysia, and facial guides for their clients.",
         "publisher": {"@type": "Organization", "name": "ESTHEMAX Singapore Pte Ltd", "url": f"{SITE}/"},
         "mainEntity": {"@type": "ItemList", "itemListElement": [
             {"@type": "ListItem", "position": i + 1, "url": f'{SITE}/{p["path"]}', "name": strip_tags(p['h1'])} for i, p in enumerate(arts)]}},
        {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{SITE}/"},
            {"@type": "ListItem", "position": 2, "name": "Articles", "item": hub_url}]},
    ]
    ld_html = '\n' + ''.join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>\n' for x in ld)
    path = os.path.join(ROOT, HUB)
    s = open(path, encoding='utf-8').read()
    s = replace_between(s, '<!-- ARTICLES:START (generated by tools/build-keyword-pages.py) -->', '<!-- ARTICLES:END -->', grid)
    s = replace_between(s, '<!-- ARTICLES-LD:START (generated by tools/build-keyword-pages.py) -->', '<!-- ARTICLES-LD:END -->', ld_html)
    open(path, 'w', encoding='utf-8').write(s)
    print('wrote', HUB, f'({len(arts)} articles)')


def update_sitemap():
    path = os.path.join(ROOT, 'sitemap.xml')
    s = open(path, encoding='utf-8').read()
    added = []
    for p in PAGES:
        loc = f'<url><loc>{SITE}/{p["path"]}</loc></url>'
        if loc not in s:
            s = s.replace('</urlset>', f'  {loc}\n</urlset>')
            added.append(p['path'])
    open(path, 'w', encoding='utf-8').write(s)
    print('sitemap.xml: added', added or 'nothing')


def update_llms():
    path = os.path.join(ROOT, 'llms.txt')
    lines = open(path, encoding='utf-8').read().split('\n')
    added = []
    for p in articles():
        url = f'{SITE}/{p["path"]}'
        if any(f'({url})' in l for l in lines):
            continue
        last = max(i for i, l in enumerate(lines) if f'({SITE}/guides/' in l)
        lines.insert(last + 1, f'- [{strip_tags(p.get("crumb", p["h1"]))}]({url}): {strip_tags(p.get("llms", p["desc"]))}')
        added.append(p['path'])
    open(path, 'w', encoding='utf-8').write('\n'.join(lines))
    print('llms.txt: added', added or 'nothing')

# ---------------------------------------------------------------------------
# Rendering
# ---------------------------------------------------------------------------

def load_shell():
    s = open(os.path.join(ROOT, 'best-hydrojelly-masks/index.html'), encoding='utf-8').read()
    head_end = s.index('<link rel="icon"')
    head_start = s.index('<title>')
    hero_start = s.index('<section class="banner-hero">')
    main_end = s.index('</main>')
    return s[:head_start], s[head_end:hero_start], s[main_end:]


def render(p, pre, mid, post):
    url = f'{SITE}/{p["path"]}'
    crumbs = [('Home', f'{SITE}/'), (strip_tags(p['crumb']), url)]
    ld = [
        {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": n, "item": u} for i, (n, u) in enumerate(crumbs)]},
        {"@context": "https://schema.org", "@type": p['kind'], "headline": strip_tags(p['h1']), "name": strip_tags(p['h1']),
         "url": url, "datePublished": p.get('date', TODAY), "dateModified": p.get('updated', p.get('date', TODAY)), "inLanguage": "en-SG",
         "author": {"@type": "Organization", "name": "ESTHEMAX Singapore Pte Ltd", "url": f"{SITE}/"},
         "publisher": {"@type": "Organization", "name": "ESTHEMAX Singapore Pte Ltd", "logo": {"@type": "ImageObject", "url": f"{SITE}/assets/logo-esthemax.png"}},
         "image": f'{SITE}/{p["image"]}'},
    ]
    if p.get('faqs'):
        ld.append({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": strip_tags(q), "acceptedAnswer": {"@type": "Answer", "text": strip_tags(a)}} for q, a in p['faqs']]})
    head = (f'<title>{p["title"]}</title>\n'
            f'<meta name="description" content="{p["desc"]}">\n'
            f'<link rel="canonical" href="{url}">\n'
            f'<link rel="alternate" hreflang="en-SG" href="{url}">\n'
            f'<link rel="alternate" hreflang="en-MY" href="{url}">\n'
            f'<link rel="alternate" hreflang="x-default" href="{url}">\n'
            f'<meta property="og:locale" content="en_SG">\n'
            f'<meta property="og:title" content="{p["title"]}">\n'
            f'<meta property="og:description" content="{p["desc"]}">\n'
            f'<meta property="og:url" content="{url}">\n'
            f'<meta property="og:image" content="{SITE}/{p["image"]}">\n'
            + ''.join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>\n' for x in ld))
    if p.get('hero'):  # richer facial layout: own hero, own stylesheet, one wrapper around hero and main
        mid = mid.replace('</head>', '<link rel="stylesheet" href="assets/facial.css?v=1">\n</head>', 1)
        return pre + head + mid + p['hero'] + p['body'] + '  <div style="height:clamp(46px,7vh,74px)"></div>\n' + post.replace('</main>', '</main>\n</div>', 1)
    hero = (f'<section class="banner-hero">\n'
            f'  <div class="bh-bg"><img src="{p["image"]}" alt="{p["alt"]}"></div>\n'
            f'  <div class="bh-veil"></div>\n  <div class="bh-in">\n    <div class="bh-copy">\n'
            f'      <div class="eyebrow">{p["eyebrow"]}</div>\n'
            f'      <h1 data-keep-case>{p["h1"]}</h1>\n'
            f'      <p>{p["intro"]}</p>\n    </div>\n  </div>\n</section>\n\n<main>\n')
    return pre + head + mid + hero + p['body'] + '  <div style="height:clamp(46px,7vh,74px)"></div>\n' + post


def main():
    pre, mid, post = load_shell()
    for p in PAGES:
        out = os.path.join(ROOT, p['path'], 'index.html')
        os.makedirs(os.path.dirname(out), exist_ok=True)
        with open(out, 'w', encoding='utf-8') as f:
            f.write(render(p, pre, mid, post))
        print('wrote', p['path'])
    build_hub()
    update_sitemap()
    update_llms()


if __name__ == '__main__':
    main()
