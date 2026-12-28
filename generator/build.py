import json
import os
import re
import shutil
import sys
from html import escape

from content import GROUPS, SERVICES, TEAM, OFFICE_STAFF, COLLAB, STEPS_JST, STEPS_FIN
import legal

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "site")
BASE = "https://kancelariaskrzynski.pl"
TODAY = "2026-12-19"
TODAY_PL = "19.12.2026"
ASSET_V = "70"

FIRM = {
    "name": "Kancelaria Adwokacka Adwokat Aleksander Skrzyński",
    "short": "Kancelaria Skrzyński",
    "email": "sekretariat@kancelariaskrzynski.pl",
    "edor": "AE:PL-63188-74665-SFWSU-24",
    "nip": "8942551046",
    "nip_fmt": "894-255-10-46",
    "regon": "933048272",
    "regon_fmt": "933-04-82-72",
    "wpis": "OPO/ADW/239",
    "phone": "+48 602 487 342",
    "phone_href": "+48602487342",
    "offices": [
        {
            "key": "brzeg",
            "label": "Siedziba w Brzegu",
            "street": "ul. Armii Krajowej 14/8",
            "zip": "49-300",
            "city": "Brzeg",
            "region": "opolskie",
            "map": "ul. Armii Krajowej 14/8, 49-300 Brzeg",
        },
        {
            "key": "wroclaw",
            "label": "Oddział we Wrocławiu",
            "street": "ul. Piękna 23D/19",
            "zip": "50-506",
            "city": "Wrocław",
            "region": "dolnośląskie",
            "map": "ul. Piękna 23D/19, 50-506 Wrocław",
        },
    ],
}

ORG_ID = BASE + "/#legalservice"
SITE_ID = BASE + "/#website"
CTA = "Umów konsultację"
DISCLAIMER = "Informacje na tej stronie mają charakter ogólny i nie zastępują porady prawnej w konkretnej sprawie."

STEP_SETS = {"STEPS_JST": STEPS_JST, "STEPS_FIN": STEPS_FIN}
SVC = {s["slug"]: s for s in SERVICES}

MISSING = []


def nbsp_text(t):
    t = re.sub(r"(^|[\s(„>])([aiouwzAIOUWZ]) ", lambda m: m.group(1) + m.group(2) + "\u00a0", t)
    t = re.sub(r"(^|[\s(„>])([aiouwzAIOUWZ]) ", lambda m: m.group(1) + m.group(2) + "\u00a0", t)
    t = re.sub(r"(\d) (zł|r\.|proc\.|%|pkt|lat|roku|miesięcy)", lambda m: m.group(1) + "\u00a0" + m.group(2), t)
    t = re.sub(r"\b(art|ust|poz|nr|ul|Dz\.U|sygn)\. ", lambda m: m.group(1) + ".\u00a0", t)
    t = re.sub(r"(\d{1,2}\.\d{2}\.\d{4}|\d{4}) (r\.)", lambda m: m.group(1) + "\u00a0" + m.group(2), t)
    t = re.sub(r"(\d) (stycznia|lutego|marca|kwietnia|maja|czerwca|lipca|sierpnia|września|października|listopada|grudnia) (\d{4})", lambda m: m.group(1) + "\u00a0" + m.group(2) + "\u00a0" + m.group(3), t)
    return t


def nbsp(html):
    parts = re.split(r"(<[^>]*>)", html)
    return "".join(p if p.startswith("<") else nbsp_text(p) for p in parts)


def esc(s):
    return escape(s, quote=True)


def full_title(t):
    cand = t + " | Kancelaria Skrzyński"
    return cand if len(cand) <= 62 else t


def office_address_html(o):
    return f'{esc(o["street"])}, <span class="nw">{esc(o["zip"])}\u00a0{esc(o["city"])}</span>'


def phone_link(cls="btn btn-secondary"):
    if not FIRM["phone"]:
        return ""
    return f'<a class="{cls}" href="tel:{FIRM["phone_href"]}">{esc(FIRM["phone"])}</a>'


MENU_GROUPS = [
    ("Kredyty i banki", ["kredyty-frankowe", "kredyty-w-innych-walutach", "wibor", "polstr", "sankcja-kredytu-darmowego"]),
    ("Nieruchomości i budowa", ["sluzebnosc-przesylu", "gospodarka-nieruchomosciami", "umowy-o-roboty-budowlane"]),
    ("Samorząd", ["zadania-zlecone-jst", "wsparcie-finansowe-jst"]),
    ("Firmy", ["prawo-spolek", "analiza-finansowa-podmiotow"]),
    ("Spory i odszkodowania", ["sprawy-sadowe", "bledy-medyczne"]),
]

LOGO = (
    '<svg class="brand-mark" viewBox="0 0 34 40" width="34" height="40" aria-hidden="true" focusable="false">'
    '<path d="M3 39 17 3l14 36" fill="none" stroke="#112735" stroke-width="3.6"/>'
    '<path d="M11 28.5h12" fill="none" stroke="#c8a96a" stroke-width="3.6"/></svg>'
)


def brand_html():
    return (
        '<a class="brand" href="/" aria-label="Kancelaria Adwokacka Aleksander Skrzyński, strona główna">'
        + LOGO
        + '<span class="brand-text"><span class="brand-top">Kancelaria Adwokacka</span><span class="brand-name">Aleksander Skrzyński</span></span></a>'
    )


def nav_html():
    assert sorted(x for _, slugs in MENU_GROUPS for x in slugs) == sorted(s["slug"] for s in SERVICES)
    items = "".join(
        f'<div class="sub-group"><p class="sub-h">{esc(title)}</p><ul class="sub-list">'
        + "".join(f'<li><a href="/{slug}/">{esc(SVC[slug]["nav"])}</a></li>' for slug in slugs)
        + "</ul></div>"
        for title, slugs in MENU_GROUPS
    )
    return (
        '<nav id="nav" class="nav" aria-label="Główna">'
        '<button type="button" class="nav-close" aria-label="Zamknij menu"></button>'
        '<ul class="nav-list">'
        '<li class="has-sub"><button type="button" class="sub-toggle" aria-expanded="false" aria-controls="sub-uslugi">Usługi</button>'
        '<div class="sub" id="sub-uslugi"><a class="sub-all" href="/uslugi/">Wszystkie usługi</a>'
        f'<div class="sub-groups">{items}</div></div></li>'
        '<li><a href="/o-kancelarii/">O kancelarii</a></li>'
        '<li><a href="/kontakt/">Kontakt</a></li>'
        "</ul>"
        f'<a class="btn btn-primary nav-cta" href="/kontakt/">{CTA}</a>'
        "</nav>"
    )


