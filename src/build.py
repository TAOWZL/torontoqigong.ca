#!/usr/bin/env python3
"""Builds the torontoqigong.ca static site into ../tq. Edit SITE and PAGES, rerun."""
import json, os, datetime, hashlib

OUT = os.path.join(os.path.dirname(__file__), "..", "docs")
TODAY = datetime.date.today().isoformat()

SITE = {
    "name": "Toronto Qigong",
    "domain": "https://torontoqigong.ca",
    "operator": "Wuji Xuan Life Wellness Ltd",
    "street": "255 Broadview Ave, Ground Floor",
    "city": "Toronto", "region": "ON", "country": "CA",
    "postal": "M4M 2G6",
    "phone": "416-595-5525", "phone_e164": "+14165955525",
    "email": "admin@wujixuan.org",
    "trial_url": "https://buy.stripe.com/8x228qePkgwX3b0cWZ3Nm0E", "monthly_url": "https://buy.stripe.com/9B600i36C6Wn26Wf573Nm0j",  # OPEN ITEM: swap for an @torontoqigong.ca address if one is set up
    "noindex": False,         # flip to False at launch
    "sameAs": ["https://maps.google.com/?cid=4381801020569972829"],  # Google listing only. Toronto Qigong has no social accounts of its own (Zac, Nov 20 2026); never add Wuji or Lane Z accounts here
    "geo": (43.6629192, -79.351416),  # Google listing pin, 255 Broadview Ave
}

NAV = [("neigong-class.html","Saturday class"),("private-qigong-lessons.html","Private lessons"),("online-qigong-class.html","Online"),
       ("qigong-forms.html","Forms"),("qigong-class-cost.html","Cost"),("what-is-neigong.html","What is neigong")]

def addr_line():
    p = f" {SITE['postal']}" if SITE["postal"] else ""
    return f"{SITE['street']}, {SITE['city']}, {SITE['region']}{p}"

def business_schema():
    a = {"@type":"PostalAddress","streetAddress":SITE["street"],"addressLocality":SITE["city"],
         "addressRegion":SITE["region"],"addressCountry":SITE["country"]}
    if SITE["postal"]: a["postalCode"] = SITE["postal"]
    s = {"@type":["LocalBusiness","EducationalOrganization"],"@id":SITE["domain"]+"/#school",
         "name":SITE["name"],"url":SITE["domain"]+"/","image":SITE["domain"]+"/assets/img/palm-hero-980.jpg","telephone":SITE["phone_e164"],"email":SITE["email"],
         "address":a,"areaServed":["Toronto","Riverdale","Leslieville","East York","Canada"],
         "knowsAbout":["Qigong","Neigong","Baduanjin (Eight Pieces of Brocade)","Fragrant Qigong (Xianggong)","Yijinjing (Sinew Changing Classic)","Huangdi Yinfu Jing"],
         "parentOrganization":{"@type":"Organization","name":SITE["operator"],"url":"https://wujixuan.ca/"},
         "openingHoursSpecification":[{"@type":"OpeningHoursSpecification","dayOfWeek":"Saturday","opens":"10:00","closes":"11:00"}],
         "description":"Neigong and qigong classes in Toronto at 255 Broadview Ave and live online. Saturday group class in person and online, private lessons in person or online through the week.",
         "makesOffer":[
           {"@type":"Offer","name":"Trial class","price":"20.00","priceCurrency":"CAD","priceSpecification":{"@type":"PriceSpecification","price":"20.00","priceCurrency":"CAD","valueAddedTaxIncluded":True},"description":"One Saturday neigong class in person. Tax included."},
           {"@type":"Offer","name":"Drop-in class","price":"30.00","priceCurrency":"CAD","priceSpecification":{"@type":"PriceSpecification","price":"30.00","priceCurrency":"CAD","valueAddedTaxIncluded":False},"description":"One Saturday neigong class after the trial. Plus HST."},
           {"@type":"Offer","name":"Silver membership","price":"150.00","priceCurrency":"CAD",
            "priceSpecification":{"@type":"UnitPriceSpecification","price":"150.00","priceCurrency":"CAD","unitText":"MONTH","valueAddedTaxIncluded":False},
            "description":"Saturday neigong class every week, Saturday Reiki 11 am to 1 pm, one private one-hour Reiki session (in person or distance) or one 30-minute divination coaching session each month, and every Queen City Curio class and event. Plus HST."}]}
    if SITE["sameAs"]: s["sameAs"] = SITE["sameAs"]
    if SITE.get("geo"):
        s["geo"] = {"@type":"GeoCoordinates","latitude":SITE["geo"][0],"longitude":SITE["geo"][1]}
        if SITE["sameAs"]: s["hasMap"] = SITE["sameAs"][0]
    return s


