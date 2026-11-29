/* Đo lượt đọc báo cáo bằng GA4 — cùng cách làm với trang portfolio (cùng origin, cùng khóa localStorage).
   - Mã đo (measurement ID) và host chỉ được điền lúc triển khai (deploy_static.py --ga4 … --ga4-host …);
     bản dựng trong repo để TRỐNG ⇒ không tải script Google, không gửi gì.
   - Chỉ chạy trên https + đúng host, không chạy khi trình duyệt tự động (navigator.webdriver) hay mở file cục bộ.
   - Đồng ý (Consent Mode v2): mặc định từ chối đo với EEA/Anh/Thụy Sĩ, cho phép nơi khác; quảng cáo luôn từ chối.
     Banner tự hiện khi múi giờ trình duyệt thuộc châu Âu; nút "Quyền riêng tư" ở chân trang mở lại cho mọi người.
   - Lượt xem của chính chủ: ?toi_la_chu_trang=1 (dùng chung cờ với portfolio) ⇒ traffic_type=internal.
   - Link gọn ?r=ma: kh01… = link gửi khách hàng; linkedin/email/zalo… = kênh; mã khác = người giới thiệu.
   - Sự kiện chỉ mang mã ngắn (chữ, số, _ . -): không gửi chữ người xem gõ (kể cả ô tra thuật ngữ). */