def header_html():
    return (
        '<a class="skip-link" href="#main">Przejdź do treści</a>'
        '<header class="site-header"><div class="wrap bar">'
        + brand_html()
        +
        '<button type="button" class="nav-toggle" aria-expanded="false" aria-controls="nav"><span class="burger" aria-hidden="true"><span></span></span><span class="nav-toggle-label">Menu</span></button>'
        f"{nav_html()}"
        '<div class="nav-backdrop"></div>'
        "</div></header>"
    )


def footer_html():
    svc = "".join(f'<li><a href="/{slug}/">{esc(SVC[slug]["nav"])}</a></li>' for _, slugs in MENU_GROUPS for slug in slugs)
    off = "".join(
        f'<div><p class="f-title">{esc(o["label"])}</p><p>{office_address_html(o)}</p></div>' for o in FIRM["offices"]
    )
    phone = f'<a href="tel:{FIRM["phone_href"]}">{esc(FIRM["phone"])}</a>' if FIRM["phone"] else ""
    return (
        '<footer class="site-footer"><div class="f-main"><div class="wrap">'
        f'<div class="f-top">{brand_html()}<div class="f-contact">{phone}<a href="mailto:{FIRM["email"]}">{FIRM["email"]}</a></div></div>'
        f'<div class="f-cols">{off}'
        f'<div><p class="f-title">Dane do faktury</p><p>{esc(FIRM["name"])}<br>NIP {FIRM["nip_fmt"]}<br>REGON {FIRM["regon_fmt"]}</p></div>'
        f'<div><p class="f-title">e-Doręczenia</p><p class="f-break">{esc(FIRM["edor"])}</p></div></div>'
        f'<div class="f-services"><p class="f-title">Usługi</p><ul class="f-list f-links">{svc}</ul></div>'
        '</div></div>'
        '<div class="f-bar"><div class="wrap">'
        '<ul class="f-nav f-links">'
        '<li><a href="/o-kancelarii/">O kancelarii</a></li>'
        '<li><a href="/kontakt/">Kontakt</a></li>'
        '<li><a href="/mapa-strony/">Mapa strony</a></li>'
        '<li><a href="/polityka-prywatnosci/">Polityka prywatności</a></li>'
        '<li><a href="/polityka-cookies/">Polityka cookies</a></li>'
        '<li><a href="/deklaracja-dostepnosci/">Deklaracja dostępności</a></li>'
        '<li><button type="button" class="link-btn js-open-consent">Ustawienia cookies</button></li></ul>'
        f'<p class="f-note">Wpis na listę adwokatów prowadzoną przez Okręgową Radę Adwokacką w\u00a0Opolu, nr\u00a0{esc(FIRM["wpis"])}. {DISCLAIMER}</p>'
        f'<p class="f-copy">\u00a9 2026 {esc(FIRM["name"])}</p>'
        "</div></div></footer>"
        '<dialog id="consent-dialog" class="consent" aria-labelledby="consent-title"><form method="dialog">'
        '<h2 id="consent-title">Ustawienia cookies</h2><div id="consent-body"></div>'
        '<div class="consent-actions"><button class="btn btn-secondary" value="close">Zamknij</button></div></form></dialog>'
        '<div id="consent-banner" class="consent-banner" role="region" aria-label="Zgoda na cookies" hidden></div>'
    )


def maps_html():
    cards = []
    for o in FIRM["offices"]:
        q = o["map"].replace(" ", "+").replace("/", "%2F")
        src = f"https://maps.google.com/maps?q={q}&output=embed"
        link = f"https://www.google.com/maps/search/?api=1&amp;query={q}"
        cards.append(
            '<div class="office">'
            f'<h3>{esc(o["label"])}</h3>'
            f'<p>{office_address_html(o)}</p>'
            f'<div class="map-box" data-src="{src}" data-title="Mapa: {esc(o["label"].lower())}, {esc(o["map"])}">'
            f'<a href="{link}" rel="noopener">Pokaż na mapie Google</a></div>'
            "</div>"
        )
    return f'<div class="offices">{"".join(cards)}</div>'


def offices_section(h2="Gdzie nas znajdziesz", extra=""):
    return (
        '<section class="section section-alt"><div class="wrap">'
        f"<h2>{esc(h2)}</h2>"
        f"{maps_html()}{extra}"
        "</div></section>"
    )


TOPICS = [s["nav"] for s in SERVICES] + ["Inna sprawa"]


def form_section(topic="", heading="Napisz do nas", intro=None):
    chips = "".join(
        f'<label class="chip"><input type="radio" name="topic" value="{esc(t)}"{" checked" if t == topic else ""}><span>{esc(t)}</span></label>'
        for t in TOPICS
    )
    phone = (
        f'<a href="tel:{FIRM["phone_href"]}">{esc(FIRM["phone"])}</a>' if FIRM["phone"] else "<span>+48 000 000 000</span>"
    )
    return (
        '<section class="section" id="formularz"><div class="wrap form-wrap">'
        f'<div><h2>{esc(heading)}</h2></div>'
        '<form class="form" method="post" action="/form.php" novalidate>'
        '<ol class="form-progress" aria-hidden="true"><li>Sprawa</li><li>Opis</li><li>Kontakt</li></ol>'
        '<fieldset class="step"><legend>Czego dotyczy sprawa?</legend>'
        f'<div class="chips">{chips}</div>'
        '<div class="step-nav"><button type="button" class="btn btn-next">Dalej</button></div></fieldset>'
        '<fieldset class="step"><legend>Co się wydarzyło?</legend>'
        '<div class="field"><label for="f-msg">Opis sprawy</label><textarea id="f-msg" name="message" rows="6" required minlength="10" maxlength="4000"></textarea></div>'
        '<div class="step-nav"><button type="button" class="btn-back">Wstecz</button><button type="button" class="btn btn-next">Dalej</button></div></fieldset>'
        '<fieldset class="step"><legend>Jak się z Tobą skontaktować?</legend>'
        '<div class="field"><label for="f-name">Imię i nazwisko</label><input id="f-name" name="name" type="text" autocomplete="name" required maxlength="100"></div>'
        '<div class="field"><label for="f-email">Adres e-mail</label><input id="f-email" name="email" type="email" autocomplete="email" required maxlength="150"></div>'
        '<div class="field"><label for="f-phone">Telefon (opcjonalnie)</label><input id="f-phone" name="phone" type="tel" autocomplete="tel" inputmode="tel" maxlength="30"></div>'
        '<div class="field check"><input id="f-consent" name="consent" type="checkbox" value="1" required>'
        '<label for="f-consent">Znam <a href="/polityka-prywatnosci/">politykę prywatności</a> i zgadzam się na przetwarzanie danych w celu odpowiedzi na zapytanie.</label></div>'
        f'<div class="step-nav"><button type="button" class="btn-back">Wstecz</button><button class="btn btn-primary" type="submit" id="f-send">{CTA}</button></div></fieldset>'
        '<div class="field hp" aria-hidden="true"><label for="f-web">Nie wypełniaj tego pola</label><input id="f-web" name="website" type="text" tabindex="-1" autocomplete="off"></div>'
        '<input type="hidden" name="ts" value="">'
        '<p class="form-status" role="status" aria-live="polite"></p>'
        f'<div class="form-contact"><a href="mailto:{FIRM["email"]}">{FIRM["email"]}</a>{phone}</div>'
        "</form></div></section>"
    )


