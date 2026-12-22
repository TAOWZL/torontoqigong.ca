#!/usr/bin/env python3
"""Builds the torontoqigong.ca static site into ../docs. Edit SITE and PAGES, rerun.

Usage: python3 src/build.py [--strict]
seats_note: if SITE["seats_note_set"] is more than 60 days old, the build drops the
sentence from every page and prints a WARNING. With --strict the build fails instead.
"""
import json, os, re, sys, datetime, hashlib
from html.parser import HTMLParser

OUT = os.path.join(os.path.dirname(__file__), "..", "docs")
TODAY = datetime.date.today().isoformat()

SITE = {
    "name": "Toronto Qigong",
    "domain": "https://torontoqigong.ca",
    "operator": "Wuji Xuan Life Wellness Ltd",
    "street": "255 Broadview Ave", "unit": "Ground Floor",
    "city": "Toronto", "region": "ON", "country": "CA",
    "postal": "M4M 2G6",
    "phone": "416-595-5525", "phone_e164": "+14165955525",
    "email": "admin@wujixuan.org",
    "trial_url": "https://buy.stripe.com/8x228qePkgwX3b0cWZ3Nm0E", "monthly_url": "https://buy.stripe.com/9B600i36C6Wn26Wf573Nm0j",
    "portal_url": "https://billing.stripe.com/p/login/eVqbJ0ePkfsTfXMaOR3Nm00",
    "silver_reiki": "Saturday Reiki training on the 2nd and 4th Saturdays from 11 am to 1 pm (entry by interview)",  # matches the Stripe Silver confirmation
    "seats_note": "In-person class: space for five more students as of December 2026. Online places are not limited.", "seats_note_set": "2026-12-04",  # owner, Dec 4 2026: at most 5 more
    "noindex": False,         # set True only for a staging build
    "map_url": "https://maps.google.com/?cid=4381801020569972829",
    "sameAs": ["https://maps.google.com/?cid=4381801020569972829"],  # Google listing only. Toronto Qigong has no social accounts of its own (Zac, Nov 20 2026); never add Wuji or Lane Z accounts here
    "geo": (43.6629192, -79.351416),  # Google listing pin, 255 Broadview Ave
}

BOOK_LABEL = "Book your $20 first class, in person"
TEXT_PAGES = ("private-qigong-lessons.html", "online-qigong-class.html")

NAV = [("neigong-class.html","Saturday class"),("private-qigong-lessons.html","Private lessons"),("online-qigong-class.html","Online"),
       ("qigong-forms.html","Forms"),("qigong-class-cost.html","Cost"),("what-is-neigong.html","What is neigong")]

def addr_line():
    p = f" {SITE['postal']}" if SITE["postal"] else ""
    return f"{SITE['street']}, {SITE['unit']}, {SITE['city']}, {SITE['region']}{p}"

