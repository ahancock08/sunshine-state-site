#!/usr/bin/env python3
"""Assemble pages from partials into the deployable site folder.
Usage: python3 build.py   (outputs to ../ssc-site by default, or pass a path)"""
import pathlib, sys, re
SRC = pathlib.Path(__file__).parent
OUT = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else SRC.parent
P = {n: (SRC / "partials" / f"{n}.html").read_text() for n in ("head", "header", "connect", "footer")}

PAGES = [
  # file, output path, url path, title, description, header_class, include_connect, scripts
  ("index.html", "index.html", "/", "The Sunshine State Company | Florida Relocation Real Estate – Sarasota & Southwest Florida",
   "The clear, confident way to choose your Florida home. Relocation-focused real estate guidance for Sarasota, Tampa, St. Petersburg, Fort Myers and Naples.", "", True, ["posts.js", "main.js"]),
  ("sellers.html", "sellers/index.html", "/sellers/", "Sell Your Florida Home | The Sunshine State Company",
   "Not guesswork. Relocation-driven results. We position your Florida home in front of the state's most motivated, relocation-ready buyers.", " transparent", True, ["main.js"]),
  ("buyers.html", "buyers/index.html", "/buyers/", "Relocating to Florida? Start With the Map | The Sunshine State Company",
   "Stop shopping homes first. Our relocation-first approach helps you understand Florida's regions and tradeoffs before you ever look at a listing.", " transparent", True, ["main.js"]),
  ("contact.html", "contact/index.html", "/contact/", "Contact | The Sunshine State Company",
   "Your Florida move starts here. Talk with The Sunshine State Company about relocating, buying or selling in Southwest Florida.", " transparent", True, ["main.js"]),
  ("about.html", "about/index.html", "/about/", "About Us & Our Team | The Sunshine State Company",
   "Meet the team behind The Sunshine State Company and The Florida Relocation Guide — Adam Hancock and our Sarasota real estate partners.", " transparent", True, ["main.js"]),
  ("plan.html", "plan/index.html", "/plan/", "Schedule a Discovery Call | The Sunshine State Company",
   "Schedule a free, no-pressure discovery call with The Sunshine State Company to talk through your Florida move.", "", False, ["main.js"]),
  ("privacy.html", "privacy/index.html", "/privacy/", "Privacy Policy | Sunshine State Company",
   "How Sunshine State Company collects, uses and protects your information.", "", False, ["main.js"]),
  ("thank-you.html", "thank-you/index.html", "/thank-you/", "Thank You | The Sunshine State Company",
   "Thanks for reaching out to The Sunshine State Company.", "", False, ["main.js"]),
  ("404.html", "404.html", "/404", "Page Not Found | The Sunshine State Company",
   "Page not found.", "", False, ["main.js"]),
]

import json, html as H
GUIDES = json.loads((SRC / "guides.json").read_text())
GUIDE_TPL = (SRC / "templates" / "guide.html").read_text()

SITE = OUT
def guide_body(g):
    b = GUIDE_TPL
    if not (SITE / g["pdf"].lstrip("/")).exists():
        b = b.replace(' data-download="{{pdf}}"', "")
        b = re.sub(r'<p>Your download should start.*?</a>', '<p>Check your inbox — we’re sending the guide to the email you entered.</p>', b, flags=re.S)
        print("  (no PDF yet:", g["pdf"], "— success message says it will be emailed)")
    rep = {k: H.escape(str(v)) for k, v in g.items() if isinstance(v, str)}
    if g["pdf"].endswith(".xlsx"):
        b = b.replace("Get the Free Guide", "Get the Free Spreadsheet").replace("Download the Guide", "Download the Spreadsheet").replace("Instant download — plus", "Excel file, instant download — plus")
    rep["cover_cls"] = " has-img" if (SITE / g["cover"].lstrip("/")).exists() else ""
    rep["bullets_html"] = "".join(f"<li>{H.escape(x)}</li>" for x in g.get("bullets", []))
    for k, v in rep.items():
        b = b.replace("{{" + k + "}}", v)
    return b

def hub_body():
    cards = "".join(f'''
      <a class="guide-card reveal" href="/guides/{g["slug"]}/">
        <div class="guide-cover{' has-img' if (OUT / g['cover'].lstrip('/')).exists() else ''}" style="--img:url('{g["cover"]}');--c:{g.get("colors","")}"><span>{H.escape(g["edition"])}</span><strong>{H.escape(g["title"])}</strong></div>
        <div class="guide-card-body"><h3>{H.escape(g["title"])}</h3><p>{H.escape(g["summary"])}</p><span class="text-link">Get the free guide →</span></div>
      </a>''' for g in GUIDES)
    return (SRC / "pages" / "guides.html").read_text().replace("{{cards}}", cards)

for g in GUIDES:
    PAGES.append((None, f"guides/{g['slug']}/index.html", f"/guides/{g['slug']}/",
                  f"{g['title']} ({g['edition']}) – Free Download | The Sunshine State Company",
                  g["summary"], " transparent", True, ["main.js"], g))
