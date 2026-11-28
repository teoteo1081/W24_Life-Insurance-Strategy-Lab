"""Public Demo (DEC-27): không engine tính, không thư viện quy tắc, không dữ liệu nghiên cứu / Package A / kho PDF / Zalo.
Bỏ qua nếu chưa dựng demo (scripts/build_demo.py cần trình duyệt)."""
from __future__ import annotations

import json
import re
import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))
DEMO = REPO / "outputs" / "demo"
FILES = ["W24_Demo_A_Bao_Cao.html", "W24_Demo_B_Strategy_Lab.html"]


class TestPublicDemo(unittest.TestCase):
    def setUp(self) -> None:
        if not all((DEMO / f).exists() for f in FILES):
            self.skipTest("chưa dựng Public Demo")

    def test_no_engine_rules_or_research_data(self) -> None:
        import build_demo as BD
        import release_sanitize as RS
        for f in FILES:
            html = (DEMO / f).read_text(encoding="utf-8")
            self.assertEqual([p for p in BD.FORBIDDEN if re.search(p, html)], [], f)
            self.assertEqual(RS.internal_traces(html), [], f)
            self.assertEqual(len(re.findall(r"<script\b", html)), 2, f)          # chỉ dữ liệu tính sẵn + demo.js
            self.assertIn('class="demo-note"', html)

    def test_payload_contains_only_precomputed_views(self) -> None:
        for f in FILES:
            html = (DEMO / f).read_text(encoding="utf-8")
            m = re.search(r"window\.DEMO = (\{.*?\});</script>", html, re.S)
            d = json.loads(m.group(1).replace("<\\/", "</"))
            self.assertEqual(set(d), {"concept", "defaults", "ctxScen", "tabs", "drec", "xk", "xc", "dnow", "dmore", "t1row", "t1detail", "t3", "gl"})
            self.assertEqual(len(d["dnow"]), 36)
            self.assertEqual(len(d["t3"]), 8)

    def test_manifest_matches_files(self) -> None:
        import hashlib
        man = json.loads((DEMO / "demo_manifest.json").read_text(encoding="utf-8"))
        for c, info in man["files"].items():
            self.assertEqual(hashlib.sha256((DEMO / info["file"]).read_text(encoding="utf-8").encode("utf-8")).hexdigest(), info["sha256"])


if __name__ == "__main__":
    unittest.main()