def business_schema():
    a = {"@type":"PostalAddress","streetAddress":SITE["street"],"addressLocality":SITE["city"],
         "addressRegion":SITE["region"],"addressCountry":SITE["country"]}
    if SITE["postal"]: a["postalCode"] = SITE["postal"]
    s = {"@type":["LocalBusiness","EducationalOrganization"],"@id":SITE["domain"]+"/#school",
         "name":SITE["name"],"url":SITE["domain"]+"/","image":SITE["domain"]+"/assets/img/zachary-lui-hero-980.jpg","telephone":SITE["phone_e164"],"email":SITE["email"],
         "address":a,"areaServed":["Toronto","Riverdale","Leslieville","East York","Canada"],
         "knowsAbout":["Qigong","Neigong","Baduanjin (Eight Pieces of Brocade)","Fragrant Qigong (Xianggong)","Yijinjing (Sinew Changing Classic)","Huangdi Yinfu Jing","Standing Post (Zhan zhuang)","Swimming Dragon (Youlonggong)","Yang style Taijiquan","Six Healing Sounds","Microcosmic Orbit"],
         "parentOrganization":{"@type":"Organization","name":SITE["operator"],"url":"https://wujixuan.ca/"},
         "openingHoursSpecification":[{"@type":"OpeningHoursSpecification","dayOfWeek":"Saturday","opens":"10:00","closes":"11:00"}],
         "description":"Neigong and qigong classes in Toronto at 255 Broadview Ave and live online. Saturday group class in person and online, private lessons in person or online through the week.",
         "makesOffer":[
           {"@type":"Offer","name":"First class","price":"20.00","priceCurrency":"CAD","priceSpecification":{"@type":"PriceSpecification","price":"20.00","priceCurrency":"CAD","valueAddedTaxIncluded":True},"description":"One Saturday neigong class in person. Tax included."},
           {"@type":"Offer","name":"Drop-in class","price":"30.00","priceCurrency":"CAD","priceSpecification":{"@type":"PriceSpecification","price":"30.00","priceCurrency":"CAD","valueAddedTaxIncluded":False},"description":"One Saturday neigong class after your first class. Plus HST."},
           {"@type":"Offer","name":"Private lesson","price":"150.00","priceCurrency":"CAD","priceSpecification":{"@type":"UnitPriceSpecification","price":"150.00","priceCurrency":"CAD","unitText":"HOUR","valueAddedTaxIncluded":False},"description":"One-hour private lesson, in person at 255 Broadview Ave or online. Plus HST."},
           {"@type":"Offer","name":"Silver membership","price":"150.00","priceCurrency":"CAD",
            "priceSpecification":{"@type":"UnitPriceSpecification","price":"150.00","priceCurrency":"CAD","unitText":"MONTH","valueAddedTaxIncluded":False},
            "description":"Saturday neigong class every week, "+SITE["silver_reiki"]+", one private one-hour Reiki session (in person or distance) or one 30-minute divination coaching session each month, and Queen City Curio classes. Plus HST."}]}
    if SITE["sameAs"]: s["sameAs"] = SITE["sameAs"]
    if SITE.get("geo"):
        s["geo"] = {"@type":"GeoCoordinates","latitude":SITE["geo"][0],"longitude":SITE["geo"][1]}
        s["hasMap"] = SITE["map_url"]
    return s


def teacher_schema():
    return {"@type":"Person","@id":SITE["domain"]+"/#teacher","name":"Zachary Lui","image":SITE["domain"]+"/assets/img/zachary-lui-480.jpg","jobTitle":"Qigong and neigong teacher",
            "worksFor":{"@id":SITE["domain"]+"/#school"},"knowsAbout":["Qigong","Neigong"],
            "hasCredential":{"@type":"EducationalOccupationalCredential","credentialCategory":"certificate","name":"Master of Medical Qigong","recognizedBy":{"@type":"Organization","name":"International Institute of Medical Qigong"}},
            "alumniOf":{"@type":"EducationalOrganization","name":"International Institute of Medical Qigong"},
            "description":"Master of Medical Qigong through the International Institute of Medical Qigong (IIMQ), founded by Jerry Alan Johnson. Trained directly under Robert Youngs, Director of IIMQ Canada. Mao Shan Shangqing Daoist transmission from Robert Youngs; Wu (巫) and Daoist priest of that lineage. Spiritual master: Andrieh Vitimus. Invited lecturer on qigong, Penn State University, 2022. Presented as Qigong Master at the World Tai Chi & Qigong Summit, April 2024. Instructor at multiple TCM colleges in Ontario."}

def webpage_schema(url, title, desc):
    return {"@type":"WebPage","@id":url+"#webpage","url":url,"name":title,"description":desc,"inLanguage":"en-CA",
            "isPartOf":{"@id":SITE["domain"]+"/#website"},"about":{"@id":SITE["domain"]+"/#school"}}

def website_schema():
    return {"@type":"WebSite","@id":SITE["domain"]+"/#website","url":SITE["domain"]+"/","name":SITE["name"],"inLanguage":"en-CA","publisher":{"@id":SITE["domain"]+"/#school"}}

