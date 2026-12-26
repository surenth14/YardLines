#!/usr/bin/env python3
"""Build the Yardlines service, partner and SEO pages.

Run from anywhere:   python tools/build_site.py

Writes:
  <slug>/index.html      one page per service or programme
  partners/index.html    partner programme page (stories appear only if data/partner_stories.json has entries)
  sitemap.xml, robots.txt, llms.txt

Partner stories are read from data/partner_stories.json. Add a story only after the partner has
approved, in writing, the name or logo, the quote and every number shown. See STORY_FORMAT below.
"""
import html
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE_URL = "https://yard-lines.com"  # confirm the live domain before launch
TODAY = "2026-12-11"
FORM_RECIPIENT = "surenthjn@gmail.com"  # same inbox the existing forms use; change to the sales inbox
FORM_ENDPOINT = f"https://formsubmit.co/{FORM_RECIPIENT}"
LOGO = "/Asserts/yardlines%20logo.png"
FAVICON = "/favicon.png"
LEGAL_NAME = "YARDLINES SOLUTIONS (OPC) PRIVATE LIMITED"
LINKEDIN = "https://www.linkedin.com/company/yardlines/"
PHONE = "+91 9487102863"
EMAIL = "admin@yard-lines.com"
# Google Analytics 4 measurement ID, e.g. "G-XXXXXXXXXX". Leave empty until provided; no tracking code is added while empty.
GA_MEASUREMENT_ID = "G-ZK00XPR3GC"

STORY_FORMAT = """
data/partner_stories.json is a list of objects:
[
  {
    "partner": "Name as approved, or null to show an anonymised descriptor",
    "descriptor": "A UK digital agency with 30 staff",
    "partner_type": "Delivery Partner",
    "challenge": "One sentence.",
    "actions": ["Three short bullets"],
    "results": [{"figure": "40%", "meaning": "Reduction in invoice backlog", "period": "90 days, measured in ..."}],
    "quote": "Approved wording",
    "quote_by": "Name, role (or null)",
    "logo": "/Asserts/partners/file.png or null"
  }
]
"""

NAV = [
    ("/software-development-outsourcing", "Software"),
    ("/ai-development-outsourcing", "AI &amp; Data"),
    ("/back-office-outsourcing", "Back Office"),
    ("/offshore-dedicated-team", "Managed Teams"),
    ("/partners", "Partners"),
    ("/blog", "Blog"),
]

ORG_ID = SITE_URL + "/#organization"


# ---------- small HTML helpers ----------

def esc(s):
    return html.escape(s, quote=True)


def section(sec_id, title, inner, tint=False):
    bg = "bg-slate-50" if tint else "bg-white"
    return (
        f'<section id="{sec_id}" class="{bg} py-16 border-t border-slate-100">'
        f'<div class="max-w-5xl mx-auto px-6">'
        f'<h2 class="text-2xl sm:text-3xl font-extrabold text-slate-900 tracking-tight mb-6">{title}</h2>'
        f"{inner}</div></section>"
    )


def paras(*texts):
    return "".join(f'<p class="text-slate-600 leading-relaxed mb-4">{t}</p>' for t in texts)


def bullets(items):
    lis = "".join(f"<li>{i}</li>" for i in items)
    return f'<ul class="list-disc pl-6 space-y-2 text-slate-700 leading-relaxed">{lis}</ul>'


def cards(items):
    out = "".join(
        f'<div class="bg-white border border-slate-200 rounded-2xl p-6 shadow-sm">'
        f'<h3 class="font-bold text-slate-900 mb-2">{t}</h3>'
        f'<p class="text-sm text-slate-600 leading-relaxed">{d}</p></div>'
        for t, d in items
    )
    return f'<div class="grid md:grid-cols-3 gap-6">{out}</div>'


def steps(items):
    out = "".join(
        f'<li class="bg-white border border-slate-200 rounded-2xl p-6">'
        f'<span class="inline-flex w-8 h-8 items-center justify-center rounded-full bg-blue-600 text-white text-sm font-bold mb-3">{n}</span>'
        f'<h3 class="font-bold text-slate-900 mb-2">{t}</h3>'
        f'<p class="text-sm text-slate-600 leading-relaxed">{d}</p></li>'
        for n, (t, d) in enumerate(items, 1)
    )
    return f'<ol class="grid md:grid-cols-4 gap-6">{out}</ol>'


def table(headers, rows):
    th = "".join(f'<th class="text-left font-bold text-slate-900 px-4 py-3 border-b border-slate-200">{h}</th>' for h in headers)
    trs = ""
    for r in rows:
        tds = "".join(f'<td class="px-4 py-3 border-b border-slate-100 align-top">{c}</td>' for c in r)
        trs += f"<tr>{tds}</tr>"
    return (
        '<div class="overflow-x-auto rounded-2xl border border-slate-200">'
        f'<table class="w-full text-sm text-slate-700"><thead class="bg-slate-50"><tr>{th}</tr></thead><tbody>{trs}</tbody></table></div>'
    )


def faq(items):
    out = "".join(
        f'<details class="group bg-white border border-slate-200 rounded-2xl px-6 py-4 mb-3">'
        f'<summary class="cursor-pointer font-bold text-slate-900 list-none flex justify-between items-center">{q}'
        f'<span class="text-blue-600 group-open:rotate-45 transition-transform text-xl leading-none">+</span></summary>'
        f'<p class="text-sm text-slate-600 leading-relaxed mt-3">{a}</p></details>'
        for q, a in items
    )
    return out


def form(sec_id, title, intro, subject, path, fields, button="Send enquiry"):
    parts = []
    for name, label, kind, required, options in fields:
        req = " required" if required else ""
        lab = f'<label class="block text-xs font-semibold text-slate-700 mb-1" for="{name}">{label}</label>'
        base = 'class="w-full bg-slate-50 border border-slate-200 rounded-xl px-4 py-3 text-sm text-slate-900 focus:outline-none focus:border-blue-600"'
        if kind == "select":
            opts = "".join(f"<option>{o}</option>" for o in options)
            control = f'<select id="{name}" name="{name}"{req} {base}><option value="">Select</option>{opts}</select>'
        elif kind == "textarea":
            control = f'<textarea id="{name}" name="{name}" rows="4"{req} {base}></textarea>'
        else:
            control = f'<input id="{name}" name="{name}" type="{kind}"{req} {base}>'
        span = " sm:col-span-2" if kind == "textarea" else ""
        parts.append(f'<div class="{span}">{lab}{control}</div>')
    hidden = (
        f'<input type="hidden" name="_subject" value="{esc(subject)}">'
        '<input type="hidden" name="_captcha" value="false">'
        '<input type="hidden" name="_template" value="table">'
        f'<input type="hidden" name="_next" value="{SITE_URL}{path}?sent=1">'
    )
    body = (
        f'<form action="{FORM_ENDPOINT}" method="POST" class="grid sm:grid-cols-2 gap-4 bg-white border border-slate-200 rounded-3xl p-6 sm:p-8 shadow-sm">'
        f"{hidden}{''.join(parts)}"
        '<div class="sm:col-span-2 flex flex-col sm:flex-row sm:items-center gap-4 pt-2">'
        f'<button type="submit" class="bg-blue-600 hover:bg-blue-700 text-white font-bold px-7 py-3.5 rounded-full text-sm shadow-lg shadow-blue-500/25">{button}</button>'
        '<p class="text-xs text-slate-500">By sending this form you agree that Yardlines may contact you about your enquiry. '
        f'Or email <a class="text-blue-600 underline" href="mailto:{EMAIL}">{EMAIL}</a>.</p>'
        "</div></form>"
    )
    return section(sec_id, title, paras(intro) + body, tint=True)


def answer_box(text):
    return (
        '<div class="max-w-3xl">'
        '<p class="text-sm font-semibold text-blue-700 uppercase tracking-wider mb-2">Summary</p>'
        f'<p data-answer class="text-lg text-slate-800 leading-relaxed bg-blue-50 border border-blue-100 rounded-2xl p-6">{text}</p>'
        "</div>"
    )


# ---------- page chrome ----------

def jsonld_org():
    return {
        "@context": "https://schema.org",
        "@type": "Organization",
        "@id": ORG_ID,
        "name": "Yardlines",
        "legalName": LEGAL_NAME,
        "url": SITE_URL,
        "logo": SITE_URL + LOGO,
        "email": EMAIL,
        "telephone": PHONE,
        "address": {
            "@type": "PostalAddress",
            "streetAddress": "Annur Tech Park, Velmayil Garden, Pogalur, Mettupalayam Main Road",
            "addressLocality": "Annur, Coimbatore",
            "addressRegion": "Tamil Nadu",
            "postalCode": "641697",
            "addressCountry": "IN",
        },
        "sameAs": [LINKEDIN],
        "description": "Managed offshore teams in software development, AI and data, QA, back office, and finance and accounting, delivered from Tamil Nadu, India.",
    }


def ga_snippet():
    """GA4 tag. Returns an empty string until GA_MEASUREMENT_ID is set."""
    if not GA_MEASUREMENT_ID:
        return ""
    return (
        f'<script async src="https://www.googletagmanager.com/gtag/js?id={GA_MEASUREMENT_ID}"></script>'
        "<script>window.dataLayer = window.dataLayer || [];"
        "function gtag(){dataLayer.push(arguments);}"
        "gtag('js', new Date());"
        f"gtag('config', '{GA_MEASUREMENT_ID}');</script>"
    )


def update_homepage_ga():
    """Writes the GA4 tag into index.html between the ga markers."""
    page = ROOT / "index.html"
    s = page.read_text(encoding="utf-8")
    start, end = "<!-- ga:start -->", "<!-- ga:end -->"
    if start not in s or end not in s:
        return False
    a = s.index(start) + len(start)
    b = s.index(end)
    s = s[:a] + ga_snippet() + s[b:]
    page.write_text(s, encoding="utf-8", newline="\n")
    return True


def head(title, description, path, schemas, extra_meta=""):
    url = SITE_URL + path
    scripts = "".join(
        f'<script type="application/ld+json">{json.dumps(s, ensure_ascii=False)}</script>' for s in schemas
    )
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{esc(title)}</title>
    <meta name="description" content="{esc(description)}">
    <meta name="robots" content="index,follow">
    {extra_meta}
    <link rel="canonical" href="{url}">
    <meta property="og:type" content="website">
    <meta property="og:site_name" content="Yardlines">
    <meta property="og:title" content="{esc(title)}">
    <meta property="og:description" content="{esc(description)}">
    <meta property="og:url" content="{url}">
    <meta property="og:image" content="{SITE_URL}{LOGO}">
    <link rel="icon" type="image/png" href="{FAVICON}">
    <link rel="preconnect" href="https://cdn.tailwindcss.com" crossorigin>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <script src="https://cdn.tailwindcss.com"></script>
    <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&display=swap" rel="stylesheet">
    <style>body {{ font-family: 'Plus Jakarta Sans', sans-serif; }}</style>
    {scripts}
    {ga_snippet()}
</head>
"""


INDUSTRY_NAV = [
    ("/saas-technology-outsourcing", "SaaS &amp; Technology"),
    ("/financial-services-outsourcing", "Financial Services"),
    ("/professional-services-outsourcing", "Professional Services"),
    ("/ecommerce-retail-outsourcing", "E-commerce &amp; Retail"),
    ("/logistics-transport-outsourcing", "Logistics &amp; Transport"),
    ("/startup-offshore-teams", "Startups &amp; Scaleups"),
]


def header():
    links = "".join(
        f'<a href="{href}" class="hover:text-blue-600 transition-colors">{label}</a>' for href, label in NAV
    )
    dropdown_items = "".join(
        f'<a href="{href}" class="block rounded-xl px-3 py-2 text-sm text-slate-700 hover:bg-blue-50 hover:text-blue-700">{label}</a>'
        for href, label in INDUSTRY_NAV
    )
    industries = (
        '<div class="relative group">'
        '<a href="/industries" class="hover:text-blue-600 transition-colors inline-flex items-center gap-1">Industries <span class="text-[10px]" aria-hidden="true">&#9662;</span></a>'
        '<div class="absolute left-0 top-full pt-3 hidden group-hover:block group-focus-within:block z-50">'
        f'<div class="bg-white border border-slate-200 rounded-2xl shadow-lg p-2 w-64 space-y-1">{dropdown_items}'
        '<a href="/industries" class="block rounded-xl px-3 py-2 text-sm font-bold text-blue-600 hover:bg-blue-50">All industries</a>'
        "</div></div></div>"
    )
    return f"""<body class="bg-white text-slate-900 font-sans antialiased">
<header class="fixed top-0 left-0 right-0 z-50 bg-white/90 backdrop-blur-md border-b border-slate-100">
    <div class="max-w-[1440px] mx-auto px-4 sm:px-6 lg:px-8 h-20 flex items-center justify-between">
        <a href="/" class="flex items-center"><img src="{LOGO}" alt="Yardlines" class="h-20 w-auto object-contain py-2"></a>
        <nav class="hidden lg:flex items-center space-x-7 text-sm font-medium text-slate-600">{links}{industries}</nav>
        <a href="/#quote" class="bg-blue-600 hover:bg-blue-700 text-white font-bold px-5 py-2.5 rounded-full text-xs shadow-md shadow-blue-500/20">Get a Quote</a>
    </div>
</header>
<main>
"""


def footer():
    service_links = "".join(f'<li><a href="{h}" class="hover:text-blue-400">{l}</a></li>' for h, l in NAV[:4])
    return f"""</main>
<footer class="bg-slate-950 text-slate-400 text-sm py-16 border-t border-slate-900">
    <div class="max-w-[1440px] mx-auto px-4 sm:px-6 lg:px-8 grid grid-cols-1 md:grid-cols-4 gap-10">
        <div class="space-y-4">
            <img src="{LOGO}" alt="Yardlines" class="h-20 w-auto object-contain bg-white p-1 rounded-lg">
            <div class="text-xs font-semibold text-slate-300">{LEGAL_NAME}</div>
            <div class="text-xs text-slate-600">&copy; 2026 {LEGAL_NAME}. All rights reserved.</div>
        </div>
        <div>
            <h4 class="font-bold text-white text-xs uppercase tracking-wider mb-4">Solutions</h4>
            <ul class="space-y-2 text-xs">{service_links}</ul>
        </div>
        <div>
            <h4 class="font-bold text-white text-xs uppercase tracking-wider mb-4">Company</h4>
            <ul class="space-y-2 text-xs">
                <li><a href="/#about" class="hover:text-blue-400">About Us</a></li>
                <li><a href="/#why-us" class="hover:text-blue-400">Why Yardlines</a></li>
                <li><a href="/partners" class="hover:text-blue-400">Partner Programme</a></li>
                <li><a href="/#quote" class="hover:text-blue-400">Request a Quote</a></li>
                <li><a href="{LINKEDIN}" class="hover:text-blue-400" rel="noopener">LinkedIn</a></li>
            </ul>
        </div>
        <div class="space-y-2 text-xs">
            <h4 class="font-bold text-white text-xs uppercase tracking-wider mb-4">Contact</h4>
            <p>Annur Tech Park, Coimbatore, Tamil Nadu 641697, India</p>
            <p><a href="tel:{PHONE.replace(' ', '')}" class="hover:text-blue-400">{PHONE}</a></p>
            <p><a href="mailto:{EMAIL}" class="hover:text-blue-400">{EMAIL}</a></p>
        </div>
    </div>
