"""Codex C18 · hồi quy cho 2 lỗi số liệu đã sửa (số kỳ vọng = số Codex tái lập độc lập).
F02: RD Chubb chuyển khoản THÁNG KẾ TIẾP [CHH0DCEB260003V : 14] → khoản tháng 12 + quý 4 không nằm trong tiền trả năm 1.
F01: chỉ tiêu đếm người (EHC/3MAA, 1mAA) dùng số đại lý có doanh số, không dùng cả đại lý không bán."""
import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO)); sys.path.insert(0, str(REPO / "scripts"))
from model.compensation.compensation_engine import calc_chubb_rd_12m  # noqa: E402
from model.compensation import hybrid_scheme as H  # noqa: E402
import build_phase2 as P2  # noqa: E402


class TestCodexC18Fixes(unittest.TestCase):
    def test_rd_cash_y1_excludes_december_and_q4(self) -> None:
        r = calc_chubb_rd_12m([1200.0] * 12, [360.0] * 12, [45] * 12, [45] * 12, [0.0] * 12, k2_pct=85,
                              weighted_reported_fyp_monthly=1200.0, training_classes_monthly=4, prior_year_q_fyp=[3600.0] * 4)
        self.assertAlmostEqual(r["total_earned"], 1166.4, places=1)
        self.assertAlmostEqual(r["paid_next_year"], 115.2, places=1)          # 25 + 8 + 12 + 43,2 (tháng 12) + 27 (tăng trưởng Q4)
        self.assertAlmostEqual(r["cash_paid_y1"], 1051.2, places=1)
        self.assertLess(r["cash_paid_y1"], r["total_earned"])

    def test_rd_counts_only_agents_with_sales(self) -> None:
        base = H.song_hanh_params()
        all45 = P2.leader("Chubb", 192.0, 45, 85.0, base)["total"] / 12
        act18 = P2.leader("Chubb", 192.0, 45, 85.0, base, active_agents=18)["total"] / 12
        self.assertAlmostEqual(all45, 32.352, places=2)
        self.assertAlmostEqual(act18, 30.852, places=2)                       # Codex: 32,352 → 30,852 triệu/tháng

    def test_aia_paf_cash_y1_follows_payment_schedule(self) -> None:
        """Codex C18b N01 — [AIAVAD 2601-035 : 5, 14]: tháng 12 + quý 4 + phí thâm niên trả năm sau."""
        from model.compensation.compensation_engine import calc_aia_paf_12m
        r = calc_aia_paf_12m("PAF", 1, [1200.0] * 12, [360.0] * 12, [45.0] * 12, fy_pct=85, attendance_pct=80.0)
        self.assertAlmostEqual(r["total_earned"], 1448.64, places=1)
        self.assertAlmostEqual(r["paid_next_year"], 453.12, places=1)
        self.assertAlmostEqual(r["cash_paid_y1"], 995.52, places=1)

    def test_direct_branch_sensitivity_is_disclosed_with_correct_meaning(self) -> None:
        lim = (REPO / "outputs/client/07_Limitations_and_Required_Data.md").read_text(encoding="utf-8")
        self.assertIn("Phạm vi hưởng của Giám đốc vùng (RD) Chubb chưa xác lập", lim)
        self.assertIn("chỉ đổi số người đạt EHC/3MAA xuống 5, giữ FYP/FYC toàn vùng → 61,9", lim)   # Codex N02: đúng định nghĩa phép thử
        self.assertIn("phí RD khi đó = *(chưa có dữ liệu)*", lim)                     # Codex C18c-01: không công bố ca 5 người sai bậc đào tạo
        for f in ("01_Executive_Summary.md", "05_Financial_Scenarios_Breakeven.md"):
            self.assertIn("phạm vi này chưa xác lập", (REPO / "outputs/client" / f).read_text(encoding="utf-8"), f)


if __name__ == "__main__":
    unittest.main()
