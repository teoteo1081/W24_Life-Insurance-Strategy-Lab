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
  const CHANNEL = {linkedin: "social", facebook: "group", zalo: "chat", email: "email", portfolio: "internal_link", cv: "internal_link"};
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
    Object.keys(p || {}).forEach(k => { const v = p[k]; if (typeof v === "string" && SAFE.test(v)) out[k] = v; });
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
  document.addEventListener("click", ev => {   // pha capture: chạy trước các handler chặn lan truyền của trang
    const t = ev.target && ev.target.closest ? ev.target : null;
    if (!t) return;
    const a = t.closest("a[href]");
    const m = a && (a.getAttribute("href") || "").match(/evidence\/(SRC-[A-Z0-9-]+)\.pdf(?:#page=(\d+))?/);
    if (m) return w24Track("pdf_open", {doc_id: m[1], page_no: m[2] || "1"});
    const d = t.closest("[data-doc],[data-pdoc]");
    if (d) { const f = (d.dataset.doc || d.dataset.pdoc || "").replace(/\.md$/, ""); return w24Track("doc_open", {doc_id: f.slice(0, 40)}); }
    const x = t.closest("[data-appx]");
    if (x) return w24Track("appendix_open", {section_id: x.dataset.appx});
    if (t.closest("#presentBtn,#dPresent") && !document.body.classList.contains("present")) return w24Track("present_mode_on", {});
  }, true);

  /* Đọc tới phần nào: một phần tính là "đã đọc" khi chiếm phần lớn màn hình ≥ 3 giây; mỗi phần 1 lần / lượt xem. */
  function watchSections() {
    if (!("IntersectionObserver" in window)) return;
    const timers = new Map();
    const io = new IntersectionObserver(es => es.forEach(e => {
      const sec = e.target.dataset.sec;
      if (!sec || once.has("sec:" + sec)) return;
      const big = e.isIntersecting && (e.intersectionRatio >= 0.35 || e.intersectionRect.height >= window.innerHeight * 0.5);
      if (big && !timers.has(sec)) timers.set(sec, setTimeout(() => { timers.delete(sec); if (!document.hidden) first("sec:" + sec, "section_read", {section_id: sec}); }, 3000));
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
    box.append(h, mk("p", "", "Trang dùng Google Analytics để biết báo cáo được đọc tới phần nào (không quảng cáo, không bán dữ liệu). Không ghi tên, email hay số điện thoại của bạn, không ghi chữ bạn gõ. Bạn có cho phép đo lường không?"));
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