PAGES.append((None, "guides/index.html", "/guides/", "Free Florida Relocation Guides | The Sunshine State Company",
              "Free downloadable guides from The Florida Relocation Guide: Sarasota relocation, condos, and more.", " transparent", True, ["main.js"], "hub"))


# ---------------- Blog & Articles ----------------
from datetime import date as _date
ARTICLES = sorted(json.loads((SRC / "articles.json").read_text()), key=lambda a: a["date"], reverse=True)
ART_TPL = (SRC / "templates" / "article.html").read_text()
GBY = {g["slug"]: g for g in GUIDES}
SITE_URL = "https://thesunshinestateco.com"

def guide_form(gslug, heading=None):
    g = GBY[gslug]
    b = guide_body(g)
    i = b.index('<div class="guide-form-wrap">')
    j = b.rindex('\n  </div>\n</section>')
    block = b[i:j]
    if heading:
        block = re.sub(r'<h2>Get the Free (Guide|Spreadsheet)</h2>', f'<h2>{H.escape(heading)}</h2>', block, count=1)
    cover = ""
    if (SITE / g["cover"].lstrip("/")).exists():
        cover = f'<a class="aside-cover" href="/guides/{g["slug"]}/"><img src="{g["cover"]}" alt="{H.escape(g["title"])} cover" loading="lazy" width="425" height="550"></a>'
    return cover + block

def human_date(d):
    y, m, _ = map(int, d.split("-"))
    return _date(y, m, 1).strftime("%B %Y")

def read_time(htmltext):
    words = len(re.sub(r"<[^>]+>", " ", htmltext).split())
    return max(3, round(words / 230))

def thumb(a): return f"https://i.ytimg.com/vi/{a['video_id']}/hqdefault.jpg"

def card(a):
    cats = "".join(f'<span class="post-tag">{H.escape(c)}</span>' for c in a["categories"][:2])
    return f'''
      <a class="post-card reveal" href="/articles/{a["slug"]}/">
        <div class="post-thumb video"><img src="{thumb(a)}" alt="" loading="lazy" width="480" height="360"><span class="play-badge" aria-hidden="true"></span></div>
        <div class="post-body"><div class="post-tags">{cats}</div><h3>{H.escape(a["title"])}</h3><p>{H.escape(a["excerpt"])}</p></div>
      </a>'''

def article_body(a):
    body = (SRC / "articles" / f"{a['slug']}.html").read_text()
    g = GBY[a["guide"]]
    noun = "spreadsheet" if g["pdf"].endswith(".xlsx") else "guide"
    cta = f'''<aside class="inline-cta"><div><p class="inline-cta-k">Free download</p><p class="inline-cta-t">{H.escape(g["title"])} <span>({H.escape(g["edition"])})</span></p></div><a class="btn btn-gold" href="#get-guide">Get the free {noun}</a></aside>'''
    body = body.replace("<!--CTA-->", cta)
    faq_html = "".join(f'<details class="faq"><summary>{H.escape(q)}</summary><p>{H.escape(ans)}</p></details>' for q, ans in a["faq"])
    related = [x for x in ARTICLES if x["slug"] != a["slug"]]
    related.sort(key=lambda x: (x["condo"] != a["condo"]))
    related_html = ""
    if related:
        related_html = '<section class="related"><div class="container"><h2>Keep reading</h2><div class="post-grid">' + "".join(card(x) for x in related[:3]) + '</div></div></section>'
    rep = {
        "title": H.escape(a["title"]), "title_attr": H.escape(a["title"], quote=True), "slug": a["slug"],
        "excerpt": H.escape(a["excerpt"]), "video_id": a["video_id"], "date_human": human_date(a["date"]),
        "read_time": str(read_time(body)),
        "cats_html": "".join(f'<span class="post-tag">{H.escape(c)}</span>' for c in a["categories"]),
        "crumb_condo": ' <span>/</span> <a href="/condo-geek/">Condo Geek</a>' if a["condo"] else "",
        "faq_html": faq_html, "related_html": related_html,
        "guide_form": guide_form(a["guide"], f'Free: {g["title"]}'),
        "body": body,
    }
    out = ART_TPL
    for k, v in rep.items():
        out = out.replace("{{" + k + "}}", v)
    return out

