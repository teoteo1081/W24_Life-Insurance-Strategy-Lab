/* W24 · Public Demo (DEC-27). KHÔNG có engine tính và KHÔNG có thư viện quy tắc:
   mọi số liệu là HTML đã tính sẵn từ bản nội bộ cho các kịch bản định sẵn (window.DEMO, sinh bởi scripts/build_demo.py).
   File này chỉ chuyển giữa các trạng thái đã tính sẵn và xử lý giao diện (điều hướng, tooltip, Sáng/Tối, trình bày). */
(function () {
  "use strict";
  const D = window.DEMO, $ = id => document.getElementById(id), qs = (s, r) => (r || document).querySelector(s), qsa = (s, r) => [...(r || document).querySelectorAll(s)];
  const st = Object.assign({}, D.defaults);
  const frag = html => { const t = document.createElement("template"); t.innerHTML = html.trim(); return t.content.firstElementChild; };
  const swap = (sel, html) => { const old = qs(sel); if (old && html) old.replaceWith(frag(html)); };

  /* ---------- Tổng quan: bối cảnh × kịch bản × cơ cấu sản phẩm ---------- */
  function applyExec(changed) {
    const k = st.scen + "|" + st.mix;
    swap("#p-exec .drec", D.drec[st.ctx]);
    swap("#p-exec .xk", D.xk[k]);
    swap("#p-exec .xc", D.xc[k]);
    swap("#p-exec .dnow", D.dnow[st.ctx + "|" + k]);
    qsa("#dCtx button").forEach(b => b.setAttribute("aria-pressed", b.dataset.ctx === st.ctx));
    qsa("#dScen button").forEach(b => b.setAttribute("aria-pressed", b.dataset.scen === st.scen));
    qsa("#dMix button").forEach(b => b.setAttribute("aria-pressed", b.dataset.mix === st.mix));
    if (changed) flash(changed);
  }
  function flash(key) {
    qsa("#p-exec .dep:not(.fixed)").forEach(d => {
      const t = d.textContent, hit = key === "ctx" ? (t.includes("bối cảnh") || st.scenAuto) : (t.includes("kịch bản") || t.includes("cơ cấu"));
      if (!hit) return; const c = d.closest(".card"); if (!c) return;
      c.classList.remove("dflash"); void c.offsetWidth; c.classList.add("dflash");
    });
  }
  function applyPeriod() {
    const open = (qs("#p-exec details.dmore") || {}).open;
    swap("#p-exec details.dmore", D.dmore[st.period]);
    const d = qs("#p-exec details.dmore"); if (d) d.open = !!open;
  }
  /* ---------- So sánh: mở chi tiết từng mốc ---------- */
  function applyT1() {
    qsa("#p-t1 td.mx").forEach(td => td.closest("tr").remove());
    ["M1", "M2", "M3", "M4"].forEach(m => swap(`#p-t1 tr.msrow[data-mid="${m}"]`, D.t1row[m][st.t1 === m ? 1 : 0]));
    if (!st.t1) return;
    let anchor = qs(`#p-t1 tr.msrow[data-mid="${st.t1}"]`);
    if (st.t1 === "M4" && anchor.nextElementSibling && !anchor.nextElementSibling.classList.contains("msrow")) anchor = anchor.nextElementSibling;
    const t = document.createElement("tbody"); t.innerHTML = D.t1detail[st.t1]; anchor.after(t.firstElementChild);
  }
  /* ---------- Đề xuất: vùng × cơ sở năng suất ---------- */
  function applyT3() { const p = $("p-t3"); if (p) p.innerHTML = D.t3[st.reg + "|" + st.basis]; }

  function resetAll() {
    Object.assign(st, D.defaults);
    applyExec(); applyPeriod(); applyT1(); applyT3();
    const d = qs("#p-exec details.dmore"); if (d) d.open = false;
  }
  document.addEventListener("click", ev => {
    const t = ev.target.closest && ev.target.closest("button,tr.msrow,a");
    if (!t) return;
    if (t.matches("#dCtx button")) { st.ctx = t.dataset.ctx; st.scen = D.ctxScen[st.ctx]; st.scenAuto = true; applyExec("ctx"); st.scenAuto = false; return; }
    if (t.matches("#dScen button")) { st.scen = t.dataset.scen; applyExec("scen"); return; }
    if (t.matches("#dMix button")) { st.mix = t.dataset.mix; applyExec("mix"); return; }
    if (t.matches("#xPer button")) { st.period = t.dataset.p; applyPeriod(); return; }
    if (t.matches("tr.msrow") && !ev.target.closest("a,abbr")) { st.t1 = st.t1 === t.dataset.mid ? "" : t.dataset.mid; applyT1(); return; }
    if (t.matches("#t3Reg button")) { st.reg = t.dataset.r; applyT3(); return; }
    if (t.matches("#t3Basis button")) { st.basis = t.dataset.b; applyT3(); return; }
    if (t.matches("#dReset, #resetAll")) { resetAll(); return; }
    if (t.matches("#dPresent, #presentBtn")) { setPresent(!document.body.classList.contains("present")); return; }
    if (t.matches("[data-go]")) { go(t.dataset.go); return; }
  });
  document.addEventListener("keydown", ev => {
    const tr = ev.target.closest && ev.target.closest("tr.msrow");
    if (tr && (ev.key === "Enter" || ev.key === " ")) { ev.preventDefault(); tr.click(); }
    if (ev.key === "Escape") { if (!GLT.hidden) glHide(); else if (document.body.classList.contains("present")) setPresent(false); closeMenus(); }
  });

  /* ---------- Chế độ trình bày ---------- */
  function setPresent(on) {
    document.body.classList.toggle("present", on);
    qsa("#dPresent, #presentBtn").forEach(b => { b.setAttribute("aria-pressed", on); b.textContent = on ? "Thoát trình bày" : (b.id === "dPresent" ? "Chế độ trình bày" : "Chế độ trình bày"); });
  }

  /* ---------- Tooltip thuật ngữ (nội dung từ từ điển công khai, tính sẵn) ---------- */
  const GLT = document.createElement("div"); GLT.id = "gltip"; GLT.setAttribute("role", "tooltip"); GLT.hidden = true; document.body.append(GLT);
  let pinned = null;
  const SEL = "abbr.gl,.glb";
  function glShow(el) {
    const t = el.dataset.term; GLT.innerHTML = (t && D.gl[t]) || ""; if (!GLT.innerHTML) GLT.textContent = el.dataset.tip || "";
    GLT.hidden = false;
    const r = el.getBoundingClientRect(), w = Math.min(380, innerWidth - 24), top = (qs(".rtop") || {offsetHeight: 0}).offsetHeight + 8;
    GLT.style.maxWidth = w + "px"; GLT.style.left = Math.max(12, Math.min(r.left, innerWidth - w - 12)) + "px";
    const h = GLT.offsetHeight, below = r.bottom + 8;
    GLT.style.top = (below + h > innerHeight - 8 ? Math.max(top, r.top - h - 8) : below) + "px";
  }
  function glHide() { GLT.hidden = true; pinned = null; }
  document.addEventListener("mouseover", ev => { const a = ev.target.closest && ev.target.closest(SEL); if (a && !pinned) glShow(a); });
  document.addEventListener("mouseout", ev => { const a = ev.target.closest && ev.target.closest(SEL); if (a && !pinned) GLT.hidden = true; });
  document.addEventListener("focusin", ev => { if (ev.target.matches && ev.target.matches(SEL)) glShow(ev.target); });
  document.addEventListener("focusout", ev => { if (ev.target.matches && ev.target.matches(SEL) && !pinned) GLT.hidden = true; });
  document.addEventListener("click", ev => {
    const a = ev.target.closest && ev.target.closest(SEL);
    if (a) { if (pinned === a) glHide(); else { pinned = a; glShow(a); } return; }
    if (pinned) glHide();
  });
  addEventListener("scroll", () => { if (!GLT.hidden) glHide(); }, {passive: true});

  /* ---------- Điều hướng ---------- */
  const A = D.concept === "A";
  function closeMenus() { const r = $("rtop"); if (r) r.classList.remove("open"); const s = qs(".side"); if (s) s.classList.remove("mopen"); }
  function go(id) {
    closeMenus();
    if (A) {
      const el = $("sec-" + id), first = qs(".rblock"), h = ($("rtop") || {offsetHeight: 0}).offsetHeight;
      if (!el) return;
      scrollTo({top: el === first ? 0 : el.getBoundingClientRect().top + scrollY - h - 8, behavior: "smooth"});
      mark(id);
    } else {
      qsa("section.panel").forEach(s => s.classList.toggle("on", s.id === "p-" + id));
      qsa("#tabs button[data-tab]").forEach(b => b.dataset.tab === id ? b.setAttribute("aria-current", "page") : b.removeAttribute("aria-current"));
      const cur = $("menuCur"); if (cur) cur.textContent = (D.tabs.find(t => t[0] === id) || ["", ""])[1];
      scrollTo(0, 0);
    }
    if (location.hash !== "#" + id) history.replaceState(null, "", "#" + id);
  }
  function mark(id) { qsa("#rnav a,#rmenu a").forEach(a => a.dataset.sec === id ? a.setAttribute("aria-current", "true") : a.removeAttribute("aria-current")); }
  document.addEventListener("click", ev => {
    const a = ev.target.closest && ev.target.closest("a[data-sec],#tabs button[data-tab]");
    if (!a) return; ev.preventDefault(); go(a.dataset.sec || a.dataset.tab);
  });
  if (A) {
    $("rMenuBtn").onclick = () => { const r = $("rtop"), o = !r.classList.contains("open"); r.classList.toggle("open", o); $("rMenuBtn").setAttribute("aria-expanded", o); };
    const spy = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) mark(e.target.dataset.sec); }), {rootMargin: "-40% 0px -55% 0px"});
    qsa(".rblock").forEach(b => spy.observe(b));
    /* Sáng / Tối (mặc định tối như W17), lưu lựa chọn */
    const root = document.documentElement, KEY = "w24_demo_theme"; let saved = null; try { saved = localStorage.getItem(KEY); } catch (e) {}
    root.dataset.theme = saved === "light" || saved === "dark" ? saved : "dark";
    $("rTheme").onclick = () => { root.dataset.theme = root.dataset.theme === "dark" ? "light" : "dark"; try { localStorage.setItem(KEY, root.dataset.theme); } catch (e) {} };
  } else {
    const mb = $("menuBtn"); if (mb) mb.onclick = () => { const s = qs(".side"), o = !s.classList.contains("mopen"); s.classList.toggle("mopen", o); mb.setAttribute("aria-expanded", o); };
  }
  /* Hướng dẫn */
  const g = $("guide"), gOpen = () => { if (g.showModal) g.showModal(); else g.setAttribute("open", ""); };
  qsa("#guideOpen,#mGuide,#rGuide").forEach(b => b.onclick = gOpen);
  const gc = $("guideClose"); if (gc) gc.onclick = () => g.close ? g.close() : g.removeAttribute("open");

  const h0 = location.hash.slice(1);
  if (h0 && D.tabs.some(t => t[0] === h0)) go(h0); else if (!A) go("exec");
})();
