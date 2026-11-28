"""Regression cho Critical Business Remediation (2026-11-28) — lỗi đã được Independent Audit xác nhận.

Mỗi test ghi: nguồn PDF, cách hiểu nghiệp vụ, expected tính tay độc lập (KHÔNG lấy từ output engine).
W24-06 (CHB-05) · W24-08 (Manulife Pro Bạch Kim) · W24-05 (earned vs paid) · W24-04 (phân bổ khi trần 75% kích hoạt).
"""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "scripts"))

from model.compensation.compensation_engine import (  # noqa: E402
    calc_aia_cvtv_12m, calc_chubb_al_12m, calc_chubb_ar_12m, calc_manulife_agent_12m,
)
from model.compensation import hybrid_scheme as H  # noqa: E402


class TestChubbNewAgentAnnualisedFyc(unittest.TestCase):
    """[CHH0DCEB260007V : 4] Đại lý làm việc dưới 03 tháng: FYC 3 tháng quy đổi = FYC thực đạt × 3 / số tháng làm việc."""

    def test_codex_case_new_ar_8m_per_month(self) -> None:
        # Tính tay: tháng 1: 8×3/1 = 24 -> bậc 20–<40 = 35%; tháng 2: 16×3/2 = 24 -> 35%; từ tháng 3: 24 -> 35%.
        # Tỷ lệ điều chỉnh K2 85% (≥80%) = 120%. Mỗi tháng 8 × 35% × 120% = 3,36 -> 12 tháng = 40,32 (engine cũ 36,72).
        r = calc_chubb_ar_12m([8.0] * 12, [0.0] * 12, [True] * 12, k2_pct=85.0, tenure_months_start=1)
        self.assertAlmostEqual(r["bonus_hqkd_monthly"], 40.32, places=4)

    def test_month_two_uses_two_month_annualisation(self) -> None:
        # Tháng 1 FYC 2 (quy đổi 6 -> 7,5%), tháng 2 FYC 4 (quy đổi (2+4)×3/2 = 9 -> 7,5%), tháng 3 FYC 4 (10 -> 25%).
        fyc = [2.0, 4.0, 4.0] + [0.0] * 9
        r = calc_chubb_ar_12m(fyc, [0.0] * 12, [True] * 12, k2_pct=None, tenure_months_start=1)
        # K2 chưa phát sinh -> tỷ lệ điều chỉnh 100%. 2×7,5% + 4×7,5% + 4×25% = 0,15 + 0,30 + 1,00 = 1,45
        self.assertAlmostEqual(r["bonus_hqkd_monthly"], 1.45, places=4)

    def test_seasoned_agent_unchanged(self) -> None:
        # Không đổi cho tenure ≥ 13 (mọi bảng so sánh đang dùng): 25/tháng, 3 tháng 75 -> 55% × 120% × 25 × 12 = 198
        r = calc_chubb_ar_12m([25.0] * 12, [0.0] * 12, [True] * 12, k2_pct=85.0, tenure_months_start=13)
        self.assertAlmostEqual(r["bonus_hqkd_monthly"], 198.0, places=4)


class TestManulifePlatinumMdrt(unittest.TestCase):
    """[0046M01_2026 : 4-5] B.IV: mức 20tr khi FYP tháng ≥ 120tr chỉ cho Pro Bạch Kim đạt đồng thời 2 điều kiện MDRT."""

    def _run(self, fyp, eligible):
        return calc_manulife_agent_12m([40.0] * 12, [fyp] * 12, [2] * 12, k2=85.0, pro_title="BachKim",
                                       platinum_mdrt_eligible=eligible)

    def test_eligible_gets_20m(self) -> None:
        # 20tr × 12 × TLDTHD 85% (hệ số 100%) × CLKD 1 = 240 (Codex W24-08)
        r = self._run(120.0, True)
        self.assertAlmostEqual(r["bonus_monthly_excellence_pro"], 240.0, places=4)
        self.assertEqual(r["platinum_120_tier_status"], "APPLIED")

    def test_unknown_eligibility_stays_16m_and_is_flagged(self) -> None:
        r = self._run(120.0, None)
        self.assertAlmostEqual(r["bonus_monthly_excellence_pro"], 192.0, places=4)   # 16 × 12
        self.assertEqual(r["platinum_120_tier_status"], "UNKNOWN")

    def test_boundary_below_120(self) -> None:
        r = self._run(119.99, True)
        self.assertAlmostEqual(r["bonus_monthly_excellence_pro"], 192.0, places=4)
        self.assertEqual(r["platinum_120_tier_status"], "NOT_APPLICABLE")

    def test_not_eligible(self) -> None:
        r = self._run(150.0, False)
        self.assertAlmostEqual(r["bonus_monthly_excellence_pro"], 192.0, places=4)
        self.assertEqual(r["platinum_120_tier_status"], "NOT_ELIGIBLE")

    def test_rejects_non_bool(self) -> None:
        with self.assertRaises(ValueError):
            self._run(120.0, "yes")