def article_schema(a):
    url = f"{SITE_URL}/articles/{a['slug']}/"
    data = [
      {"@context": "https://schema.org", "@type": "Article", "headline": a["title"][:110], "description": a["description"],
       "image": thumb(a).replace("hqdefault", "maxresdefault"), "datePublished": a["date"], "dateModified": a["date"],
       "author": {"@type": "Person", "name": "Adam Hancock", "url": f"{SITE_URL}/about/"},
       "publisher": {"@type": "Organization", "name": "Sunshine State Company", "logo": {"@type": "ImageObject", "url": f"{SITE_URL}/assets/img/favicon.png"}},
       "mainEntityOfPage": url},
      {"@context": "https://schema.org", "@type": "VideoObject", "name": a["title"], "description": a["description"],
       "thumbnailUrl": [thumb(a)], "uploadDate": a["date"], "embedUrl": f"https://www.youtube.com/embed/{a['video_id']}",
       "contentUrl": f"https://www.youtube.com/watch?v={a['video_id']}"},
      {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
         {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": ans}} for q, ans in a["faq"]]},
      {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
         {"@type": "ListItem", "position": 1, "name": "Blog & Articles", "item": f"{SITE_URL}/articles/"},
         {"@type": "ListItem", "position": 2, "name": a["title"], "item": url}]},
    ]
    return "".join(f'  <script type="application/ld+json">{json.dumps(d, ensure_ascii=False)}</script>\n' for d in data)

def articles_hub():
    cards = "".join(card(a) for a in ARTICLES)
    return (SRC / "pages" / "articles.html").read_text().replace("{{cards}}", cards).replace("{{count}}", str(len(ARTICLES)))

def condo_hub():
    condo = [a for a in ARTICLES if a["condo"]]
    cards = "".join(card(a) for a in condo) or '<p class="no-results">Condo articles are on the way.</p>'
    return (SRC / "pages" / "condo-geek.html").read_text().replace("{{cards}}", cards).replace("{{guide_form}}", guide_form("sarasota-condo-guide", "Free: 2027 Sarasota Condo Guide"))

for a in ARTICLES:
    PAGES.append((None, f"articles/{a['slug']}/index.html", f"/articles/{a['slug']}/",
                  f"{a['seo_title']} | Sunshine State Company", a["description"], "", True, ["main.js"], ("article", a)))
PAGES.append((None, "articles/index.html", "/articles/", "Blog & Articles: Florida Relocation, Sarasota Real Estate & More | Sunshine State Company",
              "Written guides to Sarasota and Southwest Florida — neighborhoods, condos, luxury market data, retirement and relocation — from Adam Hancock of The Florida Relocation Guide.", "", True, ["main.js"], "articles-hub"))
PAGES.append((None, "condo-geek/index.html", "/condo-geek/", "Condo Geek: Sarasota Condos, Buildings & Pre-Construction | Sunshine State Company",
              "Everything Sarasota condos: new and pre-construction buildings, districts, HOA math, views and rentals — nerded out by Adam Hancock.", "", True, ["main.js"], "condo-hub"))

# homepage article cards (js/posts.js)
posts = [{"title": a["title"], "tags": a["categories"][:2], "excerpt": a["excerpt"], "url": f"/articles/{a['slug']}/", "image": thumb(a)} for a in ARTICLES]
(OUT / "js" / "posts.js").write_text("/* Generated by build.py from articles.json — do not edit by hand. */\nwindow.SSC_POSTS = " + json.dumps(posts, ensure_ascii=False, indent=1) + ";\n")

for row in PAGES:
    src, out, path, title, desc, hcls, connect, scripts = row[:8]
    extra = row[8] if len(row) > 8 else None
    extra_head = ""
    og = "https://thesunshinestateco.com/assets/img/og-image.jpg"
    if extra == "hub": body = hub_body()
    elif extra == "articles-hub": body = articles_hub()
    elif extra == "condo-hub": body = condo_hub()
    elif isinstance(extra, tuple) and extra[0] == "article":
        body = article_body(extra[1]); extra_head = article_schema(extra[1]); og = thumb(extra[1]).replace("hqdefault", "maxresdefault")
    elif extra: body = guide_body(extra)
    else: body = (SRC / "pages" / src).read_text()
    body = re.sub(r"<!--HIDE.*?HIDE-->\n?", "", body, flags=re.S)
    head = P["head"].replace("{{title}}", title).replace("{{description}}", desc).replace("{{path}}", path).replace("{{og_image}}", og).replace("{{extra_head}}", extra_head)
    html = (head + "\n\n" + P["header"].replace("{{header_class}}", hcls) + "<main>\n" + body
            + (P["connect"] if connect else "") + "</main>\n\n" + P["footer"]
            + "".join(f'<script src="/js/{s}"></script>\n' for s in scripts) + "</body>\n</html>\n")
    dest = OUT / out
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(html)
    print("built", dest.relative_to(OUT))

# sitemap.xml + robots.txt
from datetime import date
urls = [row[2] for row in PAGES if row[2] not in ("/thank-you/", "/404")]
sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(
    f"  <url><loc>https://thesunshinestateco.com{u}</loc><lastmod>{date.today()}</lastmod></url>\n" for u in urls) + "</urlset>\n"
(OUT / "sitemap.xml").write_text(sm)
(OUT / "robots.txt").write_text("User-agent: *\nDisallow: /thank-you/\nDisallow: /_source/\nSitemap: https://thesunshinestateco.com/sitemap.xml\n")
print("built sitemap.xml, robots.txt")
