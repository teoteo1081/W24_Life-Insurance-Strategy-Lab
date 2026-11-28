"""Public Demo A (Báo cáo) / B (Strategy Lab) — DEC-27. Độc lập với Internal MVP.

Cách làm: mở bản NỘI BỘ đã dựng (outputs/interactive/*.html) trong Chromium, chạy chính renderer + engine của nó cho mọi
trạng thái được phép (bối cảnh × kịch bản × cơ cấu sản phẩm, kỳ thu nhập, mở từng mốc, vùng × cơ sở năng suất), chụp HTML
đã tính, rồi dựng trang demo CHỈ gồm HTML tính sẵn + web/demo/demo.js (chuyển trạng thái, tooltip, điều hướng).
Bản demo KHÔNG chứa: engine tính, tham số phương án, thư viện quy tắc, snapshot nghiên cứu, ca kiểm golden, Package A,
công cụ Phụ lục (Tự chỉnh, Chấm điểm, Mô hình 1 vùng, Cách tính, Bằng chứng, Từ điển đầy đủ), link kho PDF, link Zalo.
Build DỪNG nếu bất biến dữ liệu sai hoặc còn dấu vết bị cấm.

Dùng:  py -3 scripts/build_demo.py            (cần đã chạy build_html.py và build_html.py --report; cần playwright)
Đầu ra: outputs/demo/W24_Demo_A_Bao_Cao.html, outputs/demo/W24_Demo_B_Strategy_Lab.html, outputs/demo/demo_manifest.json
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))
import release_sanitize as RS  # noqa: E402

OUT = REPO / "outputs" / "demo"
CONCEPTS = {"A": ("W24_Bao_Cao.html", "W24_Demo_A_Bao_Cao.html", ["exec", "t1", "t2", "lens", "t3", "pilot"]),
            "B": ("W24_Strategy_Lab.html", "W24_Demo_B_Strategy_Lab.html", ["exec", "t1", "t2", "t3", "lens"])}
# Dấu vết bị cấm trong bản demo (engine, tham số, thư viện quy tắc, dữ liệu nghiên cứu, kho PDF, Zalo)
FORBIDDEN = [r'<button[^>]*data-tab="(?:tune|rubric|overview|package|money|method|evidence|learn|glossary|answer)"', r"k2Factor", r"planEnt", r"agentComp", r"renderTune", r"scoreAll", r"calc_\w+", r"\bTUNE\b", r"GOLDEN", r"W24_LOCAL_SNAPSHOT",
             r"DATA\.", r"adopt_matrix", r"Calculation_Verification", r"Source_Verification", r"Implementation_Status", r"Target_Role",
             r"workers\.dev", r"(?i)zalo", r"href=\"[^\"#][^\"]*\.pdf", r"<!--", r"(?i)supabase", r"Package A ·", r"k2_hard_floor_pct", r"agent_m_tier_rates"]

CAPTURE_JS = r"""(keep) => {
  const C = DATA.client, out = {drec: {}, xk: {}, xc: {}, dnow: {}, dmore: {}, t1row: {}, t1detail: {}, t3: {}, gl: {}, ctxScen: {}};
  const K = new Set(keep);
  /* Làm sạch MỌI mảnh chụp như khung trang: link ngoài (PDF/kho bằng chứng) → chữ; bỏ nút Package A và nút sang trang ngoài demo */
  /* brandTree: CÙNG bước chuẩn hóa tên hãng mà bản nội bộ chạy bất đồng bộ (MutationObserver) sau mỗi lần vẽ */
  const clean = h => { if (!h) return h; const t = document.createElement("template"); t.innerHTML = h; [...t.content.children].forEach(brandTree);
    t.content.querySelectorAll("[data-doc],[data-pdoc]").forEach(b => b.remove());
    t.content.querySelectorAll("[data-go]").forEach(b => { if (!K.has(b.dataset.go)) b.remove(); });
    t.content.querySelectorAll("a[href]").forEach(a => { if (a.getAttribute("href").startsWith("#")) return; const s = document.createElement("span"); s.className = a.className; s.innerHTML = a.innerHTML; a.replaceWith(s); });
    return t.innerHTML; };
  const html = s => { const e = document.querySelector(s); return e ? clean(e.outerHTML) : null; };
  const SC = ["CONS", "BASE", "HIGH"], MX = ["25", "30", "40"];
  C.contexts.forEach(c => { out.ctxScen[c.id] = c.default_scenario; });
  const check = {drec: {}, xk: {}};
  for (const c of C.contexts) for (const s of SC) for (const m of MX) {
    state.ctx = c.id; state.scen = s; state.mixRate = m; renderExec();
    const k = s + "|" + m, d = html("#p-exec .drec"), x = html("#p-exec .xk"), g = html("#p-exec .xc");
    (check.drec[c.id] = check.drec[c.id] || new Set()).add(d);
    (check.xk[k] = check.xk[k] || new Set()).add(x + g);
    out.drec[c.id] = d; out.xk[k] = x; out.xc[k] = g; out.dnow[c.id + "|" + k] = html("#p-exec .dnow");
  }
  out.invariant = {drec_by_ctx_only: Object.values(check.drec).every(v => v.size === 1), kpi_charts_by_scen_mix_only: Object.values(check.xk).every(v => v.size === 1)};
  for (const p of ["month", "quarter", "year"]) { state.exPeriod = p; renderExec(); out.dmore[p] = html("#p-exec details.dmore"); }
  for (const m of ["", "M1", "M2", "M3", "M4"]) {
    state.t1Open = m; renderT1();
    ["M1", "M2", "M3", "M4"].forEach(r => { (out.t1row[r] = out.t1row[r] || [null, null])[r === m ? 1 : 0] = html(`#p-t1 tr.msrow[data-mid="${r}"]`); });
    if (m) { const td = document.querySelector("#p-t1 td.mx"); out.t1detail[m] = td ? clean(td.closest("tr").outerHTML) : ""; }
  }
  const regs = [...document.querySelectorAll("#t3Reg button")].map(b => b.dataset.r);
  for (const r of regs) for (const b of ["regional_fyp", "national_fyp"]) { state.t3Region = r; state.t3Basis = b; renderT3(); out.t3[r + "|" + b] = clean(document.getElementById("p-t3").innerHTML); }
  Object.keys(GL_BY).forEach(t => { out.gl[t] = clean(`<div>${glCard(t)}</div>`).slice(5, -6); });
  out.counts = {contexts: C.contexts.length, scenarios: SC.length, mixes: MX.length, regions: regs.length, bases: 2};
  return out;
}"""

SKELETON_JS = r"""([concept, keep, defaults, notice, guide, tabs]) => {
  Object.assign(state, {ctx: defaults.ctx, scen: defaults.scen, mixRate: defaults.mix, exPeriod: "month", t1Open: defaults.t1, t3Region: "V1", t3Basis: "regional_fyp", execMoreOpen: false});
  renderExec(); renderT1(); renderT3();
  const K = new Set(keep.map(k => "p-" + k)), rm = s => document.querySelectorAll(s).forEach(e => e.remove());
  if (concept === "A") rm("aside.side");   // bản A điều hướng bằng header — xóa hẳn thanh bên nhiều tab, không chỉ ẩn bằng CSS
  rm("script"); rm("#gltip"); rm(".pdfpane"); rm("#planCtl"); rm("#hero"); rm("#glOpen"); rm("#rAppx"); rm("#rsub"); rm("#p-appx"); rm("#rContact");
  rm("#rdrawer"); rm("#sideResize"); rm("#pinBtn"); rm("#refToggle"); rm("#mGl"); rm("#pkgDoc"); rm("dialog#guide .gdh + *");
  document.querySelectorAll("section.panel").forEach(s => { if (!K.has(s.id)) s.remove(); });
  document.querySelectorAll(".rblock").forEach(b => { if (!b.querySelector("section.panel")) b.remove(); });
  document.querySelectorAll("section.panel").forEach(s => s.classList.toggle("on", concept === "A" || s.id === "p-exec"));
  document.querySelectorAll("[data-doc],[data-pdoc]").forEach(b => { const li = b.closest("li"); if (li && !li.dataset.demoNote) { li.dataset.demoNote = "1"; li.append(" (tài liệu chi tiết nằm trong bộ bàn giao cho khách hàng)"); } b.remove(); });
  document.querySelectorAll("[data-go]").forEach(b => { if (!K.has("p-" + b.dataset.go)) b.remove(); });
  document.querySelectorAll("a[href]").forEach(a => { const h = a.getAttribute("href"); if (h.startsWith("#")) return; const s = document.createElement("span"); s.className = a.className; s.innerHTML = a.innerHTML; a.replaceWith(s); });
  if (concept === "B") document.getElementById("tabs").innerHTML = tabs.map((t, i) => `<button type="button" data-tab="${t[0]}"${i ? "" : ' aria-current="page"'}><span class="stepn">${i ? i : "★"}</span>${t[1]}</button>`).join("");
  const g = document.querySelector("dialog#guide .gd"); if (g) g.insertAdjacentHTML("beforeend", `<div id="guideBody">${guide}</div>`);
  const w = document.querySelector(".main .wrap"); w.insertAdjacentHTML("afterbegin", `<div class="demo-note" role="note"><b>Bản demo</b> · ${notice}</div>`);
  const sn = document.getElementById("sideNote"); if (sn) sn.textContent = "Bản demo: mã [văn bản : trang] là trích dẫn nguồn; tài liệu gốc không kèm trong bản công khai.";
  document.title = document.title + " · Bản demo";
  document.body.classList.remove("present");
  brandTree(document.body);
  return "<!doctype html>\n" + document.documentElement.outerHTML;
}"""

DEMO_CSS = """<style>
.demo-note{margin:14px 0 6px;padding:10px 14px;border-radius:12px;border:1px dashed var(--accent);background:var(--accent-soft);color:var(--ink);font-size:14px}
</style>
"""


def build(concept: str, pw) -> dict:
    src, dst, keep = CONCEPTS[concept]
    content = json.loads((REPO / "web/content/vi.json").read_text(encoding="utf-8"))["text"]
    notice, guide = content["demo_notice"], "".join(f"<p>{content[k]}</p>" for k in ("demo_guide_1", "demo_guide_2", "demo_guide_3", "demo_guide_4"))
    b = pw.chromium.launch()
    pg = b.new_page(viewport={"width": 1440, "height": 900})
    errors = []
    pg.on("pageerror", lambda e: errors.append(str(e)))
    pg.goto((REPO / "outputs/interactive" / src).resolve().as_uri() + "#exec")
    pg.wait_for_timeout(1500)
    if errors:
        raise SystemExit(f"demo {concept}: lỗi JS ở bản nội bộ: {errors[:2]}")
    cap = pg.evaluate(CAPTURE_JS, keep)
    if not all(cap["invariant"].values()):
        raise SystemExit(f"demo {concept}: bất biến dữ liệu sai {cap['invariant']}")
    defaults = {"ctx": "NEW_CHANNEL", "scen": cap["ctxScen"]["NEW_CHANNEL"], "mix": "30", "period": "month",
                "t1": "" if concept == "A" else "M2", "reg": "V1", "basis": "regional_fyp"}
    tabs = pg.evaluate("k => TABS.filter(t => k.includes(t[0])).map(t => [t[0], t[1]])", keep)
    tabs.sort(key=lambda t: keep.index(t[0]))
    html = pg.evaluate(SKELETON_JS, [concept, keep, defaults, notice, guide, tabs])
    b.close()
    demo = {"concept": concept, "defaults": defaults, "ctxScen": cap["ctxScen"], "tabs": tabs,
            **{k: cap[k] for k in ("drec", "xk", "xc", "dnow", "dmore", "t1row", "t1detail", "t3", "gl")}}
    js = (REPO / "web/demo/demo.js").read_text(encoding="utf-8")
    payload = json.dumps(demo, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    html = html.replace("</head>", DEMO_CSS + "</head>", 1)
    i = html.rindex("</body>")
    html = html[:i] + "<script>window.DEMO = " + payload + ";</script>\n<script>\n" + js.replace("</", "<\\/") + "</script>\n" + html[i:]
    html = RS.sanitize_html(html)
    bad = [p for p in FORBIDDEN if re.search(p, html)] + RS.internal_traces(html)
    if bad:
        raise SystemExit(f"demo {concept}: còn dấu vết bị cấm {bad}")
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / dst).write_text(html, encoding="utf-8")
    states = {"exec": len(cap["dnow"]), "period": len(cap["dmore"]), "t1": 1 + len(cap["t1detail"]), "t3": len(cap["t3"])}
    print(f"wrote outputs/demo/{dst} ({len(html) // 1024} KB) · trạng thái tính sẵn {states} · tooltip {len(cap['gl'])}")
    return {"file": dst, "bytes": len(html), "sha256": hashlib.sha256(html.encode("utf-8")).hexdigest(), "states": states,
            "counts": cap["counts"], "source": f"outputs/interactive/{src}"}


def main() -> int:
    from playwright.sync_api import sync_playwright
    man = {"decision": "DEC-27", "note": "Public Demo — HTML tính sẵn, không có engine/thư viện quy tắc", "files": {}}
    with sync_playwright() as pw:
        for c in ("A", "B"):
            man["files"][c] = build(c, pw)
    (OUT / "demo_manifest.json").write_text(json.dumps(man, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