def course_schema():
    sched={"@type":"Schedule","repeatFrequency":"P1W","byDay":"https://schema.org/Saturday","startTime":"10:00","endTime":"11:00","duration":"PT1H","scheduleTimezone":"America/Toronto"}
    return {"@type":"Course","@id":SITE["domain"]+"/#saturday-class","name":"Saturday Neigong Class","description":"A one-hour neigong class taught through qigong forms. Three to five movements per class, with coaching on what happens inside each one.","provider":{"@id":SITE["domain"]+"/#school"},"inLanguage":"en-CA",
            "offers":[{"@type":"Offer","category":"First class","price":"20.00","priceCurrency":"CAD","description":"One in-person class. Tax included.","priceSpecification":{"@type":"PriceSpecification","price":"20.00","priceCurrency":"CAD","valueAddedTaxIncluded":True}},{"@type":"Offer","category":"Drop-in","price":"30.00","priceCurrency":"CAD","description":"One class. Plus HST.","priceSpecification":{"@type":"PriceSpecification","price":"30.00","priceCurrency":"CAD","valueAddedTaxIncluded":False}},{"@type":"Offer","category":"Silver membership","price":"150.00","priceCurrency":"CAD","description":"Monthly. Plus HST.","priceSpecification":{"@type":"UnitPriceSpecification","price":"150.00","priceCurrency":"CAD","unitText":"MONTH","valueAddedTaxIncluded":False}}],
            "hasCourseInstance":[
              {"@type":"CourseInstance","courseMode":"onsite","instructor":{"@id":SITE["domain"]+"/#teacher"},"courseSchedule":sched,"location":{"@type":"Place","name":"Toronto Qigong","address":{"@type":"PostalAddress","streetAddress":SITE["street"],"addressLocality":SITE["city"],"addressRegion":SITE["region"],"postalCode":SITE["postal"],"addressCountry":SITE["country"]}}},
              {"@type":"CourseInstance","courseMode":"online","instructor":{"@id":SITE["domain"]+"/#teacher"},"courseSchedule":sched,"location":{"@type":"VirtualLocation","url":SITE["domain"]+"/online-qigong-class.html"}}]}

def faq_schema(faqs):
    return {"@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":re.sub(r"<[^>]+>","",a)}} for q,a in faqs]}

def faq_html(faqs):
    return "\n".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q,a in faqs)

def _v(f):
    return hashlib.md5(open(os.path.join(OUT,"assets",f),"rb").read()).hexdigest()[:8]