class TestEarnedVersusPaid(unittest.TestCase):
    """W24-05: tiền của kỳ 12 tháng trả trong chính kỳ (không gồm khoản năm trước mang sang)."""

    def test_aia_q4_and_annual_paid_next_year(self) -> None:
        # [AIAVAD 2604-069 : 12] trả vào Kỳ 1 của tháng/quý/năm tiếp theo. Các quý giống nhau -> Q4 = tổng quý / 4.
        r = calc_aia_cvtv_12m([10.0] * 12, [1.0] * 12, fy_pct=85.0)
        q_total = r["bonus_quarterly_prod"] + r["bonus_quarterly_premier"] + r["bonus_syc"]
        expected = q_total / 4 + r["bonus_annual"]
        self.assertAlmostEqual(r["paid_next_year"], expected, places=3)
        self.assertAlmostEqual(r["total_earned"] - r["clawback_recovery"] - r["cash_paid_y1"], expected, places=3)
        self.assertGreater(r["paid_next_year"], 0.0)

    def test_chubb_al_q4_paid_in_january(self) -> None:
        # [CHH0DCEB260008V : 7] phí hỗ trợ khai thác nhóm theo quý trả kỳ Tháng 1/4/7/10 -> Q4 sang năm sau.
        r = calc_chubb_al_12m([30.0] * 12, [5] * 12, k2_ntt=85.0, al_tenure_start=15)
        self.assertAlmostEqual(r["paid_next_year"], r["ht_ktn_quarterly"] / 4, places=4)
        self.assertAlmostEqual(r["total_earned"] - r["cash_paid_y1"], r["paid_next_year"], places=4)

    def test_chubb_ar_monthly_and_quarterly_paid_in_period(self) -> None:
        # [CHH0DCEB260007V : 4-6] K2 ≥ 60%: tạm ứng trong kỳ trả của tháng/quý xét thưởng -> không lệch kỳ
        r = calc_chubb_ar_12m([25.0] * 12, [0.0] * 12, [True] * 12, k2_pct=85.0, tenure_months_start=13)
        self.assertAlmostEqual(r["total_earned"], r["cash_paid_y1"], places=4)