</footer>
<script>
    if (new URLSearchParams(location.search).get('sent') === '1') {{
        var n = document.createElement('div');
        n.setAttribute('role', 'status');
        n.className = 'fixed bottom-6 left-1/2 -translate-x-1/2 bg-slate-900 text-white text-sm px-6 py-3 rounded-full shadow-lg z-50';
        n.textContent = 'Thank you. Your enquiry has been sent.';
        document.body.appendChild(n);
    }}
</script>
</body>
</html>
"""


def _hero_legacy(eyebrow, h1, answer):
    return f"""<section class="bg-gradient-to-b from-blue-50 to-white py-20 border-b border-slate-100">
<div class="max-w-5xl mx-auto px-6">
<p class="text-xs font-bold text-blue-700 uppercase tracking-widest mb-4">{eyebrow}</p>
<h1 class="text-4xl sm:text-5xl font-extrabold tracking-tight text-slate-900 leading-tight mb-6">{h1}</h1>
{answer_box(answer)}
<div class="flex flex-col sm:flex-row gap-4 mt-8">
<a href="#enquiry" class="bg-blue-600 hover:bg-blue-700 text-white font-bold px-7 py-3.5 rounded-full text-sm text-center shadow-lg shadow-blue-500/25">Request an assessment</a>
<a href="/#why-us" class="border border-slate-200 hover:bg-slate-50 text-slate-700 font-bold px-7 py-3.5 rounded-full text-sm text-center">Estimate your savings</a>
</div></div></section>
"""


def hero(eyebrow, h1, answer):
    """Same two-column hero as the homepage: text on the left, globe visual on the right."""
    pills = "".join(
        '<div class="absolute ' + pos + ' bg-white/90 backdrop-blur border border-slate-200 text-slate-800 text-[11px] font-bold px-2.5 py-1 rounded-full shadow-md flex items-center space-x-1 z-20">'
        '<span class="w-1.5 h-1.5 rounded-full bg-blue-600"></span><span>' + label + "</span></div>"
        for pos, label in [
            ("top-[28%] left-[10%]", "North America"),
            ("top-[18%] left-[45%]", "UK"),
            ("top-[28%] left-[34%]", "Europe"),
        ]
    )
    return f"""<section class="relative pt-32 pb-20 overflow-hidden bg-gradient-to-b from-blue-50/40 via-white to-white">