def page(slug, title, desc, h1, lede, body, faqs=None, crumbs=True, extra_schema=None, cta_h='Book your first class', cta_p=None):
    hero = ('<p class="statement"><span>Your vitality is yours to&nbsp;reclaim.</span> <span class="s2">Nobody&rsquo;s permission&nbsp;required.</span></p>\n' if slug=="index.html" else "")
    hero_note = SITE["seats_note"].strip()
    hero_cta = ('<p class="hero-cta"><a class="btn" href="' + SITE['trial_url'] + '">' + BOOK_LABEL + '</a><a class="hero-alt" href="/neigong-class.html">How the Saturday class works</a></p>\n<p class="hero-note">' + hero_note + '</p>\n') if slug=="index.html" else ""
    hero_img = ('<figure class="hero-photo"><picture><source type="image/webp" srcset="/assets/img/zachary-lui-hero-720.webp 720w, /assets/img/zachary-lui-hero-980.webp 980w" sizes="(max-width: 900px) calc(100vw - 32px), 520px">'
                '<img src="/assets/img/zachary-lui-hero-980.jpg" srcset="/assets/img/zachary-lui-hero-720.jpg 720w, /assets/img/zachary-lui-hero-980.jpg 980w" sizes="(max-width: 900px) calc(100vw - 32px), 520px" width="980" height="920" '
                'alt="Zachary Lui, qigong teacher at Toronto Qigong, in a maroon changshan with knotted buttons" fetchpriority="high"></picture>'
                '<figcaption>Zachary Lui, Master of Medical Qigong, IIMQ.</figcaption></figure>\n') if slug=="index.html" else ""
    cta_p = cta_p or "Pay online by card. Questions first? Text " + SITE['phone'] + "."
    url = SITE["domain"] + "/" + ("" if slug=="index.html" else slug)
    graph = [business_schema()]
    if slug not in ("index.html","404.html"):
        graph.append({"@type":"BreadcrumbList","itemListElement":[
            {"@type":"ListItem","position":1,"name":"Toronto Qigong","item":SITE["domain"]+"/"},
            {"@type":"ListItem","position":2,"name":h1,"item":url}]})
    if slug != "404.html":
        graph.append(webpage_schema(url, title, desc))
        graph.append(website_schema())
    if slug in ('index.html','neigong-class.html','online-qigong-class.html'): graph.extend([course_schema(), teacher_schema()])
    if faqs: graph.append(faq_schema(faqs))
    if extra_schema: graph.extend(extra_schema)
    ld = json.dumps({"@context":"https://schema.org","@graph":graph}, ensure_ascii=False, separators=(",",":"))
    cur = ' aria-current="page"'
    navhtml = "".join('<a href="/' + h + '"' + (cur if h==slug else "") + '>' + t + '</a>' for h,t in NAV)
    robots = '<meta name="robots" content="noindex">' if (SITE["noindex"] or slug=="404.html") else ''
    canon = '' if slug=='404.html' else f'<link rel="canonical" href="{url}">'
    crumb = f'<p class="crumbs"><a href="/">Toronto Qigong</a> / {h1}</p>' if (crumbs and slug not in ("index.html","404.html")) else ""
    faqblock = f'<h2>Questions people ask</h2>\n{faq_html(faqs)}' if faqs else ""
    tel = SITE['phone_e164']; ph = SITE['phone']
    trial = SITE['trial_url']
    if slug == "online-qigong-class.html":
        side_btn = f'<a class="btn" href="sms:{tel}">Text {ph} to start online</a>\n<a class="alt" href="tel:{tel}">or call {ph}</a>\n<a class="alt" href="{trial}">First class in person, $20</a>'
        close_btn = f'<a class="btn" href="sms:{tel}">Text {ph} to start online</a>'
    elif slug == "private-qigong-lessons.html":
        side_btn = f'<a class="btn" href="sms:{tel}">Text {ph} to book</a>\n<a class="alt" href="tel:{tel}">or call {ph}</a>'
        close_btn = f'<a class="btn" href="sms:{tel}">Text {ph} to book</a>'
    else:
        side_btn = f'<a class="btn" href="{trial}">{BOOK_LABEL}</a>\n<a class="alt" href="sms:{tel}">or text {ph}</a>'
        close_btn = f'<a class="btn" href="{trial}">{BOOK_LABEL}</a>'
    mbar_href = trial if slug not in TEXT_PAGES else "sms:" + tel
    mbar_label = BOOK_LABEL if slug not in TEXT_PAGES else f"Text {ph}"
    html = f"""<!doctype html>
<html lang="en-CA" class="no-js">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
{canon}
{robots}
<meta name="theme-color" content="#BD1D21">
<script>document.documentElement.className="js"</script>
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
<link rel="preload" href="/assets/fonts/newsreader-latin-500-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/assets/fonts/inter-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/assets/fonts/inter-latin-600-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/tokens.css?v={_v("tokens.css")}">
<link rel="stylesheet" href="/assets/site.css?v={_v("site.css")}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}">
<meta property="og:type" content="website">
<meta property="og:image" content="{SITE['domain']}/assets/img/og-class-2.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Zachary Lui in a maroon changshan, beside the words: Your vitality is yours to reclaim. Nobody’s permission required.">
<meta property="og:locale" content="en_CA">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{ld}</script>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="masthead"><div class="in">
<a class="wordmark" href="/">Toronto Qigong<span class="zh" lang="zh-Hant">內功</span></a>
<button class="menu-btn" type="button" aria-expanded="false" aria-controls="mainnav">Menu</button>
<nav id="mainnav" aria-label="Main">{navhtml}</nav>
</div></header>
<main id="main" class="page">
<div class="lead{' lead-hero' if slug=='index.html' else ''}">
<div class="lead-text">
{crumb}
<h1>{h1}</h1>
{hero}<p class="lede">{lede}</p>
{hero_cta}</div>
{hero_img}</div>
<article>
{body}
{faqblock}
</article>
<aside class="card" aria-label="Class details">
<h2>Saturday neigong class</h2>
<dl>
<dt>When</dt><dd>Saturdays, 10 to 11 am</dd>
<dt>Where</dt><dd>255 Broadview Ave, ground floor</dd>
<dt>Teacher</dt><dd><a href="/what-is-neigong.html#teacher">Zachary Lui</a>, Master of Medical Qigong, IIMQ</dd>
<dt>Online</dt><dd>Live, after two in-person classes or one private lesson online</dd>
<dt>First class</dt><dd>$20 in person, tax included</dd>
<dt>Drop-in</dt><dd>$30 + HST</dd>
<dt>Silver</dt><dd>$150 + HST a month</dd>
</dl>
{side_btn}
<p class="note">Private lessons Tuesday to Sunday by appointment. Closed Mondays.</p>
<p class="note" id="localtime" hidden></p>
<script src="/assets/localtime.js?v={_v("localtime.js")}" defer></script>
<script src="/assets/menu.js?v={_v("menu.js")}" defer></script>
<script src="/assets/mbar.js?v={_v("mbar.js")}" defer></script>
</aside>
</main>
<section class="close" aria-label="Book"><div class="in">
<div><h2>{cta_h}</h2><p>{cta_p}</p></div>
{close_btn}
</div></section>
<div class="mbar" role="region" aria-label="Quick booking"><a class="btn" href="{mbar_href}">{mbar_label}</a></div>
<footer>
<p><b>{SITE['name']}</b><br>{addr_line()}<br>Use the commercial door.<br><a href="{SITE['map_url']}">Open in Google Maps</a></p>
<p><a href="tel:{tel}">{ph}</a><br><a href="mailto:{SITE['email']}">{SITE['email']}</a></p>
<p>The qigong and neigong school of <a href="https://wujixuan.ca/">{SITE['operator']}</a>.<br><a href="{SITE['portal_url']}">Manage your membership</a></p>
<p>Classes train attention and state. They do not diagnose or treat any condition.</p>
</footer>
</body>
</html>
"""
    html = (html.replace("@@TRIAL_URL@@", SITE["trial_url"]).replace("@@SILVER_URL@@", SITE["monthly_url"])
                .replace("@@PORTAL_URL@@", SITE["portal_url"]).replace("@@SILVER_REIKI@@", SITE["silver_reiki"]))
    check_page(slug, html)
    return html