def teacher_schema():
    return {"@type":"Person","@id":SITE["domain"]+"/#teacher","name":"Zachary Lui","image":SITE["domain"]+"/assets/img/zachary-lui-480.jpg","jobTitle":"Qigong and neigong teacher",
            "worksFor":{"@id":SITE["domain"]+"/#school"},"knowsAbout":["Qigong","Neigong"],
            "hasCredential":{"@type":"EducationalOccupationalCredential","credentialCategory":"certificate","name":"Master of Medical Qigong","recognizedBy":{"@type":"Organization","name":"International Institute of Medical Qigong"}},
            "description":"Master of Medical Qigong through the International Institute of Medical Qigong (IIMQ), founded by Jerry Alan Johnson, trained directly under Robert Youngs, Director of IIMQ Canada. Mao Shan Shangqing Daoist transmission from Robert Youngs. Sifu: Andrieh Vitimus. Wu (巫)."}

def webpage_schema(url, title, desc):
    return {"@type":"WebPage","@id":url+"#webpage","url":url,"name":title,"description":desc,"inLanguage":"en-CA",
            "isPartOf":{"@id":SITE["domain"]+"/#website"},"about":{"@id":SITE["domain"]+"/#school"}}

def website_schema():
    return {"@type":"WebSite","@id":SITE["domain"]+"/#website","url":SITE["domain"]+"/","name":SITE["name"],"inLanguage":"en-CA","publisher":{"@id":SITE["domain"]+"/#school"}}

def course_schema():
    sched={"@type":"Schedule","repeatFrequency":"P1W","byDay":"https://schema.org/Saturday","startTime":"10:00","endTime":"11:00","duration":"PT1H","scheduleTimezone":"America/Toronto"}
    return {"@type":"Course","@id":SITE["domain"]+"/#saturday-class","name":"Saturday Neigong Class","description":"A one-hour neigong class taught through qigong forms. Three to five movements per class, with coaching on the energetics of each.","provider":{"@id":SITE["domain"]+"/#school"},"inLanguage":"en-CA",
            "offers":[{"@type":"Offer","category":"Trial","price":"20.00","priceCurrency":"CAD","description":"One in-person class. Tax included.","priceSpecification":{"@type":"PriceSpecification","price":"20.00","priceCurrency":"CAD","valueAddedTaxIncluded":True}},{"@type":"Offer","category":"Drop-in","price":"30.00","priceCurrency":"CAD","description":"One class. Plus HST.","priceSpecification":{"@type":"PriceSpecification","price":"30.00","priceCurrency":"CAD","valueAddedTaxIncluded":False}},{"@type":"Offer","category":"Silver membership","price":"150.00","priceCurrency":"CAD","description":"Monthly. Plus HST.","priceSpecification":{"@type":"UnitPriceSpecification","price":"150.00","priceCurrency":"CAD","unitText":"MONTH","valueAddedTaxIncluded":False}}],
            "hasCourseInstance":[
              {"@type":"CourseInstance","courseMode":"onsite","instructor":{"@id":SITE["domain"]+"/#teacher"},"courseSchedule":sched,"location":{"@type":"Place","name":"Toronto Qigong","address":{"@type":"PostalAddress","streetAddress":SITE["street"],"addressLocality":SITE["city"],"addressRegion":SITE["region"],"addressCountry":SITE["country"]}}},
              {"@type":"CourseInstance","courseMode":"online","instructor":{"@id":SITE["domain"]+"/#teacher"},"courseSchedule":sched,"location":{"@type":"VirtualLocation","url":SITE["domain"]+"/online-qigong-class.html"}}]}

def faq_schema(faqs):
    return {"@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in faqs]}

def faq_html(faqs):
    return "\n".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q,a in faqs)

def _v(f):
    return hashlib.md5(open(os.path.join(OUT,"assets",f),"rb").read()).hexdigest()[:8]