<div class="max-w-[1440px] mx-auto px-4 sm:px-6 lg:px-8 relative z-10 w-full grid grid-cols-1 lg:grid-cols-12 gap-12 items-center">
<div class="lg:col-span-7 space-y-6 text-center lg:text-left lg:pl-10">
<div class="inline-flex items-center space-x-2 px-3 py-1 rounded-full border border-blue-200 bg-blue-50/80 text-blue-700 text-xs font-semibold uppercase tracking-wider"><span>{eyebrow}</span></div>
<h1 class="text-4xl sm:text-5xl font-extrabold tracking-tight text-slate-900 leading-[1.15]">{h1}</h1>
{answer_box(answer)}
<div class="flex flex-col sm:flex-row items-center justify-center lg:justify-start gap-4 pt-2">
<a href="#enquiry" class="w-full sm:w-auto bg-blue-600 hover:bg-blue-700 text-white font-bold px-7 py-3.5 rounded-full text-sm shadow-lg shadow-blue-500/25 text-center">Request an assessment</a>
<a href="/#why-us" class="w-full sm:w-auto border border-slate-200 hover:bg-slate-50 text-slate-700 font-bold px-7 py-3.5 rounded-full text-sm text-center">Estimate your savings</a>
</div></div>
<div class="lg:col-span-5 relative flex items-center justify-center">
<div class="relative w-full max-w-[580px]">
<div class="relative rounded-3xl p-4 flex items-center justify-center">
<div class="absolute inset-0 bg-gradient-to-tr from-blue-500/10 via-transparent to-cyan-400/10 rounded-full blur-2xl"></div>
<img src="/tech_globe.jpg" alt="Yardlines global delivery network globe" class="w-full h-auto object-contain rounded-full drop-shadow-2xl relative z-10 mix-blend-multiply">
{pills}
</div></div></div>
</div></section>
"""


def breadcrumb(path, name):
    return {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE_URL + "/"},
            {"@type": "ListItem", "position": 2, "name": name, "item": SITE_URL + path},
        ],
    }


def faq_schema(items):
    return {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in items
        ],
    }


def service_schema(name, desc, service_type, path):
    return {
        "@context": "https://schema.org",
        "@type": "Service",
        "name": name,
        "description": desc,
        "serviceType": service_type,
        "url": SITE_URL + path,
        "provider": {"@id": ORG_ID},
        "areaServed": ["United States", "United Kingdom", "Australia"],
    }


# Blog articles linked from each service and industry page, chosen by topic.
RELATED_BY_PATH = {
    "/software-development-outsourcing": ["checklist-before-outsourcing-software-development-to-india", "hire-dedicated-developers-india-steps", "qa-outsourcing-what-to-expect"],
    "/ai-development-outsourcing": ["ai-workflow-automation-first-project", "data-security-checklist-offshore-teams", "kpis-for-outsourced-teams"],
    "/back-office-outsourcing": ["accounts-payable-outsourcing-without-losing-control", "invoice-processing-outsourcing-guide", "outsourced-bookkeeping-checklist-for-smes"],
    "/offshore-dedicated-team": ["managed-offshore-team-vs-staff-augmentation", "how-to-compare-offshore-developer-cost-with-local-hiring", "keeping-offshore-team-productive-long-term"],
    "/saas-technology-outsourcing": ["checklist-before-outsourcing-software-development-to-india", "qa-outsourcing-what-to-expect", "data-security-checklist-offshore-teams"],
    "/financial-services-outsourcing": ["data-security-checklist-offshore-teams", "accounts-payable-outsourcing-without-losing-control", "outsourcing-sla-what-to-include"],
    "/professional-services-outsourcing": ["outsource-bookkeeping-for-accounting-firms", "outsourced-bookkeeping-checklist-for-smes", "white-label-outsourcing-for-consultants"],
    "/ecommerce-retail-outsourcing": ["data-entry-outsourcing-quality-checks", "accounts-receivable-outsourcing-for-smes", "kpis-for-outsourced-teams"],
    "/logistics-transport-outsourcing": ["logistics-document-processing-outsourcing", "freight-forwarder-back-office-outsourcing", "kpis-for-outsourced-teams"],
    "/startup-offshore-teams": ["hire-dedicated-developers-india-steps", "how-to-compare-offshore-developer-cost-with-local-hiring", "keeping-offshore-team-productive-long-term"],
}


def related_section(path):
    posts = [p for slug in RELATED_BY_PATH.get(path, []) for p in BLOG_POSTS if p["slug"] == slug]
    if not posts:
        return ""
    cards_html = "".join(
        f'<a href="/blog/{p["slug"]}" class="block bg-white border border-slate-200 rounded-2xl p-6 shadow-sm hover:border-blue-500 hover:shadow-lg transition-all">'
        f'<p class="text-xs font-bold text-blue-700 uppercase tracking-wider">{long_date(p["date"])}</p>'
        f'<h3 class="font-bold text-slate-900 mt-2 mb-2 leading-snug">{esc(p["title"])}</h3>'
        f'<p class="text-sm text-slate-600 leading-relaxed">{esc(p["description"])}</p></a>'
        for p in posts
    )
    return section("related", "Related guides", f'<div class="grid md:grid-cols-3 gap-6">{cards_html}</div>', tint=True)


def build_page(p):
    path = p["path"]
    schemas = [jsonld_org(), breadcrumb(path, p["crumb"]), service_schema(p["h1_plain"], p["description"], p["service_type"], path)]
    schemas.append(faq_schema(p["faqs"]))
    out = head(p["title"], p["description"], path, schemas)
    out += header()
    out += hero(p["eyebrow"], p["h1"], p["answer"])
    for sec_id, title, inner, tint in p["sections"]:
        out += section(sec_id, title, inner, tint)
    out += section("faqs", "Frequently asked questions", faq(p["faqs"]))
    out += related_section(path)
    out += form("enquiry", p["form_title"], p["form_intro"], p["form_subject"], path, p["form_fields"], p.get("form_button", "Send enquiry"))
    out += footer()
    return out


# ---------- page content ----------

COMMON_FIELDS = [
    ("name", "Full name", "text", True, None),
    ("email", "Work email", "email", True, None),
    ("company", "Company", "text", True, None),
    ("country", "Country", "text", True, None),
]

PAGES = [
    {
        "path": "/software-development-outsourcing",
        "crumb": "Software Development Outsourcing",
        "title": "Software Development Outsourcing Teams from India | Yardlines",
        "description": "Dedicated software developers, QA engineers and DevOps support from Coimbatore, India, working in overlapping hours with US, UK and Australian companies.",
        "h1_plain": "Software Development Outsourcing",
        "service_type": "Software development outsourcing",
        "eyebrow": "Technology and engineering",
        "h1": "Software development teams that work inside your product process",
        "answer": "Yardlines provides dedicated software development teams, including developers, QA engineers and DevOps support. Teams are managed from our delivery centre in Coimbatore, Tamil Nadu, work in hours that overlap with US, UK and Australian business days, and use your repositories, tools and release process.",
        "sections": [
            ("problem", "Why companies use managed development teams",
             paras("Roadmaps stall when a product needs senior engineers faster than local hiring allows. Contractors leave mid-project, and knowledge sits with individuals rather than the team.")
             + cards([
                 ("Hiring takes too long", "Senior engineers can take months to recruit locally. A managed pod can be scoped and onboarded on a planned timeline."),
                 ("Knowledge stays in the team", "Work is organised as a team with shared documentation, code review and handover, so one departure does not stop delivery."),
                 ("Capacity that scales", "Add or remove developers as the roadmap changes, without the overhead of employment in another country."),
             ]), False),
            ("services", "What we deliver",
             bullets([
                 "<strong>Dedicated development pods:</strong> full-stack, backend, frontend and mobile engineers organised around your product goals.",
                 "<strong>QA and test automation:</strong> manual and automated testing, regression suites and release checks.",
                 "<strong>DevOps support:</strong> CI/CD pipelines, environment set-up, monitoring and routine operations support.",
                 "<strong>Maintenance and support:</strong> bug fixing, technical debt reduction and ongoing enhancements.",
             ]), True),
            ("how", "How the model works",
             steps([
                 ("Scope", "We agree the roles, skills, hours and the outcomes that matter on a scoping call."),
                 ("Onboard", "The team joins your tools, repositories, standups and access rules. Access is limited to what the work needs."),
                 ("Deliver", "Work runs in sprints with your product owner setting priorities and approving architecture decisions."),
                 ("Review", "Weekly reporting and regular reviews show progress, risks and quality measures."),
             ]), False),
            ("control", "What you keep control of",
             bullets([
                 "Product priorities, roadmap and acceptance of finished work.",
                 "Architecture decisions and approval of major technical changes.",
                 "Ownership of code, repositories and infrastructure accounts, which stay in your name.",
                 "Access permissions, which can be changed or revoked at any time.",
             ]), True),
            ("quality", "Quality and security",
             paras("Code is reviewed through your pull request process. Development happens in your source control. Credentials are not shared between team members, and access is removed on offboarding. Client data is covered by a non-disclosure agreement and a data handling plan agreed before work starts.")
             , False),
            ("engagement", "Engagement models",
             table(["Model", "Best for", "How it runs"], [
                 ["One-week pilot", "Testing fit before a longer commitment", "A defined piece of work with agreed success criteria"],
                 ["Dedicated team", "Ongoing product development", "A stable pod with a monthly commitment and a named lead"],
                 ["Project team", "A fixed scope with a clear end point", "A team scoped to deliver specific milestones"],
             ]), True),
        ],
        "faqs": [
            ("How quickly can a development team start?", "Timelines depend on the roles, the number of people and the access your systems need. We confirm the start date on the scoping call."),
            ("Do you offer a trial before a longer engagement?", "Yes. A one-week pilot lets you test the team on a defined piece of work before you commit to a longer engagement."),
            ("Who owns the code?", "Your company owns the code, repositories and infrastructure accounts. Yardlines does not hold them in its own name."),
            ("Can the team work in our time zone?", "The team works in hours that overlap with US, UK and Australian business days. The exact overlap is agreed during scoping."),
        ],
        "form_title": "Request a software team assessment",
        "form_intro": paras("Tell us about the product and the skills you need. We will reply after reviewing your enquiry."),
        "form_subject": "Software development enquiry (Yardlines website)",
        "form_fields": COMMON_FIELDS + [
            ("team_size", "Number of people needed", "select", False, ["1 to 2", "3 to 5", "6 to 10", "More than 10", "Not sure"]),
            ("start", "Preferred start", "select", False, ["Within 1 month", "1 to 3 months", "Later", "Not sure"]),
            ("needs", "What do you need built, tested or run?", "textarea", True, None),
        ],
    },
    {
        "path": "/ai-development-outsourcing",
        "crumb": "AI and Data Development Outsourcing",
        "title": "AI Development and Data Teams from India | Yardlines",
        "description": "AI workflow automation, LLM application development and data engineering teams from Coimbatore, India, for businesses that need AI delivered into production.",
        "h1_plain": "AI and Data Development Outsourcing",
        "service_type": "AI development and data engineering outsourcing",
        "eyebrow": "AI and data",
        "h1": "AI and data teams that get prototypes into production",
        "answer": "Yardlines provides AI and data delivery teams for businesses that build AI features or automate internal workflows. Services include AI workflow implementation, LLM-based application development, data preparation and validation, and data engineering support, delivered as managed teams inside your engineering process.",
        "sections": [
            ("problem", "Why AI projects stall",
             paras("Many AI projects stop at a prototype. Hiring engineers who can build, evaluate and maintain AI systems is difficult, and quality is hard to judge without a clear measurement method.")
             + cards([
                 ("From prototype to production", "We build the integration, data flows and monitoring needed to run AI features in your product or operations."),
                 ("Measured quality", "Outputs are checked against agreed test sets and reviewed by people where accuracy matters."),
                 ("Data that is ready to use", "Cleaning, labelling and validation are handled by the team, so models and workflows get reliable inputs."),
             ]), False),
            ("services", "What we deliver",
             bullets([
                 "<strong>AI workflow automation:</strong> document extraction, classification, routing and approval steps built into your existing systems.",
                 "<strong>LLM application development:</strong> AI features integrated into your product, with prompt design, retrieval and guardrails.",
                 "<strong>Data engineering:</strong> pipelines, transformations and data quality checks.",
                 "<strong>Data preparation:</strong> cleaning, labelling and validation with documented review steps.",
                 "<strong>Evaluation and monitoring:</strong> test sets, accuracy tracking and alerts for failures.",
             ]), True),
            ("how", "How the model works",
             steps([
                 ("Assess", "We review the workflow, the data available and the outcome you want, and agree a measure of success."),
                 ("Prototype", "A working version runs on a sample of your real data inside an agreed time box."),
                 ("Build", "The team builds the production version, integrated with your systems and access controls."),
                 ("Operate", "Monitoring, review and improvements run as a managed service with regular reporting."),
             ]), False),
            ("control", "What you keep control of",
             bullets([
                 "Choice of AI models and providers, and where data is processed.",
                 "Decisions on what the AI may do without human approval.",
                 "Ownership of code, prompts, pipelines and evaluation data.",
                 "Access to data, which is limited to the agreed workflow and revocable at any time.",
             ]), True),
            ("quality", "Quality and security",
             paras("Every AI workflow has documented evaluation criteria and a review path for outputs that affect customers or money. Data is handled under a non-disclosure agreement and a data handling plan agreed before access is granted.")
             , False),
        ],
        "faqs": [
            ("Can you work with our data?", "Yes, under a non-disclosure agreement and a data handling plan agreed before access is granted. Access is limited to the agreed workflow."),
            ("Do you build AI features or only automate workflows?", "Both. We scope the work to the outcome you need, whether that is an AI feature in your product, an internal automation or a data pipeline."),
            ("How do you measure whether the AI works?", "We agree test sets and success measures at the start, track them through the project, and report results in each review."),
            ("Will a person check the AI's output?", "Where accuracy or financial impact matters, outputs are reviewed by a person. The review rules are agreed with you."),
        ],
        "form_title": "Request an AI and data assessment",
        "form_intro": paras("Describe the workflow or product you want to improve. We will reply after reviewing your enquiry."),
        "form_subject": "AI and data enquiry (Yardlines website)",
        "form_fields": COMMON_FIELDS + [
            ("interest", "What do you want to do?", "select", True, ["Automate a workflow", "Build an AI feature", "Data engineering", "Data preparation", "Not sure"]),
            ("needs", "Describe the workflow or outcome", "textarea", True, None),
        ],
    },
    {
        "path": "/back-office-outsourcing",
        "crumb": "Back-Office Outsourcing",
        "title": "Back-Office Outsourcing for Growing Businesses | Yardlines",
        "description": "Accounts payable and receivable, invoice processing, bookkeeping support, data entry and admin support delivered by managed teams from India, with your team keeping approval authority.",
        "h1_plain": "Back-Office Outsourcing",
        "service_type": "Back-office and finance operations outsourcing",
        "eyebrow": "Business operations and finance",
        "h1": "Back-office operations that run without expanding your team",
        "answer": "Yardlines runs back-office operations for international businesses, including accounts payable and receivable, invoice processing, bookkeeping support, bank reconciliation, data entry, and administrative and customer support. Managed teams in India work inside your existing systems, and your team keeps financial approval authority.",
        "sections": [
            ("problem", "Where back-office time goes",
             paras("Invoices, reconciliations, data entry and admin requests take time from people who should be doing higher-value work. Hiring for these roles locally is slow, and the work is hard to scale up or down.")
             + cards([
                 ("Finance workload", "Invoice processing, supplier statements and reconciliations are repeatable and can be run to a documented standard."),
                 ("Admin and data entry", "Records, forms and back-end updates are handled by a team that follows your rules."),
                 ("Customer and admin support", "Queries and routine requests are logged, answered and escalated as you specify."),
             ]), False),
            ("services", "Processes we take on",
             table(["Area", "Typical tasks"], [
                 ["Accounts payable", "Invoice mailbox management, data extraction and validation, PO and goods-receipt matching, vendor statement reconciliation, ERP posting support"],
                 ["Accounts receivable", "Client invoicing, payment tracking, collections follow-up, balance reconciliation"],
                 ["Bookkeeping support", "Transaction coding, bank reconciliation, month-end support as agreed"],
                 ["Data and admin", "Data entry and validation, document management, scheduling, routine admin"],
                 ["Customer and team support", "Query handling, ticket updates, internal helpdesk, escalation to your team"],
             ]), True),
            ("how", "How the model works",
             steps([
                 ("Map the process", "We document the current workflow, volumes, systems and exceptions."),
                 ("Pilot", "A defined workflow runs for an agreed period against success criteria."),
                 ("Transfer", "The process moves to the managed team with written procedures and access controls."),
                 ("Report", "Daily or weekly reports show volumes, exceptions and turnaround times."),
             ]), False),
            ("control", "What you keep control of",
             bullets([
                 "Financial approval authority. Payments and journal approvals stay with your team.",
                 "Access to bank and accounting systems, which is granted, limited and revocable by you.",
                 "Written procedures, which you approve before a process changes.",
                 "Your records. Data stays in your systems or in systems you control.",
             ]), True),
            ("quality", "Quality and controls",
             paras("Work is checked through maker-checker review, exception reports and agreed accuracy measures. Access is logged, and credentials are not shared. Data is covered by a non-disclosure agreement and a data handling plan agreed before work starts.")
             , False),
        ],
        "faqs": [
            ("Do you need access to our bank accounts?", "Only to the extent the agreed workflow requires, and that access is granted by your team and can be revoked at any time. Payment approvals remain with you."),
            ("Can you work with our accounting software?", "Yes. We work inside the accounting and ERP systems you already use, with access set up for the agreed workflow."),
            ("How do you handle exceptions?", "Exceptions are logged, reported and escalated to your team according to rules agreed during the process mapping."),
            ("Can we start with one process?", "Yes. Most clients begin with one workflow, such as accounts payable or invoice processing, before adding others."),
        ],
        "form_title": "Request a back-office process assessment",
        "form_intro": paras("Tell us which process takes the most time. We will reply after reviewing your enquiry."),
        "form_subject": "Back-office enquiry (Yardlines website)",
        "form_fields": COMMON_FIELDS + [
            ("function", "Which function do you need?", "select", True, ["Accounts payable", "Accounts receivable", "Bookkeeping support", "Data entry and admin", "Customer and team support", "Several areas"]),
            ("volume", "Approximate monthly volume", "text", False, None),
            ("needs", "What takes the most time today?", "textarea", True, None),
        ],
    },
    {
        "path": "/offshore-dedicated-team",
        "crumb": "Managed Offshore Teams",
        "title": "Managed Offshore Teams: Dedicated Pods, Not Just Headcount | Yardlines",
        "description": "How a managed offshore team differs from staff augmentation and freelancers, what Yardlines manages on your behalf, and how to start with a pilot.",
        "h1_plain": "Managed Offshore Teams",
        "service_type": "Managed offshore team provision",
        "eyebrow": "Managed offshore teams",
        "h1": "Managed offshore teams: dedicated pods, not just headcount",
        "answer": "A managed offshore team is a dedicated group of specialists who work on your goals while Yardlines manages hiring, training, tools, quality and continuity. You set the priorities and approve the work. Staff augmentation leaves day-to-day management of each person with you.",
        "sections": [
            ("compare", "Managed team, staff augmentation or freelancers",
             table(["", "Freelancers", "Staff augmentation", "Yardlines managed team"], [
                 ["Who manages day to day", "You", "You", "Yardlines, with your priorities"],
                 ["If someone leaves", "Your team finds a replacement", "Your team finds a replacement", "Yardlines manages replacement and handover"],
                 ["Quality accountability", "The individual", "The individual, with your oversight", "Yardlines, against agreed measures"],
                 ["Management time for you", "High", "High", "Low to medium, agreed in scoping"],
                 ["Continuity of knowledge", "Depends on the individual", "Depends on the individual", "Documented and shared across the team"],
             ]), False),
            ("scope", "What a managed team covers",
             cards([
                 ("Technology and AI", "Software development, QA and automation, DevOps and AI or data workflows."),
                 ("Finance and accounting", "Accounts payable and receivable, invoice processing, bookkeeping support and reconciliation."),
                 ("Business operations", "Data entry, admin, customer and team support, and routine back-office work."),
             ]), True),
            ("how", "How to start",
             steps([
                 ("Discuss", "A scoping call covers your goals, the roles you need and how the work is measured."),
                 ("Proposal", "You receive a written proposal with the team structure, process and engagement model."),
                 ("Pilot", "A one-week pilot or defined workflow tests the fit before a longer commitment."),
                 ("Scale", "The team grows when the results support it, with the same management and reporting."),
             ]), False),
            ("cost", "What it costs",
             paras("Cost depends on the roles, seniority, hours and scope. Indicative comparisons of local hiring and managed teams are available in the ROI calculator on the homepage. We confirm the figures for your situation in the scoping call, and the assumptions are shown alongside them.")
             , True),
        ],
        "faqs": [
            ("What happens if a team member leaves?", "Yardlines manages the replacement and handover so that work continues. The terms are set out in the agreement."),
            ("Do we have to manage each person?", "No. Yardlines manages the team day to day. You set priorities, approve work and receive regular reporting."),
            ("Is a managed team the same as hiring through an agency?", "No. An agency places one person. A managed team is a group that Yardlines runs against agreed outcomes and measures."),
            ("Can we start without setting up a company in India?", "Yes. Yardlines employs the team and manages delivery, so you do not need to establish an entity in India."),
        ],
        "form_title": "Discuss a managed team",
        "form_intro": paras("Tell us about the team you need. We will reply after reviewing your enquiry."),
        "form_subject": "Managed team enquiry (Yardlines website)",
        "form_fields": COMMON_FIELDS + [
            ("function", "Which area?", "select", True, ["Technology and AI", "Finance and accounting", "Business operations", "More than one area"]),
            ("team_size", "Number of people needed", "select", False, ["1 to 2", "3 to 5", "6 to 10", "More than 10", "Not sure"]),
            ("needs", "What would the team do?", "textarea", True, None),
        ],
    },
]


# ---------- industry pages ----------

STANDARD_STEPS = [
    ("Map the work", "We document the current process, volumes, systems and exceptions before any change."),
    ("Pilot", "A defined workflow runs for an agreed period against success criteria."),
    ("Transfer", "The process moves to a managed team with written procedures and access controls."),
    ("Report", "Regular reports show volumes, quality checks, exceptions and turnaround times."),
]


def industry_page(slug, name, h1, eyebrow, description, answer, pains, services, faqs, fields, subject, control):
    path = "/" + slug
    sections = [
        ("problem", "Where the work gets stuck", cards(pains), False),
        ("services", "What we take on", bullets(services), True),
        ("how", "How the model works", steps(STANDARD_STEPS), False),
        ("control", "What you keep control of", bullets(control), True),
    ]
    return {
        "path": path,
        "crumb": name,
        "title": f"{name} | Yardlines",
        "description": description,
        "h1_plain": name,
        "service_type": f"{name} outsourcing",
        "eyebrow": eyebrow,
        "h1": h1,
        "answer": answer,
        "sections": sections,
        "faqs": faqs,
        "form_title": f"Discuss {name.lower()} support",
        "form_intro": paras("Tell us about your business and the work you want to move. We will reply after reviewing your enquiry."),
        "form_subject": f"{name} enquiry (Yardlines website)",
        "form_fields": COMMON_FIELDS + fields,
    }


STD_CONTROL = [
    "Decisions and approvals that affect customers, money or compliance stay with your team.",
    "Access to your systems is granted for the agreed workflow only and can be revoked at any time.",
    "Written procedures, which you approve before a process changes.",
    "Your records, which stay in your systems or in systems you control.",
]

INDUSTRY_PAGES = [
    industry_page(
        "saas-technology-outsourcing", "SaaS and Technology Outsourcing",
        "Scale development velocity without scaling overhead",
        "SaaS and technology",
        "Outsourced SaaS development, QA automation and customer support ticket handling from managed teams in India, with bookkeeping support for subscription businesses.",
        "Yardlines supports SaaS and technology companies with dedicated engineering pods, QA automation, DevOps support, multichannel customer support ticket handling and AP/AR bookkeeping. Teams work in hours that overlap with US, UK and Australian business days, inside your repositories and tools.",
        [
            ("Release pressure", "Roadmaps slip when hiring cannot keep pace. A managed pod adds engineering and QA capacity on a planned timeline."),
            ("Support backlog", "Tickets queue up across chat, email and help centre channels. A trained team handles triage, first response and escalation rules you set."),
            ("Subscription finance", "Billing reconciliations, vendor invoices and receivables take time from the people who should be building the product."),
        ],
        [
            "<strong>Engineering pods:</strong> full-stack, backend and frontend developers working in your sprint process.",
            "<strong>QA and test automation:</strong> regression suites, automated tests and release checks.",
            "<strong>DevOps support:</strong> CI/CD pipelines, environment set-up and monitoring.",
            "<strong>Customer support operations:</strong> ticket triage, first-line responses and escalation to your team.",
            "<strong>AP/AR bookkeeping:</strong> invoice processing, subscription receivables and reconciliations.",
        ],
        [
            ("Do you work inside our engineering tools?", "Yes. The team uses your repositories, project tools and release process. Code stays in your accounts."),
            ("Can the support team follow our tone and escalation rules?", "Yes. We build the playbook from your existing macros and rules, and update it when your policies change."),
            ("Can you cover support hours outside India's working day?", "Coverage hours are agreed in scoping. Overlap with US, UK and Australian hours is designed into the rota."),
        ],
        [
            ("team_size", "Team needed", "select", False, ["Engineering pod", "QA and automation", "Customer support", "Bookkeeping", "Several areas"]),
            ("needs", "What would the team do?", "textarea", True, None),
        ],
        "SaaS and technology enquiry (Yardlines website)",
        STD_CONTROL,
    ),
    industry_page(
        "financial-services-outsourcing", "Financial Services Back-Office Outsourcing",
        "Back-office support with clear controls for financial services",
        "Financial services",
        "Back-office support for financial services firms: transaction reconciliation, audit support and KYC onboarding document work, delivered by managed teams with your compliance team in control.",
        "Yardlines supports financial services firms with back-office work including transaction audit reconciliation, document capture and checks for KYC customer onboarding, and operations administration. Work follows checklists you approve, and decisions that carry regulatory weight remain with your compliance team.",
        [
            ("Heavy documentation", "Onboarding files and transaction records need consistent checks. Inconsistent handling creates audit findings and delays."),
            ("Reconciliation volume", "Transaction audits and exception matching consume skilled time that should go to review and judgement."),
            ("Control requirements", "Any outsourced work has to fit your policies, access rules and audit trail from the first day."),
        ],
        [
            "<strong>KYC onboarding support:</strong> document capture, data checks against your checklist, and exception flagging for your review.",
            "<strong>Transaction audit reconciliation:</strong> matching, exception listing and working papers in your format.",
            "<strong>Operations administration:</strong> case handling, records updates and routine back-office work.",
            "<strong>Audit trail:</strong> every step is logged, and reports follow the structure your auditors expect.",
        ],
        [
            ("Do you make onboarding or compliance decisions?", "No. Decisions stay with your compliance team. Our team captures, checks and flags work to the checklist you approve."),
            ("How is access to customer data controlled?", "Access is limited to the agreed workflow, granted by your team, logged, and removed when a team member changes role or leaves."),
            ("Can the work meet our regulator's requirements?", "We design the process around your obligations, and your compliance team confirms that it meets them before go-live."),
        ],
        [
            ("function", "Which function?", "select", True, ["KYC onboarding support", "Transaction reconciliation", "Operations administration", "Several areas"]),
            ("needs", "What does the process involve?", "textarea", True, None),
        ],
        "Financial services enquiry (Yardlines website)",
        STD_CONTROL + ["Compliance decisions and regulatory reporting remain with your firm."],
    ),
    industry_page(
        "professional-services-outsourcing", "Professional Services Outsourcing",
        "Extend advisory capacity with white-label accounting support",
        "Professional services",
        "White-label bookkeeping, tax preparation review and transactional accounting for accounting firms, consultancies and advisors, delivered by managed teams in India under your brand.",
        "Yardlines supports accounting firms, consultancies and advisory practices with white-label bookkeeping, review of tax preparation files, and transactional accounting. Work is delivered under your brand and to your checklists, and your qualified professionals sign off the final output.",
        [
            ("Peak-season capacity", "Tax and year-end seasons create short bursts of work that are hard to staff locally without carrying idle cost."),
            ("Margin pressure", "Routine bookkeeping and preparation work absorbs billable time that should go to advisory work."),
            ("Quality consistency", "Clients expect the same format and standard on every file, whoever prepares it."),
        ],
        [
            "<strong>White-label bookkeeping:</strong> transaction coding, reconciliations and month-end support in your format.",
            "<strong>Tax preparation review:</strong> review of preparation files against your checklist, with exceptions raised to your team.",
            "<strong>Transactional accounting:</strong> journal entries, ledger work and working-paper preparation.",
            "<strong>Capacity on demand:</strong> teams that scale up for peak periods and scale back afterwards.",
        ],
        [
            ("Will our clients know Yardlines is involved?", "That is your choice. Under a white-label arrangement, the work is presented under your brand."),
            ("Who signs off the work?", "Your qualified professionals review and sign off the final output. Nothing is issued to a client without that review."),
            ("How do you handle peak periods?", "Capacity is planned with you in advance, so the team can be scaled up for the busy months and reduced afterwards."),
        ],
        [
            ("service", "Which service?", "select", True, ["White-label bookkeeping", "Tax preparation review", "Transactional accounting", "Several services"]),
            ("needs", "Describe your typical workload", "textarea", True, None),
        ],
        "Professional services enquiry (Yardlines website)",
        STD_CONTROL + ["Final sign-off on client work rests with your qualified professionals."],
    ),
    industry_page(
        "ecommerce-retail-outsourcing", "E-commerce and Retail Outsourcing",
        "Keep up with sales volume without adding back-office headcount",
        "E-commerce and retail",
        "E-commerce and retail back-office outsourcing: inventory ledger entry, vendor payouts, order matching and multichannel customer helpdesk support from managed teams in India.",
        "Yardlines supports e-commerce and retail businesses with inventory ledger entry, order and payment matching, vendor payout processing and multichannel customer helpdesk support. Teams work inside your marketplace, accounting and helpdesk tools, and your team keeps approval of payouts and refunds.",
        [
            ("Volume spikes", "Sales peaks create backlogs in order matching, inventory updates and customer messages that are hard to clear with a fixed team."),
            ("Multichannel support", "Queries arrive from several marketplaces and channels, each with its own rules and response standards."),
            ("Vendor payouts", "Payout runs and reconciliations are repetitive, error-prone and time-sensitive."),
        ],
        [
            "<strong>Inventory ledger entry:</strong> stock movements, adjustments and reconciliations to your system.",
            "<strong>Order and payment matching:</strong> marketplace and payment statements matched to orders.",
            "<strong>Vendor payouts:</strong> payout preparation, with release approved by your team.",
            "<strong>Multichannel helpdesk:</strong> responses across email, chat and marketplace messages, with escalation rules you set.",
        ],
        [
            ("Can the team work in our marketplace and helpdesk tools?", "Yes. Access is set up for the channels and systems in scope, with individual logins."),
            ("Who approves vendor payouts and refunds?", "Your team. The managed team prepares the work, and release stays with you."),
            ("How quickly can capacity be added for a sale?", "Peak plans are agreed in advance, so the team is in place before the busy period."),
        ],
        [
            ("function", "Which function?", "select", True, ["Inventory and ledger", "Order and payment matching", "Vendor payouts", "Customer helpdesk", "Several areas"]),
            ("needs", "Which channels and systems do you use?", "textarea", True, None),
        ],
        "E-commerce and retail enquiry (Yardlines website)",
        STD_CONTROL,
    ),
    industry_page(
        "logistics-transport-outsourcing", "Logistics and Transport Back-Office Outsourcing",
        "Digitise dispatch, carrier invoices and receivables",
        "Logistics and transport",
        "Logistics and transport back-office outsourcing: dispatch sheet digitisation, carrier invoice logs, bill of lading data capture and accounts receivable matching from managed teams in India.",
        "Yardlines supports logistics and transport companies with dispatch sheet digitisation, carrier invoice logging, bill of lading data capture and accounts receivable matching. Work runs inside your transport management and accounting systems, and your operations team keeps control of dispatch and carrier decisions.",
        [
            ("Paper-heavy operations", "Dispatch sheets, bills of lading and proof-of-delivery documents still arrive on paper or PDF and are re-keyed by hand."),
            ("Carrier invoice matching", "Carrier invoices need checking against shipments and rates before payment, and disputes build up when matching falls behind."),
            ("Receivables delay", "Unmatched proofs of delivery and short payments slow cash collection."),
        ],
        [
            "<strong>Dispatch digitisation:</strong> dispatch sheets captured into your system, checked against your format.",
            "<strong>Carrier invoice logs:</strong> invoices logged, matched to shipments and exceptions flagged.",
            "<strong>Bill of lading data capture:</strong> shipment, consignee and charge details keyed and validated.",
            "<strong>Accounts receivable matching:</strong> payments and proofs of delivery matched to invoices, with disputes listed for your team.",
        ],
        [
            ("Do you make dispatch or carrier decisions?", "No. Your operations team makes those decisions. We capture, match and flag work for them."),
            ("Can you work with our transport management system?", "Yes. We work inside the systems you use, with access set up for the agreed workflow."),
            ("How are errors in shipment data handled?", "Each batch has agreed quality checks, and exceptions are listed for your team to resolve."),
        ],
        [
            ("function", "Which process?", "select", True, ["Dispatch digitisation", "Carrier invoice logs", "Bill of lading capture", "Accounts receivable matching", "Several processes"]),
            ("needs", "Approximate monthly volume and systems used", "textarea", True, None),
        ],
        "Logistics and transport enquiry (Yardlines website)",
        STD_CONTROL,
    ),
    industry_page(
        "startup-offshore-teams", "Offshore Teams for Startups",
        "Protect your runway with offshore pods for engineering and operations",
        "Startups and scaleups",
        "Offshore pods for startups and scaleups: software engineering, bookkeeping and operations support from managed teams in India, designed to protect runway and scale with funding.",
        "Yardlines builds offshore pods for startups and scaleups covering software engineering, bookkeeping and operations. A pod is a small, managed team with a clear scope, and it can grow or shrink as funding and priorities change, without hiring and managing each person yourself.",
        [
            ("Runway pressure", "Local salaries and hiring costs consume runway before the product has found its market."),
            ("Hiring speed", "Early-stage teams need specialist skills quickly. Recruitment cycles are too long for the roadmap."),
            ("Operational load", "Founders end up running bookkeeping and admin themselves, taking time from customers and product."),
        ],
        [
            "<strong>Engineering pods:</strong> developers, QA and DevOps working on your product goals.",
            "<strong>Bookkeeping:</strong> transaction coding, invoices, bills and month-end support for your accounts.",
            "<strong>Operations support:</strong> admin, data work and customer support as your business needs it.",
            "<strong>Flexible scale:</strong> a team that grows with funding rounds and shrinks when priorities change.",
        ],
        [
            ("Do we need to set up a company in India?", "No. Yardlines employs and manages the team, so you do not need an entity in India."),
            ("Can we start small?", "Yes. Most startups begin with one pod or one workflow, then add more as the results justify it."),
            ("Who manages the team day to day?", "Yardlines manages the team. You set priorities, approve work and receive regular reports."),
        ],
        [
            ("pod", "Which pod do you need?", "select", True, ["Software engineering", "Bookkeeping", "Operations", "Several pods"]),
            ("needs", "What stage is the company at and what do you need first?", "textarea", True, None),
        ],
        "Startup offshore team enquiry (Yardlines website)",
        STD_CONTROL,
    ),
]


PAGES.extend(INDUSTRY_PAGES)


def industries_hub():
    path = "/industries"
    cards_html = cards([
        (f'<a class="hover:underline" href="{p["path"]}">{p["h1_plain"]}</a>', p["description"]) for p in INDUSTRY_PAGES
    ])
    intro = paras(
        "Yardlines works with businesses across software, financial services, professional services, e-commerce, logistics and startups. Each industry page describes the problems, the work we take on and how the model is controlled."
    )
    p = {
        "path": path,
        "crumb": "Industries",
        "title": "Industries We Support: Technology, Finance, Retail, Logistics | Yardlines",
        "description": "Managed offshore teams for SaaS and technology, financial services, professional services, e-commerce and retail, logistics and transport, and startups.",
        "h1_plain": "Industries",
        "service_type": "Industry-specific outsourcing",
        "eyebrow": "Industries",
        "h1": "Managed offshore teams for six industries",
        "answer": "Yardlines supports SaaS and technology, financial services, professional services, e-commerce and retail, logistics and transport, and startups. Each industry has a dedicated page describing the work we take on, how the model is controlled and the questions buyers ask most often.",
    }
    out = head(p["title"], p["description"], path, [
        jsonld_org(), breadcrumb(path, p["crumb"]),
    ])
    out += header()
    out += hero(p["eyebrow"], p["h1"], p["answer"])
    out += section("list", "Choose your industry", intro + cards_html, False)
    out += footer()
    return out


# ---------- blog ----------

BLOG_DATE = "2026-12-11"
BLOG_AUTHOR = "Yardlines Team"

BLOG_POSTS = [
    {
        "slug": "accounts-payable-outsourcing-without-losing-control",
        "title": "How to Outsource Accounts Payable Without Losing Financial Control",
        "description": "A practical guide to outsourcing accounts payable: which tasks to hand over, which approvals to keep, and the controls to put in place first.",
        "summary": "Outsourcing accounts payable can cut the manual load on your finance team. Keeping control means deciding in advance which tasks move, which approvals stay with you, and how exceptions are reported.",
        "cta": ("Discuss an accounts payable process assessment", "/back-office-outsourcing"),
        "body": [
            ("h2", "Start with the process, not the people"),
            ("p", "Before any work moves, map the accounts payable process from invoice receipt to payment. Note the systems used, the volumes, the approval limits and the cases that need judgement. A written process gives both sides a shared standard to measure against."),
            ("h2", "Decide which tasks can be handed over"),
            ("ul", [
                "Invoice mailbox management and logging",
                "Data extraction and validation against purchase orders",
                "Matching invoices to purchase orders and goods receipts",
                "Vendor statement reconciliation",
                "Preparing payment runs for your approval",
            ]),
            ("p", "Tasks that involve judgement, such as disputed invoices or unusual payment requests, usually stay with your team or are escalated to it."),
            ("h2", "Keep approval authority in your hands"),
            ("p", "Payments and journal approvals should remain with your company. The outsourced team prepares the work, and your authorised people approve it. Set approval limits in writing and check that the access the team holds matches them."),
            ("h2", "Put controls in place before go-live"),
            ("ul", [
                "Limit system access to the agreed workflow, with individual logins",
                "Use maker-checker review on payment preparation",
                "Agree how and when exceptions are reported and escalated",
                "Keep an audit trail of every change and approval",
                "Revoke access as soon as a team member changes role or leaves",
            ]),
            ("h2", "Start with a pilot"),
            ("p", "Run one supplier group or one invoice type for an agreed period. Measure accuracy, turnaround and the number of exceptions before you expand the scope."),
        ],
    },
    {
        "slug": "managed-offshore-team-vs-staff-augmentation",
        "title": "Managed Offshore Team or Staff Augmentation: What Is the Difference?",
        "description": "Staff augmentation and managed offshore teams both add capacity, but they differ in who manages the work and who answers for the results. Here is how to choose.",
        "summary": "Both models add people to your business without local hiring. The difference is who manages the day-to-day work and who is accountable for the outcome.",
        "cta": ("Discuss a managed team", "/offshore-dedicated-team"),
        "body": [
            ("h2", "What staff augmentation means"),
            ("p", "With staff augmentation, you hire individuals through a provider and manage each one yourself. You set the tasks, review the output and handle replacement if someone leaves."),
            ("h2", "What a managed offshore team means"),
            ("p", "A managed team is a group that the provider runs against agreed outcomes. The provider handles hiring, onboarding, tools, quality checks and continuity. You still set the priorities and approve the work."),
            ("h2", "How to choose"),
            ("table", ["Question", "Staff augmentation", "Managed team"], [
                ["Who manages day to day", "You", "The provider, with your priorities"],
                ["Who handles replacement", "Usually you", "The provider, with handover"],
                ["Who is accountable for quality", "Mainly you", "Shared, against agreed measures"],
                ["Management time needed", "High", "Lower, agreed in scoping"],
                ["Best when", "You have strong internal management and need specific skills", "You want to hand over a process or workstream"],
            ]),
            ("h2", "Questions to ask any provider"),
            ("ul", [
                "Who employs the people, and who manages their performance?",
                "What happens if a team member leaves mid-project?",
                "How are code, data and access controlled?",
                "How are results measured and reported?",
                "Can we start with a pilot?",
            ]),
        ],
    },
    {
        "slug": "checklist-before-outsourcing-software-development-to-india",
        "title": "Before You Outsource Software Development to India: A Checklist",
        "description": "A practical checklist for companies considering an offshore software team: ownership, access, communication, quality and how to start.",
        "summary": "An offshore software team can add engineering capacity quickly, but only if ownership, access and communication are settled before work begins. Use this checklist to assess any provider.",
        "cta": ("Discuss a software development team", "/software-development-outsourcing"),
        "body": [
            ("h2", "Ownership"),
            ("ul", [
                "Confirm that your company owns the code, repositories and infrastructure accounts from the first day.",
                "Check that the team works in your source control, not in a provider-owned environment.",
                "Agree who holds the credentials to production systems.",
            ]),
            ("h2", "Access and security"),
            ("ul", [
                "Limit access to the repositories and environments the work needs.",
                "Remove access when someone leaves the team, and review access regularly.",
                "Put a non-disclosure agreement and a data handling plan in place before access is granted.",
            ]),
            ("h2", "Communication and time zones"),
            ("ul", [
                "Agree the hours of overlap with your team and the rules for urgent issues.",
                "Set up a regular sprint review and a single point of contact on each side.",
                "Write the process down: how work is requested, reviewed and accepted.",
            ]),
            ("h2", "Quality"),
            ("ul", [
                "Use your existing code review process.",
                "Agree test and release standards before the first sprint.",
                "Ask to see a sample of the weekly reporting the team will produce.",
            ]),
            ("h2", "Start small"),
            ("p", "A pilot on a defined piece of work shows how the team communicates, how quickly it delivers and whether it meets your quality standard. Expand only once those are clear."),
        ],
    },
]


BLOG_POSTS.extend([
    {
        "slug": "how-to-compare-offshore-developer-cost-with-local-hiring",
        "title": "How to Compare the Cost of an Offshore Developer With a Local Hire",
        "description": "What to include when comparing offshore and local software developer costs: salary, benefits, recruitment, management time, tools and overhead.",
        "summary": "A fair comparison looks beyond the salary. Include recruitment, benefits, management time, tools and the cost of delay when a role stays open.",
        "cta": ("Use the ROI calculator on the homepage", "/#why-us"),
        "body": [
            ("h2", "Start with the full cost of a local hire"),
            ("p", "A local developer's cost is more than the salary. Include employer contributions and benefits, recruitment fees or advertising, equipment and software licences, workspace costs, and the time your managers spend on hiring and day-to-day supervision."),
            ("h2", "Add the cost of time to hire"),
            ("p", "A role that stays open for months delays the roadmap. When you compare options, estimate the value of the work that waits, not only the cost of the salary."),
            ("h2", "Count the full cost of an offshore team"),
            ("ul", [
                "The provider's fee for the team, including management and quality control",
                "Your own time for priorities, reviews and approvals",
                "Onboarding and any access or tool set-up",
                "Any travel or overlap-hour costs you choose to pay",
            ]),
            ("h2", "Compare the same scope"),
            ("p", "Compare the same roles, hours and skills on both sides. A senior engineer in one market is not directly comparable with a junior engineer in another. Agree the scope before you compare figures."),
            ("h2", "Check the result with a pilot"),
            ("p", "A short pilot shows whether the output meets your standards. A cost comparison is only useful if the work it buys meets the same standard."),
        ],
    },
    {
        "slug": "outsource-bookkeeping-for-accounting-firms",
        "title": "How Accounting Firms Can Outsource Bookkeeping Without Losing Client Trust",
        "description": "How accounting firms and consultancies can use white-label bookkeeping support: scope, quality control, sign-off and client communication.",
        "summary": "White-label bookkeeping lets a firm add capacity without changing how clients experience its service. The key is clear scope, a documented review process and sign-off by your own professionals.",
        "cta": ("Discuss white-label bookkeeping", "/professional-services-outsourcing"),
        "body": [
            ("h2", "Define the scope by client and task"),
            ("ul", [
                "Transaction coding and categorisation",
                "Bank and card reconciliations",
                "Accounts payable and receivable entries",
                "Month-end journals, as agreed",
                "Preparation files for your review",
            ]),
            ("h2", "Set a review standard"),
            ("p", "Agree a checklist for each task type. The outsourced team completes the checklist, and your team reviews the exceptions and signs off the output. A clear standard keeps quality consistent across clients."),
            ("h2", "Protect client confidentiality"),
            ("p", "Limit access to each client's records to the people who need it, and keep client files in systems your firm controls. Put a non-disclosure agreement and a data handling plan in place before work begins."),
            ("h2", "Keep the client experience unchanged"),
            ("p", "Under a white-label arrangement, your firm's name, templates and reporting stay in use. Clients receive the same format and the same point of contact."),
            ("h2", "Plan for peak periods"),
            ("p", "Tax and year-end seasons create short bursts of work. Plan the extra capacity with the provider in advance, so the team is in place before the busy period and can scale back afterwards."),
        ],
    },
    {
        "slug": "accounts-receivable-outsourcing-for-smes",
        "title": "Accounts Receivable Outsourcing for SMEs: What the Process Looks Like",
        "description": "A step-by-step view of accounts receivable outsourcing for small and medium businesses: invoicing, payment tracking, collections and reconciliation.",
        "summary": "Late payments and unmatched receipts absorb time a small business cannot spare. Outsourcing accounts receivable moves the routine work out, while your team keeps the customer decisions.",
        "cta": ("Discuss an accounts receivable process", "/back-office-outsourcing"),
        "body": [
            ("h2", "The core tasks"),
            ("ul", [
                "Raising invoices from agreed data",
                "Tracking payment due dates",
                "Following up on overdue invoices using your reminder rules",
                "Matching receipts to invoices",
                "Reporting on ageing and disputes",
            ]),
            ("h2", "What stays with your team"),
            ("p", "Credit decisions, payment plans, write-offs and disputes with customers remain with your team. The outsourced team prepares the information and raises issues for a decision."),
            ("h2", "Set the collection rules in writing"),
            ("p", "Agree the reminder schedule, the tone of each message and the escalation point before work starts. Written rules keep collections consistent and protect customer relationships."),
            ("h2", "Measure the right things"),
            ("ul", [
                "Average days to payment",
                "Share of invoices matched on the first pass",
                "Number of disputes raised and resolved",
                "Overdue balance by age",
            ]),
            ("h2", "Start with one customer segment"),
            ("p", "Begin with one group of customers or one invoice type. Expand once the reports show that the process works as agreed."),
        ],
    },
    {
        "slug": "data-entry-outsourcing-quality-checks",
        "title": "Data Entry Outsourcing: Quality Checks That Keep Records Accurate",
        "description": "How to keep outsourced data entry accurate: validation rules, sampling, exception reports and clear feedback loops.",
        "summary": "Data entry is simple to describe and easy to get wrong at volume. Accuracy depends on validation rules, regular sampling and a clear way to correct errors.",
        "cta": ("Discuss data entry and admin support", "/back-office-outsourcing"),
        "body": [
            ("h2", "Write the rules down"),
            ("p", "Define the fields, formats, mandatory values and the source of each piece of information. The clearer the rules, the fewer decisions the team has to make."),
            ("h2", "Build validation into the work"),
            ("ul", [
                "Mandatory-field checks before a record is saved",
                "Format checks for dates, codes and reference numbers",
                "Duplicate checks against existing records",
                "Totals checks where a batch has a known control figure",
            ]),
            ("h2", "Sample and review"),
            ("p", "Check a random sample of each batch against the source documents. Track the error rate by operator and by document type, so that training goes where it is needed."),
            ("h2", "Make feedback routine"),
            ("p", "Log each error with its cause and its fix. A short weekly review of the error log prevents the same mistakes from recurring."),
            ("h2", "Agree the quality target before go-live"),
            ("p", "Set a target accuracy level and the process for checking it. Report against the target every week so both teams can see the trend."),
        ],
    },
    {
        "slug": "ai-workflow-automation-first-project",
        "title": "Choosing Your First AI Workflow Automation Project",
        "description": "How to choose a first AI workflow automation project for an operations or product team: selecting the process, defining success and checking results.",
        "summary": "The first AI project should be a process that is frequent, well defined and easy to check. A narrow scope and a clear measure of success make the result easier to trust.",
        "cta": ("Discuss an AI and data assessment", "/ai-development-outsourcing"),
        "body": [
            ("h2", "Pick a process with clear inputs and outputs"),
            ("p", "Good first candidates are tasks where the input is a document or message and the output is a classification, an extracted field or a routed item. Examples include sorting incoming documents, extracting fields from forms and routing support requests."),
            ("h2", "Define success before you build"),
            ("ul", [
                "The accuracy level you need and how it is measured",
                "The volume the workflow handles each week",
                "The point at which a person reviews the output",
                "What happens when the system is unsure",
            ]),
            ("h2", "Build an evaluation set first"),
            ("p", "Collect real examples with the correct answers before building the workflow. Test every version against the same examples, so changes can be compared fairly."),
            ("h2", "Keep a person in the loop where it matters"),
            ("p", "For decisions that affect customers, money or compliance, the output should be reviewed before it is used. Agree the review rules with the people who own the outcome."),
            ("h2", "Monitor after launch"),
            ("p", "Track accuracy, exceptions and volumes after go-live. Data and models change over time, so monitoring is part of the work, not a one-off test."),
        ],
    },
    {
        "slug": "hire-dedicated-developers-india-steps",
        "title": "How to Hire Dedicated Developers in India: Step by Step",
        "description": "A step-by-step guide to hiring a dedicated developer team in India, from defining the roles to onboarding, reviews and scaling.",
        "summary": "A dedicated team works best when the roles, the process and the access are defined before the first sprint. These steps give a practical route from first enquiry to a working team.",
        "cta": ("Discuss a dedicated development team", "/software-development-outsourcing"),
        "body": [
            ("h2", "Step 1: Define the roles and outcomes"),
            ("p", "List the skills you need, such as backend, frontend, mobile, QA or DevOps, and the outcomes the team should deliver in the first three months."),
            ("h2", "Step 2: Agree the working model"),
            ("p", "Decide the hours of overlap, the sprint length, the reporting format and who sets priorities on your side."),
            ("h2", "Step 3: Set up access and ownership"),
            ("p", "Confirm that your company owns the code and the accounts, and grant access only to the systems each role needs. Put a non-disclosure agreement in place before access is granted."),
            ("h2", "Step 4: Onboard and review"),
            ("p", "Introduce the team to the product, the codebase and the standards. Review code and delivery closely in the first sprints, then reduce the review to the agreed level."),
            ("h2", "Step 5: Scale on evidence"),
            ("p", "Add people when the output and quality support it. Changes to the team should follow the same process as the original set-up."),
        ],
    },
    {
        "slug": "logistics-document-processing-outsourcing",
        "title": "Logistics Document Processing: What to Outsource and What to Keep",
        "description": "Which logistics documents and back-office tasks can be outsourced, including dispatch sheets, bills of lading and carrier invoices, and which decisions stay in-house.",
        "summary": "Logistics back offices handle large volumes of documents with fixed formats. Outsourcing capture, checking and matching frees operations staff, while dispatch and carrier decisions stay in-house.",
        "cta": ("Discuss logistics back-office support", "/logistics-transport-outsourcing"),
        "body": [
            ("h2", "Documents that suit outsourcing"),
            ("ul", [
                "Dispatch sheets and delivery notes",
                "Bills of lading, for data capture",
                "Carrier invoices, for logging and matching to shipments",
                "Proof-of-delivery documents, for matching to receivables",
            ]),
            ("h2", "Decisions that should stay in-house"),
            ("p", "Dispatch planning, carrier selection, rate negotiation and customer exceptions depend on operational knowledge and commercial judgement. Keep these with your operations team."),
            ("h2", "Build the document standard"),
            ("p", "Agree the fields to capture, the format for each field and the rules for missing or unclear information. A written standard makes the work repeatable across documents and shifts."),
            ("h2", "Check the data"),
            ("p", "Match captured data against shipment records, and list the exceptions for your team. Track the exception rate each week to see whether document quality is improving."),
            ("h2", "Connect to your systems carefully"),
            ("p", "Limit access to the transport management and accounting systems to the agreed workflow, and log every change."),
        ],
    },
    {
        "slug": "offshore-team-for-uk-agencies",
        "title": "An Offshore Team for UK Agencies: Time Zones, Contracts and Control",
        "description": "How UK agencies can add offshore delivery capacity: time zone overlap, contracting, invoicing and keeping control of client work.",
        "summary": "UK agencies often need extra delivery capacity without a larger local team. The practical questions are time zone overlap, how the work is contracted and invoiced, and how client work stays under your control.",
        "cta": ("Discuss a delivery partnership", "/partners"),
        "body": [
            ("h2", "Time zones"),
            ("p", "India is ahead of the UK for most of the year, so a team in India can start before UK working hours and hand over work at the end of the UK day. Agree the overlap window for meetings and urgent issues during scoping."),
            ("h2", "Contracting and invoicing"),
            ("p", "Agree the model, the scope and the invoicing basis in writing. Confirm the currency, payment terms and how changes to scope are approved."),
            ("h2", "Keeping control of client work"),
            ("ul", [
                "You keep the client relationship and the final approval of work.",
                "Code, documents and accounts stay in your name.",
                "Access is granted for the agreed scope and removed when it ends.",
            ]),
            ("h2", "Data protection"),
            ("p", "Confirm how personal data is handled, where it is stored and who can access it. Agree a data processing arrangement that meets your clients' requirements before any data is shared."),
            ("h2", "A practical starting point"),
            ("p", "A one-week pilot on a defined piece of work shows how the model works in practice before a longer commitment."),
        ],
    },
    {
        "slug": "offshore-team-for-australian-companies",
        "title": "Offshore Teams for Australian Companies: Overlap Hours and Practical Set-up",
        "description": "What Australian companies should consider before using an offshore team in India: overlap hours, communication, data handling and starting small.",
        "summary": "Australian companies can benefit from offshore delivery, but overlap hours and the working rhythm need planning. Agree these early, and start with a defined piece of work.",
        "cta": ("Discuss an offshore team", "/offshore-dedicated-team"),
        "body": [
            ("h2", "Working hours"),
            ("p", "The Indian working day overlaps with the Australian afternoon. The exact overlap changes with Australian daylight saving, so agree the overlap window with the provider before scoping the team."),
            ("h2", "Communication rhythm"),
            ("ul", [
                "A short daily stand-up in the overlap window",
                "A written handover at the end of each day",
                "A weekly review with a named contact on each side",
            ]),
            ("h2", "Data and privacy"),
            ("p", "Confirm the data your team will access, the systems it will use and the privacy obligations that apply to that data. Agree the handling rules in writing before access is granted."),
            ("h2", "Sectors that suit a first project"),
            ("p", "Logistics and freight back-office work, accounts payable, bookkeeping support and software testing are common first projects, because the scope can be defined and measured."),
            ("h2", "Start small"),
            ("p", "Begin with a pilot, measure the results, then expand the team. This keeps the decision based on evidence from your own work."),
        ],
    },
    {
        "slug": "white-label-outsourcing-for-consultants",
        "title": "White-Label Outsourcing for Consultants and Agencies: A Guide",
        "description": "How consultants and agencies can offer outsourced delivery under their own brand: models, responsibilities, quality control and client communication.",
        "summary": "White-label outsourcing lets a consultant or agency deliver more services under its own name. Clear responsibilities, quality control and agreed client communication make the arrangement work.",
        "cta": ("Apply to the partner programme", "/partners#enquiry"),
        "body": [
            ("h2", "What white-label means"),
            ("p", "The client deals only with your brand. The delivery work is carried out by a managed team, and you control how it is presented and reported to the client."),
            ("h2", "Define responsibilities"),
            ("table", ["Area", "Your firm", "Delivery partner"], [
                ["Client relationship", "Owns it", "No direct contact unless agreed"],
                ["Scope and priorities", "Agrees with the client", "Plans and delivers the agreed work"],
                ["Quality review", "Reviews and signs off", "Runs the checklist and reports exceptions"],
                ["Brand and templates", "Owns them", "Uses them as instructed"],
                ["Confidentiality", "Sets the rules", "Works under the agreed terms"],
            ]),
            ("h2", "Protect quality"),
            ("p", "Use the same review standards for outsourced work as for your own team's work. Your sign-off remains the final step before anything reaches a client."),
            ("h2", "Agree pricing and reporting in writing"),
            ("p", "Set how you price the service to clients, how the delivery cost is calculated and how often you receive reports. Put these terms in the agreement before the first client is onboarded."),
        ],
    },
])


BLOG_POSTS.extend([
    {
        "slug": "outsourced-bookkeeping-checklist-for-smes",
        "title": "Outsourced Bookkeeping Checklist for Small Businesses",
        "description": "A practical checklist for small businesses outsourcing bookkeeping: records to share, access rules, review routines and monthly reporting.",
        "summary": "Outsourced bookkeeping works best when the records, access and review routine are agreed before the first month closes. This checklist covers the steps before, during and after go-live.",
        "cta": ("Discuss bookkeeping support", "/professional-services-outsourcing"),
        "body": [
            ("h2", "Before you start"),
            ("ul", [
                "Confirm the accounting software and the chart of accounts",
                "Share bank feeds, card statements and supplier terms",
                "Agree the cut-off date for the first set of books",
                "Decide who approves journals and payments on your side",
            ]),
            ("h2", "Access and security"),
            ("ul", [
                "Give individual logins, never shared passwords",
                "Limit access to the accounts the work needs",
                "Put a data handling agreement in place before access is granted",
                "Remove access as soon as the engagement changes",
            ]),
            ("h2", "The monthly routine"),
            ("ul", [
                "Transaction coding by a fixed deadline",
                "Bank and card reconciliation",
                "Supplier and customer balance checks",
                "A short list of exceptions for your review",
                "A month-end report in an agreed format",
            ]),
            ("h2", "Review and sign-off"),
            ("p", "Your team reviews the exceptions and approves the month-end figures. Keep a record of each approval so the trail is clear for audits and advisers."),
            ("h2", "Signs the arrangement needs attention"),
            ("ul", [
                "Exceptions that repeat from month to month",
                "Reports that arrive late or in a different format",
                "Coding questions that nobody has written down",
            ]),
        ],
    },
    {
        "slug": "invoice-processing-outsourcing-guide",
        "title": "Invoice Processing Outsourcing: A Practical Guide",
        "description": "How invoice processing outsourcing works in practice: intake, data capture, matching, approval routing and the controls that keep it reliable.",
        "summary": "Invoice processing is high volume and rule-based, which makes it a strong candidate for outsourcing. The work is reliable when intake, matching and approval routing are defined in advance.",
        "cta": ("Discuss invoice processing support", "/back-office-outsourcing"),
        "body": [
            ("h2", "What invoice processing covers"),
            ("ul", [
                "Collecting invoices from email, portals and post",
                "Capturing supplier, date, amount and tax details",
                "Matching invoices to purchase orders and goods receipts",
                "Routing exceptions and approvals to the right person",
            ]),
            ("h2", "Set intake rules first"),
            ("p", "Decide which mailboxes and portals invoices arrive through, which suppliers send paper invoices, and how duplicates are handled. Clear intake rules remove most exceptions later."),
            ("h2", "Define matching tolerances"),
            ("p", "Agree how much variance is acceptable between an invoice and its purchase order before the item is flagged. A written tolerance keeps decisions consistent across the team."),
            ("h2", "Route approvals in your system"),
            ("p", "Approvals should follow your authority matrix. The outsourced team prepares each invoice for approval, and your approver decides whether to pay."),
            ("h2", "Track turnaround and accuracy"),
            ("ul", [
                "Time from receipt to approval",
                "Share of invoices matched on the first pass",
                "Errors found in sampling, by supplier",
            ]),
        ],
    },
    {
        "slug": "kpis-for-outsourced-teams",
        "title": "Key Performance Measures for Outsourced Teams",
        "description": "The measures that show whether an outsourced team is performing well: accuracy, turnaround, responsiveness, backlog and rework, and how to report them.",
        "summary": "An outsourced team should be measured on outcomes you have agreed in advance. A short set of measures, reviewed on a fixed schedule, shows whether the work is on track.",
        "cta": ("Discuss a managed team", "/offshore-dedicated-team"),
        "body": [
            ("h2", "Choose measures that match the work"),
            ("p", "Pick measures that reflect the outcome you care about. Too many measures hide the important ones, so start with five or fewer."),
            ("h2", "Five measures to start with"),
            ("ul", [
                "Accuracy: errors found in sampling, as a share of items checked",
                "Turnaround: time from request or receipt to completion",
                "Responsiveness: time to acknowledge and resolve an issue",
                "Backlog: work waiting at the end of each week",
                "Rework: items returned for correction",
            ]),
            ("h2", "Set targets before go-live"),
            ("p", "Agree the target for each measure during scoping. A target agreed after the work starts is hard to enforce and easy to dispute."),
            ("h2", "Review on a fixed cycle"),
            ("p", "Hold a weekly review of the numbers and a monthly review of trends. Use the same definitions every time, so the figures can be compared over months."),
            ("h2", "What good reporting includes"),
            ("ul", [
                "The measures and targets, with actual results",
                "The main exceptions and what was done about them",
                "Changes planned for the coming period",
            ]),
        ],
    },
    {
        "slug": "outsourcing-sla-what-to-include",
        "title": "Service Level Agreements for Outsourcing: What to Include",
        "description": "What a service level agreement for outsourced work should cover: scope, service levels, reporting, escalation, changes and exit terms.",
        "summary": "A service level agreement turns intentions into measurable commitments. The most useful ones are short, specific and tied to measures that both sides can check.",
        "cta": ("Discuss the terms of a pilot", "/partners"),
        "body": [
            ("h2", "Scope of work"),
            ("p", "Describe the processes, volumes and systems covered. Anything not listed is out of scope until it is agreed in writing."),
            ("h2", "Service levels"),
            ("ul", [
                "The measure, its definition and how it is calculated",
                "The target and the period it applies to",
                "What happens when a target is missed",
            ]),
            ("h2", "Reporting and reviews"),
            ("p", "State the report format, its frequency and the review meeting. Agree who attends from each side and how decisions are recorded."),
            ("h2", "Escalation"),
            ("p", "Set out the steps for raising issues, the people at each level and the response time expected. A short escalation path stops small problems from growing."),
            ("h2", "Changes and exit"),
            ("ul", [
                "How changes to scope or volume are requested and priced",
                "Notice periods for ending the arrangement",
                "Handover of documents, access and knowledge when it ends",
            ]),
        ],
    },
    {
        "slug": "qa-outsourcing-what-to-expect",
        "title": "QA Outsourcing: What to Expect in the First 90 Days",
        "description": "A realistic view of outsourced QA and test automation: the first weeks, the test plan, automation coverage and how quality is reported.",
        "summary": "Outsourced QA works best when the first weeks are used to learn the product and agree how quality is measured. Expectations are clearer when the first 90 days are planned in stages.",
        "cta": ("Discuss QA and test automation", "/software-development-outsourcing"),
        "body": [
            ("h2", "Weeks 1 to 2: learn the product"),
            ("p", "The QA team reviews the product, the existing test cases and the defect history. It agrees the environments, test data and defect workflow with your developers."),
            ("h2", "Weeks 3 to 6: build the test plan"),
            ("ul", [
                "Priority areas and the risks behind them",
                "Manual test cases for release-critical flows",
                "Agreed severity levels for defects",
            ]),
            ("h2", "Weeks 7 to 12: automate and report"),
            ("p", "Automation starts with stable, high-value tests. Results are reported after each build, and flaky tests are tracked and fixed rather than ignored."),
            ("h2", "What to measure"),
            ("ul", [
                "Defects found before and after release",
                "Test coverage of agreed critical flows",
                "Time to run the regression suite",
            ]),
            ("h2", "Keep developers in the loop"),
            ("p", "Quality improves when testers and developers review defects together. A short weekly triage meeting stops defects sitting unassigned."),
        ],
    },
    {
        "slug": "freight-forwarder-back-office-outsourcing",
        "title": "Back-Office Outsourcing for Freight Forwarders",
        "description": "How freight forwarders can outsource back-office work: shipment documents, carrier invoices, customer billing and receivables, with clear controls.",
        "summary": "Freight forwarders handle many documents for every shipment. Outsourcing the document-heavy back-office tasks frees operations staff, while pricing and carrier decisions stay in-house.",
        "cta": ("Discuss freight back-office support", "/logistics-transport-outsourcing"),
        "body": [
            ("h2", "Tasks that suit outsourcing"),
            ("ul", [
                "Shipment data entry from booking and dispatch records",
                "Logging and matching carrier invoices to shipments",
                "Preparing customer invoices from agreed data",
                "Tracking receivables and proofs of delivery",
            ]),
            ("h2", "Keep pricing and carrier decisions in-house"),
            ("p", "Rate quotes, carrier selection and customer exceptions depend on commercial judgement. These stay with your team, which receives the exceptions list from the outsourced team."),
            ("h2", "Standardise the documents"),
            ("p", "Agree the fields, formats and rules for incomplete shipments before work starts. A clear standard keeps output consistent across trade lanes and staff."),
            ("h2", "Control the systems"),
            ("p", "Use individual logins with access limited to the workflow. Log every change in the transport and accounting systems, so billing errors can be traced."),
            ("h2", "Measure what matters to operations"),
            ("ul", [
                "Documents processed per day, by type",
                "Invoices matched on the first pass",
                "Billing errors found after issue",
            ]),
        ],
    },
    {
        "slug": "data-security-checklist-offshore-teams",
        "title": "Data Security Checklist for Offshore Teams",
        "description": "A practical data security checklist for businesses working with offshore teams: access control, device rules, data handling, confidentiality and offboarding.",
        "summary": "Security is one of the first questions buyers ask about offshore work. A short, written checklist shows what is protected, who can access it and what happens when someone leaves.",
        "cta": ("Discuss our security approach", "/#why-us"),
        "body": [
            ("h2", "Access control"),
            ("ul", [
                "Individual logins, with multi-factor authentication where available",
                "Access limited to the systems each role needs",
                "Access reviewed on a fixed schedule",
            ]),
            ("h2", "Devices and networks"),
            ("ul", [
                "Company-managed or approved devices only",
                "Encrypted disks and screen locks",
                "No copies of client data on personal storage",
            ]),
            ("h2", "Data handling"),
            ("ul", [
                "Agreed rules for where data is stored and processed",
                "Retention and deletion periods in writing",
                "A process for reporting security incidents within a set time",
            ]),
            ("h2", "Confidentiality"),
            ("p", "Team members sign confidentiality terms, and a non-disclosure agreement covers the engagement. Staff training on handling client data is recorded."),
            ("h2", "Offboarding"),
            ("p", "When a person leaves the project, their access is removed the same day and their devices are checked. The removal is logged and confirmed to you."),
        ],
    },
    {
        "slug": "keeping-offshore-team-productive-long-term",
        "title": "How to Keep an Offshore Team Productive Over a Long Engagement",
        "description": "How to keep an offshore team productive and engaged over a long engagement: knowledge sharing, reviews, goals and regular reset points.",
        "summary": "Most offshore engagements start well and drift later. Regular reviews, shared knowledge and agreed reset points keep the team focused and the output consistent.",
        "cta": ("Talk to us about your team", "/offshore-dedicated-team"),
        "body": [
            ("h2", "Keep knowledge in writing"),
            ("p", "Maintain runbooks, process notes and a decision log. Documented knowledge protects the work when people change and helps new team members become productive faster."),
            ("h2", "Schedule reviews, not just reports"),
            ("ul", [
                "A weekly delivery review with your product or operations lead",
                "A monthly review of goals, measures and priorities",
                "A quarterly review of the team's scope and skills",
            ]),
            ("h2", "Give the team clear goals"),
            ("p", "A team that knows what success looks like makes better decisions. Share the business context behind priorities, not only the task list."),
            ("h2", "Plan reset points"),
            ("p", "Every few months, check whether the scope, team size and skills still fit the work. Adjust deliberately rather than letting the arrangement drift."),
            ("h2", "Recognise good work"),
            ("p", "Share results and give specific, timely feedback. Recognition keeps quality and motivation high over a long engagement."),
        ],
    },
])

BLOG_POSTS.extend([
    {
        "slug": "global-business-services-2026-what-the-data-says",
        "date": "2026-12-02",
        "title": "Global Business Services in 2026: What the Latest Data Says",
        "description": "What recent research says about AI, caution and outsourcing in global business services, and what it means for companies buying outsourced operations.",
        "summary": "Recent research shows AI starting to deliver measurable productivity gains in business services, while many leaders remain cautious about large new investments. Here is what that means for companies buying outsourced operations.",
        "cta": ("Discuss an operations assessment", "/back-office-outsourcing"),
        "body": [
            ("h2", "Where the market stands"),
            ("p", "PwC's Global Business Services Index 2026, published in September, reports that AI is starting to produce measurable productivity gains in areas with recurring operational bottlenecks. Half of the business services leaders surveyed say their company already has a defined AI roadmap."),
            ("h2", "The caution in the data"),
            ("p", "One in four business services leaders says geopolitical uncertainty has made them less likely to make large new investments. Arrangements that start small, can be measured and can grow or shrink suit that caution."),
            ("h2", "Outsourcing as a strategic lever"),
            ("p", "Analysts increasingly describe outsourcing as a route to digital transformation and AI adoption, not only a way to cut cost. Morgan Lewis frames the 2026 shift this way, pointing to global capability centres and global delivery models."),
            ("h2", "What this means for buyers"),
            ("ul", [
                "Measure the outcome you need before agreeing a scope",
                "Ask how AI is used in the delivery team and where human review stays",
                "Start with a pilot, then expand on the evidence",
            ]),
            ("p", "Yardlines delivers back-office and technology work with agreed review steps and reporting, so each stage can be checked before the next one starts."),
            ("sources", [
                ("PwC Global Business Services Index", "https://www.pwc.com/gx/en/1/industries/business-services/global-business-services-index.html"),
                ("Morgan Lewis: Outsourcing trends for 2026", "https://morganlewis.com/pubs/2026/01/outsourcing-trends-for-2026-ai-gccs-and-global-delivery-models"),
            ]),
            ("p", "Figures are taken from published summaries. Check them against the full reports before relying on them."),
        ],
    },
    {
        "slug": "ai-in-finance-operations-adoption-and-trust",
        "date": "2026-12-05",
        "title": "AI in Finance Operations: Adoption Is Rising, Trust Is the Constraint",
        "description": "Survey data on how finance and operations teams are adopting AI agents, where they still check the output, and which tasks should keep human review.",
        "summary": "AI use in finance and operations is growing quickly, but teams spend significant time checking the output. The useful question is not whether to use AI, but which steps can run automatically and which need a person to approve them.",
        "cta": ("Discuss back-office support", "/back-office-outsourcing"),
        "body": [
            ("h2", "Adoption is moving fast"),
            ("p", "A Zapier survey of 513 US business leaders found that use of AI agents in finance rose from 24% in 2025 to 41% in 2026. In operations it rose from 47% to 59%. Document analysis and summarisation, and data extraction and entry, were the most common uses."),
            ("h2", "Trust is the bottleneck"),
            ("p", "Finance teams are spending time checking AI output. One survey reports that teams spend about a quarter of their working week checking AI-generated work for accuracy. Trust, data quality and proving the return are the main constraints across the surveys reviewed."),
            ("h2", "Where human review should stay"),
            ("ul", [
                "Payment approvals and journal postings",
                "Exceptions that affect customers, suppliers or tax",
                "Any output that feeds a financial report",
            ]),
            ("h2", "A practical rule"),
            ("p", "Automate the repeatable steps, such as capture, matching and routing. Keep decisions and approvals with your team, and measure the accuracy of the automated steps every week."),
            ("sources", [
                ("Zapier survey, via CFO Dive", "https://www.cfodive.com/news/finance-teams-ramp-agentic-ai-adoption-zapier-survey/874855/"),
                ("ITPro: finance teams checking AI output", "https://www.itpro.com/uk/business/business-strategy/finance-teams-are-wasting-a-quarter-of-their-week-checking-ai-slop"),
            ]),
            ("p", "Survey sample sizes and definitions of adoption differ between sources, so the percentages are not directly comparable."),
        ],
    },
    {
        "slug": "freight-forwarding-2026-back-office-efficiency",
        "date": "2026-12-09",
        "title": "Freight Forwarding in 2026: Slower Growth Makes Back-Office Efficiency Matter",
        "description": "Market outlook for freight forwarding in 2026, what slower container growth means for operations, and where back-office work can recover time.",
        "summary": "Freight forwarding growth is expected to slow in 2026. When margins tighten, manual document work, billing errors and slow receivables cost more, so back-office efficiency becomes a priority.",
        "cta": ("Discuss freight back-office support", "/logistics-transport-outsourcing"),
        "body": [
            ("h2", "Growth is slowing"),
            ("p", "Transport Intelligence reports that the global freight forwarding market reached €208.1bn in 2025, with 4.4% real-terms growth, and expects growth to slow to about 2.5% in 2026. Other publishers give different estimates, so check the method before comparing them."),
            ("h2", "Container growth is slowing too"),
            ("p", "DHL expects container growth to slow from 4% in 2025 to 3% in 2026. Trade lanes will not move together, so volumes will vary by route."),
            ("h2", "Why back-office efficiency matters more"),
            ("p", "When margins are tighter, manual document handling, billing errors and slow receivables weigh more heavily. Documents per shipment, invoice matching and proof-of-delivery collection are where operations teams can recover time."),
            ("h2", "Where to start"),
            ("ul", [
                "Measure the documents processed per shipment and the time each takes",
                "List billing errors and their causes for the last quarter",
                "Outsource capture and matching work, and keep pricing and carrier decisions in-house",
            ]),
            ("sources", [
                ("Transport Intelligence, via Telsglobal", "https://telsglobal.com/media_center/tels_news/the-global-freight-forwarding-market-growth-will-cool-to-2-5-in-2026/"),
                ("DHL: Ocean Freight Market Outlook 2026", "https://go.freightforwarding.dhl.com/ocean-freight-market-outlook-2026"),
            ]),
            ("p", "Market-size and growth figures vary widely by publisher and method. Check them against the original reports."),
        ],
    },
    {
        "slug": "offshore-hiring-2026-talent-access",
        "date": "2026-12-12",
        "title": "Offshore Hiring in 2026: Access to Talent Matters as Much as Cost",
        "description": "How offshore hiring in India is changing in 2026: the cost gap, shifting demand toward AI and data roles, and why spreading the delivery footprint reduces risk.",
        "summary": "Offshore hiring is no longer only a cost decision. Demand is moving toward AI, cloud, cybersecurity and data skills, and buyers are weighing access to talent and continuity alongside price.",
        "cta": ("Discuss a managed team", "/offshore-dedicated-team"),
        "body": [
            ("h2", "Cost is not the only factor"),
            ("p", "Vendor analysis puts India's cost advantage over US salaries at roughly 70% to 85% at junior levels and 50% to 65% at senior levels. These figures come from providers of offshore services, so treat them as indicative and test them against your own role specifications."),
            ("h2", "Talent access is becoming the driver"),
            ("p", "Hiring demand is shifting toward AI, cloud, cybersecurity and data roles. Reporting from June 2026 describes active tech job openings falling to a 28-month low, while demand for specialist skills stayed strong."),
            ("h2", "Global capability centres are taking a larger share"),
            ("p", "One report says global capability centres made up around 27% of India's IT hiring demand in 2025, up from around 15% the year before. More companies are building their own offshore teams, which changes the talent available to outsourcing providers."),
            ("h2", "Spread the risk"),
            ("p", "Research cited by CIO recommends that enterprises broaden their hiring footprint beyond traditional offshore hubs. Relying on one location is a concentration risk, so plan for continuity, documentation and knowledge sharing across the team."),
            ("sources", [
                ("CIO: India tech pay and offshoring dynamics", "https://www.cio.com/article/4083886/india-tech-pay-plunges-40-signaling-a-shift-in-offshoring-dynamics.html"),
                ("Wisemonk: India cost to talent advantage", "https://www.wisemonk.io/blogs/india-cost-to-talent-advantage.md"),
            ]),
            ("p", "Several sources here are vendor or blog content. Treat the cost and share figures as indicative."),
        ],
    },
    {
        "slug": "nearshoring-trade-shifts-operations",
        "date": "2026-12-16",
        "title": "Nearshoring and Trade Shifts: What Changing Trade Lanes Mean for Operations",
        "description": "How manufacturing diversification and nearshoring change shipment documents and back-office work, and how operations teams can prepare.",
        "summary": "Manufacturing is diversifying, and trade lanes are shifting with it. Each new route brings its own documents, currencies and exceptions, so operations teams need clear rules for each lane before volumes move.",
        "cta": ("Discuss a logistics back-office assessment", "/logistics-transport-outsourcing"),
        "body": [
            ("h2", "Trade lanes are shifting"),
            ("p", "Manufacturing is diversifying, and trade lanes are changing with it. Industry outlooks point to growing production and trade hubs in Asia and to Mexico as a nearshoring base for US market access."),
            ("h2", "What changes for operations teams"),
            ("ul", [
                "Shipment documents come from more origins and carriers",
                "Currency, payment terms and tax treatment vary by lane",
                "Exception handling needs clear rules for each route",
            ]),
            ("h2", "How to prepare"),
            ("p", "Map your volumes by lane, document the standard for each document type, and check that your systems can handle new routes without manual rework."),
            ("sources", [
                ("UPS: 2026 Supply Chain Outlook", "https://www.ups.com/us/en/supplychain/resources/news-and-market-updates/2026-supply-chain-outlook"),
                ("The Loadstar: freight and supply chains in 2026", "https://theloadstar.com/freight-and-supply-chains-in-2026-key-trends-shaping-the-year-ahead/"),
            ]),
            ("p", "Trade volume and lane forecasts change quickly. Check the latest figures before planning capacity."),
        ],
    },
    {
        "slug": "starting-outsourcing-under-uncertainty",
        "date": "2026-12-19",
        "title": "Investing Under Uncertainty: How to Start an Outsourcing Relationship Without Big Commitments",
        "description": "How to start an outsourcing relationship in uncertain conditions: a defined first step, agreed success measures and clear terms for scaling up or stopping.",
        "summary": "When buyers are cautious, a well-defined pilot is the safest way to start. Define the process, the measures of success and the decision points before any large commitment.",
        "cta": ("Request a pilot discussion", "/#quote"),
        "body": [
            ("h2", "The caution is real"),
            ("p", "PwC's 2026 index found that one in four business services leaders says geopolitical uncertainty has made them less likely to make large new investments. Many buyers now prefer arrangements they can test first."),
            ("h2", "Structure the first step to limit risk"),
            ("ul", [
                "A defined process with measurable results, rather than a full function",
                "A fixed period with agreed review points",
                "Clear terms for scaling up, scaling down and ending the arrangement",
            ]),
            ("h2", "Decide what success looks like"),
            ("p", "Write down the three measures that will show the pilot worked, such as accuracy, turnaround and backlog. Agree the targets before work starts, and review them with the provider each week."),
            ("h2", "Keep the decision with you"),
            ("p", "A good pilot ends with a clear decision to expand, pause or stop, based on the evidence. You should be able to take that decision without being locked in."),
            ("sources", [
                ("PwC Global Business Services Index 2026", "https://www.pwc.com/gx/en/1/industries/business-services/global-business-services-index.html"),
            ]),
            ("p", "Check the figures against the full report before relying on them."),
        ],
    },
])


from datetime import date, timedelta

# Articles without a set date are dated from 12 September 2026, three days apart, so every date is in the past.
for _i, _post in enumerate(BLOG_POSTS):
    if "date" in _post:
        _post["date"] = date.fromisoformat(_post["date"])
    else:
        _post["date"] = date(2026, 9, 12) + timedelta(days=3 * _i)


def long_date(d):
    return f"{d.day} {d.strftime('%B %Y')}"


def render_blocks(blocks):
    out = []
    for block in blocks:
        kind = block[0]
        if kind == "h2":
            out.append(f'<h2 class="text-2xl font-extrabold text-slate-900 tracking-tight mt-10 mb-4">{esc(block[1])}</h2>')
        elif kind == "p":
            out.append(f'<p class="text-slate-700 leading-relaxed mb-4">{esc(block[1])}</p>')
        elif kind == "ul":
            lis = "".join(f"<li>{esc(i)}</li>" for i in block[1])
            out.append(f'<ul class="list-disc pl-6 space-y-2 text-slate-700 leading-relaxed mb-4">{lis}</ul>')
        elif kind == "sources":
            items = "".join(
                f'<li><a href="{esc(url)}" target="_blank" rel="noopener" class="text-blue-600 hover:underline">{esc(label)}</a></li>'
                for label, url in block[1]
            )
            out.append(
                '<div class="mt-10 mb-4 bg-slate-50 border border-slate-200 rounded-2xl p-6">'
                '<p class="text-xs font-bold text-slate-700 uppercase tracking-wider mb-3">Sources</p>'
                f'<ul class="list-disc pl-6 space-y-2 text-sm">{items}</ul></div>'
            )
        elif kind == "table":
            headers, rows = block[1], block[2]
            th = "".join(f'<th class="text-left font-bold text-slate-900 px-4 py-3 border-b border-slate-200">{esc(h)}</th>' for h in headers)
            trs = "".join(
                "<tr>" + "".join(f'<td class="px-4 py-3 border-b border-slate-100 align-top">{esc(c)}</td>' for c in r) + "</tr>"
                for r in rows
            )
            out.append(
                '<div class="overflow-x-auto rounded-2xl border border-slate-200 my-6">'
                f'<table class="w-full text-sm text-slate-700"><thead class="bg-slate-50"><tr>{th}</tr></thead><tbody>{trs}</tbody></table></div>'
            )
    return "".join(out)


def blog_sidebar(current_slug=None):
    """Right-hand sidebar used on blog pages: services, related articles and a partner card."""
    services = [
        ("/software-development-outsourcing", "Software Development"),
        ("/ai-development-outsourcing", "AI &amp; Data"),
        ("/back-office-outsourcing", "Back Office &amp; Finance"),
        ("/offshore-dedicated-team", "Managed Offshore Teams"),
        ("/industries", "All industries"),
    ]
    svc_links = "".join(
        f'<li><a href="{h}" class="block rounded-xl px-3 py-2 text-sm text-slate-700 hover:bg-blue-50 hover:text-blue-700">{l}</a></li>'
        for h, l in services
    )
    others = [p for p in BLOG_POSTS if p["slug"] != current_slug]
    related = others[:4]
    rel_links = "".join(
        f'<li><a href="/blog/{p["slug"]}" class="block text-sm font-semibold text-slate-800 hover:text-blue-700 leading-snug py-2 border-b border-slate-100 last:border-0">{esc(p["title"])}</a></li>'
        for p in related
    )
    return (
        '<aside class="lg:col-span-4 space-y-6 lg:sticky lg:top-28 self-start">'
        '<div class="bg-white border border-slate-200 rounded-3xl p-6 shadow-sm">'
        '<p class="text-xs font-bold text-blue-700 uppercase tracking-widest mb-3">Our services</p>'
        f'<ul class="space-y-1">{svc_links}</ul></div>'
        '<div class="bg-white border border-slate-200 rounded-3xl p-6 shadow-sm">'
        '<p class="text-xs font-bold text-blue-700 uppercase tracking-widest mb-3">Related articles</p>'
        f'<ul>{rel_links}</ul>'
        '<a href="/blog" class="inline-block mt-4 text-sm font-bold text-blue-600 hover:underline">All articles &rarr;</a></div>'
        '<div class="bg-gradient-to-br from-blue-600 to-blue-700 text-white rounded-3xl p-6 shadow-lg">'
        '<p class="text-xs font-bold uppercase tracking-widest text-blue-100 mb-2">Partners</p>'
        '<p class="font-bold text-lg leading-snug mb-4">Extend your delivery capacity with a Yardlines partnership.</p>'
        '<a href="/partners" class="inline-block bg-white text-blue-700 font-bold px-5 py-2.5 rounded-full text-sm">View the partner programme</a>'
        '</div>'
        "</aside>"
    )


def blog_article(post):
    path = f"/blog/{post['slug']}"
    article_schema = {
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": post["title"],
        "description": post["description"],
        "datePublished": post["date"].isoformat(),
        "dateModified": post["date"].isoformat(),
        "author": {"@type": "Organization", "name": BLOG_AUTHOR},
        "publisher": {"@id": ORG_ID},
        "mainEntityOfPage": SITE_URL + path,
    }
    crumbs = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE_URL + "/"},
            {"@type": "ListItem", "position": 2, "name": "Blog", "item": SITE_URL + "/blog"},
            {"@type": "ListItem", "position": 3, "name": post["title"], "item": SITE_URL + path},
        ],
    }
    article_meta = (
        '<meta property="og:type" content="article">'
        f'<meta property="article:published_time" content="{post["date"].isoformat()}T09:00:00+05:30">'
        f'<meta property="article:author" content="{esc(BLOG_AUTHOR)}">'
    )
    out = head(post["title"], post["description"], path, [jsonld_org(), crumbs, article_schema], article_meta)
    out += header()
    cta_label, cta_href = post["cta"]
    out += f"""<section class="bg-gradient-to-b from-blue-50/40 to-white pt-32 pb-12 border-b border-slate-100">