CJK = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff\U00020000-\U0002ffff]")
VOID = {"area","base","br","col","embed","hr","img","input","link","meta","source","track","wbr"}

class _LangCheck(HTMLParser):
    """Fails on any visible CJK text whose nearest lang ancestor is not zh*."""
    def __init__(self):
        super().__init__(); self.stack = []; self.bad = []
    def handle_starttag(self, tag, attrs):
        if tag in VOID: return
        a = dict(attrs)
        parent = self.stack[-1][1] if self.stack else ""
        self.stack.append((tag, a.get("lang", parent)))
    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i][0] == tag: del self.stack[i:]; break
    def handle_data(self, data):
        if not CJK.search(data): return
        tags = [t for t, _ in self.stack]
        if "script" in tags or "style" in tags or "title" in tags: return
        lang = self.stack[-1][1] if self.stack else ""
        if not lang.lower().startswith("zh"): self.bad.append(data.strip()[:60])

def check_page(slug, html):
    # Stripe and portal URLs come only from SITE
    assert "@@" not in html, slug
    for u in re.findall(r'https://(?:buy|billing)\.stripe\.com/[^"<\s\\]+', html):
        assert u in (SITE["trial_url"], SITE["monthly_url"], SITE["portal_url"]), (slug, u)
    # Silver Reiki wording defined once (SITE["silver_reiki"])
    for bad in ("Saturday Reiki, 11 am", "Saturday Reiki from 11"):
        assert bad not in html, (slug, bad)
    # every visible CJK run carries lang="zh-Hant"
    lc = _LangCheck(); lc.feed(html)
    assert not lc.bad, (slug, "CJK without zh lang", lc.bad)
    # seats: the only scarcity line is SITE["seats_note"], and only when current
    rest = html.replace(SITE["seats_note"], "") if SITE["seats_note"] else html
    assert "five more" not in rest.lower(), (slug, "stray seats line")
    if slug == "index.html" and SITE["seats_note"]:
        assert SITE["seats_note"] in html, "seats_note missing from home"
    assert "—" not in html, (slug, "em dash")

