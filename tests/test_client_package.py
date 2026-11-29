"""Package A (outputs/client) phải nhất quán với engine và không chứa câu xếp hạng (Definition of Done §9)."""
from __future__ import annotations

import json
import re
import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "scripts"))

import build_client_package as CP  # noqa: E402

OUT = REPO / "outputs" / "client"
FORBIDDEN = ["ngang thị trường", "rẻ nhất", "đắt nhất", "an toàn nhất", "dẫn đầu", "sát nút", "vượt trội",
             "best-in-class", "đã chứng minh phù hợp", "thắng cuộc", "3,77"]


class TestClientPackage(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.d = CP.compute()
        cls.h = CP.headline(cls.d)

    def test_files_exist(self) -> None:
        for f in ["00_README.md", "client_numbers.json", *CP.DOCS]:
            self.assertTrue((OUT / f).exists(), f)

    def test_headline_numbers_match_engine(self) -> None:
        saved = json.loads((OUT / "client_numbers.json").read_text(encoding="utf-8"))["headline"]
        self.assertEqual(saved, self.h, "client_numbers.json lệch engine — chạy lại scripts/build_client_package.py")

    def test_cost_numbers_printed_in_financial_doc(self) -> None:
        txt = (OUT / "05_Financial_Scenarios_Breakeven.md").read_text(encoding="utf-8")
        for k in ("HIGH", "BASE", "CONS"):
            for s in CP.SCHEMES:
                self.assertIn(CP.pct(self.d["scenarios"][k]["schemes"][s]["cost_pct"]), txt, f"{k}.{s}")
        self.assertIn(CP.pct(self.d["pool_scale_worst_fyc40"] * 100), txt)

    def test_high_scenario_is_the_45_agent_model(self) -> None:
        st = self.d["scenarios"]["HIGH"]["stats"]
        self.assertEqual((st["agents"], round(st["org_fyp_m"])), (45, 1200))
        for k in ("BASE", "CONS"):
            self.assertLess(self.d["scenarios"][k]["stats"]["org_fyp_m"], st["org_fyp_m"])

    def test_no_ranking_or_validation_claims(self) -> None:
        for f in CP.DOCS:
            low = (OUT / f).read_text(encoding="utf-8").lower()
            for w in FORBIDDEN:
                self.assertNotIn(w, low, f"{f}: '{w}'")

    def test_roi_and_benchmark_labels(self) -> None:
        ex = (OUT / "01_Executive_Summary.md").read_text(encoding="utf-8")
        self.assertIn("ROI thực tế = *(chưa có dữ liệu)*", ex)   # TJ 2026-11-29 quyết định A: nhãn UNKNOWN hiển thị tiếng Việt
        fe = (OUT / "03_Vietnam_Market_Feasibility.md").read_text(encoding="utf-8")
        self.assertIn("không phải benchmark", fe)
        self.assertIn("## 1. Ba kịch bản (*giả định tổng hợp*", fe)   # = `SYNTHETIC ASSUMPTION`, hiển thị tiếng Việt đúng vị trí (quyết định A)

    def test_exec_shows_both_high_bases(self) -> None:
        ex = (OUT / "01_Executive_Summary.md").read_text(encoding="utf-8")
        for s in CP.SCHEMES:
            self.assertIn(CP.pct(self.d["sens"][s]["std"]), ex)                              # bán đều = số HTML
            self.assertIn(CP.pct(self.d["scenarios"]["HIGH"]["schemes"][s]["cost_pct"]), ex)  # 4 nhóm

    def test_executive_summary_length(self) -> None:
        words = len(re.findall(r"\S+", (OUT / "01_Executive_Summary.md").read_text(encoding="utf-8")))
        # 2–3 trang. 1600 → 1800 (DEC-26, 2026-11-28): tiêu chí TJ bắt buộc thêm lớp ② Mục tiêu và ③ Cách làm vào bản này (+~150 từ);
        # không cắt nội dung guardrail đã kiểm toán để bù. Ghi trong docs/decisions/decision-register.md DEC-26.
        self.assertLessEqual(words, 1800)


if __name__ == "__main__":
    unittest.main()