<div class="max-w-3xl mx-auto px-6">
<p class="text-xs font-bold text-blue-700 uppercase tracking-widest mb-4"><a href="/blog" class="hover:underline">Blog</a> &middot; {long_date(post['date'])}</p>
<h1 class="text-4xl font-extrabold tracking-tight text-slate-900 leading-tight mb-6">{esc(post['title'])}</h1>
<p data-answer class="text-lg text-slate-800 leading-relaxed bg-blue-50 border border-blue-100 rounded-2xl p-6">{esc(post['summary'])}</p>
<p class="text-sm text-slate-500 mt-4">By {esc(BLOG_AUTHOR)}</p>
</div></section>
<article class="py-12 bg-white">
<div class="max-w-[1440px] mx-auto px-4 sm:px-6 lg:px-8 grid grid-cols-1 lg:grid-cols-12 gap-12">
<div class="lg:col-span-8 max-w-3xl">
{render_blocks(post['body'])}
<div class="mt-12 bg-slate-50 border border-slate-200 rounded-3xl p-8">
<p class="font-bold text-slate-900 mb-4">Want to see how this applies to your business?</p>
<a href="{cta_href}" class="inline-block bg-blue-600 hover:bg-blue-700 text-white font-bold px-7 py-3.5 rounded-full text-sm shadow-lg shadow-blue-500/25">{esc(cta_label)}</a>
</div>
<p class="mt-10"><a href="/blog" class="text-blue-600 font-bold hover:underline">&larr; Back to all articles</a></p>
</div>
{blog_sidebar(post['slug'])}
</div></article>
"""
    out += footer()
    return out


def blog_index():
    path = "/blog"
    cards_html = "".join(
        '<a href="/blog/' + p["slug"] + '" class="block bg-white border border-slate-200 rounded-3xl p-8 shadow-sm hover:border-blue-500 hover:shadow-lg transition-all">'
        f'<p class="text-xs font-bold text-blue-700 uppercase tracking-wider">{long_date(p["date"])}</p>'
        f'<h2 class="text-xl font-extrabold text-slate-900 mt-2 mb-3">{esc(p["title"])}</h2>'
        f'<p class="text-sm text-slate-600 leading-relaxed">{esc(p["description"])}</p>'
        "</a>"
        for p in sorted(BLOG_POSTS, key=lambda x: x["date"], reverse=True)
    )
    crumbs = breadcrumb(path, "Blog")
    out = head("Blog: Outsourcing Guides for Finance, Operations and Software Teams | Yardlines",
               "Practical guides on outsourcing accounts payable, back-office operations and software development, from the Yardlines team.",
               path, [jsonld_org(), crumbs])
    out += header()
    out += f"""<section class="bg-gradient-to-b from-blue-50/40 to-white pt-32 pb-12 border-b border-slate-100">