class TestCapAllocationPerRole(unittest.TestCase):
    """W24-04: khi trần 75% kích hoạt, hoa hồng và phần cố định của từng vai trò giữ nguyên; chỉ phần biến đổi co."""

    @classmethod
    def setUpClass(cls) -> None:
        import build_phase2 as P2
        cls.P2 = P2
        cls.base = H.song_hanh_params()

    def test_infeasible_cap_is_reported(self) -> None:
        # Ca tổng hợp của Codex: hoa hồng 70 + cố định 10 trên FYP 100 -> trần 75 không thể đạt bằng cách co phần biến đổi
        self.assertEqual(H.pool_cap_scale(total=95.0, commission=70.0, fixed=10.0, fyp_y=100.0), 0.0)
        self.assertGreater(70.0 + 10.0, H.COST_CAP_PCT_FYP)

    def test_binding_cap_preserves_commission_and_sums(self) -> None:
        # Điểm xấu nhất ở 02 (V4, ~128tr FYP/ĐL) với hoa hồng 40%: trần kích hoạt (02 ghi "40% xấu nhất 75,0%")
        m4_fpa = 1200.0 / 45
        r = self.P2.org_cost("Hybrid", 85.0, self.base, prod=128.33 / m4_fpa, region="V4", fyc_rate=0.40)
        self.assertLess(r["pool_scale"], 1.0)
        self.assertTrue(r["cap_feasible"])
        self.assertAlmostEqual(r["cost_pct"], H.COST_CAP_PCT_FYP, places=6)
        self.assertAlmostEqual(sum(r["parts"].values()), r["total"], places=6)
        # Hoa hồng 40% của 45 ĐL × 26,67tr × 12 không bị co: phần đại lý ≥ hoa hồng
        agent_part = [v for k, v in r["parts"].items() if "đại lý" in k][0]
        self.assertGreaterEqual(agent_part, r["fyp_y"] * 0.40 - 1e-6)
        # Rổ Điều 52 = thưởng ĐL sau co (không âm)
        self.assertGreaterEqual(r["art52_pct"], 0.0)

    def test_non_binding_cap_unchanged(self) -> None:
        r = self.P2.org_cost("Hybrid", 85.0, self.base)
        self.assertEqual(r["pool_scale"], 1.0)
        self.assertTrue(r["cap_feasible"])


if __name__ == "__main__":
    unittest.main()


class TestCodexLC1Findings(unittest.TestCase):
    """Long Cycle vòng 1 — findings của Codex (CODEX_LC1_REPORT.md)."""

    def test_lc1_01_chubb_partial_quarter_two_months_two_ehc(self) -> None:
        # [CHH0DCEB260007V : 5] làm 02 tháng trong quý, đạt 02 lượt EHC -> tỷ lệ thưởng quý 30%.
        # Tháng 2 và 3 của quý, FYC 8/tháng: FYC 3 tháng quy đổi 24 -> 35% × 120% (K2 85%) -> 3,36/tháng; quý = 6,72 × 30% = 2,016
        r = calc_chubb_ar_12m([0.0, 8.0, 8.0] + [0.0] * 9, [0.0] * 12, [False, True, True] + [False] * 9,
                              k2_pct=85.0, tenure_months_start=1, months_worked_first_quarter=2)
        self.assertAlmostEqual(r["bonus_hqkd_quarterly"], 2.016, places=4)

    def test_lc1_01_two_months_one_ehc_and_one_month(self) -> None:
        r = calc_chubb_ar_12m([0.0, 8.0, 8.0] + [0.0] * 9, [0.0] * 12, [False, True, False] + [False] * 9,
                              k2_pct=85.0, tenure_months_start=1, months_worked_first_quarter=2)
        self.assertAlmostEqual(r["bonus_hqkd_quarterly"], 6.72 * 0.15, places=4)   # 1 lượt EHC trong 2 tháng -> 15%
        r1 = calc_chubb_ar_12m([0.0, 0.0, 8.0] + [0.0] * 9, [0.0] * 12, [False, False, True] + [False] * 9,
                               k2_pct=85.0, tenure_months_start=1, months_worked_first_quarter=1)
        self.assertAlmostEqual(r1["bonus_hqkd_quarterly"], 3.36 * 0.30, places=4)   # 1 tháng, đạt EHC -> 30%

    def test_lc1_01_rejects_inconsistent_inputs(self) -> None:
        with self.assertRaises(ValueError):   # tháng trước gia nhập có FYC
            calc_chubb_ar_12m([5.0] * 12, [0.0] * 12, [True] * 12, k2_pct=85.0, tenure_months_start=1, months_worked_first_quarter=2)
        with self.assertRaises(ValueError):   # chỉ áp cho đại lý mới
            calc_chubb_ar_12m([0.0] + [5.0] * 11, [0.0] * 12, [False] + [True] * 11, k2_pct=85.0, tenure_months_start=13,
                              months_worked_first_quarter=2)

    def test_lc1_02_psm_quarterly_activity_uses_own_target(self) -> None:
        # [0048M01_2026 : 1-3] phí hoạt động quý theo % hoàn thành chỉ tiêu 1mAA_4mFYC, tách khỏi % đạt FYP
        import build_phase2 as P2
        base = H.song_hanh_params()
        fyp = 600.0
        # Codex LC3: thiếu % chỉ tiêu quý = UNKNOWN -> từ chối, không suy từ % FYP tháng (thay fallback cũ)
        with self.assertRaises(ValueError):
            P2.leader("Manulife", fyp, 45, 85.0, base, psm_ach=fyp / 1200.0)
        same = P2.leader("Manulife", fyp, 45, 85.0, base, psm_ach=fyp / 1200.0, psm_aa_ach=fyp / 1200.0)
        own = P2.leader("Manulife", fyp, 45, 85.0, base, psm_ach=fyp / 1200.0, psm_aa_ach=1.0)
        self.assertGreater(own["total"], same["total"])                     # chỉ tiêu quý đạt 100% thì phí hoạt động quý được trả
        # Số đã công bố không đổi: 4 nhóm chuẩn có cùng số ĐL đạt FYC ≥ 4tr với chính nó -> 100%
        self.assertAlmostEqual(P2.org_cost("Manulife", 85.0, base, mix=P2.MIX)["cost_pct"], 57.223, places=2)

    def test_lc1_06_k2_contract(self) -> None:
        import build_phase2 as P2
        base = H.song_hanh_params()
        for bad in (0.0, -1.0, float("nan"), 120.0):
            with self.assertRaises(ValueError):
                P2.org_cost("Hybrid", bad, base)


