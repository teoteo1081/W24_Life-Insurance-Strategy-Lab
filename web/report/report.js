/* W24 · Giao diện "Báo cáo" (DEC-26, phương án C).
   Chạy SAU script chính của template (cùng renderer, engine, dữ liệu, tự kiểm 60 ca). File này chỉ đổi điều hướng:
   - Báo cáo = 1 trang cuộn gồm các mục trong DATA.content.layout (thứ tự, tên, ẩn/hiện; mục required không ẩn được).
   - Phụ lục = các trang tra cứu / phân tích sâu sẵn có của bản B (mỗi lần 1 trang, có thanh chọn phụ).
   - Ngăn kéo: Package A và PDF dẫn chứng mở bên phải, đóng lại vẫn ở chỗ cũ.
   Giữ nguyên id p-* và hash #exec/#t1/#t2/#t3/#lens/#glossary… để link cũ và probe cũ vẫn chạy. */
(function () {
  "use strict";
  const C = DATA.content || {};
  const T = k => ctext(k);
  const LAYOUT = ((C.layout || {}).sections || []).filter(s => s.required || s.visible !== false);
  const MAIN = LAYOUT.map(s => s.id), MAINP = LAYOUT.map(s => s.panel);
  const APPX = TABS.filter(t => !MAIN.includes(t[0]));
  const CARDS = MAIN.filter(id => id !== "exec").concat("appx");   // C16: 6 thẻ = 5 mục + Tra cứu (trang Phụ lục cũ)   // trang Phụ lục = mọi trang bản B không nằm trong Báo cáo
  document.body.classList.add("report");

  /* ---------- chữ có khóa data-i18n (Editable Content) ---------- */
  document.querySelectorAll("[data-i18n]").forEach(el => { el.textContent = T(el.dataset.i18n); });
  document.querySelectorAll("[data-i18n-aria]").forEach(el => { el.setAttribute("aria-label", T(el.dataset.i18nAria)); });
  document.title = T("page_title");   // tên trang (tab trình duyệt), TJ 2026-11-29

  /* ---------- dựng khối mục theo layout (eyebrow + cách đọc + panel sẵn có) ---------- */
  const wrap = $("p-exec").parentNode, mark = document.createElement("div");
  mark.id = "rMainEnd"; $("p-exec").before(mark);
  const sub = document.createElement("div"); sub.className = "rsub"; sub.id = "rsub"; sub.setAttribute("role", "navigation"); sub.setAttribute("aria-label", T("nav_appendix"));
  LAYOUT.forEach(s => {
    const blk = document.createElement("div"); blk.className = "rblock"; blk.id = "sec-" + s.id; blk.dataset.sec = s.id;
    const has = k => ((C.text || {})[k] != null);
    if (s.id !== "exec") blk.innerHTML = `<div class="rhead"><span class="reye">${esc(T("sec_" + s.id + "_eye"))}</span>${has("sec_" + s.id + "_q") ? `<p class="rq">${esc(T("sec_" + s.id + "_q"))}</p>` : ""}${has("sec_" + s.id + "_read") ? `<p class="rread">${esc(T("sec_" + s.id + "_read"))}</p>` : ""}</div>`;
    blk.append($(s.panel)); mark.before(blk);
  });
  mark.before(sub);
  /* C16: mỗi thẻ mở thành màn hình đầy đủ trong trang; thanh trên cùng có tên phần + nút ✕ (về đúng chỗ lưới thẻ) */
  const bar = document.createElement("div"); bar.className = "rvbar"; bar.id = "rvbar";
  bar.innerHTML = `<span class="rcn" id="rvN"></span><div class="rvt"><small id="rvTag"></small><b id="rvQ"></b></div><button type="button" class="rvx" id="rvX" aria-label="${esc(T("view_close"))}" title="${esc(T("view_close"))}">✕</button>`;
  $("sec-exec").before(bar);
  function setBar(id) {
    const k = CARDS.includes(id) ? id : "appx";
    $("rvN").textContent = CARDS.indexOf(k) + 1; $("rvTag").textContent = T("sec_" + k + "_tag"); $("rvQ").textContent = T("sec_" + k + "_q");
  }
  function scrollToCards() {
    const g = document.querySelector("#p-exec .dstory"); if (!g) return;
    window.scrollTo({top: Math.max(0, g.getBoundingClientRect().top + window.scrollY - hdrH() - 8), behavior: "instant"});
  }
  function closeView() {
    setMenu(false);
    const hs = history.state || {};
    if (hs.from && MAIN.includes(hs.from)) { history.back(); return; }   // C18: vào Tra cứu từ trang chính → Back trả đúng vị trí cũ
    go("exec"); setTimeout(scrollToCards, 60);
  }
  $("rvX").onclick = closeView;
  document.addEventListener("keydown", ev => {
    if (ev.key !== "Escape" || ev.defaultPrevented) return;
    if (!$("rdrawer").hidden || rtop.classList.contains("open") || document.body.classList.contains("present")) return;
    const pp = document.querySelector(".pdfpane"); if (pp && !pp.hidden) return;
    if (document.body.classList.contains("rview") || document.body.classList.contains("appx")) closeView();
  });

  /* ---------- header: mục lục, menu điện thoại ---------- */
  const navHtml = LAYOUT.map(s => `<a href="#${s.id}" data-sec="${s.id}">${esc(s.nav)}</a>`).join("") + `<a href="#phu-luc" data-sec="appx">${esc(T("sec_appx_tag"))}</a>`;
  $("rAppx").hidden = true;   // C16: Tra cứu là thẻ thứ 6, không còn nút Phụ lục riêng
  $("rnav").innerHTML = navHtml; $("rmenu").innerHTML = navHtml;
  const rtop = $("rtop");
  const setMenu = open => { rtop.classList.toggle("open", open); $("rMenuBtn").setAttribute("aria-expanded", open); };
  $("rMenuBtn").onclick = () => setMenu(!rtop.classList.contains("open"));
  document.addEventListener("keydown", ev => { if (ev.key === "Escape" && rtop.classList.contains("open")) { setMenu(false); $("rMenuBtn").focus(); } });
  const markNav = id => document.querySelectorAll("#rnav a,#rmenu a").forEach(a => a.dataset.sec === id ? a.setAttribute("aria-current", "true") : a.removeAttribute("aria-current"));

  /* ---------- Liên hệ (Zalo): chỉ có ở bản xem trước cục bộ; repo / bản public không chứa URL (DEC-26) ---------- */
  const site = window.W24_SITE || {};
  if (site.zaloUrl && /^https:\/\/zalo\.me\/[\w-]+$/.test(site.zaloUrl)) { $("rContact").href = site.zaloUrl; $("rContact").hidden = false; }

  /* ---------- Sáng / Tối (lưu lựa chọn; mặc định tối như W17) ---------- */
  const root = document.documentElement, KEY = "w24_report_theme";
  let saved = null; try { saved = localStorage.getItem(KEY); } catch (e) {}
  root.dataset.theme = saved === "light" || saved === "dark" ? saved : "dark";
  $("rTheme").setAttribute("aria-pressed", root.dataset.theme === "dark");
  $("rTheme").onclick = () => {
    root.dataset.theme = root.dataset.theme === "dark" ? "light" : "dark";
    $("rTheme").setAttribute("aria-pressed", root.dataset.theme === "dark");
    try { localStorage.setItem(KEY, root.dataset.theme); } catch (e) {}
  };

  /* ---------- Thí điểm (dữ liệu: DATA.client.pilot_conditions, tài liệu: Package A 06/07) ---------- */
  function renderPilot() {
    const cl = DATA.client || {}, conds = cl.pilot_conditions || [];
    $("p-pilot").innerHTML = `<h2>${esc(T("pilot_title"))}</h2><p class="lede">${esc(T("pilot_lede"))}</p>
      <ol class="rsteps">${conds.map(c => `<li>${esc(c)} <span class="badge">chưa có</span></li>`).join("")}</ol>
      ${pilotDesign()}
      <div class="rbtns"><button type="button" class="rbtn pri" data-pdoc="06_Pilot_Proposal.md">${esc(T("pilot_doc_btn"))}</button>
      <button type="button" class="rbtn" data-pdoc="07_Limitations_and_Required_Data.md">${esc(T("pilot_lim_btn"))}</button></div>`;
  }

  /* Mục 1, 2, 4, 5, 6 của Package A 06 (mục 3 = danh sách điều kiện ở trên). Thiếu tài liệu → không vẽ gì, nút mở tài liệu vẫn còn. */
  function pilotDesign() {
    const md = ((DATA.client || {}).docs || {})["06_Pilot_Proposal.md"]; if (!md) return "";
    const parts = md.split(/\r?\n(?=## )/).slice(1).map(x => { const m = x.match(/^## (\d+)\.\s*(.*)\r?\n([\s\S]*)$/); return m ? {n: m[1], h: m[2], body: m[3]} : null; }).filter(Boolean);
    const keep = parts.filter(p => ["1", "2", "4", "5", "6"].includes(p.n)); if (!keep.length) return "";
    return `<div class="rpilot"><p class="small muted">${esc(T("pilot_src"))}</p>${keep.map(p => `<h3>${esc(p.h)}</h3>${mdLite(p.body)}`).join("")}</div>`;
  }

  /* ---------- Ngăn kéo tài liệu (Package A) ---------- */
  let lastFocus = null;
  function openDoc(f, fromHistory) {
    const md = ((DATA.client || {}).docs || {})[f];
    $("rdTitle").textContent = "Tài liệu · " + f;
    $("rdBody").innerHTML = md ? mdLite(md) : '<p class="muted">Không có nội dung.</p>';
    if (!$("pdfpane").hidden && typeof closePdf === "function") closePdf();   // C19j: một ngăn bên phải mỗi lúc
    lastFocus = document.activeElement; $("rdrawer").hidden = false; $("rdBody").scrollTop = 0; $("rdClose").focus();
    if (!fromHistory) { navSnap(); try { history.pushState({w24: 1, tab: state.tab, y: Math.round(window.scrollY), drawer: 1, doc: f}, ""); } catch (e) {} }
  }
  function hideDoc() { $("rdrawer").hidden = true; if (lastFocus && lastFocus.focus) lastFocus.focus({preventScroll: true}); }
  function closeDoc() { if (history.state && history.state.drawer) history.back(); else hideDoc(); }   // Back sẽ ẩn qua popstate
  $("rdClose").onclick = closeDoc;
  document.addEventListener("keydown", ev => { if (ev.key === "Escape" && !$("rdrawer").hidden) closeDoc(); });
  /* Nút Package A trên trang Tổng quan mở trong ngăn kéo thay vì chèn giữa trang (không có thanh dính nào che nút Đóng) */
  document.addEventListener("click", ev => {
    const b = ev.target.closest && ev.target.closest("[data-doc],[data-pdoc]");
    if (!b || !document.body.classList.contains("report")) return;
    ev.preventDefault(); ev.stopImmediatePropagation(); openDoc(b.dataset.doc || b.dataset.pdoc);
  }, true);
  /* Nút "Đọc theo mạch đề bài" / Trả lời đề bài: điều hướng của Báo cáo (ghi lịch sử, cuộn tới mục) */
  document.addEventListener("click", ev => {
    const b = ev.target.closest && ev.target.closest("[data-go]");
    if (!b || !b.closest("#p-exec,#p-answer")) return;
    ev.preventDefault(); ev.stopImmediatePropagation(); go(b.dataset.go);
  }, true);

  /* ---------- Phụ lục: mục lục thẻ + thanh chọn phụ ---------- */
  const appxName = n => n.replace(/^Phụ lục:\s*/, "");
  const LEGACY = new Set(["overview", "package", "money", "rubric", "method", "tune"]);   // C18: mô hình đời trước — lưu trữ, không phải khuyến nghị hiện hành
  function renderAppx() {
    $("p-appx").innerHTML = `<span class="reye">${esc(T("appx_eye"))}</span><h2>${esc(T("appx_title"))}</h2><p class="lede">${esc(T("appx_lede"))}</p>
      <div class="rgrid">${APPX.slice().sort((a, b) => LEGACY.has(a[0]) - LEGACY.has(b[0])).map(t => `<button type="button" data-appx="${t[0]}"${LEGACY.has(t[0]) ? ' class="legacy"' : ""}><b>${esc(appxName(t[1]))}</b>${(C.text || {})["appx_d_" + t[0]] != null ? `<span>${esc(T("appx_d_" + t[0]))}</span>` : ""}${LEGACY.has(t[0]) ? `<span class="rlegacy">${esc(T("legacy_badge"))}</span>` : ""}<i>Mở →</i></button>`).join("")}
      <button type="button" data-guide="1"><b>${esc(T("appx_guide"))}</b><span>${esc(T("appx_d_guide"))}</span><i>Mở →</i></button></div>`;
    sub.innerHTML = `<button type="button" data-back="1">${esc(T("nav_report"))}</button><button type="button" data-appx="appx">${esc(T("appx_index"))}</button>` +
      APPX.map(t => `<button type="button" data-appx="${t[0]}">${esc(appxName(t[1]))}</button>`).join("");
  }
  document.addEventListener("click", ev => {
    const a = ev.target.closest && ev.target.closest("[data-appx],[data-back],[data-guide]");
    if (!a || !a.closest("#p-appx,#rsub")) return;
    if (a.dataset.guide) { openGuide(); return; }
    if (a.dataset.back) { closeView(); return; }
    go(a.dataset.appx);
  });
  $("rAppx").onclick = () => go(document.body.classList.contains("appx") ? (shownMain || "exec") : "appx");

  /* ---------- Điều hướng: thay showTab của bản B (giữ bản gốc cho trang Phụ lục) ---------- */
  const origShow = showTab;
  let shown = null, shownMain = null, spyLock = 0;
  const hdrH = () => $("rtop").offsetHeight;
  function scrollToSec(id, smooth) {
    const el = $("sec-" + id), first = document.querySelector(".rblock");
    const y = el && el !== first ? el.getBoundingClientRect().top + window.scrollY - hdrH() - 8 : 0;
    spyLock = Date.now() + 900;
    window.scrollTo({top: Math.max(0, y), behavior: smooth ? "smooth" : "auto"});
  }
  showTab = function () {
    const id = state.tab;
    const appx = !MAIN.includes(id);
    document.body.classList.toggle("appx", appx);
    $("rAppx").setAttribute("aria-pressed", appx);
    if (!appx) {
      document.querySelectorAll("section.panel").forEach(sec => sec.classList.toggle("on", MAINP.includes(sec.id)));
      $("hero").hidden = true; $("planCtl").hidden = true;
      document.body.classList.remove("rview");   // C18: trang cuộn liền — không còn màn hình riêng cho từng phần
      document.querySelectorAll(".rblock").forEach(b => { b.hidden = false; });
      markNav(id);
      if (shown !== id) { const wasAppx = appxWas; shown = shownMain = id; appxWas = false; navSmooth = false;
        setTimeout(() => { Object.values(FOLD_PANELS).forEach(post); if (!NAV.restoring && !wasAppx) scrollToSec(id); }, 0); }
      return;
    }
    appxWas = true; markNav(null); document.body.classList.remove("rview"); setBar("appx");
    document.querySelectorAll("#rnav a,#rmenu a").forEach(a => a.dataset.sec === "appx" ? a.setAttribute("aria-current", "true") : null);
    if (id === "appx") {
      document.querySelectorAll("section.panel").forEach(sec => sec.classList.toggle("on", sec.id === "p-appx"));
      $("hero").hidden = true; $("planCtl").hidden = true;
    } else { origShow(); const gh = document.querySelector("#p-glossary > h2"); if (gh) gh.textContent = gh.textContent.replace(/^Phụ lục tra cứu:\s*/, "Tra cứu: "); }
    sub.querySelectorAll("[data-appx]").forEach(b => b.dataset.appx === id ? b.setAttribute("aria-current", "true") : b.removeAttribute("aria-current"));
    if (shown !== id) { shown = id; if (!NAV.restoring) setTimeout(() => window.scrollTo(0, 0), 0); }
  };
  let appxWas = false, navSmooth = false;
  const HASH_ALIAS = {"phu-luc": "appx", "pilot": "pilot"};
  function syncSpy() {   // mục có đường 40% màn hình đi qua = mục đang đọc
    if (document.body.classList.contains("appx")) return;
    const line = window.innerHeight * 0.4;
    const blk = [...document.querySelectorAll(".rblock")].find(b => { const q = b.getBoundingClientRect(); return q.top <= line && q.bottom > line; });
    if (blk) { const id = blk.dataset.sec; state.tab = id; shown = shownMain = id; markNav(id); }
  }
  /* Điều hướng Báo cáo dùng chung cơ chế lịch sử của template (navGo / NAV) */
  function go(id, extra) {
    setMenu(false);
    if (MAIN.includes(id) && !document.body.classList.contains("appx")) {   // C18: cuộn tới phần, không ghi lịch sử (Safari ổn định)
      state.tab = id; shownMain = shown = id; markNav(id); scrollToSec(id); return;
    }
    shown = null; navSmooth = true;
    navGo(id, "#" + (id === "appx" ? "phu-luc" : id), Object.assign({from: state.tab}, extra || {}));
  }
  NAV.arrive = id => { if (NAV.restoring) window.scrollTo({top: 0, behavior: "instant"}); };   // điều hướng thường: showTab đã cuộn
  NAV.afterRestore = () => syncSpy();
  window.addEventListener("popstate", ev => {
    const s = ev.state || {};
    if (s.drawer) { if ($("rdrawer").hidden) openDoc(s.doc, true); }
    else if (!$("rdrawer").hidden) hideDoc();
  });
  document.addEventListener("click", ev => {
    const a = ev.target.closest && ev.target.closest("a[data-sec]");
    if (!a) return;
    ev.preventDefault(); go(a.dataset.sec);
  });
  window.addEventListener("hashchange", () => {   // các hash riêng của bản Báo cáo; hash của bản B do listener gốc xử lý
    const k = HASH_ALIAS[location.hash.slice(1)];
    if (k && k !== state.tab) { state.tab = k; showTab(); }
  });

  /* ---------- Scrollspy: mục đang đọc sáng trên mục lục (không ghi vào lịch sử trình duyệt) ---------- */
  const spy = new IntersectionObserver(es => {
    if (document.body.classList.contains("appx") || Date.now() < spyLock || NAV.restoring) return;
    es.forEach(e => { if (e.isIntersecting) { const id = e.target.dataset.sec; state.tab = id; shown = shownMain = id; markNav(id); } });
  }, {rootMargin: "-40% 0px -55% 0px"});
  document.querySelectorAll(".rblock").forEach(b => spy.observe(b));

  /* ---------- Mở chi tiết dần: trong Báo cáo, bảng cao hơn ~1 màn hình được gập (giữ trạng thái mở khi vẽ lại) ---------- */
  const FOLD_OPEN = new Set();
  function fold(panelId) {
    const P = $(panelId); if (!P || !P.classList.contains("on") || document.body.classList.contains("appx")) return;
    const lim = Math.max(720, window.innerHeight * 0.95);
    [...P.querySelectorAll(".tbl-wrap")].forEach((el, i) => {
      if (el.closest("details") || el.offsetHeight <= lim) return;
      let h = el.previousElementSibling; while (h && !/^H[2-4]$/.test(h.tagName)) h = h.previousElementSibling;
      const key = panelId + ":" + i, rows = el.querySelectorAll("tbody tr").length;
      const d = document.createElement("details"); d.className = "rfold"; d.open = FOLD_OPEN.has(key);
      d.innerHTML = `<summary>${esc(h ? h.textContent.trim() : "Bảng chi tiết")} — mở bảng chi tiết${rows ? " (" + rows + " dòng)" : ""}</summary>`;
      d.ontoggle = () => { d.open ? FOLD_OPEN.add(key) : FOLD_OPEN.delete(key); };
      el.before(d); d.append(el);
      const f = document.createElement("p"); f.className = "dfoot";
      f.innerHTML = '<button type="button" class="rbtn">▲ Thu gọn bảng</button>';
      f.firstChild.onclick = () => { d.open = false; const s = d.querySelector("summary"); window.scrollTo({top: s.getBoundingClientRect().top + window.scrollY - hdrH() - 12, behavior: "instant"}); };
      d.append(f);
    });
  }
  /* Sau mỗi lần vẽ: bỏ số thứ tự trang của bản B ở tiêu đề ("2 · …") vì Báo cáo đã có nhãn mục; gập bảng dài
     (trang So sánh là bằng chứng chính — không gập, chỉ đóng sẵn 6 dòng quyền lợi). */
  function post(pid) {
    const h = document.querySelector("#" + pid + " > h2");
    if (h && /^\d+\s·\s/.test(h.textContent)) h.textContent = h.textContent.replace(/^\d+\s·\s/, "");
    reshape(pid); openMain($(pid));
  }
  /* C18: dời khối có sẵn về đúng phần (renderer vẽ lại → làm rỗng chỗ chứa rồi dời lại, không nhân bản) */
  const grabH3 = (P, re) => { const h = [...P.querySelectorAll(":scope > h3")].find(x => re.test(x.textContent.trim())); if (!h) return [];
    const g = [h]; let n = h.nextElementSibling; while (n && !/^H[23]$/.test(n.tagName)) { g.push(n); n = n.nextElementSibling; } return g; };
  function holder(id, sec, where) {
    let b = $(id); if (b) return b;
    const blk = $("sec-" + sec); if (!blk) return null;
    b = document.createElement("div"); b.id = id; b.className = "rmove";
    const panel = blk.querySelector("section.panel");
    if (where === "before" && panel) panel.before(b); else blk.append(b);
    return b;
  }
  function moveInto(id, sec, nodes, where) { const b = holder(id, sec, where); if (!b || !nodes.length) return; b.replaceChildren(...nodes); }
  const pkg = f => ((DATA.client || {}).docs || {})[f] || "";
  const mdPart = (md, re) => { const p = md.split(/\r?\n(?=## )/).find(x => re.test(x.split(/\r?\n/)[0])); return p ? p.replace(/^## .*\r?\n/, "") : ""; };
  const srcBox = (title, src, html) => html ? `<h3>${esc(title)}</h3><p class="small muted rsrc">${esc(src)}</p>${html}` : "";
  function staticMoves() {   // nội dung trích nguyên văn Package A — dựng 1 lần
    if ($("mv-learn")) return;
    const learn = holder("mv-learn", "t1");
    if (learn) learn.innerHTML = srcBox(T("learn_title"), T("learn_src"), mdLite(mdPart(pkg("02_Competitor_Comparison.md"), /^## 4\./)));
    const ctx = holder("mv-context", "t3", "before");
    if (ctx) {
      const a04 = pkg("04_Strategic_Options_and_Recommendation.md"), opts = a04.split(/\r?\n(?=## Đánh đổi)/)[0].split(/\r?\n/).slice(1).join("\n");
      ctx.innerHTML = srcBox(T("context_title"), T("context_src"), mdLite(mdPart(pkg("01_Executive_Summary.md"), /^## 5\./))) +
        srcBox(T("options_title"), T("options_src"), mdLite(opts.replace(/^>.*$/m, "")));
    }
    const roi = holder("mv-roi", "t2", "before");
    if (roi) roi.innerHTML = `<div class="robj-roi">${["model", "status", "pilot"].map(c => `<div><b>${esc(T("obj_col_" + c))}</b><p>${esc(T("obj_roi_" + c))}</p></div>`).join("")}</div>`;
  }
  /* C17: chỉ dời / thay khối hiển thị trong bản Báo cáo; renderer, dữ liệu và bản Strategy Lab giữ nguyên. Không tìm thấy khối → không làm gì. */
  function reshape(pid) {
    const P = $(pid); if (!P) return;
    staticMoves();
    if (pid === "p-lens") {   // C18: góc nhìn người bán → phần Các hãng; góc nhìn doanh nghiệp → phần ROI hôm nay
      moveInto("mv-lens-seller", "t1", [...grabH3(P, /^A ·/), ...grabH3(P, /^B ·/)]);
      moveInto("mv-lens-biz", "t2", grabH3(P, /^C ·/));
      cleanBizTable();
    }
    if (pid === "p-t2") {
      const traps = grabH3(P, /^Bẫy hành vi/);
      if (traps.length) moveInto("mv-traps", "t1", traps);   // bẫy hành vi = bài học từ cơ chế của các hãng
    }
    if (pid === "p-t2") {
      const hs = [...P.querySelectorAll(":scope > h3")], note = P.querySelector(":scope > p.note");
      const trap = hs.find(x => /^Bẫy hành vi/.test(x.textContent.trim()));
      if (trap && note && !trap.dataset.moved) {
        trap.dataset.moved = "1";
        const grp = [trap]; let n = trap.nextElementSibling;
        while (n && !/^H[23]$/.test(n.tagName)) { grp.push(n); n = n.nextElementSibling; }
        note.after(...grp);
      }
      const rb = hs.find(x => /^Bảng chấm điểm/.test(x.textContent.trim())); if (rb) rb.id = "t2-rubric";
    }
    if (pid === "p-t3") {
      const h = [...P.querySelectorAll(".card > h3")].find(x => /^Điểm chấm thiết kế/.test(x.textContent.trim()));
      if (h) h.closest(".card").innerHTML = `<h3 style="margin-top:0">${esc(T("t3_rubric_title"))}</h3><p class="small muted">${esc(T("t3_rubric_note"))}</p><button type="button" class="rbtn" data-sec-go="t2" data-ret="1" data-focus="t2-rubric">${esc(T("t3_rubric_btn"))}</button>`;
    }
  }
  /* C15: Báo cáo là trang đọc liền — nội dung chính mở sẵn; chỉ phần tra cứu sâu (điều kiện từng khoản, trích dẫn PDF, danh sách PDF) còn gập */
  function openMain(P) {
    if (!P) return;
    P.querySelectorAll("details:not(.cond):not(.rules):not(.more):not(.pdfdoc)").forEach(d => {
      if (!d.open) d.open = true;
      const s = d.querySelector("summary .muted"); if (s) s.textContent = s.textContent.replace(/\s*—\s*bấm để mở\s*$/, "");
    });
  }
  const FOLD_PANELS = {renderT1: "p-t1", renderT2: "p-t2", renderLens: "p-lens", renderT3: "p-t3"};
  Object.entries(FOLD_PANELS).forEach(([fn, pid]) => {
    const orig = window[fn]; if (typeof orig !== "function") return;   // eslint-disable-line
    window[fn] = function () { orig.apply(this, arguments); post(pid); };
  });

  /* ---------- Trang Tổng quan: badge + nhấn gradient cho câu hỏi (chữ từ vi.json / renderer bản B) ---------- */
  function chapters() {
    const st = document.querySelector("#p-exec .dstory"), xl = document.querySelector("#p-exec .xlay");
    if (st && xl && xl.nextElementSibling !== st) xl.after(st);   // C17: thẻ lên trước bộ chọn (renderExec vẽ lại mỗi lần đổi lựa chọn)
    if (st && !document.querySelector("#p-exec .rshort")) {
      const a01 = pkg("01_Executive_Summary.md"), m = a01.match(/\*\*Trả lời ngắn:\*\*\s*([^\n]*)/);
      const txt = m ? m[1].charAt(0).toUpperCase() + m[1].slice(1) : "";
      const objs = ["sales", "quality", "roi"], cols = ["lever", "model", "pilot", "status"];
      st.insertAdjacentHTML("beforebegin", (txt ? `<div class="card rshort"><div class="rsh"><b>${esc(T("short_title"))}</b><span>${esc(T("short_src"))}</span></div>${mdLite(txt)}</div>` : "") +
        `<div class="card robj"><h3>${esc(T("obj_title"))}</h3><div class="tbl-wrap"><table><thead><tr><th></th>${cols.map(c => `<th>${esc(T("obj_col_" + c))}</th>`).join("")}</tr></thead><tbody>` +
        objs.map(o => `<tr><th scope="row">${esc(T("obj_" + o))}</th>${cols.map(c => `<td data-label="${esc(T("obj_col_" + c))}">${esc(T("obj_" + o + "_" + c))}</td>`).join("")}</tr>`).join("") + `</tbody></table></div></div>`);
    }
    if (!st || st.querySelector(".rchaps")) return;
    const lb = st.querySelector(".lb"); if (lb) { lb.textContent = T("story_title"); lb.insertAdjacentHTML("afterend", `<p class="rcsub">${esc(T("story_sub"))}</p>`); }
    const box = document.createElement("div"); box.className = "rchaps";
    box.innerHTML = CARDS.map((id, i) => `<button type="button" class="rchap" data-sec-go="${id}"><span class="rctop"><span class="rcn">${i + 1}</span><span class="rctag">${esc(T("sec_" + id + "_tag"))}</span></span><b>${esc(T("sec_" + id + "_q"))}</b><span class="rcd">${esc(T("sec_" + id + "_desc"))}</span><i>${esc(T("story_open"))}</i></button>`).join("");
    st.querySelector("ol").after(box);
    const docs = [...st.querySelectorAll("ol [data-doc]")];   // tài liệu Package A: giữ nút, đưa ra ngoài danh sách cũ
    if (docs.length) { const p = document.createElement("p"); p.className = "rdocs"; p.innerHTML = `<span class="lb">${esc(T("story_docs"))}</span> `;
      docs.forEach(d => { const c = d.cloneNode(true); c.textContent = c.textContent.replace(/\s*→\s*$/, ""); p.append(c, " "); }); box.after(p); }
  }
  document.addEventListener("click", ev => {
    const b = ev.target.closest && ev.target.closest("[data-sec-go]"); if (!b) return;
    ev.preventDefault(); go(b.dataset.secGo, b.dataset.ret ? {ret: 1} : null);
    if (b.dataset.focus) setTimeout(() => {   // liên kết chéo: mở phần rồi cuộn tới đúng mục
      const el = $(b.dataset.focus); if (!el) return;
      window.scrollTo({top: Math.max(0, el.getBoundingClientRect().top + window.scrollY - hdrH() - $("rvbar").offsetHeight - 8), behavior: "instant"});
    }, 120);
  });
  function decorateExec() {
    chapters(); openMain($("p-exec"));
    const eye = document.querySelector("#p-exec .xeye"); if (eye) eye.textContent = T("hero_badge");
    const h = document.querySelector("#p-exec h2.xh"), key = T("hero_em");
    if (h && !h.querySelector("em") && h.textContent.includes(key)) h.innerHTML = esc(h.textContent).replace(key, "<em>" + key + "</em>");
  }
  const origExec = renderExec;
  renderExec = function () { origExec(); decorateExec(); };

  /* C19 — bảng «Doanh nghiệp được gì» trên trang chính: bản gọn (bỏ điểm chấm/công thức) + bản đầy đủ mở được ngay bên dưới.
     Cờ đặt trên chính bảng (không trên khung chứa) nên khi bảng được vẽ lại (đổi K2, quay lại từ Tra cứu) sẽ gọn lại đúng. */
  function cleanBizTable() {
    const b = $("mv-lens-biz"); if (!b) return;
    const tb = [...b.querySelectorAll("table")].find(t => !t.closest("details.bizfull"));
    if (!tb || tb.dataset.clean) return;
    const full = tb.cloneNode(true); full.dataset.full = "1"; delete full.dataset.cards; full.classList.remove("rcards");
    tb.querySelectorAll("tr").forEach(tr => {
      const th = tr.querySelector("th,td"); if (!th) return;
      if (/^Điểm thiết kế/.test(th.textContent.trim())) { tr.remove(); return; }
      tr.querySelectorAll("td").forEach(td => {
        // điểm chấm đứng đầu ô: <b>4,08</b> — … → bỏ điểm, giữ câu mô tả
        const f = td.firstElementChild;
        if (f && f.tagName === "B" && /^\d+,\d+$/.test(f.textContent.trim()) && td.firstChild === f) {
          f.remove(); if (td.firstChild && td.firstChild.nodeType === 3) td.firstChild.nodeValue = td.firstChild.nodeValue.replace(/^\s*—\s*/, "");
        }
        // điểm thành phần « · Sức hút … M1 80% · M2 … » → bỏ (cảnh báo phạm vi so sánh nằm ở ghi chú ngay dưới bảng)
        const w = document.createTreeWalker(td, NodeFilter.SHOW_TEXT); let n, cut = null;
        while ((n = w.nextNode())) { const k = n.nodeValue.indexOf(" · Sức hút"); if (k >= 0) { n.nodeValue = n.nodeValue.slice(0, k); cut = n; break; } }
        if (cut) { let x = cut; while (x && x !== td) { while (x.nextSibling) x.nextSibling.remove(); x = x.parentNode; } }
      });
    });
    tb.dataset.clean = "1";
    b.querySelectorAll(".bizcav,details.bizfull").forEach(e => e.remove());
    const anchor = tb.closest(".tbl-wrap,.tw") || tb;
    anchor.insertAdjacentHTML("afterend", `<p class="small muted bizcav">${esc(T("biz_note"))}</p>` +
      `<details class="bizfull"><summary>${esc(T("biz_full"))}</summary><div class="tbl-wrap"></div><p class="small">${esc(T("biz_formula"))}</p><div class="bizrub"></div></details>`);
    b.querySelector("details.bizfull .tbl-wrap").appendChild(full);
    // bảng trọng số + cảnh báo tự chấm: sao từ mục «Bảng chấm điểm 5 tiêu chí» (cùng dữ liệu, không tính lại)
    const h = [...document.querySelectorAll("h3")].find(x => x.textContent.trim() === "Bảng chấm điểm 5 tiêu chí" && !x.closest("details.bizfull"));
    const box = b.querySelector("details.bizfull .bizrub");
    if (h && box) { let x = h.nextElementSibling; while (x && !/^H[23]$/.test(x.tagName)) { box.appendChild(x.cloneNode(true)); x = x.nextElementSibling; } }
  }
  /* C19 — quyết định A của TJ: nhãn phân loại hiển thị bằng tiếng Việt (nghĩa giữ nguyên; Từ điển giữ nhãn gốc).
     Chỉ thay nhãn đứng riêng: không đụng từ ghép, mã dẫn chiếu [MÃ : trang], mã giả định A1…, số. Danh sách phải khớp LABEL_VI của build_client_package.py (test). */
  const LABEL_VI = [["SYNTHETIC ASSUMPTION", "giả định tổng hợp"], ["VERIFIED_FACT", "theo văn bản gốc"], ["VERIFIED FACT", "theo văn bản gốc"],
    ["SOURCE_NOT_VERIFIED", "chưa đối chiếu nguồn"], ["SOURCE_CLAIM", "nguồn chưa đối chiếu toàn văn"], ["SOURCE CLAIM", "nguồn chưa đối chiếu toàn văn"],
    ["CONFLICTING_EVIDENCE", "nguồn mâu thuẫn"], ["CONFLICTING EVIDENCE", "nguồn mâu thuẫn"], ["MODEL_OUTPUT", "mô phỏng"], ["PROPOSAL", "đề xuất"],
    ["ASSUMPTION", "giả định"], ["HYPOTHESIS", "giả thuyết"], ["UNKNOWN", "chưa có dữ liệu"], ["CONDITIONAL", "có điều kiện"],
    ["NEED VALIDATION", "cần kiểm chứng"], ["ADOPT", "áp dụng"], ["ADAPT", "cải tiến"], ["AVOID", "tránh"]];
  const LABEL_RE = LABEL_VI.map(([en, vi]) => [new RegExp("(?<![\\p{L}\\p{M}\\p{N}_\\[])" + en + "(?![\\p{L}\\p{M}\\p{N}_]|\\s*:\\s*\\d)", "gu"), vi]);
  const vnText = s => {
    let t = s.split("DRAFT — RESEARCH USE ONLY — NOT APPROVED FOR AUTOMATED PILOT OR DEPLOYMENT DECISIONS").join("Bản nghiên cứu — chưa dùng cho quyết định thí điểm hay triển khai")
             .split("DRAFT — RESEARCH USE ONLY").join("Bản nghiên cứu");
    LABEL_RE.forEach(([re, vi]) => { t = t.replace(re, vi); });
    return t;
  };
  function vnLabels(root) {
    if (!root || root.nodeType !== 1 || root.closest("#p-glossary")) return;
    const w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT); const ns = []; while (w.nextNode()) ns.push(w.currentNode);
    ns.forEach(n => { if (n.parentElement && n.parentElement.closest("#p-glossary,script,style")) return; const t = vnText(n.nodeValue); if (t !== n.nodeValue) n.nodeValue = t; });
  }
  /* C19 — bảng rộng ở trang chính và ngăn tài liệu: trên điện thoại thành thẻ dọc có nhãn cột */
  function cardTables(root) {
    if (!root || root.nodeType !== 1) return;
    root.querySelectorAll(".rblock table, #rdrawer table").forEach(tb => {
      if (tb.dataset.cards || tb.closest(".robj") || tb.classList.contains("t1") || tb.querySelector("[rowspan],[colspan]")) return;
      const hs = [...tb.querySelectorAll("thead th")].map(th => th.textContent.trim()); if (hs.length < 3) return;
      tb.querySelectorAll("tbody tr").forEach(tr => [...tr.children].forEach((c, i) => { if (hs[i]) c.setAttribute("data-label", hs[i]); }));
      tb.classList.add("rcards"); tb.dataset.cards = "1";
    });
  }
  let pend = false;
  const touchUp = () => { pend = false; cleanBizTable(); vnLabels(document.body); cardTables(document.body); };
  new MutationObserver(() => { if (!pend) { pend = true; requestAnimationFrame(touchUp); } }).observe(document.body, {childList: true, subtree: true});

  /* ---------- khởi động ---------- */
  renderPilot(); renderAppx(); decorateExec(); Object.values(FOLD_PANELS).forEach(pid => openMain($(pid)));
  document.querySelectorAll(".rhead, #p-pilot").forEach(el => glossify(el));
  const h0 = location.hash.slice(1);
  if (HASH_ALIAS[h0]) state.tab = HASH_ALIAS[h0];
  shown = null; showTab();
  Object.values(FOLD_PANELS).forEach(post);
  setTimeout(() => navSnap(), 0);   // mục lịch sử đầu tiên mang {tab, y} của bản Báo cáo
  touchUp();
})();