def page(slug, title, desc, h1, lede, body, faqs=None, crumbs=True, extra_schema=None, cta_h='Book a trial class', cta_p=None):
    hero = ('<p class="statement">Your vitality is yours to reclaim. Nobody&rsquo;s permission&nbsp;required.</p>\n' if slug=="index.html" else "")
    hero_cta = ('<p class="hero-cta"><a class="btn" href="' + SITE['trial_url'] + '">Book your $20 first class</a><a class="hero-alt" href="/neigong-class.html">How the Saturday class works</a></p>\n<p class="hero-note">Saturdays, 10 am. In person at 255 Broadview, live online. Space for five more students.</p>\n') if slug=="index.html" else ""
    hero_img = ('<figure class="hero-photo"><picture><source type="image/webp" srcset="/assets/img/palm-hero-720.webp 720w, /assets/img/palm-hero-980.webp 980w" sizes="(max-width: 900px) 100vw, 520px">'
                '<img src="/assets/img/palm-hero-980.jpg" srcset="/assets/img/palm-hero-720.jpg 720w, /assets/img/palm-hero-980.jpg 980w" sizes="(max-width: 900px) 100vw, 520px" width="980" height="920" '
                'alt="Zachary Lui in a red robe, looking straight at the camera, one palm pushed out toward the viewer in a Baduanjin movement, at 255 Broadview Ave" fetchpriority="high"></picture>'
                '<figcaption>Eight Pieces of Brocade (八段錦).</figcaption></figure>\n') if slug=="index.html" else ""
    cta_p = cta_p or "Pay online by card and you are booked. Questions first? Text " + SITE['phone'] + "."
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
        side_btn = f'<a class="btn" href="sms:{tel}">Text to book a private lesson</a>\n<a class="alt" href="{trial}">In-person trial, $20</a>'
        close_btn = f'<a class="btn" href="sms:{tel}">Text to book a private lesson</a>'
    else:
        side_btn = f'<a class="btn" href="{trial}">Book your $20 first class</a>\n<a class="alt" href="sms:{tel}">or text {ph}</a>'
        close_btn = f'<a class="btn" href="{trial}">Book the $20 in-person trial</a>'
    return f"""<!doctype html>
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
<link rel="stylesheet" href="/assets/tokens.css?v={_v("tokens.css")}">
<link rel="stylesheet" href="/assets/site.css?v={_v("site.css")}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}">
<meta property="og:type" content="website">
<meta property="og:image" content="{SITE['domain']}/assets/img/og-class.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Zachary Lui pushing one palm toward the camera, beside the words: Your vitality is yours to reclaim. Nobody's permission required.">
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
<dt>Online</dt><dd>Live, after one private lesson</dd>
<dt>Trial</dt><dd>$20 in person, tax included</dd>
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
<div class="mbar"><a class="btn" href="{trial if slug!="online-qigong-class.html" else "sms:"+tel}">{"Book your $20 first class" if slug!="online-qigong-class.html" else "Text to start online"}</a></div>
<footer>
<p><b>{SITE['name']}</b><br>{addr_line()}<br>Use the commercial door.</p>
<p><a href="tel:{tel}">{ph}</a><br><a href="mailto:{SITE['email']}">{SITE['email']}</a></p>
<p>The qigong and neigong school of {SITE['operator']}.<br><a href="https://billing.stripe.com/p/login/eVqbJ0ePkfsTfXMaOR3Nm00">Manage your membership</a></p>
</footer>
</body>
</html>
"""

from pages import PAGES  # content lives in pages.py

def main():
    os.makedirs(OUT, exist_ok=True)
    urls = []
    for p in PAGES:
        html = page(**p)
        with open(os.path.join(OUT, p["slug"]), "w", encoding="utf-8") as f: f.write(html)
        urls.append(SITE["domain"] + "/" + ("" if p["slug"]=="index.html" else p["slug"]))
    # 404 (real 404; host must serve it with status 404)
    nf = page(slug="404.html", title="Page not found | Toronto Qigong", desc="This page does not exist.",
              h1="That page is not here", lede="The link may be old. The class schedule, prices and booking are one click away.",
              body='<p>Try the <a href="/">home page</a>, the <a href="/neigong-class.html">Saturday class</a> or <a href="/qigong-class-cost.html">prices</a>.</p>', crumbs=False)
    open(os.path.join(OUT,"404.html"),"w",encoding="utf-8").write(nf)
    sm = ['<?xml version="1.0" encoding="UTF-8"?>','<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    sm += [f"<url><loc>{u}</loc><lastmod>{TODAY}</lastmod></url>" for u in urls] + ["</urlset>"]
    open(os.path.join(OUT,"sitemap.xml"),"w").write("\n".join(sm)+"\n")
    open(os.path.join(OUT,"robots.txt"),"w").write(f"User-agent: *\nAllow: /\nSitemap: {SITE['domain']}/sitemap.xml\n")
    print("built", len(urls), "pages")

if __name__ == "__main__":
    main()
