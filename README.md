# Sunshine State Company — website (Netlify)

## MVP launch checklist
1. Put this folder in a GitHub repo and connect it in Netlify (Import from Git). No build command; publish ".".
2. Netlify → Environment variables → FUB_API_KEY. Redeploy. Submit a test on /plan/ and confirm it lands in Follow Up Boss.
3. Upload guide PDFs to /assets/guides/<slug>.pdf (names listed in _source/guides.json), then run the build so downloads start instantly.
   Until a PDF is there, that guide's form says "check your inbox" — set a Follow Up Boss action plan on each "Guide: …" tag to email the link.
4. Netlify → Forms → enable notifications (backup copy of every lead).
5. Point thesunshinestateco.com DNS to Netlify (Domain management) once you're happy on the netlify.app preview URL.
6. Have your broker/attorney review /privacy/ and the seller "What Your Listing Gets" promises.

Hidden for now (bring back later): homepage blog/articles + "Explore Southwest Florida" map, Buyers "Macro Markets".
In _source/pages, sections wrapped in <!--HIDE ... HIDE--> are left out of the build. Delete the markers to show them again.

## Deploy (IMPORTANT — read this)
The lead forms send to Follow Up Boss through a Netlify Function (`netlify/functions/lead.js`).
Functions do NOT deploy with Netlify's drag-and-drop. Use one of these:
  A) Recommended: put this folder in a GitHub repo → Netlify "Import from Git". Every push redeploys.
  B) Netlify CLI: `npm i -g netlify-cli` → `netlify login` → `netlify deploy --prod` from this folder.
No build command. Publish directory "." · Functions directory "netlify/functions" (already in netlify.toml).

## Follow Up Boss setup
1. Follow Up Boss → Admin → API → create an API key.
2. Netlify → Site configuration → Environment variables → add FUB_API_KEY = <your key>. Redeploy.
3. Submit a test on /plan/ and confirm the lead appears in FUB.
Every form also saves to Netlify → Forms as a backup.

Lead source: "YouTube – The Florida Relocation Guide" when the visitor came from YouTube, otherwise "TheSunshineStateCo.com".
Use those sources in FUB Lead Flow to route/assign leads.

Tags added automatically: Website, form tag (Relocation Plan / Guide: … / Newsletter / Home Valuation / Contact Form),
YouTube, intent, Timeline: …, Budget: …, Campaign: <utm_campaign>, Video: <v>.

## Tracking links for YouTube descriptions
Add these to links so FUB shows which video produced the lead:
  https://thesunshinestateco.com/guides/sarasota-relocation-guide/?utm_source=youtube&utm_medium=description&utm_campaign=<topic>&v=<VIDEO_ID>
  https://thesunshinestateco.com/plan/?utm_source=youtube&utm_medium=description&v=<VIDEO_ID>
Attribution is remembered across pages, so a visitor who lands on a guide and later fills out /plan/ keeps the video.

## Pages
/ · /plan/ · /sellers/ (home value form) · /buyers/ · /about/ (team) · /contact/ · /guides/ (+12 guide pages) · /thank-you/ · 404
Old AgentFire guide URLs (e.g. /2027-sarasota-relo-guide/) 301-redirect to the new guide pages — see netlify.toml.

## Guides
All guides are defined in _source/guides.json (title, edition, summary, bullets, PDF, cover, FUB tag).
To add/edit: change guides.json → run `python3 _source/build.py .` → redeploy.
Put files in /assets/guides/:  <slug>.pdf  and  <slug>-cover.jpg (portrait, ~850x1100).
Until a cover exists, a colored placeholder shows. Until the PDF exists, the download link 404s.

## Images still needed in /assets/img/
about-hero.jpg, sellers-hero.jpg, buyers-hero.jpg, contact-hero.jpg, beach.jpg (newsletter band)
card-relocation.jpg, card-construction.jpg, card-selling.jpg (home) · card-manifesto.jpg, card-recommendations.jpg (buyers)
market-sarasota.jpg, market-tampa.jpg, market-st-petersburg.jpg, market-fort-myers.jpg, market-naples.jpg
favicon.png, og-image.jpg (1200x630)

## Editing
Shared header/footer/newsletter: _source/partials/*.html. Page bodies: _source/pages/*.html.
After edits run `python3 _source/build.py .` from this folder. Homepage article cards: js/posts.js.

## Blog & Articles + Condo Geek
Articles live in _source/articles.json (title, SEO title, description, YouTube id, date, categories, condo true/false, matching guide, FAQs)
and _source/articles/<slug>.html (the article body). <!--CTA--> in a body marks where the inline free-guide box goes.
"condo": true puts an article on /condo-geek/ as well as /articles/.
Run `python3 _source/build.py .` to rebuild: it generates each article page, both hubs, the homepage article cards (js/posts.js) and the sitemap.
