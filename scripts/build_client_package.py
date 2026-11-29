"""Package A — gói trả bài Bước 1 cho chị Nhi (SRC-REQ-001). Báo cáo, KHÔNG phải simulator.

Mọi con số lấy trực tiếp từ engine (`model/compensation/*`) qua `scripts/build_phase2.org_cost` và các hàm engine;
không gõ tay số. `outputs/client/client_numbers.json` lưu các số tiêu đề để test đối chiếu (tests/test_client_package.py).

Kịch bản Conservative / Base là SYNTHETIC ASSUMPTION (không phải benchmark thị trường); High = mô hình 45 ĐL × 1,2 tỷ FYP/tháng.
Dùng:  py -3 scripts/build_client_package.py
"""
from __future__ import annotations

import json
import re
import unicodedata
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
for p in (REPO, REPO / "scripts"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import build_phase2 as P2  # noqa: E402


def anchor_brief() -> str:
    """Nguyên văn SRC-REQ-001 đọc thẳng từ ANCHOR_SPEC.md §1 (không gõ lại, không diễn giải)."""
    import re
    m = re.search(r'> \*\*"(Bước 1: [^"]+)"\*\*', (REPO / "ANCHOR_SPEC.md").read_text(encoding="utf-8"))
    if not m:
        raise ValueError("Không tìm thấy nguyên văn SRC-REQ-001 trong ANCHOR_SPEC.md")
    return m.group(1)


def content_vi() -> dict:
    """Lớp Editable Content (DEC-26): web/content/vi.json — nguồn duy nhất cho chữ ② Mục tiêu / ③ Cách làm (HTML + Package A)."""
    return json.loads((REPO / "web" / "content" / "vi.json").read_text(encoding="utf-8"))


def bind(text: str) -> str:
    """Thay {{bind:đường.dẫn}} bằng dữ liệu thật (không gõ tay số). Đường dẫn hỗ trợ ở Package A: pdfs.length."""
    import re
    ctx = {"pdfs.length": len(json.loads((REPO / "knowledge/sources/pdf-bookmarks.json").read_text(encoding="utf-8"))["files"]),
           "client.scenarios.length": len(SCENARIOS)}

    def rep(m):
        if m.group(1) not in ctx:
            raise KeyError(f"vi.json: binding không hỗ trợ trong Package A: {m.group(1)}")
        return str(ctx[m.group(1)])
    return re.sub(r"\{\{bind:([a-z_.]+)\}\}", rep, text)


from model.compensation import hybrid_scheme as H  # noqa: E402
from model.compensation.compensation_engine import (  # noqa: E402
    K2_NO_K2_YET, calc_aia_cvtv_12m, calc_chubb_ar_12m, calc_chubb_rd_12m, calc_manulife_agent_12m,
)

OUT = REPO / "outputs" / "client"
SNAP = REPO / "web" / "data" / "snapshot.json"
SCHEMES = ["AIA", "Chubb", "Manulife", "Hybrid"]
NAME = {"AIA": "AIA Alpha", "Chubb": "Chubb Life", "Manulife": "Manulife", "Hybrid": "Chính sách Đề xuất 2026"}
K2 = 85.0
FYC_RATE = 0.30

# ---- Kịch bản (SYNTHETIC ASSUMPTION — thay bằng dữ liệu DN đích khi có; KHÔNG phải benchmark) ----
SCENARIOS = {
    "HIGH": {"name": "High — văn phòng chuyên nghiệp năng suất cao (khu vực chuẩn)",
             "mix": [(n, f) for _, n, f in P2.PRODUCTIVITY_MIX]},
    "BASE": {"name": "Base — giả định tổng hợp", "mix": [(18, 0.0), (14, 7.0), (10, 17.0), (3, 45.0)]},
    "CONS": {"name": "Conservative — giả định tổng hợp", "mix": [(27, 0.0), (10, 5.0), (6, 12.0), (2, 35.0)]},
}
# ---- 4 bối cảnh: MỘT nguồn cho Package A và HTML (DR-03: giả thuyết làm việc = NEW_CHANNEL, chưa được chị Nhi xác nhận) ----
PILOT_CONDITIONS = ["Ngân sách thí điểm, hạn mức lỗ, ngưỡng dừng, thời gian chịu lỗ (một phê duyệt bằng văn bản) — chờ doanh nghiệp phê duyệt",
                    "Ý kiến Pháp chế sơ bộ (phân loại trợ cấp Full-time; Điều 51–52 TT 67/2023; NĐ 97/2026)",
                    "Chạy thử bảng lương đối soát với kết quả tính độc lập",
                    "Dữ liệu chính sách hiện hành (BAU) và dữ liệu nền của văn phòng đối chứng"]
CONTEXTS = [
    {"id": "NEW_CHANNEL", "name": "Kênh đại lý mới trong công ty hiện hữu", "short": "Kênh mới", "verdict": "Chưa đủ bằng chứng",
     "default_scenario": "CONS", "concept": "Growth First có kiểm soát",
     "recommendation": "Chưa chọn một chính sách cụ thể. Khởi đầu theo hướng Growth First có kiểm soát (thiết kế, chưa có số) và thu dữ liệu nền 6 tháng; đo FYP tăng thêm so với kênh ngân hàng (rủi ro ăn lẫn kênh).",
     "why": "Mô hình hiện có giả định đội ngũ năng suất cao (kịch bản High) mà một kênh mới chưa có; ở kịch bản Thận trọng, thu nhập người bán và lãnh đạo sụt mạnh ở mọi phương án."},
    {"id": "NEW_ENTRANT", "name": "Công ty bảo hiểm mới gia nhập", "short": "Công ty mới", "verdict": "Chưa đủ bằng chứng",
     "default_scenario": "CONS", "concept": "Growth First có kiểm soát",
     "recommendation": "Như kênh mới, thêm rủi ro chưa có thương hiệu, hệ thống và lãnh đạo; cần gói chuyển đổi cho quản lý tuyển từ hãng khác trước khi tuyển.",
     "why": "Không có dữ liệu nền; thu hút lãnh đạo là UNKNOWN; tân binh trên thị trường chủ yếu có ngân hàng đứng sau (HYPOTHESIS về kênh)."},
    {"id": "EXPANSION", "name": "Đang mở rộng kênh đại lý", "short": "Mở rộng", "verdict": "Ứng viên thí điểm",
     "default_scenario": "BASE", "concept": "Balanced Hybrid (Chính sách Đề xuất 2026, điều chỉnh)",
     "recommendation": "Chính sách Đề xuất 2026 với 3 điều chỉnh — trợ cấp giảm dần thay vì mất trọn, gói chuyển đổi cho quản lý, công bố trước cơ chế co quỹ khi trần 75% kích hoạt. Cần đủ điều kiện thí điểm.",
     "why": "Có lực lượng nền để ghép văn phòng đối chứng; Đề xuất co chi trả mạnh khi K2 xấu nhưng yếu ở động lực bán thêm."},
    {"id": "MATURE", "name": "Kênh đại lý trưởng thành", "short": "Trưởng thành", "verdict": "Ứng viên thí điểm",
     "default_scenario": "HIGH", "concept": "Balanced Hybrid hoặc Quality First",
     "recommendation": "Chính sách Đề xuất 2026 hoặc hướng Quality First, kèm bảng «ai được / ai mất» và bảo đảm chuyển đổi. Cần đủ điều kiện thí điểm.",
     "why": "Gần giả định mô hình nhất; rủi ro chính là sốc thu nhập khi chuyển đổi và vách đá K2 80%."},
]
FYC_RATES = ("25", "30", "40")   # cơ cấu sản phẩm: hoa hồng năm đầu % FYP (40% ≈ nghiêng bảo vệ thuần)
BENCH = {"min_wage_v1": 5.31, "min_wage_v1_label": "Lương tối thiểu Vùng I 2026 (NĐ 293/2025, SOURCE CLAIM)",
         "wage_earner": 10.1, "wage_earner_label": "Thu nhập BQ lao động làm công 9T/2026 (Cục Thống kê, VERIFIED FACT)"}
REFERENCE_CEILING = 15.0   # tr FYP/ĐL hoạt động/tháng — phép chia thô từ số IAV, SOURCE CLAIM derived ceiling, CONFLICTING; chỉ tham khảo


def vn(x, d=1):
    s = f"{x:,.{d}f}"
    return s.replace(",", "#").replace(".", ",").replace("#", ".")


def pct(x, d=1):
    return vn(x, d) + "%"


def mix_stats(mix):
    n = sum(a for a, _ in mix)
    active = sum(a for a, f in mix if f > 0)
    fyp = sum(a * f for a, f in mix)
    return {"agents": n, "active": active, "active_ratio": active / n * 100, "org_fyp_m": fyp,
            "fyp_per_active": fyp / active if active else 0.0}


def compute() -> dict:
    base = H.song_hanh_params()
    d = {"k2": K2, "scenarios": {}, "adverse": {}, "new_agent": {}, "sens": {}}
    for key, sc in SCENARIOS.items():
        st = mix_stats(sc["mix"])
        rows = {}
        for s in SCHEMES:
            r = P2.org_cost(s, K2, base, mix=sc["mix"])
            rows[s] = {"cost_pct": r["cost_pct"], "fixed_share": r["fixed_share"], "cash_share": r["cash_share"],
                       "art52_pct": r["art52_pct"], "cost_per_persisted_pct": r["cost_per_persisted_pct"],
                       "total_y": r["total"], "cash_y": r["cash"], "fixed_y": r["fixed"], "fyp_y": r["fyp_y"],
                       "pool_scale": r["pool_scale"], "cap_feasible": r["cap_feasible"],
                       "leader_y": r["parts"].get("lãnh đạo khu vực", 0.0),
                       "agent_income_m": {str(k): v for k, v in r["agent_income_m"].items()}}
        d["scenarios"][key] = {"name": sc["name"], "mix": sc["mix"], "stats": st, "schemes": rows}
    d["grid"] = {}
    for key, sc in SCENARIOS.items():
        d["grid"][key] = {}
        for rate in FYC_RATES:
            row = {}
            for s in SCHEMES:
                r = P2.org_cost(s, K2, base, mix=sc["mix"], fyc_rate=int(rate) / 100)
                row[s] = {"cost_pct": r["cost_pct"], "fixed_share": r["fixed_share"], "pool_scale": r["pool_scale"],
                          "cap_feasible": r["cap_feasible"], "leader_m": r["parts"].get("lãnh đạo khu vực", 0.0) / 12,
                          "agent_income_m": {str(k): v for k, v in r["agent_income_m"].items()}}
            d["grid"][key][rate] = row
    d["contexts"], d["pilot_conditions"], d["bench_ref"] = CONTEXTS, PILOT_CONDITIONS, BENCH
    # Joint adverse: Conservative + K2 70% + hoa hồng 40% (nghiêng bảo vệ thuần)
    for s in SCHEMES:
        r = P2.org_cost(s, 70.0, base, mix=SCENARIOS["CONS"]["mix"], fyc_rate=0.40)
        d["adverse"][s] = {"cost_pct": r["cost_pct"], "fixed_share": r["fixed_share"], "pool_scale": r["pool_scale"],
                           "cap_feasible": r["cap_feasible"]}
    # Độ nhạy trên High (đều 26,7tr): năng suất −50%, K2 65%, hoa hồng 25/40%
    for s in SCHEMES:
        d["sens"][s] = {"std": P2.org_cost(s, K2, base)["cost_pct"],
                        "prod_half": P2.org_cost(s, K2, base, prod=0.5)["cost_pct"],
                        "k2_65_per_persisted": P2.org_cost(s, 65.0, base)["cost_per_persisted_pct"],
                        "fyc25": P2.org_cost(s, K2, base, fyc_rate=0.25)["cost_pct"],
                        "fyc40": P2.org_cost(s, K2, base, fyc_rate=0.40)["cost_pct"]}
    # Đại lý MỚI (tháng làm việc đầu tiên = tháng 1), 12 tháng: earned vs tiền trả trong năm (không gồm khoản sang năm sau)
    for fyp in (10.0, 20.0):
        fyc = fyp * FYC_RATE
        a = calc_aia_cvtv_12m([fyc] * 12, [0.0] * 12, fy_pct=65.0, is_new_sa=True)   # chưa có FY -> hệ số 100% [AIAVAD 2604-069 : 3]
        c = calc_chubb_ar_12m([fyc] * 12, [0.0] * 12, [True] * 12, k2_pct=None, tenure_months_start=1)
        m = calc_manulife_agent_12m([fyc] * 12, [fyp] * 12, [1] * 12, k2=K2_NO_K2_YET, tenure_months_start=1)
        hf = H.hybrid_agent_12m(fyp, H.FT_MIN_CC_MONTH, None, "V1", "FULL_TIME", base, is_new_agent=True)
        hp = H.hybrid_agent_12m(fyp, H.FT_MIN_CC_MONTH, None, "V1", "PART_TIME", base, is_new_agent=True)
        d["new_agent"][str(int(fyp))] = {
            "AIA": {"earned": a["total_earned"], "cash_y1": a["cash_paid_y1"]},
            "Chubb": {"earned": c["total_earned"], "cash_y1": c["cash_paid_y1"]},
            "Manulife": {"earned": m["total_earned"], "cash_y1": m["cash_paid_y1"]},
            "Hybrid_FT": {"earned": hf["total_earned"], "cash_y1": hf["cash_paid_y1"]},
            "Hybrid_PT": {"earned": hp["total_earned"], "cash_y1": hp["cash_paid_y1"]},
        }
    # Mức co sâu nhất của quỹ biến đổi khi trần 75% kích hoạt (hoa hồng 40%, lưới quét 02)
    sens40 = next(r for r in P2.compute()["fyc_sensitivity"] if r["scheme"] == "Hybrid" and abs(r["rate"] - 0.40) < 1e-9)
    d["pool_scale_worst_fyc40"] = sens40["pool_scale_worst"]
    # Thu nhập 4 tầng (bình quân tháng, cùng nguồn trang web) — snapshot
    snap = json.loads(SNAP.read_text(encoding="utf-8"))
    import build_exec_summary as ES
    d["tiers"] = [{k: r[k] for k in ("milestone_id", "tier", "scheme", "title", "month")} for r in ES.build(snap["tables"])["agent"]]
    T = snap["tables"]
    d["hy_drop_k2_85_65"] = next(r["value"] for r in T["roi_analysis"] if r["scheme"] == "Hybrid" and r["metric"] == "payout_drop_k2_85_to_65")
    d["hy_ft_cliff"] = next(x["metric_value"] for x in T["behavior_traps"] if x["scheme"] == "Hybrid" and x["trap"] == "Vách đá K2 của đại lý Full-time")
    tl = json.loads((REPO / "web/data/two_lens.json").read_text(encoding="utf-8"))
    inc = {s: {r["group"]: r["month"] for r in tl["schemes"][s]["income"]} for s in SCHEMES}
    d["group_month"] = {g: [inc[s][g] for s in SCHEMES] for g in ("Thấp", "Nòng cốt")}
    d["payout_drop"] = {s: next(r["value"] for r in T["roi_analysis"] if r["scheme"] == s and r["metric"] == "payout_drop_k2_85_to_65") for s in SCHEMES}
    return d


# ---------------------------------------------------------------- render ----------------------------------------------------------------
COVER = ("> **Bộ tài liệu phân tích Bước 1.** 9 văn bản nguồn là tài liệu công khai (theo xác nhận của chủ dự án); gói này không kèm PDF nguồn, "
         "chỉ dẫn chiếu `[Mã văn bản : trang]` — quyền tái phân phối toàn văn chưa được xác nhận đầy đủ. Số liệu là mô phỏng hoặc đề xuất, **chưa kiểm chứng trên thị trường**. ROI thực tế = `UNKNOWN`.")


def tier_table(d):
    T = {}
    for r in d["tiers"]:
        T.setdefault(r["milestone_id"], {})[r["scheme"]] = r
    names = {"M1": "L1 · Đại lý (cá nhân, 30tr FYP/tháng)", "M2": "L2 · Trưởng nhóm (5 ĐL, phí quản lý thuần)",
             "M3": "L3 · Trưởng ban (15 ĐL, phí quản lý thuần)", "M4": "L4 · Lãnh đạo khu vực (45 ĐL, phí quản lý thuần)"}
    lower = {("M2", "Chubb"), ("M3", "Chubb"), ("M4", "Chubb"), ("M2", "Manulife"), ("M3", "Manulife")}
    L = ["| Tầng | " + " | ".join(NAME[s] for s in SCHEMES) + " |", "|---|" + "---:|" * len(SCHEMES)]
    for mid in ("M1", "M2", "M3", "M4"):
        cells = []
        for s in SCHEMES:
            r = T.get(mid, {}).get(s)
            if not r:
                cells.append("—")
                continue
            cells.append(("~ " if (mid, s) in lower else "") + vn(r["month"]) + (" *(PROPOSAL)*" if s == "Hybrid" else ""))
        L.append(f"| {names[mid]} | " + " | ".join(cells) + " |")
    return L


def doc_exec(d):
    H_, B_, C_ = (d["scenarios"][k]["schemes"] for k in ("HIGH", "BASE", "CONS"))
    hs, bs, cs = (d["scenarios"][k]["stats"] for k in ("HIGH", "BASE", "CONS"))
    na = d["new_agent"]
    CV = content_vi()
    L = ["# Tóm tắt điều hành: Chính sách thu nhập đại lý BHNT tại Việt Nam (Bước 1)", "", COVER, "",
         f"**① Nguyên văn đề bài** *(yêu cầu của khách hàng — trích nguyên văn, không chỉnh sửa)*: “{anchor_brief()}”", "",
         f"**② Mục tiêu kinh doanh** *({CV['text']['layer2_sub']})*:", "",
         *[f"{i}. {bind(x)}" for i, x in enumerate(CV["lists"]["objectives"], 1)], "",
         f"**③ Cách chúng tôi làm** *({CV['text']['layer3_sub']})*:", "",
         *[f"{i}. {bind(x)}" for i, x in enumerate(CV["lists"]["approach"], 1)], "",
         "**Trả lời ngắn:** ba hãng (AIA Alpha, Chubb Life, Manulife) dùng ba cách trả khác nhau, mỗi cách có điểm mạnh và rủi ro riêng. "
         "**Chưa có cơ sở để nói chính sách nào tốt nhất:** phạm vi khoản được tính giữa các hãng chưa tương đương, và chưa có dữ liệu thị trường "
         "hay dữ liệu doanh nghiệp đích để đo kết quả thật. Nhóm tư vấn đề xuất một **chiến lược theo bối cảnh doanh nghiệp**, trong đó "
         "*Chính sách Đề xuất 2026* (Balanced Hybrid) là **ứng viên thí điểm có điều kiện** cho doanh nghiệp đang mở rộng hoặc đã có kênh đại lý.", "",
         "## 1. Chính sách thu nhập giữa các công ty khác nhau thế nào?", "",
         "| | AIA Alpha | Chubb Life | Manulife |", "|---|---|---|---|",
         "| Cách trả chính | Thưởng quý/năm theo FYC, nhân hệ số FY; lãnh đạo PAF+ có phí cơ bản theo cấp, % đạt, chuyên cần [AIAVAD 2604-069 : 3-7], [AIAVAD 2601-035 : 2-5] | Thưởng tháng theo FYC 3 tháng, trả sớm, tỷ lệ cao; RD có phí tăng trưởng quý [CHH0DCEB260007V : 4-6], [CHH0DCEB260003V : 5-10] | Thưởng tháng/quý vừa phải; lãnh đạo phí cơ bản × % đạt chỉ tiêu (sàn 30%, trần 150%), phần dài hạn trả chậm 3 năm [0046M01_2026 : 4-7], [0048M01_2026 : 1-5] |",
         "| Chất lượng | Hệ số FY: 2026 dưới 65% giảm dần; 2027 dưới 70% về 0 [AIAVAD 2604-069 : 3] | Tỷ lệ điều chỉnh theo K2: dưới 50% vẫn nhận 25% [CHH0DCEB260007V : 4] | TLDTHD năm 2 từ 04/2026: dưới 50% hệ số = TLDTHD ÷ 2 [0046M01_2026 : 1] |",
         "| Thời điểm trả | Thưởng quý/năm trả kỳ 1 của quý/năm sau [AIAVAD 2604-069 : 12] | Thưởng tháng/quý tạm ứng trong kỳ; phí quý quản lý trả tháng 1/4/7/10 [CHH0DCEB260008V : 7] | M-Star năm và phần dài hạn trả năm sau [0046M01_2026 : 7-8] |", "",
         "Thu nhập bình quân tháng theo 4 tầng (mô hình chuẩn hóa, K2 85%, triệu đồng; L2–L4 không gồm tự bán):", ""]
    L += tier_table(d)
    L += ["", "*«~» = mô phỏng khi đủ điều kiện, không bảo đảm; L4 Chubb: RYC giả định, cả vùng là nhánh RD; trừ khoản thăng cấp/phát triển quản lý (CHB-46, CHB-61/62, A.IV). "
          "**Không xếp hạng**.*", "",
          "## 2. Cơ chế nào thúc đẩy doanh số?", "",
          "- **Thưởng lũy tiến theo FYC 3 tháng trả hằng tháng** (Chubb) tạo động lực bán ngay, nhưng trả trước khi biết hợp đồng có duy trì hay không, nên tổng chi phụ thuộc K2 giả định (độ nhạy chi phí mô phỏng; chất lượng thật chưa đo).",
          "- **Bậc thưởng quý/năm có ngưỡng** (AIA, Manulife) khuyến khích bán đều, nhưng tạo vách đá ở ngưỡng.",
          "- **Hỗ trợ khởi nghiệp có điều kiện cho đại lý mới** (AIA 72H/3M; Chubb thưởng đại lý mới M3/M6/M12) giúp kích hoạt; hiệu quả thật chưa đo được.",
          "- Trong mô phỏng, động lực bán thêm của Đề xuất 2026 thấp hơn 3 hãng đã mô hình hóa: bán gấp 1,5 lần thì thu nhập tăng ít hơn. "
          "**Tác động doanh số thật = UNKNOWN**, cần thí điểm có đối chứng.", "",
          "## 3. Cơ chế nào hỗ trợ chất lượng kinh doanh?", "",
          "- Thưởng nhân hệ số duy trì hợp đồng (cả 3 hãng), thu hồi khi hợp đồng hủy (cả 3 hãng), trả chậm gắn K2 cho quản lý/lãnh đạo (AIA CQL, Manulife PSM+).",
          "- Độ nhạy chi phí theo K2 (mô phỏng; cho thấy tiền gắn với K2, **không** chứng minh chất lượng tốt hơn): chi trả giảm khi K2 85%→65% — " + " · ".join(f"{NAME[s]} −{vn(d['payout_drop'][s])}%" for s in SCHEMES)
          + f". Đề xuất 2026 có **vách đá**: đại lý Full-time mất trọn trợ cấp khi K2 80%→79% (−{vn(d['hy_ft_cliff'])}% thu nhập).",
          "- Kiểm soát càng chặt **không mặc nhiên** tốt hơn: sàn cứng có thể làm đại lý né khách rủi ro hoặc bỏ nghề. Đây là câu hỏi thí điểm.", "",
          "## 4. Chi phí và hiệu quả đầu tư được đánh giá thế nào?", "",
          "- **Tổng chi trả kênh đại lý / FYP** (hoa hồng + thưởng + phí quản lý, năm đầu, K2 85%), khu vực 45 đại lý × 1,2 tỷ FYP/tháng: "
          "mọi đại lý bán đều 26,7tr — " + " · ".join(f"{NAME[s]} {pct(d['sens'][s]['std'])}" for s in SCHEMES)
          + "; cùng tổng FYP nhưng chia 4 nhóm năng suất (High) — " + " · ".join(f"{NAME[s]} {pct(H_[s]['cost_pct'])}" for s in SCHEMES) + ".",
          f"- Ở kịch bản Base ({vn(bs['org_fyp_m'], 0)}tr FYP/tháng, {pct(bs['active_ratio'], 0)} đại lý hoạt động) và Conservative "
          f"({vn(cs['org_fyp_m'], 0)}tr, {pct(cs['active_ratio'], 0)}): " + " · ".join(
              f"{NAME[s]} {pct(B_[s]['cost_pct'])} / {pct(C_[s]['cost_pct'])}" for s in SCHEMES)
          + ". Hai kịch bản này là **giả định tổng hợp**, không phải số thị trường. Tỷ lệ chi phí thấp hơn ở kịch bản yếu "
          "**không phải hiệu quả** mà là thu nhập người bán và lãnh đạo sụt (thưởng bậc thấp, phí cơ bản chạm sàn).",
          "- Chubb lãnh đạo, tổng chi: phạm vi này chưa xác lập (`07` mục 0).",
          "- Đây là **chi phí mô phỏng, không phải ROI.** Chi phí phân phối đầy đủ (văn phòng, đào tạo, marketing, công nghệ) = `UNKNOWN`. "
          "ROI thật cần giá trị hợp đồng mới (VNB) theo sản phẩm và so với chính sách hiện hành của doanh nghiệp (BAU), cùng nhóm đại lý, cùng kỳ.", "",
          "## 5. Chính sách nào có tiềm năng phù hợp Việt Nam, trong điều kiện nào?", "",
          "| Bối cảnh | Khuyến nghị (có điều kiện) |", "|---|---|",
          *[f"| {c['name']}{' *(giả thuyết làm việc)*' if c['id'] == 'NEW_CHANNEL' else ''} | **{c['verdict']}.** {c['recommendation']} |" for c in CONTEXTS], "",
          "Không chính sách nào **đã được chứng minh** phù hợp thị trường Việt Nam.", "",
          "## 6. Cần dữ liệu gì để xác nhận ROI thật?", "",
          "VNB/biên lợi nhuận theo sản phẩm (Actuarial) · chi phí phân phối ngoài thu nhập đại lý (Finance) · năng suất, tỷ lệ hoạt động, case size thật theo văn phòng/vùng · "
          "persistency P13/P25 theo phí và theo hợp đồng · chi phí tuyển và đào tạo một đại lý · dữ liệu bảng lương thực trả (tháng thấp nhất, tháng 1–6 của đại lý mới) · "
          "chính sách hiện hành (BAU) của doanh nghiệp đích.", "",
          "## 7. Đề xuất thí điểm và tiêu chí thành công", "",
          "Thí điểm 6–12 tháng ở cấp **văn phòng** (2–4 văn phòng mỗi nhánh, ghép cặp với văn phòng đối chứng giữ chính sách hiện hành), đọc sớm sau 1 quý, kết luận persistency ở tháng 13–15. "
          "**Điều kiện vào thí điểm:** ngân sách và hạn mức lỗ được duyệt, ngưỡng dừng, ý kiến Pháp chế sơ bộ, chạy thử bảng lương, dữ liệu đối chứng. "
          "**Thành công** khi doanh số và persistency không thấp hơn đối chứng, bảo vệ khách hàng không xấu đi, và giá trị kinh tế tăng thêm so với BAU dương ở kịch bản Base "
          "(Conservative không âm hoặc trong hạn mức lỗ đã duyệt). Chi tiết: `06_Pilot_Proposal.md`.", "",
          "**Giới hạn chính:** xem `07_Limitations_and_Required_Data.md`."]
    return L


def doc_competitor(d):
    L = ["# 02 — So sánh chính sách thu nhập giữa các công ty", "", COVER, "",
         "Cùng hệ quy chiếu: K2 85%, đại lý thâm niên 13 tháng, hoa hồng năm đầu 30% FYP (`ASSUMPTION`: trong bộ 9 văn bản chỉ Chubb có biểu hoa hồng theo sản phẩm [CHH0DCEB260007V : 13-19]; AIA và Manulife dẫn sang văn bản khác; 30% là mức chuẩn hóa chung, không đại diện danh mục của hãng nào), "
         "khu vực 45 đại lý. Thu nhập tính trên **tiền được hưởng (earned)**; tiền thực trả trong năm thấp hơn ở các khoản trả năm sau.", "",
         "## 1. Thu nhập 4 tầng (triệu đồng/tháng, bình quân)", ""]
    L += tier_table(d)
    L += ["", "*«~» = phần đã mô phỏng khi giả định đủ điều kiện hưởng (chưa gồm khoản thăng cấp/phát triển quản lý); L4 Chubb gồm phí trên phí tái tục (RYC) theo giả định và phụ thuộc phạm vi nhánh của RD chưa xác lập (tài liệu 07, mục 0). Không phải mức bảo đảm. Không xếp hạng.*", "",
          "## 2. Góc nhìn người bán", "",
          "| Câu hỏi | AIA Alpha | Chubb Life | Manulife |", "|---|---|---|---|",
          "| Điều kiện đạt thưởng | FYC quý ≥16tr mới có thưởng quý; hệ số FY [AIAVAD 2604-069 : 3-6] | FYC 3 tháng ≥5tr; mỗi tháng tính lại [CHH0DCEB260007V : 4] | FYC 3 tháng ≥5tr (≤6 tháng đầu) / ≥10tr; mỗi tháng ≥1 HĐ thực cấp [0046M01_2026 : 4] |",
          "| Dòng tiền | Thưởng quý/năm trả sau kỳ → tiền đến chậm hơn thưởng tháng [AIAVAD 2604-069 : 12] | Trả sớm nhất (tháng) [CHH0DCEB260007V : 4-6] | Thưởng tháng; M-Star năm, thưởng dài hạn trả năm sau [0046M01_2026 : 7-8] |",
          "| Lộ trình | SA → UM/SUM/DM/SDM → PAF+ [AIAVAD 2604-069 : 2], [AIAVAD 2601-034 : 2, 8-11], [AIAVAD 2601-035 : 2-12] | AR → AL (UM/SM/DM) → RD [CHH0DCEB260007V : 7-8], [CHH0DCEB260008V : 4-10], [CHH0DCEB260003V : 1-15] | Đại Lý → UM+ → PSM+ / HKD [0046M01_2026 : 1-11], [0047M01_2026 : 1-8], [0048M01_2026 : 1, 5-6] |",
          "| Rủi ro mất tiền | 2027: FY dưới 70% về 0 [AIAVAD 2604-069 : 3]; thu hồi khi HĐ hủy trong 6 tháng [AIAVAD 2604-069 : 13] | Thu hồi thưởng khi HĐ trong kỳ bị hủy [CHH0DCEB260007V : 5-6] | Thu hồi 100% hoa hồng khi HĐ mất hiệu lực/bị hủy mà chưa đóng phí kỳ tháng thứ 6, kỳ quý thứ 2 hoặc kỳ nửa năm thứ 2 (theo kỳ đóng phí) [0046M01_2026 : 10] |", "",
          "## 3. Góc nhìn doanh nghiệp (khu vực 45 đại lý, 1,2 tỷ FYP/tháng, K2 85%)", "",
          "*Chubb: kịch bản coi cả khu vực là nhánh trực tiếp của Giám đốc vùng (RD) và RD đủ điều kiện hưởng; nhánh thật và cổng duy trì = `UNKNOWN` (`07` mục 0). *Tỷ trọng định mức có điều kiện* = các khoản trả theo biểu tiền khi đạt KPI (phí cơ bản, trợ cấp…) ÷ tổng chi mô phỏng cùng kịch bản.*", "",
          "| Chỉ số | " + " | ".join(NAME[s] for s in SCHEMES) + " |", "|---|" + "---:|" * len(SCHEMES)]
    H_ = d["scenarios"]["HIGH"]["schemes"]; S_ = d["sens"]
    L += ["| Tổng chi / FYP — 4 nhóm năng suất (kịch bản High) | " + " | ".join(pct(H_[s]["cost_pct"]) for s in SCHEMES) + " |",
          "| Tổng chi / FYP — mọi đại lý bán đều 26,7tr | " + " | ".join(pct(S_[s]["std"]) for s in SCHEMES) + " |",
          "| Khi năng suất −50% (bán đều) | " + " | ".join(pct(S_[s]["prod_half"]) for s in SCHEMES) + " |",
          "| Chi phí / phí còn duy trì khi K2 65% | " + " | ".join(pct(S_[s]["k2_65_per_persisted"]) for s in SCHEMES) + " |",
          "| Hoa hồng 40% (nghiêng bảo vệ thuần) | " + " | ".join(pct(S_[s]["fyc40"]) for s in SCHEMES) + " |",
          "| Tỷ trọng định mức có điều kiện | " + " | ".join(pct(H_[s]["fixed_share"]) for s in SCHEMES) + " |",
          "| Rổ Điều 52 (thưởng+hỗ trợ ĐL / FYP, mô phỏng, `CONDITIONAL`) | " + " | ".join(pct(H_[s]["art52_pct"]) for s in SCHEMES) + " |", "",
          "Đọc: chi phí thấp chưa chắc tốt (có thể đi kèm doanh số thấp hoặc đóng góp âm); chi phí cao chưa chắc xấu. Chỉ so được khi có VNB và BAU.", "",
          "## 4. ADOPT / ADAPT / AVOID / NEED VALIDATION (theo cơ chế, không theo hãng)", "",
          "| Cơ chế | Nguồn | Quyết định | Lý do | Bằng chứng còn thiếu |", "|---|---|---|---|---|",
          "| Thưởng nhân hệ số duy trì hợp đồng, có bậc đệm thay vì vách đá | [AIAVAD 2604-069 : 3], [CHH0DCEB260007V : 4], [0046M01_2026 : 1] | ADAPT | Gắn tiền với chất lượng; tránh cả đáy mềm 25% và vách đá về 0 | Phân phối K2 thật quanh ngưỡng |",
          "| Thu hồi thưởng/hoa hồng khi hợp đồng hủy | [AIAVAD 2604-069 : 13], [CHH0DCEB260007V : 5-6], [0046M01_2026 : 9-10] | ADOPT | Chặn trả tiền cho hợp đồng không đứng vững; cả 3 hãng đều có | Tỷ lệ thu hồi thực tế |",
          "| Trả chậm nhiều năm gắn K2 cho quản lý/lãnh đạo | [AIAVAD 2601-034 : 3-6], [0048M01_2026 : 4-5] | ADAPT | Giữ người và giảm áp lực tiền mặt; nhưng làm thiếu tiền mặt cho người nhận | Phản ứng của quản lý; giá trị hiện tại |",
          "| Phí cơ bản lãnh đạo × % đạt chỉ tiêu, có sàn/trần | [0048M01_2026 : 1] | ADOPT | Phần cố định co theo kết quả | — |",
          "| Phí cơ bản lãnh đạo cao theo cấp (có điều kiện % đạt và chuyên cần) | [AIAVAD 2601-035 : 3-4] | AVOID cho công ty mới / NEED VALIDATION | Định phí lớn khi năng suất thấp | Ngân sách và runway của DN đích |",
          "| Cổng gián tiếp: nhóm trực tiếp phải đạt FYC tối thiểu | [CHH0DCEB260008V : 7-8] | ADOPT | Quản lý phải dẫn dắt đội trực tiếp | — |",
          "| Thưởng tăng trưởng quý của RD: so với quý liền trước khi thâm niên ≤ 12 tháng, so với cùng quý năm trước khi > 12 tháng | [CHH0DCEB260003V : 8-9, 13] | ADAPT | Kỳ so ngắn dễ dồn/nén số giữa các quý (`HYPOTHESIS`); kỳ so cùng quý năm trước giảm mùa vụ | Kiểm theo mùa vụ trong thí điểm |",
          "| Thưởng tháng tỷ lệ cao trả ngay | [CHH0DCEB260007V : 4-6] | NEED VALIDATION | Động lực mạnh nhưng trả trước khi biết hợp đồng có duy trì; tổng chi phụ thuộc K2 giả định (chất lượng thật chưa đo) | Uplift doanh số thật so với chi phí |",
          "| Hỗ trợ khởi nghiệp đại lý mới có điều kiện | [AIAVAD 2604-069 : 4-5], [CHH0DCEB260007V : 6-7] | NEED VALIDATION | Cần cho công ty mới; rủi ro hợp đồng «người thân» | Tỷ lệ kích hoạt, hủy sau freelook |",
          "| Top-up tính vào FYP chỉ tiêu (6% phí đóng thêm) | [0048M01_2026 : 6] | AVOID | Đẩy chỉ tiêu bằng phí đóng thêm | Đối chiếu TT 96/2026 (`CONDITIONAL`) |",
          "| Gói toàn thời gian AIA Exchange/Pro | không có trong 9 văn bản | NEED VALIDATION | Ảnh hưởng lớn đến tuyển dụng toàn thời gian | Văn bản gốc |"]
    return L


def doc_feasibility(d):
    sc = d["scenarios"]; na = d["new_agent"]
    L = ["# 03 — Tính khả thi tại thị trường Việt Nam", "", COVER, "",
         "Nguồn thị trường: Market Discovery Report (2026-11-28) — số IAV/MOF/NSO đều gắn nhãn nguồn. "
         f"Mốc tham khảo «~{vn(REFERENCE_CEILING, 0)}tr FYP/đại lý hoạt động/tháng» (IAV 9T/2026) là **phép chia thô** từ số IAV (phí khai thác mới qua kênh đại lý 9T/2026 ÷ «hơn 60.000 đại lý đang hoạt động» tại cuối 6T/2026, không định nghĩa; nguồn: IAV https://iav.vn/tin-hoat-dong-khoi-nhan-tho/345374-345374-tong-quan-thi-truong-bao-hiem-nhan-tho-9-thang-dau-nam và https://thoibaotaichinhvietnam.vn/kho-khan-trong-tuyen-dung-dai-ly-thach-thuc-da-phuc-hoi-cua-thi-truong-bao-hiem-nhan-tho-202266.html; hai kỳ khác nhau), "
         "`SOURCE CLAIM` + `CONFLICTING EVIDENCE` — **không phải benchmark**. Tỷ lệ hoạt động thị trường = `UNKNOWN`.", "",
         "## 1. Ba kịch bản (`SYNTHETIC ASSUMPTION`, 45 đại lý)", "",
         "| Kịch bản | FYP khu vực/tháng | Đại lý hoạt động | FYP / ĐL hoạt động | Phân bổ (số ĐL × FYP tr/tháng) |", "|---|---:|---:|---:|---|"]
    for k in ("CONS", "BASE", "HIGH"):
        st = sc[k]["stats"]
        L.append(f"| {sc[k]['name']} | {vn(st['org_fyp_m'], 0)}tr | {st['active']}/{st['agents']} ({pct(st['active_ratio'], 0)}) | {vn(st['fyp_per_active'])}tr | "
                 + " · ".join(f"{n}×{vn(f, 0)}" for n, f in sc[k]["mix"]) + " |")
    L += ["", "Quy tắc: thay bằng dữ liệu doanh nghiệp đích khi có; kết luận chỉ «bền» khi giữ được ở cả 3 kịch bản. Công ty mới / kênh mới mặc định Conservative.", "",
          "## 2. Đánh giá theo chiều", "",
          "| Chiều | Đánh giá | Mức bằng chứng |", "|---|---|---|"]
    hy = {k: sc[k]["schemes"]["Hybrid"] for k in sc}
    lo, co = d["group_month"]["Thấp"], d["group_month"]["Nòng cốt"]
    L += [f"| Thu hút đại lý | Đại lý «Thấp» (10tr FYP) nhận {vn(min(lo))}–{vn(max(lo))}tr/tháng ở 4 phương án (earned/12, năm đầu) — dưới lương tối thiểu Vùng I 5,31tr (NĐ 293/2025, `SOURCE CLAIM`); «Nòng cốt» (20tr) {vn(min(co))}–{vn(max(co))}tr, dưới thu nhập bình quân lao động làm công 10,1tr (Cục Thống kê 9T/2026, `VERIFIED FACT`). Thu nhập quan sát được = `UNKNOWN` | Mô hình so với số chính thức |",
          "| Thu nhập & dòng tiền đại lý mới | Xem bảng §3. 3 và 6 tháng đầu = `UNKNOWN` (cần lịch bảng lương thật) | Mô hình; thiếu khoản (Manulife B.I/B.II, Chubb thưởng ĐL mới cần số HĐ) |",
          "| Thu hút quản lý | Đề xuất không có gói chuyển đổi (mất phần trả chậm ở hãng cũ); thu nhập lãnh đạo đối thủ chỉ gồm phần đã mô phỏng khi đủ điều kiện | `UNKNOWN` |",
          "| Tuyển dụng & kích hoạt | Thị trường tuyển mới giảm >20% (IAV 6T/2026); đỗ chứng chỉ ~58% (2024) — `SOURCE CLAIM` | Thứ cấp |",
          "| Năng suất | Mô hình hiện hành cao hơn phép chia thô kênh đại lý toàn thị trường (phần phí khai thác mới qua đại lý ÷ số đại lý, khác cohort và kỳ, `SOURCE CLAIM` IAV) khoảng 2 lần — không phải trần năng suất | Mâu thuẫn mẫu số |",
          "| Khả năng chi trả của khách hàng | Phí bình quân HĐ mới ~13,9tr (mọi kênh, 9T/2026); tử kỳ chiếm 50% số HĐ mới — HĐ nhỏ làm khó đạt quota FYP; ≥2 HĐ/tháng không giãn theo vùng (hướng tác động `UNKNOWN`) | Thứ cấp, suy ra |",
          "| Vùng miền | Hệ số vùng neo lương tối thiểu (100/89/78/70%); 2027 tỷ lệ gần như giữ nguyên nhưng danh mục địa bàn đổi (NĐ 399/2026, `SOURCE CLAIM`); vùng miền núi có thể cần bậc thấp hơn | Thứ cấp |",
          "| Chất lượng | Persistency thị trường không có số công khai; ngưỡng K2 80% của Đề xuất cao hơn ngưỡng nhận đủ danh nghĩa của 3 hãng (khác định nghĩa) | `UNKNOWN` |",
          f"| Bền vững tài chính | Đề xuất: tổng chi {pct(hy['HIGH']['cost_pct'])} (High) / {pct(hy['BASE']['cost_pct'])} (Base) / {pct(hy['CONS']['cost_pct'])} (Conservative); "
          f"tỷ trọng định mức có điều kiện {pct(hy['HIGH']['fixed_share'])} / {pct(hy['BASE']['fixed_share'])} / {pct(hy['CONS']['fixed_share'])}. VNB `UNKNOWN` | Mô phỏng |", "",
          "## 2a. Thu nhập lãnh đạo khu vực theo kịch bản (triệu đồng/tháng, phí quản lý thuần, earned)", "",
          "| Phương án | High | Base | Conservative |", "|---|---:|---:|---:|"]
    for s in SCHEMES:
        L.append(f"| {NAME[s]} | " + " | ".join(vn(sc[k]["schemes"][s]["leader_y"] / 12) for k in ("HIGH", "BASE", "CONS")) + " |")
    L += ["", "Khi năng suất thấp, thu nhập lãnh đạo giảm mạnh ở mọi phương án — khó thu hút quản lý cho công ty mới hoặc vùng mới nếu không có gói chuyển đổi. "
          "Chubb RD và Manulife: phần đã mô phỏng khi giả định đủ điều kiện hưởng (khoản thăng cấp/phát triển chưa mô hình; phạm vi nhánh RD xem `07` mục 0). Bảng này là chi phí **năm đầu, không gồm phí tính trên phí tái tục**, nên thấp hơn cột L4 của bảng 4 tầng ở `02` (bảng đó gồm tái tục ổn định, ví dụ Chubb RD 30% RYC).", "",
          "## 3. Đại lý mới — 12 tháng đầu (tháng làm việc đầu tiên = tháng 1, triệu đồng/năm)", "",
          "Tiền được hưởng (earned) so với tiền trả trong năm (không gồm khoản trả sang năm sau). So với lương tối thiểu Vùng I cả năm 63,7tr và thu nhập làm công cả năm ~121tr.", "",
          "| FYP/tháng | AIA Alpha | Chubb Life | Manulife | Đề xuất Full-time | Đề xuất Part-time |", "|---:|---:|---:|---:|---:|---:|"]
    for fyp in ("10", "20"):
        r = na[fyp]
        L.append(f"| {fyp}tr | " + " | ".join(f"{vn(r[k]['earned'])} / {vn(r[k]['cash_y1'])}" for k in ("AIA", "Chubb", "Manulife", "Hybrid_FT", "Hybrid_PT")) + " |")
    L += ["", "Ô = earned / tiền trả trong năm. **Không so sánh «tốt nhất cho đại lý mới»**: Manulife chưa gồm thưởng đại lý mới B.I/B.II; Chubb chưa gồm thưởng ĐL mới M3/M6/M12 (cần số HĐ); "
          "AIA gồm thưởng 3M theo giả định đạt điều kiện chuyên cần/ACK. Hoa hồng 30% FYP là giả định.", "",
          "## 4. Khi nào scheme thất bại", "",
          "1. Năng suất và tỷ lệ hoạt động thật ở mức Conservative: phần cố định của lãnh đạo chiếm tỷ trọng lớn; với Đề xuất, phí cơ bản lãnh đạo về 0 khi đạt dưới 30% chỉ tiêu (vách đá).",
          "2. Ít đại lý đạt cả 3 cổng Full-time (quota, ≥2 HĐ, K2 ≥80%): trợ cấp không có tác dụng tuyển dụng.",
          "3. Nhiều đại lý đạt quota (đội chuyên nghiệp): phần cố định tăng lên ~20% và tổng chi sát trần 75%.",
          f"4. Bán nghiêng bảo vệ thuần (hoa hồng 40%): trần 75% kích hoạt, phần thưởng và phí quản lý biến đổi bị co còn {pct(d['pool_scale_worst_fyc40'] * 100)} ở kịch bản xấu nhất — rủi ro mất lòng tin của đại lý/quản lý.",
          "5. Không tuyển được quản lý từ hãng khác vì thiếu gói chuyển đổi.",
          "6. Phân loại pháp lý khoản trợ cấp Full-time sai (thưởng/hỗ trợ theo Điều 52 hay phí dịch vụ theo NĐ 97/2026): rủi ro thanh tra (`CONDITIONAL`)."]
    return L


def doc_options(d):
    sc = d["scenarios"]
    L = ["# 04 — Ba phương án chiến lược, khuyến nghị và đánh đổi", "", COVER, "",
         "Ba hướng dùng chung một khung tính, không dựng ba mô hình riêng. *Balanced Hybrid* = Chính sách Đề xuất 2026 (có số mô phỏng). *Quality First* kế thừa các biến thể siết K2 / thưởng theo chất lượng đã thử ở mô hình 1 vùng đời trước. "
         "*Growth First* **chỉ ở mức thiết kế, không có số**.", "",
         "| | Growth First | Quality First | Balanced Hybrid (Đề xuất 2026) |", "|---|---|---|---|",
         "| Hành vi muốn có | Tuyển nhanh, ra HĐ đầu tiên sớm, bán đều | Bán đúng nhu cầu, giữ HĐ, chăm sóc tái tục | Bán đều có chất lượng; quản lý xây đội |",
         "| Cơ chế doanh số | Hỗ trợ khởi nghiệp 3–6 tháng có điều kiện HĐ qua freelook; thưởng tháng lũy tiến; thưởng tuyển gắn doanh số thật của người mới | Thưởng vừa phải; tăng thưởng tái tục | Thưởng tháng 5 bậc; trợ cấp Full-time khi đạt quota |",
         "| Cơ chế chất lượng | Cổng chất lượng mềm (hệ số liên tục), thu hồi khi hủy | Hệ số K2 mạnh, trả chậm lớn, thu hồi cả sau nghỉ | Hệ số K2 liên tục (sàn 60%); trợ cấp và trả chậm chỉ khi K2 ≥80% (bậc đệm 75–80% cho trả chậm) |",
         "| Cơ cấu chi phí | Biến đổi là chính + phần hỗ trợ khởi nghiệp có trần | Biến đổi, phần trả chậm lớn | Biến đổi + trợ cấp Full-time + phí cơ bản lãnh đạo theo % chỉ tiêu; trần tổng chi 75% |",
         "| Dòng tiền | Chi sớm, chịu rủi ro hủy sớm | Chi muộn; đại lý nhận ít tiền mặt năm đầu | Trung bình; " + pct(sc["HIGH"]["schemes"]["Hybrid"]["cash_share"]) + " trả trong năm đầu (High) |",
         "| Khả thi Việt Nam | Hợp với công ty mới/kênh mới (giả thuyết) | Hợp với kênh trưởng thành có dữ liệu persistency | Hợp với kênh đang mở rộng/trưởng thành (giả thuyết) |",
         "| Rủi ro chính | Tuyển ảo, HĐ «người thân», hủy sớm, cháy ngân sách khi tỷ lệ hoạt động thấp | Thu nhập đại lý mới thấp → bỏ nghề; né khách | Vách đá K2 80% và quota; co quỹ khi trần kích hoạt; thiếu gói chuyển đổi quản lý |",
         "| Bằng chứng | Chỉ thiết kế | Thiết kế + mô phỏng 1 vùng (đời trước) | Thiết kế + mô phỏng 45 ĐL, 3 kịch bản |", "",
         "## Khuyến nghị: lộ trình theo giai đoạn phát triển của doanh nghiệp (có điều kiện)", "",
         "1. **Xây lực lượng (công ty mới / kênh mới):** khởi đầu theo hướng *Growth First* có kiểm soát. Chưa có số để chứng minh; bước đầu là thu dữ liệu nền (năng suất, kích hoạt, hủy sớm, persistency) để thiết kế chi tiết.",
         "2. **Mở rộng:** chuyển sang *Balanced Hybrid* — Chính sách Đề xuất 2026 với 3 điều chỉnh đề xuất: (a) trợ cấp Full-time giảm dần quanh quota và K2 thay vì mất trọn; "
         "(b) gói chuyển đổi cho quản lý tuyển từ hãng khác, có thu hồi; (c) công bố trước cơ chế co quỹ khi trần 75% kích hoạt.",
         "3. **Trưởng thành:** nghiêng *Quality First* khi đã có dữ liệu persistency; kèm bảng «ai được / ai mất» và bảo đảm chuyển đổi.", "",
         "Chính sách Đề xuất 2026 **không phải phương án thắng mặc định**: trong mô phỏng, động lực bán thêm thấp hơn 3 hãng đã mô hình hóa và tổng chi thu nhập kênh/FYP cao hơn AIA và Manulife ở kịch bản High, "
         "đổi lại chi trả co mạnh khi K2 xấu (−" + vn(d["payout_drop"]["Hybrid"]) + "% khi K2 85%→65%, độ nhạy chi phí mô phỏng — chưa phải bằng chứng chất lượng kinh doanh).", "",
         "## Khung triển khai cho kênh đang mở rộng (định tính — mức cụ thể do doanh nghiệp đặt ở Bước 2)", "",
         "**Gói chuyển đổi cho quản lý tuyển từ hãng khác.** Thành phần: (1) bù một phần thu nhập trả chậm mà người đó mất ở hãng cũ, chỉ cho phần có chứng từ; "
         "(2) chi theo đợt, gắn chỉ tiêu tuyển và giữ đội, chất lượng hợp đồng (K2) của đội; (3) điều khoản thu hồi nếu nghỉ sớm, thời hạn do doanh nghiệp đặt; "
         "(4) trần tổng gói và tính vào quỹ thu nhập kênh để không vượt trần chi. Định mức và thời hạn = chưa có dữ liệu — cần bảng lương và dữ liệu tuyển dụng của doanh nghiệp.", "",
         "**Truyền thông về trần tổng chi 75% FYP** (tổng chi trả kênh ÷ FYP của chính kỳ quyết toán). Trong thiết kế đề xuất, khi kỳ vượt trần thì phần quỹ biến đổi của kỳ đó co theo tỷ lệ. "
         "Truyền thông: công bố trước công thức và ví dụ cá nhân; cảnh báo sớm theo tháng khi quỹ tiến gần trần; kênh hỏi đáp cho quản lý; theo dõi tỷ lệ nghỉ việc của đội năng suất cao.", "",
         "**Rủi ro vận hành của cơ chế co quỹ khi chạm trần** (phản biện từ góc nhìn kênh bán): co thưởng và phí quản lý giữa kỳ có thể gây phản ứng mạnh của đội ngũ, "
         "nhất là khi nguyên nhân là cơ cấu sản phẩm toàn công ty. Đây là rủi ro cần kiểm trong thí điểm, cùng hai phương án thay thế để so sánh: "
         "(a) trần tính theo năm, phần vượt điều chỉnh vào biểu phí năm sau; (b) trích trước quỹ đệm dự phòng để không co thu nhập trong năm. "
         "Cả hai cần dữ liệu doanh nghiệp ở Bước 2, ý kiến Pháp chế và chạy thử bảng lương trước thí điểm. Thiết kế hiện tại chưa đổi.", "",
         "## Đánh đổi giữa Tăng trưởng doanh số · Chất lượng kinh doanh · Hiệu quả đầu tư (ROI) — phần chi phí mô phỏng (Đề xuất 2026, K2 85%)", "",
         "| Kịch bản | Tổng chi / FYP | Tỷ trọng định mức có điều kiện | Trả trong năm đầu | Rổ Điều 52 |", "|---|---:|---:|---:|---:|"]
    for k in ("HIGH", "BASE", "CONS"):
        h = sc[k]["schemes"]["Hybrid"]
        L.append(f"| {sc[k]['name']} | {pct(h['cost_pct'])} | {pct(h['fixed_share'])} | {pct(h['cash_share'])} | {pct(h['art52_pct'])} |")
    L += ["", "*Tỷ trọng định mức có điều kiện* = khoản trả theo biểu tiền khi đạt KPI ÷ tổng tiền được hưởng mô phỏng cùng kịch bản; "
          "*trả trong năm đầu* theo lịch giả định tháng 1–12 (xem `05` §2).", ""]
    return L


def doc_financial(d):
    sc, adv, S_ = d["scenarios"], d["adverse"], d["sens"]
    L = ["# 05 — Phân tích tài chính, hòa vốn và độ nhạy", "", COVER, "",
         "**Định nghĩa:** *Chi phí thu nhập kênh đại lý / FYP* = hoa hồng + thưởng + phí quản lý năm đầu (tiền được hưởng). "
         "*Chi phí phân phối / FYP* = chỉ số trên + văn phòng, đào tạo, tuyển dụng, marketing, công nghệ — **phần thêm = `UNKNOWN`**. "
         "**Chi phí/FYP không phải ROI.** ROI thật = `UNKNOWN`. Số Chubb tầng lãnh đạo và tổng chi giả định Giám đốc vùng (RD) đủ điều kiện hưởng và cả khu vực thuộc nhánh trực tiếp — phạm vi này chưa xác lập, xem `07` mục 0.", "",
         "## 1. Chi phí thu nhập kênh đại lý / FYP theo kịch bản (K2 85%)", "",
         "| Phương án | High | Base | Conservative | Joint adverse (Conservative + K2 70% + hoa hồng 40%) |", "|---|---:|---:|---:|---:|"]
    for s in SCHEMES:
        L.append(f"| {NAME[s]} | {pct(sc['HIGH']['schemes'][s]['cost_pct'])} | {pct(sc['BASE']['schemes'][s]['cost_pct'])} | "
                 f"{pct(sc['CONS']['schemes'][s]['cost_pct'])} | {pct(adv[s]['cost_pct'])} |")
    L += ["", "**Đọc đúng:** tỷ lệ chi phí/FYP **giảm** ở Conservative và Joint adverse **không phải là hiệu quả**: thưởng rơi xuống bậc thấp, "
          "phí cơ bản lãnh đạo chạm sàn (Manulife và Đề xuất về 0 khi đạt dưới 30% chỉ tiêu), trợ cấp Full-time và phần trả chậm của Đề xuất mất khi K2 dưới ngưỡng. "
          "Nghĩa là **thu nhập của người bán và quản lý sụt mạnh** — rủi ro bỏ nghề, xem `03` §2a.", ""]
    L += ["", "## 2. Cố định và biến đổi; dòng tiền của khu vực (triệu đồng/tháng)", "",
          "| Phương án | Kịch bản | Tổng chi/tháng | Trong đó cố định | Dòng tiền năm 1 theo lịch giả định/tháng | Tỷ trọng định mức có điều kiện |", "|---|---|---:|---:|---:|---:|"]
    for s in SCHEMES:
        for k in ("HIGH", "CONS"):
            r = sc[k]["schemes"][s]
            L.append(f"| {NAME[s]} | {SCEN_VI[k]} | {vn(r['total_y'] / 12)} | {vn(r['fixed_y'] / 12)} | {vn(r['cash_y'] / 12)} | {pct(r['fixed_share'])} |")
    L += ["", "*Dòng tiền năm 1 theo lịch giả định* (kỳ tháng 1–12, trước thuế, không có số dư năm trước): AIA PAF+ và Chubb RD dời khoản tháng 12, quý 4 (và phí thâm niên PAF+) sang năm 2; phần trả chậm có điều kiện (AIA CQL, Manulife PSM+/UM+) tách khỏi năm 1; các khoản tháng/quý còn lại của AIA CQL và Manulife PSM+/UM+ chưa có lịch chi đối soát nên tính theo tiền được hưởng (kỳ chi `UNKNOWN`). *Tỷ trọng định mức có điều kiện* = các khoản trả theo biểu tiền khi đạt KPI (phí cơ bản, trợ cấp…) ÷ tổng chi mô phỏng cùng kịch bản. Chubb: kịch bản coi cả khu vực là nhánh trực tiếp của Giám đốc vùng (RD) và RD đủ điều kiện hưởng; nhánh thật và cổng duy trì = `UNKNOWN` (`07` mục 0).", "", "*Trả trong năm đầu* = cơ sở năm thứ nhất (không có khoản năm trước mang sang); với văn phòng đã ổn định nhiều năm, tiền trả hằng năm ≈ tiền được hưởng. "
          "Không dùng chênh lệch tỷ trọng tiền mặt giữa các hãng làm bằng chứng thanh khoản tốt hơn.", "",
          "## 3. Hòa vốn: đóng góp kinh tế tối thiểu", "",
          "Để chỉ riêng chi phí thu nhập kênh đại lý được bù, **biên đóng góp của sản phẩm trước chi phí phân phối** (theo chuẩn Actuarial) phải ≥ tỷ lệ chi phí/FYP ở bảng §1, "
          "cộng thêm chi phí phân phối khác (`UNKNOWN`). Ví dụ Đề xuất: ≥ " + pct(sc["HIGH"]["schemes"]["Hybrid"]["cost_pct"]) + " FYP (High), ≥ "
          + pct(sc["CONS"]["schemes"]["Hybrid"]["cost_pct"]) + " (Conservative). Biên VNB thật chưa có → hòa vốn kinh tế = `UNKNOWN`.", "",
          "## 4. Độ nhạy (bán đều 26,7tr FYP/ĐL, High)", "",
          "| Phương án | Chuẩn | Năng suất −50% | Hoa hồng 25% | Hoa hồng 40% | Chi phí/phí còn duy trì khi K2 65% |", "|---|---:|---:|---:|---:|---:|"]
    for s in SCHEMES:
        r = S_[s]
        L.append(f"| {NAME[s]} | {pct(r['std'])} | {pct(r['prod_half'])} | {pct(r['fyc25'])} | {pct(r['fyc40'])} | {pct(r['k2_65_per_persisted'])} |")
    L += ["", f"Trần 75% của Đề xuất: khi kích hoạt (hoa hồng 40%), quỹ thưởng + phí quản lý biến đổi còn {pct(d['pool_scale_worst_fyc40'] * 100)} ở kịch bản xấu nhất. "
          "Trần là ràng buộc thiết kế đã kiểm trên lưới kịch bản; nếu hoa hồng + phần cố định > 75% FYP thì không thể đạt bằng cơ chế co.", "",
          "## 5. Phương pháp ROI tăng thêm so với chính sách hiện hành (BAU)", "",
          "1. Phản thực tế: chính sách hiện hành của doanh nghiệp, **cùng nhóm đại lý, cùng phạm vi khoản, cùng kỳ**; thí điểm dùng văn phòng đối chứng.",
          "2. Dòng tiền tăng thêm: phí, quyền lợi và dự phòng theo chuẩn Actuarial; chi phí khai thác, phục vụ, bảng lương, triển khai; thu hồi thực tế; thuế; chi phí vốn.",
          "3. Không tính trùng: nếu dùng VNB, liệt kê các khoản chi phí đã nằm trong VNB và không trừ lại.",
          "4. Đại lượng chính: **ΔNPV** (horizon và lãi suất chiết khấu do Finance khai báo) và **thời gian hoàn vốn**. ROI% chỉ khi Finance duyệt trước mẫu số đầu tư; mẫu số ≤ 0 → không tính ROI%, vẫn báo ΔNPV.",
          "5. Báo cho cả 3 kịch bản. Conservative được phép âm nếu nằm trong hạn mức lỗ đã duyệt; Base = 0 là hòa vốn, không phải lợi nhuận."]
    return L


def doc_pilot(d):
    return ["# 06 — Đề xuất thí điểm và tiêu chí thành công", "", COVER, "",
            "## 1. Câu hỏi thí điểm", "",
            "1. Doanh số tăng thêm (FYP đã thu, tính trên **toàn bộ** đại lý ban đầu của văn phòng) so với đối chứng.",
            "2. Cổng K2 80% cứng so với bậc giảm dần 75–85%: persistency, tỷ lệ bỏ nghề, tỷ lệ từ chối khách.",
            "3. Quota và ≥2 HĐ/tháng có cần giãn theo vùng không.",
            "4. Trợ cấp Full-time có cải thiện kích hoạt và giữ chân đủ bù phần cố định không.", "",
            "## 2. Thiết kế", "",
            "- Đơn vị: **văn phòng** (không phải từng đại lý, để tránh so bì trong cùng văn phòng). Ghép cặp theo vùng, quy mô, năng suất và persistency 6–12 tháng trước; ngẫu nhiên hóa trong cặp nếu được.",
            "- Phân tích chênh lệch kép (DiD) so với văn phòng đối chứng; kiểm xu hướng song song trước thí điểm.",
            "- 2–4 văn phòng mỗi nhánh chỉ phát hiện được hiệu ứng **lớn**; mức tác động tối thiểu phát hiện được = `UNKNOWN` cho tới khi có phương sai nền.",
            "- Thời lượng 6–12 tháng; đọc sớm sau 1 quý (chỉ báo sớm); persistency kết luận ở tháng 13–15.", "",
            "## 3. Điều kiện vào thí điểm (checklist, do Tài chính / Pháp chế của doanh nghiệp cung cấp)", "",
            "Ngân sách thí điểm · hạn mức lỗ tối đa · ngưỡng dừng · thời gian chịu lỗ (một phê duyệt bằng văn bản) · ý kiến Pháp chế sơ bộ (phân loại trợ cấp Full-time, Điều 51–52, NĐ 97/2026) · "
            "chạy thử bảng lương đối soát với kết quả tính độc lập (sau khi sửa lỗi thời điểm trả và phân bổ trần) · dữ liệu chính sách hiện hành và dữ liệu nền của văn phòng đối chứng.", "",
            "## 4. Chỉ số", "",
            "| Nhóm | Chỉ số | Có ngay (≤ 3 tháng) | Cần quan sát dài |", "|---|---|---|---|",
            "| Tuyển & kích hoạt | Tuyển → chứng chỉ → mã → HĐ đầu tiên qua freelook; số ngày | ✓ | Còn hoạt động tháng 13 |",
            "| Thu nhập đại lý | Tiền thực nhận P25/P50/P75 theo tháng, tháng thấp nhất; so với thu nhập làm công cùng vùng | ✓ (tháng 1–3) | 12 tháng gồm trả chậm |",
            "| Năng suất | FYP đã thu / đại lý ban đầu; % đại lý có ≥1 HĐ; dồn HĐ quanh quota | ✓ | Mùa vụ |",
            "| Bảo vệ khách hàng | Hủy trong freelook; hủy sớm ≤ tháng 6; khiếu nại/1.000 HĐ; kiểm tra tư vấn phù hợp | ✓ (freelook, khiếu nại) | Hủy sớm 6 tháng |",
            "| Persistency | P13, P25 theo phí và theo HĐ | Chỉ báo: đóng phí kỳ 2 | 13–25 tháng |",
            "| Chi thu nhập kênh (một phần của chi phí phân phối) | Chi trả earned và thực trả / FYP; phần cố định; mức co khi trần kích hoạt | ✓ | — |",
            "| Đóng góp kinh tế | Đóng góp sau chi phí phân phối | Một phần | Cần VNB |",
            "| ROI | ΔNPV và hoàn vốn so với BAU | ✗ | Bắt buộc trước khi mở rộng |", "",
            "## 5. Ngưỡng dừng (khung — doanh nghiệp đặt số)", "",
            "Chi phí vượt trần N tháng liên tiếp · hủy freelook hoặc khiếu nại cao hơn đối chứng · tiền thực nhận P50 dưới mốc hoặc bỏ nghề cao hơn đối chứng · Pháp chế báo không tuân thủ · không đo được chỉ số chính.", "",
            "## 6. Điều kiện mở rộng", "",
            "Có kết quả thí điểm cho kích hoạt, doanh số, persistency P13 và bảo vệ khách hàng; không xấu hơn đối chứng; ΔNPV so với BAU dương ở Base và Conservative không âm hoặc trong hạn mức lỗ đã duyệt; "
            "Pháp chế duyệt đầy đủ; không còn ngưỡng dừng đang mở."]


def doc_limits(d):
    # Codex C18 F01: phạm vi "nhánh trực tiếp" của RD Chubb chưa xác lập — công bố khoảng chênh tính bằng engine (không gõ tay)
    fyp_hi, base = d["scenarios"]["HIGH"]["stats"]["org_fyp_m"], H.song_hanh_params()
    rd_all = P2.leader("Chubb", fyp_hi, 45, 85.0, base)["total"] / 12
    rd_5 = P2.leader("Chubb", fyp_hi, 45, 85.0, base, active_agents=5)["total"] / 12
    return ["# 07 — Giới hạn và dữ liệu cần bổ sung", "", COVER, "",
            "## Giới hạn đã công khai", "",
            f"0. **Phạm vi hưởng của Giám đốc vùng (RD) Chubb chưa xác lập:** văn bản xét EHC/3MAA và FYP theo «nhánh trực tiếp» của RD, phân biệt với toàn nhánh "
            f"[CHH0DCEB260003V : 4, 6-9, 13-14]. Mô hình coi cả {45} đại lý của khu vực thuộc nhánh trực tiếp và đếm EHC/3MAA bằng số đại lý có doanh số (đại diện trong kịch bản lặp đều, không phải cận áp dụng chung). "
            f"Độ nhạy (kịch bản High, phí RD được hưởng): mô hình {vn(rd_all)} triệu/tháng; chỉ đổi số người đạt EHC/3MAA xuống {5}, giữ FYP/FYC toàn vùng → {vn(rd_5)}; "
            "nếu nhánh trực tiếp thật nhỏ hơn khu vực thì FYP/FYC, FYP đào tạo có trọng số theo cấp báo cáo và cổng duy trì của nhánh đều đổi — phí RD khi đó = `UNKNOWN` "
            "cho tới khi có sơ đồ báo cáo. Đây là độ nhạy, không phải số đã xác lập; các số Chubb tầng lãnh đạo và tổng chi phụ thuộc giả định này. "
            "Trong kịch bản lặp đều, số đại lý có doanh số được dùng làm đại diện cho EHC/3MAA; tăng trưởng RD giả định FYP đi ngang. "
            "Cần sơ đồ báo cáo thật của doanh nghiệp để chốt.",
            "1. **Không xếp hạng** các phương án: phạm vi khoản giữa các hãng chưa tương đương; điểm theo thang chấm thiết kế là `DRAFT — RESEARCH USE ONLY`, tự chấm, chênh lệch nhỏ hơn biên độ nhạy.",
            "2. **Khoản bị loại khỏi so sánh (EXCLUDED):** Chubb phí phát triển SM (CHB-46) và phí RD II.7/II.8 (CHB-61/62); Manulife phí phát triển nhóm mới UM+ (A.IV), thưởng đại lý mới B.I/B.II; "
            "AIA gói Exchange/Pro (không có văn bản). Thu nhập quản lý/lãnh đạo các hãng này chỉ gồm phần đã mô phỏng khi đủ điều kiện.",
            "3. **Thời điểm trả:** đã tách cho AIA đại lý [AIAVAD 2604-069 : 12], Chubb quản lý [CHH0DCEB260008V : 7], Manulife thưởng xuất sắc [0046M01_2026 : 5]; "
            "Chubb RD chuyển khoản tháng kế tiếp [CHH0DCEB260003V : 14] và AIA PAF+ chốt sổ cuối tháng, chi ngày 08–10 tháng sau [AIAVAD 2601-035 : 5, 14] → với năm giả định tháng 1–12, "
            "khoản tháng 12, quý 4 (và phí thâm niên PAF+) trả năm sau; Manulife PSM+/UM+ phí hợp tác dài hạn trả chậm 30/30/40% đã tách [0048M01_2026 : 4-5]. "
            "Ngày chi các khoản tháng/quý còn lại của AIA CQL, Manulife PSM+/UM+ chưa đối soát lịch bảng lương → theo tiền được hưởng (`UNKNOWN` về thời điểm). Không có số dư năm trước mang sang. Dòng tiền 3 và 6 tháng đầu = `UNKNOWN`.",
            "4. **Hoa hồng 30% FYP** là giả định chuẩn hóa: trong 9 văn bản chỉ Chubb có biểu hoa hồng theo sản phẩm [CHH0DCEB260007V : 13-19]; AIA/Manulife dẫn sang văn bản khác. Mức 40% (bảo vệ thuần) là kịch bản stress, không đại diện danh mục Chubb.",
            "4b. **Excel và mô hình 1 vùng 12 tỷ** (trang «Phân tích sâu» của HTML) **chưa tách** tiền được hưởng với tiền trả trong năm: vẫn tính thưởng quý 4/thưởng năm AIA, phí quý 4 Chubb AL và toàn bộ phí Chubb RD vào tiền mặt năm 1. Số tổng chi không đổi.",
            "5. **Kịch bản Base/Conservative** là giả định tổng hợp; mốc ~15tr FYP/đại lý hoạt động là phép chia thô, không phải benchmark; tỷ lệ hoạt động thị trường `UNKNOWN`.",
            "6. **Pháp lý** `CONDITIONAL`: toàn văn Điều 51–52 TT 67/2023 (hợp nhất 44/2026) chưa đối chiếu; kiểm Điều 52 trong mô phỏng không phải ý kiến pháp lý.",
            "7. **Mâu thuẫn văn bản chưa giải:** Chubb W1 80% hay 50%; cách làm tròn FY của AIA.",
            "8. Thu nhập đại lý quan sát được, chi phí tự chi, bảo hiểm xã hội = `UNKNOWN`.",
            "9. Khung đánh giá M1–M4 V3: `DRAFT — RESEARCH USE ONLY — NOT APPROVED FOR AUTOMATED PILOT OR DEPLOYMENT DECISIONS`; chỉ dùng làm checklist.", "",
            "## Dữ liệu cần bổ sung", "",
            "| Dữ liệu | Dùng để | Nguồn |", "|---|---|---|",
            "| VNB / biên đóng góp theo sản phẩm, expense overrun | ROI thật, hòa vốn kinh tế | Actuarial |",
            "| Chi phí phân phối ngoài thu nhập đại lý | Chi phí phân phối / FYP | Finance |",
            "| Năng suất, tỷ lệ hoạt động, case size theo văn phòng/vùng (P10–P90) | Thay kịch bản tổng hợp | Sales Ops |",
            "| Persistency P13/P25 theo phí và theo HĐ | Cổng K2, chất lượng | Actuarial |",
            "| Bảng lương thực trả theo tháng | Dòng tiền đại lý mới, tháng thấp nhất | Payroll |",
            "| Chi phí tuyển, đào tạo, cấp chứng chỉ / đại lý | Kinh tế tuyển dụng | HR / Agency |",
            "| Chính sách hiện hành (BAU) của doanh nghiệp đích | Phản thực tế ROI | Doanh nghiệp |",
            "| Biểu hoa hồng theo sản phẩm của AIA và Manulife, gói AIA Exchange/Pro, văn bản Chubb 260005V/006V/009V, Manulife 0050M01 | Đóng khoản bị loại | Issuer |",
            "| Ý kiến Pháp chế | Cổng pháp lý | Legal |"]


SCEN_VI = {"HIGH": "Năng suất cao", "BASE": "Cơ sở", "CONS": "Thận trọng"}
DOC_DESC = {
    "01_Executive_Summary.md": "Tóm tắt điều hành: câu trả lời cho đề bài theo 3 mục tiêu, khuyến nghị theo bối cảnh, thí điểm",
    "02_Competitor_Comparison.md": "So sánh AIA, Chubb Life, Manulife: thu nhập theo tầng, góc nhìn người bán và doanh nghiệp, học từ đối thủ",
    "03_Vietnam_Market_Feasibility.md": "Mức phù hợp với thị trường Việt Nam: năng suất, thu nhập đại lý mới, rủi ro theo kịch bản",
    "04_Strategic_Options_and_Recommendation.md": "Ba hướng chính sách, khuyến nghị theo giai đoạn doanh nghiệp, khung triển khai cho kênh đang mở rộng",
    "05_Financial_Scenarios_Breakeven.md": "Chi phí thu nhập kênh, dòng tiền năm 1, hòa vốn và cách đo ROI thật",
    "06_Pilot_Proposal.md": "Thiết kế thí điểm có văn phòng đối chứng, chỉ số, ngưỡng dừng, điều kiện mở rộng",
    "07_Limitations_and_Required_Data.md": "Giới hạn của phân tích và dữ liệu doanh nghiệp cần cung cấp",
}
DOCS = {"01_Executive_Summary.md": doc_exec, "02_Competitor_Comparison.md": doc_competitor,
        "03_Vietnam_Market_Feasibility.md": doc_feasibility, "04_Strategic_Options_and_Recommendation.md": doc_options,
        "05_Financial_Scenarios_Breakeven.md": doc_financial, "06_Pilot_Proposal.md": doc_pilot,
        "07_Limitations_and_Required_Data.md": doc_limits}


def headline(d) -> dict:
    """Số tiêu đề được trích trong Package A — test đối chiếu với engine."""
    h = {}
    for k in ("HIGH", "BASE", "CONS"):
        for s in SCHEMES:
            h[f"cost_pct.{k}.{s}"] = round(d["scenarios"][k]["schemes"][s]["cost_pct"], 1)
    h["pool_scale_worst_fyc40_pct"] = round(d["pool_scale_worst_fyc40"] * 100, 1)
    return h


# TJ 2026-11-29 (quyết định A): khách đọc nhãn phân loại bằng tiếng Việt; nghĩa giữ nguyên (Từ điển ghi nhãn gốc).
LABEL_VI = [("SYNTHETIC ASSUMPTION", "giả định tổng hợp"), ("VERIFIED_FACT", "theo văn bản gốc"), ("VERIFIED FACT", "theo văn bản gốc"), ("SOURCE_NOT_VERIFIED", "chưa đối chiếu nguồn"),
            ("SOURCE_CLAIM", "nguồn chưa đối chiếu toàn văn"), ("SOURCE CLAIM", "nguồn chưa đối chiếu toàn văn"), ("CONFLICTING_EVIDENCE", "nguồn mâu thuẫn"),
            ("CONFLICTING EVIDENCE", "nguồn mâu thuẫn"), ("MODEL_OUTPUT", "mô phỏng"), ("PROPOSAL", "đề xuất"), ("ASSUMPTION", "giả định"),
            ("HYPOTHESIS", "giả thuyết"), ("UNKNOWN", "chưa có dữ liệu"), ("CONDITIONAL", "có điều kiện"), ("NEED VALIDATION", "cần kiểm chứng"),
            ("ADOPT", "áp dụng"), ("ADAPT", "cải tiến"), ("AVOID", "tránh")]


def _wordish(ch: str) -> bool:
    """Chữ, số, '_' hoặc dấu tổ hợp (Unicode category M*) — cùng quy tắc với [\\p{L}\\p{M}\\p{N}_] của report.js."""
    return ch == "_" or ch.isalnum() or unicodedata.category(ch).startswith(("L", "M", "N"))


def _label_sub(en: str, vi: str, text: str) -> str:
    def rep(m: re.Match) -> str:
        s, e = m.start(), m.end()
        if (s and (_wordish(text[s - 1]) or text[s - 1] == "[")) or (e < len(text) and _wordish(text[e])):
            return m.group(0)
        return vi
    return re.sub(rf"{re.escape(en)}(?!\s*:\s*\d)", rep, text)


def vn_labels(text: str) -> str:
    text = text.replace("DRAFT — RESEARCH USE ONLY — NOT APPROVED FOR AUTOMATED PILOT OR DEPLOYMENT DECISIONS",
                        "Bản nghiên cứu — chưa dùng cho quyết định thí điểm hay triển khai").replace("DRAFT — RESEARCH USE ONLY", "bản nghiên cứu")
    text = text.replace("`DRAFT — RESEARCH USE ONLY`", "*bản nghiên cứu*")
    text = re.sub(r"`(DRAFT — RESEARCH USE ONLY[^`]*)`", r"**", text)
    for en, vi in LABEL_VI:
        text = re.sub(rf"`{re.escape(en)}`", f"*({vi})*", text)
        text = _label_sub(en, vi, text)   # chỉ nhãn đứng riêng; giữ từ ghép (kể cả dấu tổ hợp), [MÃ : trang], số
    text = re.sub(r"`([Bb]ản nghiên cứu[^`]*)`", r"*\1*", text)
    text = re.sub(r"\(\*\(([^()*]+)\)\*", r"(*\1*", text)   # "(`X`, …" → "(*x*, …", tránh ngoặc kép
    return text


def main() -> int:
    d = compute()
    OUT.mkdir(parents=True, exist_ok=True)
    readme = ["# Bộ tài liệu phân tích Bước 1", "", COVER, "",
              "| File | Nội dung |", "|---|---|"] + [f"| `{f}` | {DOC_DESC[f]} |" for f in DOCS] + [
              "", "Mọi con số trong gói được sinh từ cùng mô hình tính với trang tương tác, không nhập tay.",
              "Hồ sơ làm việc nội bộ của nhóm tư vấn không nằm trong bộ tài liệu này."]
    (OUT / "00_README.md").write_text(vn_labels("\n".join(readme)) + "\n", encoding="utf-8")
    for f, fn in DOCS.items():
        (OUT / f).write_text(vn_labels("\n".join(fn(d))) + "\n", encoding="utf-8")
    (OUT / "client_numbers.json").write_text(json.dumps({"headline": headline(d), "data": d}, ensure_ascii=False, indent=1, default=str),
                                             encoding="utf-8")
    print(f"wrote {OUT.relative_to(REPO)} ({len(DOCS) + 2} files)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