def faq_section(faq, heading="Najczęstsze pytania"):
    items = "".join(f'<details class="acc"><summary><h3>{esc(q)}</h3></summary><p>{esc(a)}</p></details>' for q, a in faq)
    return f'<section class="faq" id="faq"><h2>{esc(heading)}</h2>{items}</section>'


def steps_section(steps, heading="Jak wygląda współpraca?"):
    items = "".join(f"<li><h3>{esc(t)}</h3><p>{esc(d)}</p></li>" for t, d in steps)
    return f'<section><h2>{esc(heading)}</h2><ol class="steps">{items}</ol></section>'


def related_aside(slugs):
    links = "".join(f'<li><a href="/{s}/">{esc(SVC[s]["nav"])}</a></li>' for s in slugs)
    phone = f'<p><a href="tel:{FIRM["phone_href"]}">{esc(FIRM["phone"])}</a></p>' if FIRM["phone"] else ""
    return (
        '<aside class="side">'
        '<div class="side-box"><p class="side-title">Powiązane usługi</p>'
        f"<ul>{links}</ul></div>"
        '<div class="side-box side-contact"><p class="side-title">Kontakt</p>'
        f'{phone}<p><a href="mailto:{FIRM["email"]}">{FIRM["email"]}</a></p>'
        f'<p>{office_address_html(FIRM["offices"][0])}<br>{office_address_html(FIRM["offices"][1])}</p>'
        f'<a class="btn btn-primary" href="#formularz">{CTA}</a></div>'
        "</aside>"
    )


def org_graph():
    brzeg, wroc = FIRM["offices"]
    people = [
        ("aleksander-skrzynski", "Aleksander Skrzyński", "Adwokat"),
        ("joanna-poplonska", "Joanna Popłońska", "Radca prawny"),
        ("rafal-dobrzynski", "Rafał Dobrzyński", "Adwokat"),
    ]
    nodes = []
    org = {
        "@type": "LegalService",
        "@id": ORG_ID,
        "name": FIRM["name"],
        "alternateName": FIRM["short"],
        "url": BASE + "/",
        "email": FIRM["email"],
        "logo": {"@type": "ImageObject", "url": BASE + "/assets/img/icon-512.png", "width": 512, "height": 512},
        "image": BASE + "/assets/img/og-default.png",
        "address": {
            "@type": "PostalAddress",
            "streetAddress": brzeg["street"].replace("ul. ", ""),
            "postalCode": brzeg["zip"],
            "addressLocality": brzeg["city"],
            "addressRegion": brzeg["region"],
            "addressCountry": "PL",
        },
        "identifier": [
            {"@type": "PropertyValue", "propertyID": "NIP", "value": FIRM["nip"]},
            {"@type": "PropertyValue", "propertyID": "REGON", "value": FIRM["regon"]},
            {"@type": "PropertyValue", "propertyID": "Wpis na listę adwokatów, Okręgowa Rada Adwokacka w Opolu", "value": FIRM["wpis"]},
        ],
        "knowsAbout": [s["nav"] for s in SERVICES],
        "founder": {"@id": BASE + "/#aleksander-skrzynski"},
        "employee": [{"@id": BASE + "/#" + p[0]} for p in people],
        "department": {
            "@type": "LegalService",
            "@id": BASE + "/#oddzial-wroclaw",
            "name": FIRM["short"] + ", oddział we Wrocławiu",
            "parentOrganization": {"@id": ORG_ID},
            "address": {
                "@type": "PostalAddress",
                "streetAddress": wroc["street"].replace("ul. ", ""),
                "postalCode": wroc["zip"],
                "addressLocality": wroc["city"],
                "addressRegion": wroc["region"],
                "addressCountry": "PL",
            },
        },
        "contactPoint": {"@type": "ContactPoint", "contactType": "customer service", "email": FIRM["email"], "availableLanguage": "pl"},
    }
    if FIRM["phone"]:
        org["telephone"] = FIRM["phone"]
    branch = org.pop("department")
    org["department"] = {"@id": branch["@id"]}
    nodes.append(org)
    nodes.append(branch)
    for pid, name, job in people:
        nodes.append({"@type": "Person", "@id": BASE + "/#" + pid, "name": name, "jobTitle": job, "worksFor": {"@id": ORG_ID}})
    nodes.append(
        {"@type": "WebSite", "@id": SITE_ID, "url": BASE + "/", "name": FIRM["short"], "inLanguage": "pl", "publisher": {"@id": ORG_ID}}
    )
    return nodes