<div class="max-w-5xl mx-auto px-6">
<p class="text-xs font-bold text-blue-700 uppercase tracking-widest mb-4">Blog</p>
<h1 class="text-4xl sm:text-5xl font-extrabold tracking-tight text-slate-900 leading-tight mb-4">Guides for outsourcing with confidence</h1>
<p class="text-lg text-slate-600 max-w-2xl leading-relaxed">Practical articles on finance operations, back-office work and software delivery, written by the Yardlines team.</p>
</div></section>
<section class="py-16 bg-white">
<div class="max-w-[1440px] mx-auto px-4 sm:px-6 lg:px-8 grid grid-cols-1 lg:grid-cols-12 gap-12">
<div class="lg:col-span-8 grid md:grid-cols-2 gap-6 content-start">{cards_html}</div>
{blog_sidebar()}
</div>
</section>
"""
    out += footer()
    return out


# ---------- partner page ----------

def partner_stories():
    path = ROOT / "data" / "partner_stories.json"
    if not path.exists():
        return []
    stories = json.loads(path.read_text(encoding="utf-8"))
    return [s for s in stories if s]


def story_card(s):
    name = s.get("partner") or s.get("descriptor") or "Partner"
    logo = f'<img src="{esc(s["logo"])}" alt="{esc(name)} logo" class="h-10 w-auto object-contain mb-4">' if s.get("logo") else ""
    actions = "".join(f"<li>{esc(a)}</li>" for a in s.get("actions", []))
    results = "".join(
        f'<li><span class="font-extrabold text-slate-900">{esc(r["figure"])}</span> {esc(r["meaning"])} <span class="text-slate-500">({esc(r["period"])})</span></li>'
        for r in s.get("results", [])
    )
    quote = ""
    if s.get("quote"):
        by = f'<footer class="text-xs text-slate-500 mt-2">{esc(s["quote_by"])}</footer>' if s.get("quote_by") else ""
        quote = f'<blockquote class="border-l-4 border-blue-600 pl-4 text-slate-700 italic mt-4">“{esc(s["quote"])}”{by}</blockquote>'
    return (
        '<article class="bg-white border border-slate-200 rounded-3xl p-6 sm:p-8 shadow-sm">'
        f'{logo}<p class="text-xs font-bold text-blue-700 uppercase tracking-wider">{esc(s.get("partner_type", "Partner"))}</p>'
        f'<h3 class="text-xl font-extrabold text-slate-900 mt-1">{esc(name)}</h3>'
        f'<p class="text-sm text-slate-600 mt-3"><strong>Challenge:</strong> {esc(s.get("challenge", ""))}</p>'
        f'<p class="text-sm font-bold text-slate-900 mt-4">What we did</p><ul class="list-disc pl-5 text-sm text-slate-600 space-y-1">{actions}</ul>'
        f'<p class="text-sm font-bold text-slate-900 mt-4">Results</p><ul class="list-disc pl-5 text-sm text-slate-600 space-y-1">{results}</ul>'
        f"{quote}</article>"
    )


def partner_directory():
    path = ROOT / "data" / "partners.json"
    if not path.exists():
        return ""
    items = [p for p in json.loads(path.read_text(encoding="utf-8")) if p]
    if not items:
        return ""
    cards_html = "".join(
        '<article class="w-72 flex-shrink-0 bg-white border border-slate-200 rounded-3xl p-6 shadow-sm whitespace-normal">'
        + (f'<img src="{esc(p["logo"])}" alt="{esc(p["name"])} logo" class="h-14 w-auto object-contain mb-4">' if p.get("logo") else "")
        + f'<p class="text-xs font-bold text-blue-700 uppercase tracking-wider">{esc(p.get("type", "Partner"))}</p>'
        + f'<h3 class="text-lg font-extrabold text-slate-900 mt-1">{esc(p["name"])}</h3>'
        + (f'<p class="text-sm text-slate-600 leading-relaxed mt-3">{esc(p["description"])}</p>' if p.get("description") else "")
        + (f'<a class="inline-block text-sm font-bold text-blue-600 hover:underline mt-4" href="{esc(p["website"])}" rel="noopener" target="_blank">Visit {esc(p["name"])} website</a>' if p.get("website") else "")
        + "</article>"
        for p in items
    )
    # One row of partner cards that slides continuously. The list is written twice so the loop
    # restarts seamlessly; the second copy is hidden from screen readers.
    copy = f'<div class="flex gap-6 pr-6">{cards_html}</div>'
    copy_hidden = f'<div class="flex gap-6 pr-6" aria-hidden="true">{cards_html}</div>'
    seconds = max(12, len(items) * 6)
    marquee = (
        "<style>"
        "@keyframes partner-slide{from{transform:translateX(0)}to{transform:translateX(-50%)}}"
        ".partner-track{animation:partner-slide linear infinite;width:max-content}"
        ".partner-marquee:hover .partner-track,.partner-marquee:focus-within .partner-track{animation-play-state:paused}"
        "@media (prefers-reduced-motion: reduce){.partner-track{animation:none}}"
        "</style>"
        '<div class="partner-marquee overflow-hidden py-4">'
        f'<div class="partner-track flex" style="animation-duration:{seconds}s">{copy}{copy_hidden}</div>'
        "</div>"
    )
    return (
        '<section id="directory" class="bg-slate-50 py-16 border-t border-slate-100">'
        '<div class="max-w-[1440px] mx-auto px-4 sm:px-6 lg:px-8">'
        '<h2 class="text-2xl sm:text-3xl font-extrabold text-slate-900 tracking-tight mb-6">Our partners</h2>'
        + paras("Organisations we work with through the Yardlines partner programme.")
        + marquee
        + "</div></section>"
    )


def home_partner_block():
    """Compact sliding partner row for the homepage. Each card links to the partnership page."""
    path = ROOT / "data" / "partners.json"
    items = [p for p in json.loads(path.read_text(encoding="utf-8")) if p] if path.exists() else []
    if not items:
        return ""
    cards_html = "".join(
        '<a href="/partners" class="w-64 flex-shrink-0 bg-white border border-slate-200 rounded-2xl p-5 shadow-sm hover:border-blue-500 hover:shadow-lg transition-all flex items-center gap-4">'
        + (
            f'<img src="{esc(p["logo"])}" alt="{esc(p["name"])} logo" class="h-12 w-12 flex-shrink-0 object-contain">'
            if p.get("logo")
            else f'<span class="h-12 w-12 flex-shrink-0 rounded-xl bg-blue-50 text-blue-700 font-extrabold flex items-center justify-center">{esc(p["name"][:1])}</span>'
        )
        + f'<span class="min-w-0"><span class="block text-[11px] font-bold text-blue-700 uppercase tracking-wider">{esc(p.get("type", "Partner"))}</span>'
        + f'<span class="block font-bold text-slate-900 text-sm leading-snug">{esc(p["name"])}</span></span>'
        + "</a>"
        for p in items
    )
    copy = f'<div class="flex gap-6 pr-6">{cards_html}</div>'
    copy_hidden = f'<div class="flex gap-6 pr-6" aria-hidden="true">{cards_html}</div>'
    seconds = max(12, len(items) * 6)
    return (
        '<section id="partners-home" class="py-24 bg-white border-t border-slate-100">'
        '<style>'
        "@keyframes home-partner-slide{from{transform:translateX(0)}to{transform:translateX(-50%)}}"
        ".home-partner-track{animation:home-partner-slide linear infinite;width:max-content}"
        ".home-partner-marquee:hover .home-partner-track,.home-partner-marquee:focus-within .home-partner-track{animation-play-state:paused}"
        "@media (prefers-reduced-motion: reduce){.home-partner-track{animation:none}}"
        "</style>"
        '<div class="max-w-[1440px] mx-auto px-4 sm:px-6 lg:px-8">'
        '<div class="text-center max-w-3xl mx-auto mb-12 space-y-4">'
        '<span class="text-xs font-bold text-blue-600 uppercase tracking-widest block">Our Partners</span>'
        '<h3 class="text-4xl sm:text-5xl font-extrabold text-slate-900 tracking-tight">Partners Who Extend Our Delivery</h3>'
        '<p class="text-slate-600 text-sm max-w-xl mx-auto leading-relaxed">Consultants, agencies and businesses we work with through the Yardlines partner programme. Select a partner to learn about partnership options.</p>'
        "</div>"
        '<div class="home-partner-marquee overflow-hidden py-4">'
        f'<div class="home-partner-track flex" style="animation-duration:{seconds}s">{copy}{copy_hidden}</div>'
        "</div>"
        '<div class="text-center mt-10"><a href="/partners#enquiry" class="inline-block bg-blue-600 hover:bg-blue-700 text-white font-bold px-7 py-3.5 rounded-full text-sm shadow-lg shadow-blue-500/25">Become a partner</a></div>'
        "</div></section>"
    )


def update_homepage_partners():
    page = ROOT / "index.html"
    s = page.read_text(encoding="utf-8")
    start, end = "<!-- partner-marquee:start -->", "<!-- partner-marquee:end -->"
    if start not in s or end not in s:
        return False
    a = s.index(start) + len(start)
    b = s.index(end)
    s = s[:a] + "\n" + home_partner_block() + "\n    " + s[b:]
    page.write_text(s, encoding="utf-8", newline="\n")
    return True


def build_partners():
    path = "/partners"
    stories = partner_stories()
    directory = partner_directory()
    proof = ""
    if stories:
        proof = section(
            "stories",
            "Partner stories",
            paras("Each story shows the partner's challenge, what was done and the measured result, with the period it covers.")
            + f'<div class="grid md:grid-cols-2 gap-6">{"".join(story_card(s) for s in stories)}</div>',
            tint=False,
        )
    models = cards([
        ("Referral Partner", "Introduce clients who need technology, finance or back-office support. Agreed commission is paid on signed engagements."),
        ("Delivery Partner", "Use Yardlines as your offshore delivery team. You keep the client relationship and we run the delivery."),
        ("White-Label Partner", "Offer Yardlines services to your clients under your own brand, with delivery managed by Yardlines."),
    ])
    types = bullets([
        "Business and management consultants",
        "Accounting firms and bookkeeping practices",
        "Software development and digital agencies",
        "Recruitment agencies",
        "Independent business advisors",
        "Fractional COOs and CFOs",
    ])
    steps_html = steps([
        ("Enquire", "Tell us about your firm, your clients and the services you want to deliver."),
        ("Discuss", "A short call confirms fit, the partnership model and the expected workload."),
        ("Agree", "We agree terms in writing, including commission or delivery pricing where relevant."),
        ("Launch", "You receive a capability deck, a partner contact and a process for introducing clients."),
    ])
    inner_intro = paras(
        "Yardlines works with consultants, accounting firms, agencies and advisors who want to expand their delivery capacity without building their own offshore team. Partners can refer clients, deliver Yardlines teams under their own management, or offer Yardlines services under their own brand."
    )
    body_sections = [
        ("models", "Three ways to partner", models, False),
        ("types", "Who we work with", types, True),
        ("how", "How a partnership starts", steps_html, False),
    ]
    p = {
        "path": path,
        "crumb": "Partner Programme",
        "title": "Partner Programme: Referral, Delivery and White-Label | Yardlines",
        "description": "Yardlines partner programme for consultants, accounting firms, agencies and advisors: referral, delivery and white-label models for managed technology, finance and operations teams.",
        "h1_plain": "Yardlines Partner Programme",
        "service_type": "Partner programme for outsourced delivery",
        "eyebrow": "Partner programme",
        "h1": "Extend your delivery capacity with a Yardlines partnership",
        "answer": "Yardlines runs a partner programme for consultants, accounting firms, agencies and advisors. Partners can refer clients, deliver Yardlines teams under their own management, or offer Yardlines services under their own brand. Each partnership starts with a short discussion and is agreed in writing.",
        "sections": [],
        "faqs": [
            ("Who can become a partner?", "Consultants, accounting firms, software and digital agencies, recruitment agencies, independent advisors and fractional executives who serve businesses that need technology, finance or operations support."),
            ("How are referral commissions paid?", "Commission terms are agreed in writing and paid on signed engagements. The terms are shared in the partner deck during the discussion."),
            ("Do partners need an offshore entity?", "No. Yardlines employs and manages the delivery team, so partners do not need to establish an entity in India."),
            ("Will our clients know we use Yardlines?", "That depends on the model. Referral and delivery partners can choose whether to disclose Yardlines. White-label partners present the service under their own brand."),
        ],
        "form_title": "Apply to become a partner",
        "form_intro": paras("Tell us about your firm and the clients you serve. We will reply after reviewing your enquiry."),
        "form_subject": "Partner enquiry (Yardlines website)",
        "form_fields": [
            ("company", "Company name", "text", True, None),
            ("website", "Website", "text", True, None),
            ("name", "Contact name", "text", True, None),
            ("email", "Work email", "email", True, None),
            ("country", "Country", "text", True, None),
            ("business_type", "Business type", "select", True, ["Consultancy", "Accounting firm", "Software or digital agency", "Recruitment agency", "Independent advisor", "Fractional executive", "Other"]),
            ("model", "Partnership model", "select", True, ["Referral", "Delivery", "White-label", "Not sure"]),
            ("client_base", "Existing client base (approximate)", "text", False, None),
            ("services", "Services you want to deliver or refer", "text", False, None),
            ("workload", "Expected monthly workload", "text", False, None),
        ],
        "form_button": "Send partner enquiry",
    }
    out = head(p["title"], p["description"], path, [
        jsonld_org(),
        breadcrumb(path, p["crumb"]),
        service_schema(p["h1_plain"], p["description"], p["service_type"], path),
        faq_schema(p["faqs"]),
    ])
    out += header()
    out += hero(p["eyebrow"], p["h1"], p["answer"])
    out += section("intro", "About the programme", inner_intro, False)
    for sec_id, title, inner, tint in body_sections:
        out += section(sec_id, title, inner, tint)
    out += directory
    out += proof
    out += section("faqs", "Frequently asked questions", faq(p["faqs"]), True)
    out += form("enquiry", p["form_title"], p["form_intro"], p["form_subject"], path, p["form_fields"], p["form_button"])
    out += footer()
    return out


# ---------- site files ----------

def build_service(p):
    return build_page(p)


def write(rel, content):
    target = ROOT / rel
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8", newline="\n")
    return target


def site_files(urls):
    lastmod = TODAY
    def _lastmod(u):
        for post in BLOG_POSTS:
            if u == f"/blog/{post['slug']}":
                return post["date"].isoformat()
        return lastmod

    entries = "".join(
        f"  <url><loc>{SITE_URL}{u}</loc><lastmod>{_lastmod(u)}</lastmod></url>\n" for u in urls
    )
    sitemap = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f"  <url><loc>{SITE_URL}/</loc><lastmod>{lastmod}</lastmod></url>\n"
        f"{entries}</urlset>\n"
    )
    robots = (
        "User-agent: *\n"
        "Allow: /\n\n"
        f"Sitemap: {SITE_URL}/sitemap.xml\n"
    )
    lines = [
        "# Yardlines",
        "",
        "> Yardlines (YARDLINES SOLUTIONS (OPC) PRIVATE LIMITED) is a globally managed solutions company based in Coimbatore, Tamil Nadu, India. It provides managed offshore teams in software development, QA and DevOps, AI and data, back-office operations, and finance and accounting, working in overlapping hours with US, UK and Australian businesses.",
        "",
        "## Services",
        "",
    ]
    for p in PAGES:
        lines.append(f"- [{p['h1_plain']}]({SITE_URL}{p['path']}): {p['description']}")
    lines += [
        "",
        "## Partners",
        "",
        f"- [Partner programme]({SITE_URL}/partners): referral, delivery and white-label partnerships.",
        "",
        "## Blog",
        "",
        *[f"- [{p['title']}]({SITE_URL}/blog/{p['slug']}): {p['description']}" for p in BLOG_POSTS],
        "",
        "## Company",
        "",
        f"- [Homepage]({SITE_URL}/): overview, ROI calculator and quote request.",
        f"- Contact: {EMAIL}, {PHONE}",
        f"- LinkedIn: {LINKEDIN}",
        "",
    ]
    return sitemap, robots, "\n".join(lines)


def main():
    for p in PAGES:
        write(p["path"].lstrip("/") + "/index.html", build_service(p))
    write("partners/index.html", build_partners())
    write("industries/index.html", industries_hub())
    update_homepage_partners()
    update_homepage_ga()
    write("blog/index.html", blog_index())
    for post in BLOG_POSTS:
        write(f"blog/{post['slug']}/index.html", blog_article(post))
    urls = [p["path"] for p in PAGES] + ["/partners", "/industries", "/blog"] + [f"/blog/{p['slug']}" for p in BLOG_POSTS]
    sitemap, robots, llms = site_files(urls)
    write("sitemap.xml", sitemap)
    write("robots.txt", robots)
    write("llms.txt", llms)
    print("Built:", ", ".join(urls), "+ sitemap.xml, robots.txt, llms.txt")


if __name__ == "__main__":
    main()