(function () {
  "use strict";
  const KEY_CONSENT = "w17_03_consent", KEY_OWNER = "w17_03_internal";
  const CAMPAIGN = "bao_cao_thu_nhap_dai_ly", GROUP = "bao_cao_thu_nhap_dai_ly";
  const EEA = ["AT", "BE", "BG", "HR", "CY", "CZ", "DK", "EE", "FI", "FR", "DE", "GR", "HU", "IE", "IT", "LV", "LT", "LU", "MT", "NL",
    "PL", "PT", "RO", "SK", "SI", "ES", "SE", "IS", "LI", "NO", "GB", "CH"];
  const meta = n => { const m = document.querySelector('meta[name="' + n + '"]'); return m ? (m.getAttribute("content") || "") : ""; };
  const id = meta("w24-ga4"), host = meta("w24-ga4-host");
  const active = /^G-[A-Z0-9]{6,12}$/.test(id) && /^[a-z0-9.-]{3,80}$/.test(host) && location.protocol === "https:"
    && location.hostname === host && !navigator.webdriver;
  const SAFE = /^[A-Za-z0-9_.-]{1,40}$/;
  const lang = () => (document.documentElement.lang || "vi").slice(0, 2);
  const stored = () => { try { const v = localStorage.getItem(KEY_CONSENT); return v === "granted" || v === "denied" ? v : null; } catch (e) { return null; } };

  const owner = (() => {
    try {
      const m = location.search.match(/[?&]toi_la_chu_trang=([01])(?:&|$)/);
      if (m) localStorage.setItem(KEY_OWNER, m[1]);
      return localStorage.getItem(KEY_OWNER) === "1";
    } catch (e) { return false; }
  })();

  /* ?r=ma → utm_* (GA4 đọc qua page_location). kh01, kh02… = link gửi riêng từng khách hàng. */
  /* Cùng bộ mã kênh với portfolio (tab «Link theo kênh» trong Sheet); thêm instagram + link nội bộ portfolio/cv.
     Dạng ma.nhom (vd. facebook.nhom_bao_hiem, linkedin.bai_roi) ghi thêm nhóm / bài đăng vào utm_content. */
  const CHANNEL = {ban_be: "referral", other: "referral", upwork: "freelance_platform", freelancer: "freelance_platform",
    fiverr: "freelance_platform", vlance: "freelance_platform", topcv: "job_board", vietnamworks: "job_board",
    linkedin: "social", instagram: "social", threads: "social", facebook: "group", zalo: "chat", email: "email", portfolio: "internal_link", cv: "internal_link"};
  function mapRef(r) {
    const parts = r.split(".");
    if (/^kh\d{1,4}$/.test(parts[0])) return {source: parts[0], medium: "client_link", content: parts[1] || ""};
    if (Object.prototype.hasOwnProperty.call(CHANNEL, parts[0])) return {source: parts[0], medium: CHANNEL[parts[0]], content: parts[1] || ""};
    return {source: "ban_be", medium: "referral", content: parts.join("_")};
  }
  const trackedHref = (() => {
    try {
      const q = new URLSearchParams(location.search);
      const r = (q.get("r") || "").toLowerCase();
      if (q.has("utm_source") || !/^[a-z0-9_-]{1,40}(\.[a-z0-9_-]{1,40})?$/.test(r)) return location.href;
      const x = mapRef(r);
      q.delete("r"); q.set("utm_source", x.source); q.set("utm_medium", x.medium); q.set("utm_campaign", CAMPAIGN);
      if (x.content) q.set("utm_content", x.content);
      return location.origin + location.pathname + "?" + q.toString() + location.hash;
    } catch (e) { return location.href; }
  })();

  const params = p => {
    const out = {content_group: GROUP, site_lang: lang()};
    Object.keys(p || {}).forEach(k => {
      const v = p[k];
      if (typeof v === "string" && (SAFE.test(v) || (k === "visit_path" && /^[a-z0-9_-]{1,100}$/.test(v)))) out[k] = v;
      else if (typeof v === "number" && Number.isFinite(v) && v >= 0 && v <= 86400) out[k] = Math.round(v);
    });
    return out;
  };
  let send = function () {};
  if (active) {
    window.dataLayer = window.dataLayer || [];
    window.gtag = function () { window.dataLayer.push(arguments); };
    const noAds = {ad_storage: "denied", ad_user_data: "denied", ad_personalization: "denied"};
    gtag("consent", "default", Object.assign({analytics_storage: "denied", region: EEA, wait_for_update: 500}, noAds));
    gtag("consent", "default", Object.assign({analytics_storage: "granted"}, noAds));
    const choice = stored();
    if (choice) gtag("consent", "update", {analytics_storage: choice});
    gtag("set", "ads_data_redaction", true);
    gtag("js", new Date());
    const debug = /[?&]ga_debug=1(?:&|$)/.test(location.search);
    const conf = {content_group: GROUP, site_lang: lang(), allow_google_signals: false, allow_ad_personalization_signals: false,
      page_location: trackedHref};
    if (debug) conf.debug_mode = true;
    if (owner) { conf.traffic_type = "internal"; gtag("set", {traffic_type: "internal"}); }
    gtag("config", id, conf);
    const tag = document.createElement("script");
    tag.async = true; tag.src = "https://www.googletagmanager.com/gtag/js?id=" + encodeURIComponent(id);
    document.head.appendChild(tag);
    send = (name, p) => { const o = params(p); if (debug) o.debug_mode = true; gtag("event", name, o); };
  }
  window.w24Track = (name, p) => { if (SAFE.test(name)) send(name, p); };

  /* GA4 đã giữ địa chỉ đầy đủ → làm sạch thanh địa chỉ (bỏ r, utm_*, cờ chủ trang) để người xem chỉ thấy link gọn. */
  try {
    const q = new URLSearchParams(location.search);
    const drop = Array.from(q.keys()).filter(k => k === "r" || k === "toi_la_chu_trang" || /^utm_/.test(k));
    if (drop.length) {
      drop.forEach(k => q.delete(k));
      const rest = q.toString();
      history.replaceState(history.state, "", location.pathname + (rest ? "?" + rest : "") + location.hash);
    }
  } catch (e) {}

  /* ---------- Sự kiện của báo cáo ---------- */
  const once = new Set();
  const first = (key, name, p) => { if (once.has(key)) return; once.add(key); w24Track(name, p); };
  const tabNow = () => { try { return typeof state !== "undefined" && state && typeof state.tab === "string" ? state.tab : ""; } catch (e) { return ""; } };
  const code = s => String(s || "").toLowerCase().replace(/[^a-z0-9_-]+/g, "_").replace(/^_+|_+$/g, "").slice(0, 40);
  /* Phần chứa một phần tử: mục báo cáo (exec, t1…) hoặc trang tra cứu (appx_<trang>) */
  const secOf = el => {
    const b = el && el.closest && el.closest(".rblock[data-sec]");
    if (b) return b.dataset.sec;
    if (el && el.closest && el.closest("#rdrawer")) return "doc_reader";
    if (el && el.closest && el.closest("#pdfpane")) return "pdf_reader";
    return document.body.classList.contains("appx") ? code("appx_" + tabNow()) : "other";
  };
  const CTRL = ["ctx", "scen", "mix", "plan", "tier", "w", "preset", "k2"];
  document.addEventListener("click", ev => {   // pha capture: chạy trước các handler chặn lan truyền của trang
    const t = ev.target && ev.target.closest ? ev.target : null;
    if (!t) return;
    const a = t.closest("a[href]");
    const m = a && (a.getAttribute("href") || "").match(/evidence\/(SRC-[A-Z0-9-]+)\.pdf(?:#page=(\d+))?/);
    if (m) return w24Track("pdf_open", {doc_id: m[1], page_no: m[2] || "1", section_id: secOf(a)});
    const d = t.closest("[data-doc],[data-pdoc]");
    if (d) { const f = (d.dataset.doc || d.dataset.pdoc || "").replace(/\.md$/, ""); return w24Track("doc_open", {doc_id: f.slice(0, 40), section_id: secOf(d)}); }
    /* Cách khám phá: bấm mục lục trên, menu điện thoại, thẻ chương, phụ lục, logo */
    const nav = t.closest("#rnav a,#rmenu a,.rchap,[data-go],[data-appx],.rbrand,#rvX");
    if (nav) {
      const via = nav.closest("#rnav") ? "top_nav" : nav.closest("#rmenu") ? "menu" : nav.closest(".rchap,[data-go]") ? "card"
        : nav.closest("[data-appx]") ? "appendix" : nav.closest(".rbrand") ? "logo" : "close_view";
      const target = code(nav.dataset.sec || nav.dataset.go || nav.dataset.appx || (via === "logo" ? "exec" : "back"));
      w24Track("nav_click", {nav_via: via, target_id: target, section_id: secOf(nav)});
      if (nav.dataset.appx) w24Track("appendix_open", {section_id: code(nav.dataset.appx)});
      return;
    }
    /* Thử bối cảnh / kịch bản / mức hoa hồng: khách đang "chạy thử" mô hình */
    const c = t.closest(CTRL.map(k => "[data-" + k + "]").join(","));
    if (c) { const k = CTRL.find(k => c.dataset[k] != null); return w24Track("control_change", {control_id: k, ctl_value: code(c.dataset[k]), section_id: secOf(c)}); }
    if (t.closest("#presentBtn,#dPresent") && !document.body.classList.contains("present")) return w24Track("present_mode_on", {});
  }, true);

  /* Mở phần chi tiết (bảng gập, «Chi tiết mô hình», bảng đầy đủ…) */
  document.addEventListener("toggle", ev => {
    const d = ev.target;
    if (!d || d.tagName !== "DETAILS" || !d.open) return;
    const sec = secOf(d), item = code(d.id || (d.className || "").split(/\s+/).filter(x => x && x !== "card")[0] || "details");
    first("det:" + sec + ":" + item, "detail_open", {section_id: sec, item_id: item});
  }, true);

  /* Thuật ngữ khách dừng lại xem giải thích (rê chuột ≥ 0,6 giây, chạm, hoặc bàn phím) — mỗi thuật ngữ 1 lần / lượt xem */
  let termTimer = null;
  const termOf = el => el && el.closest && el.closest("abbr.gl[data-term]");
  const termSend = ab => { const k = code(ab.dataset.term); if (k) first("term:" + k, "term_view", {item_id: k, section_id: secOf(ab)}); };
  document.addEventListener("mouseover", ev => { const ab = termOf(ev.target); clearTimeout(termTimer); if (ab) termTimer = setTimeout(() => termSend(ab), 600); }, true);
  document.addEventListener("focusin", ev => { const ab = termOf(ev.target); if (ab) termSend(ab); }, true);
  document.addEventListener("touchend", ev => { const ab = termOf(ev.target); if (ab) termSend(ab); }, {capture: true, passive: true});

  /* Biểu đồ khách rê chuột / chạm để xem số — mỗi biểu đồ 1 lần / lượt xem */
  document.addEventListener("pointerover", ev => {
    const svg = ev.target && ev.target.closest && ev.target.closest("svg");
    if (!svg || !svg.querySelector("title") || svg.closest("button,a,.ricon")) return;
    const sec = secOf(svg), all = Array.from(document.querySelectorAll("svg")).filter(s => secOf(s) === sec && s.querySelector("title"));
    first("chart:" + sec + ":" + all.indexOf(svg), "chart_view", {section_id: sec, item_id: "chart_" + Math.max(0, all.indexOf(svg))});
  }, true);

  /* Chép nội dung (không gửi nội dung): dấu hiệu khách muốn dùng lại phần đó */
  document.addEventListener("copy", () => {
    const s = window.getSelection && window.getSelection(), n = s && s.anchorNode;
    w24Track("copy_text", {section_id: secOf(n && (n.nodeType === 1 ? n : n.parentElement))});
  }, true);
  document.addEventListener("input", ev => {   // dùng ô tra thuật ngữ: chỉ ghi "có dùng", không ghi chữ gõ
    if (ev.target && ev.target.closest && ev.target.closest("#p-glossary") && ev.target.matches("input")) first("glsearch", "glossary_search", {});
  }, true);
  window.addEventListener("beforeprint", () => w24Track("print_page", {section_id: secOf(document.elementFromPoint(innerWidth / 2, innerHeight * 0.4))}));

  /* Thời gian đọc từng phần: mỗi giây, phần nằm ở 40% chiều cao màn hình được cộng 1 giây — chỉ khi tab đang hiện và
     người xem còn thao tác trong 60 giây gần nhất. Gửi gộp khi rời/ẩn trang. Kèm đường đi (thứ tự các phần đã ghé). */
  const secs = {}, blocks = {}, path = [];
  const slug = t => String(t || "").normalize("NFD").replace(/[̀-ͯ]/g, "").replace(/[đĐ]/g, "d").toLowerCase()
    .replace(/[^a-z0-9]+/g, "_").replace(/^_+|_+$/g, "").slice(0, 40);
  /* Khối nội dung = tiêu đề mục nhỏ gần nhất phía trên vạch đọc (40% màn hình) trong cùng phần */
  function blockAt(el, line) {
    const b = el && el.closest && el.closest(".rblock[data-sec]");
    if (!b) return "";
    let best = "";
    b.querySelectorAll("h2,h3,h4,.lt,summary").forEach(h => {
      if (!h.offsetParent) return;
      const r = h.getBoundingClientRect();
      if (r.top <= line) best = slug(h.textContent);
    });
    return best || "dau_phan";
  }
  let lastAct = Date.now(), maxDepth = 0, sentPath = "";
  ["scroll", "pointerdown", "keydown", "touchstart", "mousemove"].forEach(e => addEventListener(e, () => { lastAct = Date.now(); }, {passive: true, capture: true}));
  function tick() {
    if (document.visibilityState !== "visible" || Date.now() - lastAct > 60000) return;
    const rd = document.getElementById("rdrawer"), pp = document.getElementById("pdfpane");
    let sec;
    if (rd && !rd.hidden) sec = "doc_reader";
    else if (pp && !pp.hidden && window.innerWidth < 1100) sec = "pdf_reader";
    else {
      const el = document.elementFromPoint(window.innerWidth / 2, window.innerHeight * 0.4);
      sec = secOf(el);
      const blk = blockAt(el, window.innerHeight * 0.4);
      if (blk) { const k = sec + "|" + blk; blocks[k] = (blocks[k] || 0) + 1; }
    }
    if (!sec || sec === "other") return;
    secs[sec] = (secs[sec] || 0) + 1;
    if (path[path.length - 1] !== sec && secs[sec] >= 3) {
      if (path.includes(sec)) first("rev:" + sec, "section_revisit", {section_id: sec});   // quay lại đọc lại = phần có giá trị
      path.push(sec);
    }
    if (!document.body.classList.contains("appx")) {
      const h = document.documentElement.scrollHeight - window.innerHeight;
      const pct = h > 0 ? Math.round(window.scrollY / h * 100) : 100;
      [25, 50, 75, 90].forEach(p => { if (pct >= p && maxDepth < p) { maxDepth = p; first("depth:" + p, "scroll_depth", {percent: String(p)}); } });
    }
  }
  function flush() {
    Object.keys(secs).forEach(k => { if (secs[k] >= 2) w24Track("section_time", {section_id: k, read_secs: secs[k]}); delete secs[k]; });
    Object.keys(blocks).forEach(k => {
      const [sec, blk] = k.split("|");
      if (blocks[k] >= 3) w24Track("block_time", {section_id: sec, block_id: blk, read_secs: blocks[k]});
      delete blocks[k];
    });
    const p = path.map(x => x.replace(/^appx_/, "a_")).join("-").slice(0, 100);
    if (p && p !== sentPath) { sentPath = p; w24Track("visit_path", {visit_path: p}); }
  }
  if (active) setInterval(tick, 1000);
  document.addEventListener("visibilitychange", () => { if (document.visibilityState === "hidden") flush(); });
  addEventListener("pagehide", flush);

  /* Đọc tới phần nào: một phần tính là "đã đọc" khi chiếm phần lớn màn hình ≥ 3 giây; mỗi phần 1 lần / lượt xem. */
  /* Mạch kể chuyện: thứ tự các phần trên trang là thứ tự câu chuyện. Ghi bước thứ mấy, đọc đúng thứ tự / nhảy cóc / quay lại,
     và khi đọc đủ mọi phần. */
  let storyMax = 0, storyAllInOrder = true;
  const storyRead = new Set();
  function story(sec) {
    const order = Array.from(document.querySelectorAll(".rblock[data-sec]")).map(b => b.dataset.sec);
    const step = order.indexOf(sec) + 1;
    if (!step) return;
    const how = step === storyMax + 1 ? "in_order" : step > storyMax + 1 ? "skip_ahead" : "go_back";
    if (how !== "in_order") storyAllInOrder = false;
    storyMax = Math.max(storyMax, step); storyRead.add(sec);
    w24Track("story_step", {section_id: sec, step_no: String(step), story_order: how});
    if (order.every(s => storyRead.has(s))) first("story_done", "story_complete", {story_order: storyAllInOrder ? "in_order" : "mixed"});
  }
  function watchSections() {
    if (!("IntersectionObserver" in window)) return;
    const timers = new Map();
    const io = new IntersectionObserver(es => es.forEach(e => {
      const sec = e.target.dataset.sec;
      if (!sec || once.has("sec:" + sec)) return;
      const big = e.isIntersecting && (e.intersectionRatio >= 0.35 || e.intersectionRect.height >= window.innerHeight * 0.5);
      if (big && !timers.has(sec)) timers.set(sec, setTimeout(() => { timers.delete(sec); if (!document.hidden && !once.has("sec:" + sec)) { first("sec:" + sec, "section_read", {section_id: sec}); story(sec); } }, 3000));
      else if (!big && timers.has(sec)) { clearTimeout(timers.get(sec)); timers.delete(sec); }
    }), {threshold: [0, 0.2, 0.35, 0.5, 0.8]});
    document.querySelectorAll(".rblock[data-sec]").forEach(b => io.observe(b));
  }

  /* Chân trang: mở lại lựa chọn quyền riêng tư */
  function choose(value, box) {
    try { localStorage.setItem(KEY_CONSENT, value); } catch (e) {}
    if (active) gtag("consent", "update", {analytics_storage: value});
    box.remove();
  }
  function banner(opener) {
    if (document.getElementById("w24-consent")) return;
    const mk = (tag, cls, text) => { const n = document.createElement(tag); if (cls) n.className = cls; if (text !== undefined) n.textContent = text; return n; };
    const box = mk("div", "rconsent"); box.id = "w24-consent"; box.setAttribute("role", "region"); box.setAttribute("aria-labelledby", "w24-consent-t");
    const h = mk("b", "", "Quyền riêng tư"); h.id = "w24-consent-t";
    box.append(h, mk("p", "", "Trang dùng Google Analytics để biết phần nào của báo cáo được đọc và đọc bao lâu (không quảng cáo, không bán dữ liệu). Không ghi tên, email hay số điện thoại của bạn, không ghi chữ bạn gõ. Bạn có cho phép đo lường không?"));
    const s = stored(); if (s) box.append(mk("small", "", s === "granted" ? "Lựa chọn hiện tại: đồng ý." : "Lựa chọn hiện tại: từ chối."));
    const row = mk("div", "rcrow"), no = mk("button", "rbtn", "Từ chối"), yes = mk("button", "rbtn pri", "Đồng ý");
    no.type = yes.type = "button";
    no.onclick = () => { choose("denied", box); if (opener && document.contains(opener)) opener.focus(); };
    yes.onclick = () => { choose("granted", box); if (opener && document.contains(opener)) opener.focus(); };
    row.append(no, yes); box.append(row); document.body.appendChild(box);
    if (opener) yes.focus();
  }
  function footerLink() {
    const f = document.getElementById("foot"); if (!f || f.querySelector(".rprivacy")) return;
    const p = document.createElement("p"), b = document.createElement("button");
    b.type = "button"; b.className = "rprivacy"; b.textContent = "Quyền riêng tư & cookie"; b.onclick = () => banner(b);
    p.append(b); f.append(p);
  }
  function start() {
    watchSections(); if (active) footerLink();
    let tz = ""; try { tz = Intl.DateTimeFormat().resolvedOptions().timeZone || ""; } catch (e) {}
    const europe = /^Europe\//.test(tz) || ["Atlantic/Reykjavik", "Atlantic/Canary", "Atlantic/Madeira", "Atlantic/Azores", "Atlantic/Faroe", "Arctic/Longyearbyen"].includes(tz);
    if (active && europe && !stored()) banner(null);
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start); else start();
})();