def page_graph(page):
    url = BASE + page["path"]
    nodes = org_graph()
    web = {
        "@type": page.get("webtype", "WebPage"),
        "@id": url + "#webpage",
        "url": url,
        "name": page["title"],
        "description": page["desc"],
        "inLanguage": "pl",
        "isPartOf": {"@id": SITE_ID},
        "dateModified": TODAY,
    }
    if page.get("crumbs") and len(page["crumbs"]) > 1:
        web["breadcrumb"] = {"@id": url + "#breadcrumb"}
        nodes.append(
            {
                "@type": "BreadcrumbList",
                "@id": url + "#breadcrumb",
                "itemListElement": [
                    {"@type": "ListItem", "position": i + 1, "name": n, "item": BASE + (p if p else page["path"])}
                    for i, (n, p) in enumerate(page["crumbs"])
                ],
            }
        )
    if page.get("service"):
        s = page["service"]
        sid = url + "#service"
        nodes.append(
            {
                "@type": "Service",
                "@id": sid,
                "name": s["h1"],
                "serviceType": s["nav"],
                "description": s["desc"],
                "url": url,
                "provider": {"@id": ORG_ID},
                "inLanguage": "pl",
            }
        )
        web["about"] = {"@id": sid}
    if page.get("faq"):
        nodes.append(
            {
                "@type": "FAQPage",
                "@id": url + "#faq",
                "mainEntity": [
                    {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in page["faq"]
                ],
            }
        )
        web["mainEntity"] = {"@id": url + "#faq"}
    nodes.append(web)
    return {"@context": "https://schema.org", "@graph": nodes}


def head_html(page):
    url = BASE + page["path"]
    title = page["title_full"]
    robots = "noindex,follow" if page.get("noindex") else "index,follow"
    img = BASE + "/assets/img/og-default.png"
    d = esc(page["desc"])
    t = esc(title)
    parts = [
        '<meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width, initial-scale=1">',
        f"<title>{t}</title>",
        f'<meta name="description" content="{d}">',
        f'<meta name="robots" content="{robots}">',
        f'<link rel="canonical" href="{url}">',
        '<meta name="theme-color" content="#112735">',
        '<meta property="og:type" content="website">',
        '<meta property="og:locale" content="pl_PL">',
        f'<meta property="og:site_name" content="{esc(FIRM["short"])}">',
        f'<meta property="og:title" content="{t}">',
        f'<meta property="og:description" content="{d}">',
        f'<meta property="og:url" content="{url}">',
        f'<meta property="og:image" content="{img}">',
        '<meta property="og:image:width" content="1200">',
        '<meta property="og:image:height" content="630">',
        '<meta name="twitter:card" content="summary_large_image">',
        f'<meta name="twitter:title" content="{t}">',
        f'<meta name="twitter:description" content="{d}">',
        f'<meta name="twitter:image" content="{img}">',
        '<link rel="icon" href="/favicon.ico" sizes="48x48">',
        '<link rel="icon" href="/assets/img/favicon.svg" type="image/svg+xml">',
        '<link rel="icon" href="/assets/img/favicon-32.png" type="image/png" sizes="32x32">',
        '<link rel="icon" href="/assets/img/favicon-16.png" type="image/png" sizes="16x16">',
        '<link rel="apple-touch-icon" href="/assets/img/apple-touch-icon.png">',
        '<link rel="manifest" href="/site.webmanifest">',
        f'<link rel="preload" href="/assets/fonts/manrope-400.woff2?v={ASSET_V}" as="font" type="font/woff2" crossorigin>',
        f'<link rel="preload" href="/assets/fonts/manrope-800.woff2?v={ASSET_V}" as="font" type="font/woff2" crossorigin>',
        f'<link rel="stylesheet" href="/assets/css/style.css?v={ASSET_V}">',
        '<script type="application/ld+json">' + json.dumps(page_graph(page), ensure_ascii=False, separators=(",", ":")) + "</script>",
    ]
    return "<head>" + "".join(parts) + "</head>"


def render(page):
    page["title_full"] = page.get("title_full") or full_title(page["title"])
    body = header_html() + '<main id="main">' + page["main"] + "</main>" + footer_html()
    if not page.get("noindex"):
        target = "#formularz" if 'id="formularz"' in page["main"] else "/kontakt/"
        call = f'<a class="btn btn-secondary" href="tel:{FIRM["phone_href"]}">Zadzwoń</a>' if FIRM["phone"] else ""
        cls = "mbar" if call else "mbar single"
        body += f'<div class="{cls}"><a class="btn btn-primary" href="{target}">{CTA}</a>{call}</div>'
    body += f'<script src="/assets/js/app.js?v={ASSET_V}" defer></script>'
    html = '<!DOCTYPE html><html lang="pl">' + head_html(page) + "<body>" + nbsp(body) + "</body></html>"
    return html


def write(path, content):
    full = os.path.join(OUT, path.lstrip("/"))
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8", newline="\n") as f:
        f.write(content)


def page_path(p):
    if p.endswith("/"):
        return p + "index.html"
    return p


def hero_head(h1, lead, cta=False):
    extra = ""
    if cta:
        extra = (
            f'<p class="lead-cta"><a class="btn btn-primary" href="#formularz">{CTA}</a></p>'
            '<ul class="anchors"><li><a href="#faq">Najczęstsze pytania</a></li><li><a href="#formularz">Formularz kontaktowy</a></li></ul>'
        )
    return (
        '<header class="page-head"><div class="wrap">'
        f"<h1>{esc(h1)}</h1>"
        f'<p class="lead">{esc(lead)}</p>{extra}'
        "</div></header>"
    )


ABBREVIATIONS = ("m.in.", "np.", "tzw.", "tj.", "ul.", "art.", "ust.", "pkt.", "poz.", "nr.", "ok.", "św.", "im.", "tys.", "mln.")


def sentences(text):
    parts = []
    start = 0
    for m in re.finditer(r"[.?!] +(?=[A-ZĄĆĘŁŃÓŚŹŻ„])", text):
        head = text[start:m.start() + 1]
        if head.lower().endswith(ABBREVIATIONS) or re.search(r"\b[A-ZĄĆĘŁŃÓŚŹŻ]\.$", head):
            continue
        if len(re.findall(r"<(?!/|br)[a-z]", head)) != len(re.findall(r"</[a-z]", head)):
            continue
        parts.append(head)
        start = m.end()
    parts.append(text[start:])
    return parts


def more_block(html):
    if not html:
        return ""
    return f'<details class="more"><summary>Czytaj więcej</summary><div>{html}</div></details>'


def split_body(body):
    lead, label, visible, rest = "", "", [], []
    blocks = [(m.group(1), m.group(0)) for m in re.finditer(r"<(p|ul|ol|table|div|h3)\b[^>]*>.*?</\1>", body, re.S)]
    left = body
    for _, block in blocks:
        left = left.replace(block, "", 1)
    assert not left.strip(), left[:200]
    for i, (tag, block) in enumerate(blocks):
        following = blocks[i + 1][0] if i + 1 < len(blocks) else ""
        if tag == "p":
            parts = sentences(re.sub(r"^<p[^>]*>|</p>$", "", block))
            if following in ("ul", "ol", "table") and parts[-1].rstrip().endswith(":"):
                label = f'<p class="list-label">{parts.pop()}</p>'
            if parts and not lead:
                take = 2 if len(parts) > 1 and len(parts[0]) + len(parts[1]) < 190 else 1
                lead = f'<p class="row-lead">{" ".join(parts[:take])}</p>'
                parts = parts[take:]
            if parts:
                rest.append(f'<p>{" ".join(parts)}</p>')
        elif tag in ("ul", "ol"):
            visible.append(label + block.replace(f"<{tag}", f'<{tag} class="points"', 1))
            label = ""
        elif tag == "table":
            visible.append(label + f'<div class="table-scroll">{block}</div>')
            label = ""
        else:
            visible.append(block)
    return lead, "".join(visible), "".join(rest)


def row_photo(slugs, slug, index):
    html = photo(f"uslugi/{slug}-{index + 1}", 800, 600, "case-img")
    if html.startswith("<span"):
        html = photo("uslugi/" + slugs[index % len(slugs)], 800, 600, "case-img")
    return html


def content_rows(s):
    slugs = list(s["related"]) + [s["slug"]]
    rows = []
    picture = 0
    for heading, body in s["sections"]:
        if re.search(r"wsp[oó]łprac|krok po kroku", heading, re.I):
            continue
        lead, visible, rest = split_body(body)
        text = f"<h2>{esc(heading)}</h2>{lead}{visible}{more_block(rest)}"
        if "<table" in visible or visible.count("<li") > 4:
            rows.append(f'<article class="wide">{text}</article>')
        else:
            rows.append(f'<article class="case">{row_photo(slugs, s["slug"], picture)}<div>{text}</div></article>')
            picture += 1
    return "".join(rows)


def page_hero(h1, image, cta=False):
    button = f'<div class="hero-actions"><a class="btn btn-primary" href="#formularz">{CTA}</a></div>' if cta else ""
    return (
        '<header class="page-hero">'
        f'{photo(image, 1920, 1080, "page-hero-img", eager=True)}'
        f'<div class="wrap"><h1>{esc(h1)}</h1>{button}</div></header>'
    )


def statement(text):
    parts = sentences(esc(text))
    rest = f'<p>{" ".join(parts[1:])}</p>' if len(parts) > 1 else ""
    return f'<section class="section statement"><div class="wrap"><p class="statement-text">{parts[0]}</p>{more_block(rest)}</div></section>'


def build_service(s):
    path = f"/{s['slug']}/"
    cr = [("Strona główna", "/"), ("Usługi", "/uslugi/"), (s["nav"], path)]
    related = "".join(service_tile(SVC[x]) for x in s["related"])
    main = (
        page_hero(s["h1"], "uslugi/" + s["slug"], cta=True)
        + statement(s["lead"])
        + f'<div class="section section-alt"><div class="wrap rows">{content_rows(s)}</div></div>'
        + f'<div class="section"><div class="wrap faq-wrap">{faq_section(s["faq"])}</div></div>'
        + '<section class="section section-alt"><div class="wrap"><h2>Powiązane usługi</h2>'
        + f'<div class="svc-grid">{related}</div></div></section>'
        + form_section(topic=s["nav"], heading=CTA)
    )
    return {
        "path": path,
        "title": s["title"],
        "desc": s["desc"],
        "main": main,
        "crumbs": cr,
        "service": s,
        "faq": s["faq"],
    }


def photo(name, width, height, cls, eager=False):
    base = os.path.join(OUT, "assets", "img")
    for ext in ("webp", "jpg"):
        if os.path.exists(os.path.join(base, f"{name}.{ext}")):
            load = 'fetchpriority="high"' if eager else 'loading="lazy" decoding="async"'
            return f'<img class="{cls}" src="/assets/img/{name}.{ext}?v={ASSET_V}" alt="" width="{width}" height="{height}" {load}>'
    return f'<span class="{cls}"></span>'


def person_slug(name):
    return name.lower().translate(str.maketrans("ąćęłńóśźż", "acelnoszz")).replace(" ", "-")


def person_card(name, role):
    html = photo("osoby/" + person_slug(name), 600, 750, "person-img")
    if html.startswith("<span"):
        html = f'<img class="person-img" src="/assets/img/osoby/sylwetka.svg?v={ASSET_V}" alt="" width="600" height="750" loading="lazy" decoding="async">'
    return f'<li>{html}<span class="person-name">{esc(name)}</span><span class="person-role">{esc(role)}</span></li>'


def service_tile(s):
    return (
        f'<a class="svc" href="/{s["slug"]}/">{photo("uslugi/" + s["slug"], 800, 600, "svc-img")}'
        f'<span class="svc-title">{esc(s["nav"])}</span></a>'
    )


def services_index():
    path = "/uslugi/"
    cr = [("Strona główna", "/"), ("Usługi", path)]
    tiles = "".join(service_tile(x) for x in SERVICES)
    desc = "Usługi prawne kancelarii adwokackiej w Brzegu i Wrocławiu: kredyty frankowe i WIBOR, służebność przesyłu, prawo spółek, finanse samorządów, sprawy sądowe."
    main = (
        '<div class="wrap idx"><h1>Usługi</h1>'
        f'<div class="svc-grid">{tiles}</div></div>'
        + form_section(heading=CTA)
    )
    return {"path": path, "title": "Usługi prawne w Brzegu i Wrocławiu", "desc": desc, "main": main, "crumbs": cr, "webtype": "CollectionPage"}


def org_photo(name):
    html = photo("osoby/" + person_slug(name), 600, 750, "org-img")
    if html.startswith("<span"):
        html = f'<img class="org-img" src="/assets/img/osoby/sylwetka.svg?v={ASSET_V}" alt="" width="600" height="750" loading="lazy" decoding="async">'
    return html


def org_cards(people, kind):
    cards = "".join(
        f'<li class="org-card">{org_photo(n)}<div><h3>{esc(n)}</h3><p class="org-role">{esc(r)}</p>'
        + (f'<p class="org-text">{esc(t)}</p>' if t else "")
        + "</div></li>"
        for n, r, t in people
    )
    return f'<ul class="org org-{kind}">{cards}</ul>'


def about_page():
    path = "/o-kancelarii/"
    cr = [("Strona główna", "/"), ("O kancelarii", path)]
    head = TEAM[0]
    lawyers = [(n, r, "") for n, r, _, _ in TEAM[1:]]
    analysts = [
        ("Artur Michałuszek", "Analiza finansowa sektora publicznego", "Liczy finanse gmin, powiatów, województw i innych podmiotów publicznych."),
        ("Joanna Michałuszek", "Rachunkowość i finanse", "Analizuje finanse i księgi podmiotów prywatnych."),
        ("Marzena Filipek", "Księgowość i podatki", "Zajmuje się księgowością i doradztwem podatkowym."),
    ]
    office = [
        ("Karolina Binkowska", "Biuro kancelarii", ""),
        ("Anna Popłońska", "Biuro kancelarii, stażystka", ""),
        ("Mateusz Skrzyński", "Informatyka i AI", ""),
    ]
    links = "".join(
        f'<li><a href="/{slug}/">{esc(SVC[slug]["nav"])}</a></li>'
        for slug in ("kredyty-frankowe", "wibor", "sankcja-kredytu-darmowego", "sluzebnosc-przesylu", "zadania-zlecone-jst", "prawo-spolek", "umowy-o-roboty-budowlane", "bledy-medyczne")
    )
    h1 = "Kancelaria adwokacka Aleksandra Skrzyńskiego w Brzegu i we Wrocławiu"
    desc = "Kancelaria adwokacka w Brzegu z oddziałem we Wrocławiu: adwokaci, radca prawny, biuro i specjaliści od rachunkowości oraz analizy finansowej. Dane i zespół."
    main = (
        page_hero(h1, "hero", cta=True)
        + '<section class="section"><div class="wrap"><ul class="figures">'
        + "<li><strong>2021</strong><span>od tego roku prowadzimy sprawy frankowe</span></li>"
        + "<li><strong>2</strong><span>biura: Brzeg i Wrocław</span></li>"
        + "<li><strong>3</strong><span>prawników: dwóch adwokatów i radca prawny</span></li>"
        + "</ul></div></section>"
        + '<section class="section section-dark"><div class="wrap"><h2>Kancelarię prowadzi</h2>'
        + f'<div class="boss">{org_photo(head[0])}<div><h3>{esc(head[0])}</h3><p class="org-role">{esc(head[1])}</p>'
        + f"<p>Wpisany na listę adwokatów Okręgowej Rady Adwokackiej w Opolu, numer {esc(FIRM['wpis'])}.</p>"
        + f'<a class="btn btn-primary" href="#formularz">{CTA}</a></div></div></div></section>'
        + '<section class="section"><div class="wrap"><h2>Prawnicy</h2>' + org_cards(lawyers, "two") + "</div></section>"
        + '<section class="section section-alt"><div class="wrap"><h2>Liczby i podatki</h2>' + org_cards(analysts, "three") + "</div></section>"
        + '<section class="section"><div class="wrap"><h2>Biuro i technologia</h2>' + org_cards(office, "small") + "</div></section>"
        + f'<section class="section section-alt"><div class="wrap"><h2>Nasze sprawy</h2><ul class="points points-links">{links}</ul>'
        + "</div></section>"
        + form_section(heading=CTA)
    )
    return {"path": path, "title": "O kancelarii Skrzyński: Brzeg i Wrocław", "desc": desc, "main": main, "crumbs": cr, "webtype": "AboutPage"}


def contact_page():
    path = "/kontakt/"
    cr = [("Strona główna", "/"), ("Kontakt", path)]
    h1 = "Kontakt z kancelarią adwokacką w Brzegu i we Wrocławiu"
    lead = "Napisz, co się stało. Powiemy, jakie dokumenty przynieść."
    desc = "Kontakt z Kancelarią Adwokacką Aleksander Skrzyński: siedziba w Brzegu, oddział we Wrocławiu, e-mail i formularz. Umów konsultację."
    data = (
        '<dl class="firm-data">'
        f'<div><dt>Nazwa</dt><dd>{esc(FIRM["name"])}</dd></div>'
        f'<div><dt>Adres do e-Doręczeń</dt><dd>{esc(FIRM["edor"])}</dd></div>'
        f'<div><dt>NIP</dt><dd>{FIRM["nip_fmt"]}</dd></div><div><dt>REGON</dt><dd>{FIRM["regon_fmt"]}</dd></div></dl>'
    )
    main = page_hero(h1, "hero") + form_section(heading="Napisz do nas") + offices_section("Kontakt i dojazd", data)
    return {"path": path, "title": "Kontakt: kancelaria adwokacka Brzeg, Wrocław", "desc": desc, "main": main, "crumbs": cr, "webtype": "ContactPage"}


def home_page():
    path = "/"
    desc = "Kancelaria adwokacka Aleksander Skrzyński: kredyty frankowe i WIBOR, służebność przesyłu, prawo spółek, finanse samorządów. Siedziba w Brzegu, oddział we Wrocławiu."
    hero = (
        '<section class="hero">'
        f'{photo("hero", 1920, 1080, "hero-img", eager=True)}'
        '<div class="wrap hero-main">'
        "<h1>Kancelaria adwokacka w Brzegu i we Wrocławiu</h1>"
        f'<div class="hero-actions"><a class="btn btn-primary" href="#formularz">{CTA}</a>'
        f'<a class="btn btn-secondary btn-on-dark" href="#uslugi">Zobacz usługi</a></div></div>'
        "</section>"
    )
    rows = "".join(
        f'<article class="case">{photo("uslugi/" + slug, 800, 600, "case-img")}'
        f'<div><h3>{esc(title)}</h3><p>{esc(text)}</p><p><a href="/{slug}/">{esc(more)}</a></p></div></article>'
        for slug, title, text, more in (
            ("kredyty-frankowe", "Kredyt powiązany z frankiem", "Analizujemy umowę, przeliczamy dotychczasowe spłaty i wybieramy drogę: sąd, ugodę albo mediację.", "Kredyty frankowe"),
            ("sluzebnosc-przesylu", "Słup lub gazociąg na działce", "Właściciel gruntu może dochodzić od przedsiębiorstwa przesyłowego wynagrodzenia i ustanowienia odpłatnej służebności.", "Służebność przesyłu"),
            ("zadania-zlecone-jst", "Gmina dopłaca do zadań zleconych", "Sprawdzamy, czy dotacje pokrywają uzasadnione koszty, i dochodzimy różnicy od Skarbu Państwa.", "Zadania zlecone JST"),
        )
    )
    cases = f'<section class="section section-alt"><div class="wrap"><h2>Typowe sprawy</h2>{rows}</div></section>'
    tiles = "".join(service_tile(x) for x in SERVICES)
    services = (
        '<section class="section" id="uslugi"><div class="wrap"><h2>Usługi</h2>'
        f'<div class="svc-grid">{tiles}</div>'
        '</div></section>'
    )
    people = "".join(person_card(n, r) for n, r, _, _ in TEAM)
    about = (
        '<section class="section-dark team-scene"><div class="team-pin"><div class="wrap"><h2>Zespół</h2>'
        f'<ul class="persons">{people}</ul>'
        '<p class="team-more"><a class="btn btn-primary" href="/o-kancelarii/">Poznaj cały zespół</a></p></div></div></section>'
    )
    faq = [
        ("W jakich sprawach pomaga kancelaria?",
         "Prowadzimy sprawy kredytobiorców (kredyty frankowe, WIBOR, sankcja kredytu darmowego), właścicieli nieruchomości (służebność przesyłu, obrót nieruchomościami), firm (prawo spółek, umowy o roboty budowlane) i samorządów. Zajmujemy się też błędami w sztuce medycznej i sprawami sądowymi z zakresu prawa cywilnego."),
        ("Gdzie jest kancelaria?",
         "Kancelaria ma siedzibę w Brzegu przy ul. Armii Krajowej 14/8, a oddział we Wrocławiu przy ul. Pięknej 23D/19."),
        ("Jak zacząć współpracę?",
         "Wyślij formularz albo napisz na sekretariat@kancelariaskrzynski.pl. Umówimy rozmowę, przeczytamy dokumenty i ustalimy, czym się zajmiemy."),
        ("Czy kancelaria prowadzi sprawy spoza wymienionych specjalizacji?",
         "Zależy od sprawy. Jeśli nie możemy pomóc, polecamy specjalistę z danej dziedziny."),
    ]
    faq += [
        ("Jak pracujemy?",
         "Najpierw rozmawiamy o sprawie. Potem czytamy dokumenty i mówimy, co można zrobić i z jakim ryzykiem. Sprawę prowadzimy w sądzie, w mediacji albo w negocjacjach."),
        ("Co przygotować na pierwszą rozmowę?",
         "Umowę lub inny dokument, którego dotyczy sprawa, razem z aneksami, harmonogram spłat albo zestawienie wpłat, jeśli chodzi o kredyt, oraz pisma od banku, urzędu, sądu lub drugiej strony."),
    ]
    faq_html = '<section class="section section-alt"><div class="wrap faq-wrap">' + faq_section(faq) + "</div></section>"
    main = hero + services + about + cases + faq_html + form_section(heading=CTA)
    return {"path": path, "title": "Kancelaria adwokacka Brzeg i Wrocław", "desc": desc, "main": main, "crumbs": [("Strona główna", "/")], "faq": faq, "title_full": "Kancelaria adwokacka Brzeg i Wrocław | Aleksander Skrzyński"}


def sitemap_page():
    path = "/mapa-strony/"
    cr = [("Strona główna", "/"), ("Mapa strony", path)]
    svc = "".join(f'<li><a href="/{s["slug"]}/">{esc(s["h1"])}</a></li>' for s in SERVICES)
    main = (
        hero_head("Mapa strony kancelarii", "Wszystkie strony serwisu kancelarii adwokackiej Aleksander Skrzyński w jednym miejscu.")
        + '<div class="wrap prose"><section><h2>Strony główne</h2><ul>'
        '<li><a href="/">Strona główna</a></li><li><a href="/uslugi/">Usługi</a></li><li><a href="/o-kancelarii/">O kancelarii</a></li><li><a href="/kontakt/">Kontakt</a></li></ul></section>'
        f"<section><h2>Usługi</h2><ul>{svc}</ul></section>"
        '<section><h2>Dokumenty</h2><ul><li><a href="/polityka-prywatnosci/">Polityka prywatności</a></li><li><a href="/polityka-cookies/">Polityka cookies</a></li><li><a href="/deklaracja-dostepnosci/">Deklaracja dostępności</a></li></ul></section></div>'
    )
    return {"path": path, "title": "Mapa strony", "desc": "Mapa strony kancelarii adwokackiej Aleksander Skrzyński: wszystkie usługi, informacje o kancelarii, kontakt i dokumenty prawne w jednym miejscu.", "main": main, "crumbs": cr}


def legal_page(path, title, desc, h1, body):
    cr = [("Strona główna", "/"), (title, path)]
    main = hero_head(h1, desc) + f'<div class="wrap prose legal">{body}</div>'
    return {"path": path, "title": title, "desc": desc, "main": main, "crumbs": cr}


def thanks_page():
    path = "/dziekujemy/"
    main = (
        '<div class="wrap prose center"><h1>Dziękujemy za wiadomość</h1>'
        '<p class="lead">Zapytanie dotarło do kancelarii. Odpowiemy na podany adres e-mail lub numer telefonu.</p>'
        '<div class="next-steps"><h2>Co możesz przygotować</h2><ul>'
        '<li>Umowę kredytu lub inny dokument, którego dotyczy sprawa.</li>'
        '<li>Harmonogram spłat lub zestawienie dotychczasowych wpłat, jeśli sprawa dotyczy kredytu.</li>'
        '<li>Korespondencję z drugą stroną, w tym pisma z banku, urzędu lub sądu.</li></ul></div>'
        f'<p><a class="btn btn-primary" href="/uslugi/">Zobacz usługi</a></p></div>'
    )
    return {"path": path, "title": "Dziękujemy za wiadomość", "desc": "Potwierdzenie wysłania zapytania do Kancelarii Adwokackiej Aleksander Skrzyński w Brzegu i Wrocławiu. Odpowiemy na podany adres e-mail lub telefon.", "main": main, "noindex": True}


def error_page(path, code, title, text):
    links = "".join(f'<li><a href="/{s["slug"]}/">{esc(s["nav"])}</a></li>' for s in SERVICES[:6])
    main = (
        f'<div class="wrap prose center"><h1>{esc(title)}</h1><p class="lead">{esc(text)}</p>'
        f'<p><a class="btn btn-primary" href="/">Strona główna</a> <a class="btn btn-secondary" href="/kontakt/">Kontakt</a></p>'
        f'<h2>Popularne usługi</h2><ul class="plain">{links}</ul></div>'
    )
    return {"path": path, "title": title, "desc": text + " Wróć na stronę główną lub przejdź do listy usług kancelarii adwokackiej w Brzegu i Wrocławiu.", "main": main, "noindex": True}


def robots_txt():
    bots = ["OAI-SearchBot", "ChatGPT-User", "PerplexityBot", "Perplexity-User", "Googlebot", "Bingbot", "Claude-SearchBot", "Claude-User", "Applebot"]
    out = ["User-agent: *", "Disallow: /form.php", "Allow: /", ""]
    for b in bots:
        out += [f"User-agent: {b}", "Allow: /", ""]
    out.append(f"Sitemap: {BASE}/sitemap.xml")
    return "\n".join(out) + "\n"


def sitemap_xml(paths):
    rows = "".join(f"<url><loc>{BASE}{p}</loc><lastmod>{TODAY}</lastmod></url>" for p in paths)
    return '<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + rows + "</urlset>\n"


def llms_txt():
    lines = [
        f"# {FIRM['name']}",
        "",
        "> Kancelaria adwokacka z siedzibą w Brzegu i oddziałem we Wrocławiu. Sprawy kredytobiorców (kredyty frankowe, WIBOR, sankcja kredytu darmowego), nieruchomości, prawo spółek, finanse samorządów i sprawy sądowe z zakresu prawa cywilnego.",
        "",
        "## Usługi",
        "",
    ]
    for s in SERVICES:
        lines.append(f"- [{s['nav']}]({BASE}/{s['slug']}/): {s['desc']}")
    lines += [
        "",
        "## Kancelaria",
        "",
        f"- [O kancelarii i zespół]({BASE}/o-kancelarii/): adwokaci, radca prawny, biuro i osoby współpracujące.",
        f"- [Kontakt]({BASE}/kontakt/): adresy, e-mail, formularz.",
        "",
        "## Dane",
        "",
        f"- Siedziba: {FIRM['offices'][0]['street']}, {FIRM['offices'][0]['zip']} {FIRM['offices'][0]['city']}",
        f"- Oddział: {FIRM['offices'][1]['street']}, {FIRM['offices'][1]['zip']} {FIRM['offices'][1]['city']}",
        f"- E-mail: {FIRM['email']}",
        f"- NIP: {FIRM['nip_fmt']}, REGON: {FIRM['regon_fmt']}",
        f"- Wpis na listę adwokatów, Okręgowa Rada Adwokacka w Opolu: {FIRM['wpis']}",
        "",
    ]
    return "\n".join(lines)


def security_txt():
    return (
        f"Contact: mailto:{FIRM['email']}\n"
        "Expires: 2027-12-19T00:00:00.000Z\n"
        "Preferred-Languages: pl, en\n"
        f"Canonical: {BASE}/.well-known/security.txt\n"
    )


def manifest():
    return json.dumps(
        {
            "name": FIRM["name"],
            "short_name": FIRM["short"],
            "start_url": "/",
            "display": "browser",
            "background_color": "#fafaf8",
            "theme_color": "#112735",
            "lang": "pl",
            "icons": [
                {"src": "/assets/img/icon-192.png", "sizes": "192x192", "type": "image/png"},
                {"src": "/assets/img/icon-512.png", "sizes": "512x512", "type": "image/png"},
            ],
        },
        ensure_ascii=False,
        indent=2,
    ) + "\n"


def validate(pages, rendered):
    problems = []
    titles = {}
    banned = ["kompleksow", "innowacyjn", "szeroki wachlarz", "w dzisiejszych czasach", "kluczow", "niezwykle", "unikaln", "wyjątkow", "profesjonaln", "zanurzmy", "najlepsz", "gwarantuj"]
    paths = {p["path"] for p in pages}
    for p in pages:
        h = rendered[p["path"]]
        url = p["path"]
        if h.count("<h1") != 1:
            problems.append(f"{url}: h1 count {h.count('<h1')}")
        tl = len(p["title_full"])
        if tl > 65 or tl < 20:
            problems.append(f"{url}: title length {tl}")
        dl = len(p["desc"])
        if not (110 <= dl <= 165):
            problems.append(f"{url}: desc length {dl}")
        if p["title_full"] in titles:
            problems.append(f"{url}: duplicate title with {titles[p['title_full']]}")
        titles[p["title_full"]] = url
        body = re.split(r"<body[^>]*>", h, 1)[1]
        text = re.sub(r"<[^>]+>", " ", body)
        if "\u2013" in text or "\u2014" in text:
            problems.append(f"{url}: dash char in text")
        low = text.lower()
        for b in banned:
            if b in low:
                problems.append(f"{url}: banned word {b}")
        if "<!--" in h:
            problems.append(f"{url}: html comment")
        for m in re.finditer(r'href="(/[^"#?]*)', body):
            target = m.group(1)
            if target.startswith("/assets") or target in ("/form.php", "/favicon.ico", "/site.webmanifest"):
                continue
            if target not in paths:
                problems.append(f"{url}: broken link {target}")
        if len(re.findall(r'<link rel="canonical"', h)) != 1:
            problems.append(f"{url}: canonical count")
        for c in re.findall(r"[Ââ][\u0080-\u00ff€™]|Ĺ|Ä[\u0080-\u00ff]", text):
            problems.append(f"{url}: mojibake {c}")
    return problems


def main():
    if os.path.isdir(OUT):
        for name in os.listdir(OUT):
            if name in ("assets", "form.php", "favicon.ico"):
                continue
            full = os.path.join(OUT, name)
            if os.path.isdir(full):
                shutil.rmtree(full)
            else:
                os.remove(full)
    pages = [home_page(), services_index()]
    pages += [build_service(s) for s in SERVICES]
    pages += [about_page(), contact_page(), sitemap_page()]
    pages.append(legal_page("/polityka-prywatnosci/", "Polityka prywatności", "Zasady przetwarzania danych osobowych w kancelarii: administrator, cele, podstawy prawne, odbiorcy, okresy przechowywania i prawa osób.", "Polityka prywatności", legal.privacy(FIRM, TODAY_PL)))
    pages.append(legal_page("/polityka-cookies/", "Polityka cookies", "Informacje o plikach cookies i podobnych technologiach używanych na stronie kancelarii oraz o sposobie zmiany ustawień zgód.", "Polityka cookies", legal.cookies(FIRM, TODAY_PL)))
    pages.append(legal_page("/deklaracja-dostepnosci/", "Deklaracja dostępności", "Deklaracja dostępności cyfrowej strony kancelarii: stan zgodności, znane ograniczenia i sposób zgłaszania problemów z dostępnością.", "Deklaracja dostępności", legal.accessibility(FIRM, TODAY_PL)))
    pages.append(thanks_page())
    pages.append(error_page("/404.html", 404, "Nie znaleziono strony", "Adres, który wpisałeś, nie istnieje lub został zmieniony."))
    pages.append(error_page("/500.html", 500, "Błąd serwera", "Wystąpił błąd po stronie serwera. Spróbuj ponownie za chwilę."))
    rendered = {}
    for p in pages:
        p["title_full"] = p.get("title_full") or full_title(p["title"])
        html = render(p)
        rendered[p["path"]] = html
        write(page_path(p["path"]), html)
    problems = validate(pages, rendered)
    idx = [p["path"] for p in pages if not p.get("noindex")]
    write("sitemap.xml", sitemap_xml(idx))
    write("robots.txt", robots_txt())
    write("llms.txt", llms_txt())
    write(".well-known/security.txt", security_txt())
    write("site.webmanifest", manifest())
    print("pages:", len(pages), "indexed:", len(idx))
    if not FIRM["phone"]:
        print("MISSING: phone")
    if problems:
        print("PROBLEMS:")
        for x in problems:
            print(" -", x)
        sys.exit(1)
    print("validation ok")


if __name__ == "__main__":
    main()
