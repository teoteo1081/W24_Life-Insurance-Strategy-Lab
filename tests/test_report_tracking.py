"""Đo lượt đọc báo cáo (GA4): repo không chứa mã đo; chỉ bản triển khai được điền, và chỉ bằng mã hợp lệ."""
import re
import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))
import deploy_static as D  # noqa: E402
import build_html as BH  # noqa: E402


class TestReportTracking(unittest.TestCase):
    def test_repo_builds_have_no_measurement_id(self) -> None:
        for f in ("outputs/public/W24_Bao_Cao.html", "outputs/interactive/W24_Bao_Cao.html"):
            html = (REPO / f).read_text(encoding="utf-8")
            self.assertEqual(html.count('<meta name="w24-ga4" content="">'), 1, f)
            self.assertEqual(html.count('<meta name="w24-ga4-host" content="">'), 1, f)
            self.assertIsNone(re.search(r"G-[A-Z0-9]{8,}", html), f)

    def test_fill_tracking(self) -> None:
        html = "<head>" + BH.TRACK_META + "</head>"
        self.assertEqual(D.fill_tracking(html, None, None), html)
        out = D.fill_tracking(html, "G-ABC12345", "example.github.io")
        self.assertIn('<meta name="w24-ga4" content="G-ABC12345">', out)
        self.assertIn('<meta name="w24-ga4-host" content="example.github.io">', out)
        for ga4, host in (("G-ABC12345", None), ("UA-1", "example.github.io"), ('G-ABC"><script>', "x.io"), ("G-ABC12345", "a b")):
            with self.assertRaises(D.Blocked):
                D.fill_tracking(html, ga4, host)
        with self.assertRaises(D.Blocked):
            D.fill_tracking("<head></head>", "G-ABC12345", "example.github.io")

    def test_script_guards(self) -> None:
        js = (REPO / "web/report/track.js").read_text(encoding="utf-8")
        self.assertIn("!navigator.webdriver", js)
        self.assertIn('location.protocol === "https:"', js)
        self.assertIn("/^[A-Za-z0-9_.-]{1,40}$/", js)   # chỉ gửi mã ngắn, không gửi chữ tự do
        self.assertIn('"w17_03_internal"', js)          # dùng chung cờ chủ trang với portfolio (cùng origin)
        self.assertIn('first("glsearch", "glossary_search", {})', js)   # ô tra thuật ngữ: chỉ ghi "có dùng", không gửi chữ gõ
        self.assertNotIn(".value", js)                                  # không đọc giá trị ô nhập nào
        self.assertIn("if (active) setInterval(tick, 1000)", js)        # không đo thời gian khi chưa bật

    def test_channel_codes_match_portfolio(self) -> None:
        """Mã ?r= của báo cáo phải gồm đủ mã kênh của portfolio, cùng loại kênh (một Sheet theo dõi chung)."""
        js = (REPO / "web/report/track.js").read_text(encoding="utf-8")
        block = js[js.index("const CHANNEL = {"):js.index("};", js.index("const CHANNEL = {"))]
        got = dict(re.findall(r'(\w+): "(\w+)"', block))
        portfolio = {"ban_be": "referral", "other": "referral", "upwork": "freelance_platform", "freelancer": "freelance_platform",
                     "fiverr": "freelance_platform", "vlance": "freelance_platform", "topcv": "job_board", "vietnamworks": "job_board",
                     "linkedin": "social", "facebook": "group", "zalo": "chat", "email": "email"}
        for k, v in portfolio.items():
            self.assertEqual(got.get(k), v, k)


if __name__ == "__main__":
    unittest.main()
