"""DEC-36 / C18 · Chống lệch yêu cầu (Requirement Drift): 3 mục tiêu của đề bài phải giữ đúng nghĩa ở mọi tầng
Anchor → Hero → Tóm tắt điều hành (Package A 01) → Khung 3 mục tiêu → Đề xuất → Thí điểm.
Nguồn duy nhất của nhãn: web/content/vi.json (obj_sales / obj_quality / obj_roi)."""
import json
import re
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
VI = json.loads((REPO / "web/content/vi.json").read_text(encoding="utf-8"))
T = VI["text"]
# cụm từ từng làm lệch nghĩa đề bài: "giữ" ≠ "nâng cao" chất lượng; "kiểm soát chi phí" ≠ ROI; vế 3 bị gọi là "Chi phí"
BANNED = [r"giữ chất lượng", r"kiểm soát chi phí(?! vận hành)",   # "kiểm soát chi phí vận hành kiểm tra FNA" là nhận định cơ chế trong dữ liệu nghiên cứu, không phải diễn đạt mục tiêu
           r"Doanh số · Chất lượng · Chi phí", r"Chi phí ≠ ROI",
           r"(?<!không phải )mẫu số của ROI"]   # Codex F03: Cost/FYP không phải mẫu số ROI
SURFACES = ["web/content/vi.json", "web/template.html", "web/report/report.js",
            "outputs/public/W24_Bao_Cao.html", "outputs/public/W24_Strategy_Lab.html"] + \
           [str(p.relative_to(REPO)) for p in sorted((REPO / "outputs/client").glob("*.md"))]


def low(s: str) -> str:
    return s.lower()


class TestObjectiveAlignment(unittest.TestCase):
    def test_anchor_brief_unchanged(self) -> None:
        anchor = (REPO / "ANCHOR_SPEC.md").read_text(encoding="utf-8")
        brief = "Bước 1: Phân tích các chính sách thu nhập giữa các công ty, và đề xuất chính sách phù hợp tại thị trường VN, nhằm thúc đẩy gia tăng doanh số, chất lượng kinh doanh và hiệu quả về mặt chi phí (ROI)."
        self.assertIn(brief, anchor)

    def test_canonical_labels_exist(self) -> None:
        self.assertEqual(T.get("obj_sales"), "Tăng trưởng doanh số")
        self.assertEqual(T.get("obj_quality"), "Nâng cao chất lượng kinh doanh")
        self.assertEqual(T.get("obj_roi"), "Hiệu quả đầu tư (ROI)")

    def test_hero_carries_all_three_objectives(self) -> None:
        hero = low(T.get("hero_q", ""))
        for k in ("obj_sales", "obj_quality", "obj_roi"):
            self.assertIn(low(T[k]), hero, k)

    def test_objective_list_and_executive_summary_use_canonical_labels(self) -> None:
        objs = VI["lists"]["objectives"]
        for item, k in zip(objs, ("obj_sales", "obj_quality", "obj_roi")):
            self.assertTrue(item.startswith(T[k]), item)
        a01 = (REPO / "outputs/client/01_Executive_Summary.md").read_text(encoding="utf-8")
        for k in ("obj_sales", "obj_quality", "obj_roi"):
            self.assertIn(T[k], a01, k)

    def test_roi_row_keeps_three_distinct_concepts(self) -> None:
        roi = " ".join(T.get(f"obj_roi_{c}", "") for c in ("lever", "model", "pilot", "status"))
        self.assertIn("Cost/FYP", roi)                       # chỉ số chi phí trong mô hình
        self.assertIn("không phải ROI", roi)
        self.assertRegex(roi, r"Actual ROI[^.]*chưa xác định")  # ROI thật = UNKNOWN
        self.assertIn("kế hoạch đo", low(roi))              # ROI Measurement Plan
        self.assertNotRegex(roi, r"ROI[^.]{0,20}\d+[.,]?\d*\s*%")   # không có số ROI giả định

    def test_no_drift_phrases_on_any_surface(self) -> None:
        for rel in SURFACES:
            text = (REPO / rel).read_text(encoding="utf-8")
            for pat in BANNED:
                with self.subTest(surface=rel, phrase=pat):
                    self.assertIsNone(re.search(pat, text, re.I), f"{rel}: còn '{pat}'")


if __name__ == "__main__":
    unittest.main()
