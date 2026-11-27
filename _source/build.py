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
   "The clear, confident way to choose your Florida home. Relocation-focused real estate guidance for Sarasota, Tampa, St. Petersburg, Fort Myers and Naples.", "", True, ["main.js"]),
  ("sellers.html", "sellers/index.html", "/sellers/", "Sell Your Florida Home | The Sunshine State Company",
   "Not guesswork. Relocation-driven results. We position your Florida home in front of the state's most motivated, relocation-ready buyers.", " transparent", True, ["main.js"]),
  ("buyers.html", "buyers/index.html", "/buyers/", "Relocating to Florida? Start With the Map | The Sunshine State Company",
   "Stop shopping homes first. Our relocation-first approach helps you understand Florida's regions and tradeoffs before you ever look at a listing.", " transparent", True, ["main.js"]),
  ("contact.html", "contact/index.html", "/contact/", "Contact | The Sunshine State Company",
   "Your Florida move starts here. Talk with The Sunshine State Company about relocating, buying or selling in Southwest Florida.", " transparent", True, ["main.js"]),
  ("about.html", "about/index.html", "/about/", "About Us & Our Team | The Sunshine State Company",
   "Meet the team behind The Sunshine State Company and The Florida Relocation Guide — Adam Hancock and our Sarasota real estate partners.", " transparent", True, ["main.js"]),
  ("plan.html", "plan/index.html", "/plan/", "Get Your Florida Relocation Plan | The Sunshine State Company",
   "Tell us your budget, timeline and must-haves and we'll build your personalized Florida relocation plan. Free, no pressure.", "", False, ["main.js"]),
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

for row in PAGES:
    src, out, path, title, desc, hcls, connect, scripts = row[:8]
    extra = row[8] if len(row) > 8 else None
    if extra == "hub": body = hub_body()
    elif extra: body = guide_body(extra)
    else: body = (SRC / "pages" / src).read_text()
    body = re.sub(r"<!--HIDE.*?HIDE-->\n?", "", body, flags=re.S)
    head = P["head"].replace("{{title}}", title).replace("{{description}}", desc).replace("{{path}}", path)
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
