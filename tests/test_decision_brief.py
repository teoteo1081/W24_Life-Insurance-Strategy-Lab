"""Trang đầu Decision Brief (Concept A) phải dùng CÙNG số và CÙNG khuyến nghị theo bối cảnh với Package A."""
from __future__ import annotations

import json

import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
HTML = [REPO / "outputs" / "interactive" / "W24_Strategy_Lab.html", REPO / "outputs" / "public" / "W24_Strategy_Lab.html"]
CN = REPO / "outputs" / "client" / "client_numbers.json"


def embedded_data(path: Path) -> dict:
    t = path.read_text(encoding="utf-8")
    assert '"client":{' in t, f"không thấy DATA.client trong {path.name}"
    s, depth = t.index('"client":') + len('"client":'), 0
    for i, ch in enumerate(t[s:], s):   # cắt đúng object JSON
        depth += ch == "{"
        depth -= ch == "}"
        if depth == 0:
            return json.loads(t[s:i + 1].replace("<\/", "</"))
    raise AssertionError("JSON không đóng")


class TestDecisionBrief(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.pkg = json.loads(CN.read_text(encoding="utf-8"))["data"]

    def test_html_uses_package_a_numbers_and_contexts(self) -> None:
        for h in HTML:
            with self.subTest(html=h.parent.name):
                c = embedded_data(h)
                self.assertEqual(c["grid"], self.pkg["grid"])
                self.assertEqual(c["contexts"], self.pkg["contexts"])
                self.assertEqual(c["payout_drop"], self.pkg["payout_drop"])

    def test_default_context_is_po_working_hypothesis(self) -> None:
        tpl = (REPO / "web" / "template.html").read_text(encoding="utf-8")
        self.assertIn('const CTX_DEFAULT = "NEW_CHANNEL";', tpl)
        self.assertEqual({c["id"] for c in self.pkg["contexts"]}, {"NEW_CHANNEL", "NEW_ENTRANT", "EXPANSION", "MATURE"})

    def test_package_a_exec_table_matches_contexts(self) -> None:
        ex = (REPO / "outputs" / "client" / "01_Executive_Summary.md").read_text(encoding="utf-8")
        for c in self.pkg["contexts"]:
            self.assertIn(c["recommendation"], ex)

    def test_first_page_has_no_rubric_score_card(self) -> None:
        tpl = (REPO / "web" / "template.html").read_text(encoding="utf-8")
        s = tpl.index("function execDetailHtml() {")
        e = tpl.index("/* ---------- Trang 0: Trả lời đề bài")
        self.assertNotIn("Điểm thiết kế (rubric DEC-19)", tpl[s:e])


if __name__ == "__main__":
    unittest.main()
