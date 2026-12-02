(function () {
  "use strict";
  var $ = function (s, c) { return (c || document).querySelector(s); };
  var $$ = function (s, c) { return Array.prototype.slice.call((c || document).querySelectorAll(s)); };

  /* Header: solid on scroll */
  var header = $(".site-header");
  function onScroll() { if (header) header.classList.toggle("scrolled", window.scrollY > 40); }
  window.addEventListener("scroll", onScroll, { passive: true }); onScroll();

  /* Mobile nav */
  var toggle = $(".nav-toggle"), nav = $("#site-nav");
  if (toggle && nav) {
    toggle.addEventListener("click", function () {
      var open = nav.classList.toggle("open");
      toggle.setAttribute("aria-expanded", open);
      document.body.style.overflow = open ? "hidden" : "";
    });
    $$("a", nav).forEach(function (a) {
      a.addEventListener("click", function () {
        nav.classList.remove("open"); toggle.setAttribute("aria-expanded", "false"); document.body.style.overflow = "";
      });
    });
  }
  /* Dropdowns (click/tap + keyboard) */
  $$(".dropdown-toggle").forEach(function (btn) {
    btn.addEventListener("click", function (e) {
      e.stopPropagation();
      var li = btn.parentElement, open = !li.classList.contains("open");
      $$(".has-dropdown.open").forEach(function (o) { o.classList.remove("open"); o.firstElementChild.setAttribute("aria-expanded", "false"); });
      li.classList.toggle("open", open); btn.setAttribute("aria-expanded", open);
    });
  });
  document.addEventListener("click", function () { $$(".has-dropdown.open").forEach(function (o) { o.classList.remove("open"); }); });

  /* Reveal on scroll */
  if ("IntersectionObserver" in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) { if (en.isIntersecting) { en.target.classList.add("in"); io.unobserve(en.target); } });
    }, { threshold: 0.12 });
    $$(".reveal").forEach(function (el) { io.observe(el); });
  } else { $$(".reveal").forEach(function (el) { el.classList.add("in"); }); }

  /* Count-up for $500M+ */
  $$(".count").forEach(function (el) {
    var target = +el.dataset.target, done = false;
    var obs = new IntersectionObserver(function (en) {
      if (!en[0].isIntersecting || done) return; done = true;
      var t0 = performance.now();
      (function step(t) {
        var p = Math.min((t - t0) / 1600, 1);
        el.textContent = Math.round(target * (1 - Math.pow(1 - p, 3)));
        if (p < 1) requestAnimationFrame(step);
      })(t0);
    }, { threshold: 0.5 });
    obs.observe(el);
  });

  /* Blog grid with search + pagination */
  var grid = $("#post-grid");
  if (grid && window.SSC_POSTS) {
    var PER = 9, page = 1, list = window.SSC_POSTS.slice();
    var pager = $("#pagination"), empty = $("#no-results"), q = $("#q");
    var esc = function (s) { return String(s).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; }); };
    function render() {
      var pages = Math.max(1, Math.ceil(list.length / PER));
      page = Math.min(page, pages);
      grid.innerHTML = list.slice((page - 1) * PER, page * PER).map(function (p) {
        var ext = /^https?:/.test(p.url);
        return '<a class="post-card" href="' + esc(p.url) + '"' + (ext ? ' target="_blank" rel="noopener"' : '') + '>' +
          '<div class="post-thumb">' + (p.image ? '<img src="' + esc(p.image) + '" alt="" loading="lazy">' : '') + '</div>' +
          '<div class="post-body"><div class="post-tags">' + p.tags.map(function (t) { return '<span class="post-tag">' + esc(t) + '</span>'; }).join("") + '</div>' +
          '<h3>' + esc(p.title) + '</h3><p>' + esc(p.excerpt) + '</p></div></a>';
      }).join("");
      empty.hidden = list.length > 0;
      pager.innerHTML = "";
      if (pages > 1) {
        for (var i = 1; i <= pages; i++) {
          var b = document.createElement("button"); b.textContent = i;
          if (i === page) b.setAttribute("aria-current", "page");
          b.addEventListener("click", (function (n) { return function () { page = n; render(); grid.scrollIntoView({ behavior: "smooth", block: "start" }); }; })(i));
          pager.appendChild(b);
        }
      }
    }
    function filter() {
      var term = q.value.trim().toLowerCase();
      list = window.SSC_POSTS.filter(function (p) { return !term || (p.title + " " + p.tags.join(" ") + " " + p.excerpt).toLowerCase().indexOf(term) > -1; });
      page = 1; render();
    }
    $("#post-search").addEventListener("submit", function (e) { e.preventDefault(); filter(); });
    q.addEventListener("input", filter);
    render();
  }

  /* Macro markets carousel */
  var track = $("#market-track");
  if (track) {
    var slides = $$(".market-slide", track), bar = $("#market-progress");
    function current() {
      var mid = track.scrollLeft + track.clientWidth / 2, best = 0, d = Infinity;
      slides.forEach(function (s, i) { var c = s.offsetLeft + s.offsetWidth / 2, dd = Math.abs(c - mid); if (dd < d) { d = dd; best = i; } });
      return best;
    }
    function update() {
      var i = current();
      slides.forEach(function (s, j) { s.classList.toggle("active", i === j); });
      if (bar) bar.style.width = ((i + 1) / slides.length * 100) + "%";
    }
    function go(i) {
      i = (i + slides.length) % slides.length;
      var s = slides[i];
      track.scrollTo({ left: s.offsetLeft - (track.clientWidth - s.offsetWidth) / 2, behavior: "smooth" });
    }
    $$(".arrow-btn").forEach(function (b) { b.addEventListener("click", function () { go(current() + (+b.dataset.dir)); }); });
    track.addEventListener("keydown", function (e) { if (e.key === "ArrowRight") go(current() + 1); if (e.key === "ArrowLeft") go(current() - 1); });
    var raf; track.addEventListener("scroll", function () { cancelAnimationFrame(raf); raf = requestAnimationFrame(update); }, { passive: true });
    update();
  }


  /* ---------- Lead attribution (UTMs, video, landing page) ---------- */
  var ATTR_KEY = "ssc-attr", attr = {};
  try { attr = JSON.parse(localStorage.getItem(ATTR_KEY) || "{}") || {}; } catch (e) { attr = {}; }
  (function () {
    var qs = new URLSearchParams(location.search), keys = ["utm_source", "utm_medium", "utm_campaign", "utm_content", "utm_term", "v"], fresh = {};
    keys.forEach(function (k) { if (qs.get(k)) fresh[k] = qs.get(k).slice(0, 120); });
    var extRef = document.referrer && document.referrer.indexOf(location.host) === -1 ? document.referrer : "";
    if (Object.keys(fresh).length || !attr.landing) {
      if (Object.keys(fresh).length) attr = fresh; // new campaign click wins
      attr.landing = location.href.slice(0, 300);
      if (extRef) attr.referrer = extRef.slice(0, 300);
      attr.ts = Date.now();
      try { localStorage.setItem(ATTR_KEY, JSON.stringify(attr)); } catch (e) {}
    }
  })();

  /* ---------- Form submission → Follow Up Boss + Netlify Forms backup ---------- */
  function formToObject(form) {
    var o = {};
    new FormData(form).forEach(function (v, k) {
      if (o[k] === undefined) o[k] = v; else o[k] = [].concat(o[k], v);
    });
    return o;
  }
  function encode(form) {
    var p = new URLSearchParams();
    new FormData(form).forEach(function (v, k) { p.append(k, v); });
    return p.toString();
  }
  function submitLead(form) {
    var a = $("input[name=attribution]", form); if (a) a.value = JSON.stringify(attr);
    var data = formToObject(form);
    if (Array.isArray(data.areas)) data.areas = data.areas.join(", ");
    data._type = form.dataset.fub || "General Inquiry";
    data._tags = form.dataset.tags || "";
    data._form = form.getAttribute("name");
    data._page = location.href; data._title = document.title;
    var nf = fetch("/", { method: "POST", headers: { "Content-Type": "application/x-www-form-urlencoded" }, body: encode(form) })
      .then(function (r) { if (!r.ok) throw 0; return true; });
    var fub = fetch("/.netlify/functions/lead", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(data) })
      .then(function (r) { if (!r.ok) throw 0; return true; });
    return Promise.all([nf.catch(function () { return false; }), fub.catch(function () { return false; })])
      .then(function (res) { if (!res[0] && !res[1]) throw new Error("both failed"); return res; });
  }
  function onSuccess(form) {
    if (window.dataLayer) window.dataLayer.push({ event: "lead_submit", form: form.getAttribute("name") });
    if (form.dataset.success === "inline") {
      var ok = form.nextElementSibling;
      form.hidden = true; if (ok) { ok.hidden = false; ok.scrollIntoView({ behavior: "smooth", block: "center" }); }
      if (form.dataset.download) { var l = document.createElement("a"); l.href = form.dataset.download; l.download = ""; document.body.appendChild(l); l.click(); l.remove(); }
    } else {
      location.href = (form.getAttribute("action") || "/thank-you/") + "?f=" + encodeURIComponent(form.getAttribute("name"));
    }
  }
  $$("form[data-fub]").forEach(function (form) {
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      if (form.id === "plan-form" && !planValidate()) return;
      if (form.id !== "plan-form" && !form.checkValidity()) { form.reportValidity(); return; }
      var btn = $("button[type=submit]", form), label = btn ? btn.textContent : "";
      if (btn) { btn.disabled = true; btn.textContent = "Sending…"; }
      submitLead(form).then(function () { onSuccess(form); }).catch(function () {
        if (btn) { btn.disabled = false; btn.textContent = label; }
        alert("Sorry — something went wrong. Please call (941) 263-2613 or email info@thesunshinestateco.com.");
      });
    });
  });

  /* ---------- Multi-step relocation plan ---------- */
  var plan = $("#plan-form"), step = 1, planValidate = function () { return true; };
  if (plan) {
    var steps = $$(".plan-step", plan), total = steps.length;
    var next = $("#plan-next"), back = $("#plan-back"), submit = $("#plan-submit"), err = $("#plan-error");
    function show(n) {
      step = n;
      steps.forEach(function (s) { s.hidden = +s.dataset.step !== n; });
      $("#plan-bar").style.width = (n / total * 100) + "%";
      $("#plan-step-label").textContent = "Step " + n + " of " + total;
      back.hidden = n === 1; next.hidden = n === total; submit.hidden = n !== total;
      err.hidden = true;
    }
    planValidate = function () {
      var cur = steps[step - 1], bad = null;
      $$("input, select, textarea", cur).forEach(function (el) {
        if (bad) return;
        if (el.type === "radio") { if (el.required && !$("input[name='" + el.name + "']:checked", cur)) bad = "Please choose an option."; return; }
        if (!el.checkValidity()) bad = el.type === "checkbox" ? "Please agree to be contacted so we can send your plan." : "Please complete the highlighted fields.";
      });
      if (step === 3 && !$("input[name=areas]:checked", cur) && !bad) bad = "Pick at least one area (or “Not sure yet”).";
      if (bad) { err.textContent = bad; err.hidden = false; var f = $(":invalid", cur); if (f) f.focus(); }
      return !bad;
    };
    next.addEventListener("click", function () { if (planValidate()) show(step + 1); });
    back.addEventListener("click", function () { show(step - 1); });
    // auto-advance on step 1 choice
    $$("input[name=intent]", plan).forEach(function (r) { r.addEventListener("change", function () { setTimeout(function () { show(2); }, 220); }); });
    // pre-fill "found via" when the visitor came from YouTube
    if (/youtube|^yt$/i.test(attr.utm_source || "") || /youtube\.com|youtu\.be/.test(attr.referrer || "")) { var fv = $("select[name=found_via]", plan); if (fv) fv.value = "YouTube"; }
    show(1);
  }

  /* Thank-you page message per form */
  var ty = $("#ty-msg");
  if (ty) {
    var f = new URLSearchParams(location.search).get("f");
    var msgs = {
      "discovery-call": "Your discovery call request is in. A member of our team will reach out shortly to find a time that works for you.",
      "relocation-plan": "Your request is in. A member of our team will reach out shortly.",
      "home-value": "Your home value request is in. We’ll review your property and follow up, usually within one business day.",
      "newsletter": "You’re on the list for Adam’s Monthly Manifesto. Watch your inbox."
    };
    if (msgs[f]) ty.textContent = msgs[f];
  }

  /* Lite YouTube embeds (load the player only on click) */
  $$(".yt-lite").forEach(function (box) {
    box.addEventListener("click", function () {
      if (box.querySelector("iframe")) return;
      var f = document.createElement("iframe");
      f.src = "https://www.youtube-nocookie.com/embed/" + box.dataset.id + "?autoplay=1&rel=0&modestbranding=1&playsinline=1";
      f.title = box.dataset.title || "YouTube video";
      f.allow = "accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share";
      f.allowFullscreen = true;
      box.appendChild(f);
    });
  });

  /* Articles hub search */
  var ag = $("#article-grid");
  if (ag) {
    var acards = $$(".post-card", ag), aq = $("#aq");
    $("#article-search").addEventListener("submit", function (e) { e.preventDefault(); });
    aq.addEventListener("input", function () {
      var t = aq.value.trim().toLowerCase(), shown = 0;
      acards.forEach(function (c) { var ok = !t || c.textContent.toLowerCase().indexOf(t) > -1; c.hidden = !ok; if (ok) shown++; });
      $("#article-empty").hidden = shown > 0;
    });
  }

  /* Cookie banner */
  var cookie = $("#cookie");
  try {
    if (cookie && !localStorage.getItem("ssc-cookie")) cookie.hidden = false;
    $$("[data-cookie]").forEach(function (b) {
      b.addEventListener("click", function () { localStorage.setItem("ssc-cookie", b.dataset.cookie); cookie.hidden = true; });
    });
  } catch (e) { if (cookie) cookie.hidden = true; }

  var y = $("#year"); if (y) y.textContent = new Date().getFullYear();
})();

/* ===== Team bio modals ===== */
document.querySelectorAll('[data-bio]').forEach(function (btn) {
  btn.addEventListener('click', function () {
    var d = document.getElementById(btn.getAttribute('data-bio'));
    if (d && d.showModal) { d.showModal(); document.body.style.overflow = 'hidden'; }
  });
});
document.querySelectorAll('dialog.bio-modal').forEach(function (d) {
  d.addEventListener('close', function () { document.body.style.overflow = ''; });
  d.querySelector('.bio-close').addEventListener('click', function () { d.close(); });
  d.addEventListener('click', function (e) { if (e.target === d) d.close(); });
});
