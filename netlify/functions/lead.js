/**
 * Netlify Function: send website leads to Follow Up Boss (Events API).
 *
 * Setup (Netlify → Site configuration → Environment variables):
 *   FUB_API_KEY       required — Follow Up Boss → Admin → API → Create API key
 *   FUB_X_SYSTEM_KEY  optional — only if you register a system with FUB
 *
 * Every form on the site posts here (and to Netlify Forms as a backup).
 * POST /.netlify/functions/lead   body: JSON of the form fields
 */
const FUB_URL = "https://api.followupboss.com/v1/events";
const TYPES = new Set(["General Inquiry", "Registration", "Seller Inquiry", "Property Inquiry"]);
const SKIP = new Set(["form-name", "bot-field", "attribution", "_type", "_tags", "_form", "_page", "_title",
  "first_name", "last_name", "email", "phone", "consent"]);
const LABELS = {
  intent: "Planning", timeline: "Timeline", budget: "Budget", areas: "Areas of interest",
  moving_from: "Moving from", found_via: "Found us via", video: "Video", message: "Message",
  address: "Property address", city: "City / community", guide: "Guide downloaded", reason: "Reason for relocation"
};

const clip = (v, n = 1500) => String(v == null ? "" : v).trim().slice(0, n);
const json = (status, obj) => ({ statusCode: status, headers: { "Content-Type": "application/json" }, body: JSON.stringify(obj) });

exports.handler = async (event) => {
  if (event.httpMethod !== "POST") return json(405, { ok: false, error: "Method not allowed" });

  let d;
  try { d = JSON.parse(event.body || "{}"); } catch { return json(400, { ok: false, error: "Bad request" }); }

  // Spam honeypot: pretend success
  if (d["bot-field"]) return json(200, { ok: true });

  const email = clip(d.email, 200);
  const phone = clip(d.phone, 40);
  if (!email && !phone) return json(400, { ok: false, error: "Email or phone required" });

  const key = process.env.FUB_API_KEY;
  if (!key) return json(500, { ok: false, error: "FUB_API_KEY is not set" });

  let attr = {};
  try { attr = JSON.parse(d.attribution || "{}") || {}; } catch { attr = {}; }

  const src = (attr.utm_source || "").toLowerCase();
  const fromYouTube = src.includes("youtube") || src === "yt" || /youtube/i.test(d.found_via || "") || /youtube\.com|youtu\.be/i.test(attr.referrer || "");

  // Tags
  const tags = new Set(["Website"]);
  clip(d._tags, 500).split(",").map((t) => t.trim()).filter(Boolean).forEach((t) => tags.add(t));
  if (fromYouTube) tags.add("YouTube");
  if (d.intent) tags.add(clip(d.intent, 60));
  if (d.timeline) tags.add("Timeline: " + clip(d.timeline, 40));
  if (d.budget) tags.add("Budget: " + clip(d.budget, 40));
  if (attr.utm_campaign) tags.add("Campaign: " + clip(attr.utm_campaign, 60));
  if (attr.v) tags.add("Video: " + clip(attr.v, 60));

  // Readable message for the lead's timeline in FUB
  const lines = [];
  for (const [k, v] of Object.entries(d)) {
    if (SKIP.has(k) || v === "" || v == null) continue;
    lines.push(`${LABELS[k] || k}: ${clip(Array.isArray(v) ? v.join(", ") : v)}`);
  }
  const attrBits = ["utm_source", "utm_medium", "utm_campaign", "utm_content", "utm_term", "v"]
    .filter((k) => attr[k]).map((k) => `${k}=${clip(attr[k], 100)}`);
  if (attrBits.length) lines.push("Tracking: " + attrBits.join(" · "));
  if (attr.landing) lines.push("First landing page: " + clip(attr.landing, 300));
  if (attr.referrer) lines.push("Referrer: " + clip(attr.referrer, 300));
  if (d._page) lines.push("Submitted on: " + clip(d._page, 300));

  const body = {
    // Guide downloads use the guide's name as the lead source (e.g. "Sarasota Condo Guide (2027 Edition)")
    source: d.guide ? clip(d.guide, 120) : (fromYouTube ? "YouTube – The Florida Relocation Guide" : "TheSunshineStateCo.com"),
    system: "SSC Website",
    type: TYPES.has(d._type) ? d._type : "General Inquiry",
    message: lines.join("\n"),
    description: clip(d._form || "Website form", 120),
    pageUrl: clip(d._page, 300) || undefined,
    pageTitle: clip(d._title, 200) || undefined,
    person: {
      firstName: clip(d.first_name, 80) || undefined,
      lastName: clip(d.last_name, 80) || undefined,
      emails: email ? [{ value: email }] : [],
      phones: phone ? [{ value: phone }] : [],
      tags: [...tags].slice(0, 25),
      sourceUrl: clip(attr.landing || d._page, 300) || undefined
    }
  };
  if (d.address) body.property = { street: clip(d.address, 200), city: clip(d.city, 100) || undefined, state: "FL" };

  const headers = {
    "Content-Type": "application/json",
    Authorization: "Basic " + Buffer.from(key + ":").toString("base64"),
    "X-System": "SSC-Website"
  };
  if (process.env.FUB_X_SYSTEM_KEY) headers["X-System-Key"] = process.env.FUB_X_SYSTEM_KEY;

  try {
    const res = await fetch(FUB_URL, { method: "POST", headers, body: JSON.stringify(body) });
    if (!res.ok) {
      const text = await res.text();
      console.error("FUB error", res.status, text.slice(0, 500));
      return json(502, { ok: false, error: "CRM rejected the lead" });
    }
    return json(200, { ok: true });
  } catch (err) {
    console.error("FUB request failed", err);
    return json(502, { ok: false, error: "CRM unreachable" });
  }
};