class TestCodexLC2Findings(unittest.TestCase):
    """Long Cycle vòng sửa 2 — findings của Codex (CODEX_LC2_REPORT.md)."""

    def test_lc1_02_uniform_branch_uses_own_quarterly_target(self) -> None:
        # [0048M01_2026 : 1-3]: năng suất −50% (FYC 4tr/ĐL vẫn ≥ 4tr) -> mọi ĐL vẫn đạt 1mAA_4mFYC -> chỉ tiêu quý 100%,
        # khác % đạt FYP 50%. Trước sửa, phí hoạt động quý bị tính theo 50%.
        import build_phase2 as P2
        base = H.song_hanh_params()
        half = P2.org_cost("Manulife", 85.0, base, prod=0.5)
        fyp_half = 1200.0 * 0.5
        same = P2.leader("Manulife", fyp_half, 45, 85.0, base, psm_ach=0.5, psm_aa_ach=0.5)["total"]
        own = P2.leader("Manulife", fyp_half, 45, 85.0, base, psm_ach=0.5, psm_aa_ach=1.0)["total"]
        self.assertAlmostEqual(half["parts"]["lãnh đạo khu vực"], own, places=4)
        self.assertGreater(own, same)
        self.assertAlmostEqual(P2.org_cost("Manulife", 85.0, base)["cost_pct"], 50.815, places=2)   # chuẩn không đổi

    def test_lc2_03_rejects_ryc_before_joining(self) -> None:
        with self.assertRaises(ValueError):
            calc_chubb_ar_12m([0.0, 8.0, 8.0] + [8.0] * 9, [9.0] + [0.0] * 11, [False, True, True] + [True] * 9,
                              k2_pct=85.0, tenure_months_start=1, months_worked_first_quarter=2)

    def test_lc2_04_zero_reference_is_unknown_not_zero(self) -> None:
        import build_phase2 as P2
        base = H.song_hanh_params()
        with self.assertRaises(ValueError):
            P2.org_cost("Manulife", 85.0, base, mix=[(44, 0.0), (1, 100.0)], fyc_rate=0.05)

    def test_lc2_01_html_is_self_contained_for_package_a(self) -> None:
        html = (REPO / "outputs" / "interactive" / "W24_Strategy_Lab.html").read_text(encoding="utf-8")
        self.assertNotIn('href="../client/', html)
        for f in ("01_Executive_Summary.md", "06_Pilot_Proposal.md", "07_Limitations_and_Required_Data.md"):
            self.assertIn(f'"{f}":', html)