from pages import PAGES  # content lives in pages.py

def check_seats_note():
    age = (datetime.date.today() - datetime.date.fromisoformat(SITE["seats_note_set"])).days
    if age > 60 and SITE["seats_note"]:
        msg = f"seats_note is {age} days old: ask the owner, update or delete"
        if "--strict" in sys.argv: raise SystemExit("ERROR: " + msg)
        print("WARNING: " + msg + ". Dropped from all pages for this build.", file=sys.stderr)
        SITE["seats_note"] = ""

def main():
    check_seats_note()
    os.makedirs(OUT, exist_ok=True)
    # render everything first: a failed check must not leave half-written pages behind,
    # or the next build would see them as unchanged and keep a stale lastmod
    rendered = []
    for p in PAGES:
        url = SITE["domain"] + "/" + ("" if p["slug"]=="index.html" else p["slug"])
        rendered.append((p["slug"], url, page(**p)))
    # 404 (real 404; host must serve it with status 404)
    nf = page(slug="404.html", title="Page not found | Toronto Qigong", desc="This page does not exist.",
              h1="That page is not here", lede="The link may be old. The class schedule, prices and booking are one click away.",
              body='<p>Try the <a href="/">home page</a>, the <a href="/neigong-class.html">Saturday class</a> or <a href="/qigong-class-cost.html">prices</a>.</p>', crumbs=False)
    # lastmod moves only when a page's HTML actually changes, so crawlers can trust it
    old_lastmod = {}
    sm_path = os.path.join(OUT, "sitemap.xml")
    if os.path.exists(sm_path):
        old_lastmod = dict(re.findall(r"<loc>(.*?)</loc><lastmod>(.*?)</lastmod>", open(sm_path).read()))
    urls, lastmod = [], {}
    for slug, url, html in rendered:
        path = os.path.join(OUT, slug)
        unchanged = os.path.exists(path) and open(path, encoding="utf-8").read() == html
        lastmod[url] = old_lastmod.get(url, TODAY) if unchanged else TODAY
        urls.append(url)
    # write the sitemap before the pages: if a page write fails, its date is already today
    sm = ['<?xml version="1.0" encoding="UTF-8"?>','<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    sm += [f"<url><loc>{u}</loc><lastmod>{lastmod[u]}</lastmod></url>" for u in urls] + ["</urlset>"]
    open(sm_path,"w").write("\n".join(sm)+"\n")
    for slug, url, html in rendered:
        with open(os.path.join(OUT, slug), "w", encoding="utf-8") as f: f.write(html)
    open(os.path.join(OUT,"404.html"),"w",encoding="utf-8").write(nf)
    open(os.path.join(OUT,"robots.txt"),"w").write(f"User-agent: *\nAllow: /\nSitemap: {SITE['domain']}/sitemap.xml\n")
    print("built", len(urls), "pages")

if __name__ == "__main__":
    main()
