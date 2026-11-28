"""Giao diện "Báo cáo" (DEC-26) và lớp Editable Content web/content/vi.json.

Bản Báo cáo dùng CÙNG template, renderer, engine và dữ liệu với bản Strategy Lab (B); chỉ phủ lớp vỏ web/report/*.
Các test này khóa: nguyên văn đề bài, không gõ tay số trong vi.json, mục bắt buộc không ẩn được, mọi khóa data-i18n có chữ,
hai bản nhúng cùng một DATA, và không có link Zalo (chứa số điện thoại) trong repo / bản công khai.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))

import build_html as B  # noqa: E402
from build_client_package import anchor_brief  # noqa: E402

VI = json.loads((REPO / "web/content/vi.json").read_text(encoding="utf-8"))
OUT_B = REPO / "outputs/interactive/W24_Strategy_Lab.html"
OUT_R = REPO / "outputs/interactive/W24_Bao_Cao.html"


def embedded_data(html: str) -> dict:
    m = re.search(r"const DATA = (\{.*?\});\nconst GOLDEN", html, re.S)
    return json.loads(m.group(1).replace("<\\/", "</"))


class TestContentLayer(unittest.TestCase):
    def test_no_brief_and_no_hand_typed_business_numbers(self) -> None:
        flat = json.dumps(VI, ensure_ascii=False)
        self.assertNotIn("Bước 1: Phân tích", flat)               # đề bài chỉ đọc từ ANCHOR_SPEC.md
        texts = list(VI["text"].values()) + [x for v in VI["lists"].values() for x in v]
        for t in texts:
            body = re.sub(r"\{\{bind:[a-z_.]+\}\}", "", t)
            self.assertIsNone(re.search(r"\d+(?:[.,]\d+)?\s*(?:%|tr\b|triệu|tỷ)", body), t)   # số nghiệp vụ phải qua {{bind:…}}

    def test_required_sections_cannot_be_hidden(self) -> None:
        req = {s["id"] for s in VI["layout"]["sections"] if s.get("required")}
        self.assertTrue({"exec", "t1", "t2", "t3", "pilot"} <= req)
        bad = json.loads(json.dumps(VI)); bad["layout"]["sections"][0]["visible"] = False
        orig = B.CONTENT_VI.read_text(encoding="utf-8")
        try:
            B.CONTENT_VI.write_text(json.dumps(bad, ensure_ascii=False), encoding="utf-8")
            with self.assertRaises(SystemExit):
                B.load_content()
        finally:
            B.CONTENT_VI.write_text(orig, encoding="utf-8")

    def test_every_i18n_key_has_text(self) -> None:
        shell = (REPO / "web/report/shell.html").read_text(encoding="utf-8")
        js = (REPO / "web/report/report.js").read_text(encoding="utf-8") + (REPO / "web/template.html").read_text(encoding="utf-8")
        keys = set(re.findall(r'data-i18n(?:-aria)?="([a-z0-9_]+)"', shell)) | set(re.findall(r'(?:ctext|T)\("([a-z0-9_]+)"\)', js))
        missing = sorted(k for k in keys if k not in VI["text"])
        self.assertEqual(missing, [])
        for s in VI["layout"]["sections"]:
            if s["id"] != "exec":
                self.assertIn(f"sec_{s['id']}_eye", VI["text"])

    def test_package_a_layers_come_from_content(self) -> None:
        ex = (REPO / "outputs/client/01_Executive_Summary.md").read_text(encoding="utf-8")
        self.assertIn(f"“{anchor_brief()}”", ex)
        for x in VI["lists"]["objectives"]:
            self.assertIn(x, ex)
        self.assertIn("**② Mục tiêu kinh doanh**", ex)
        self.assertIn("**③ Cách chúng tôi làm**", ex)


class TestReportBuild(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.b = OUT_B.read_text(encoding="utf-8")
        cls.r = OUT_R.read_text(encoding="utf-8")

    def test_same_data_as_strategy_lab(self) -> None:
        self.assertEqual(embedded_data(self.b), embedded_data(self.r))

    def test_brief_verbatim_and_shell_present(self) -> None:
        a = anchor_brief()
        self.assertEqual(self.r.count(a), self.b.count(a))
        self.assertGreaterEqual(self.r.count(a), 2)
        for marker in ('id="rtop"', 'id="rdrawer"', 'id="p-pilot"', 'id="p-appx"', "body.report"):
            self.assertIn(marker, self.r)
        self.assertNotIn('id="rtop"', self.b)

    def test_no_zalo_url_in_repo_outputs(self) -> None:
        for p in [OUT_B, OUT_R, REPO / "outputs/public/W24_Strategy_Lab.html", REPO / "outputs/public/W24_Bao_Cao.html",
                  REPO / "web/content/vi.json", REPO / "web/report/shell.html", REPO / "web/report/report.js"]:
            if p.exists():
                self.assertNotRegex(p.read_text(encoding="utf-8"), r"zalo\.me/\d", p.name)

    def test_public_report_passes_public_scan(self) -> None:
        p = REPO / "outputs/public/W24_Bao_Cao.html"
        if not p.exists():
            self.skipTest("chưa dựng bản công khai Báo cáo")
        import check_public_build as C
        self.assertEqual(C.scan(p), [])

    def test_brief_guard_rejects_drift(self) -> None:
        tpl = (REPO / "web/template.html").read_text(encoding="utf-8")
        B.check_brief(tpl)
        with self.assertRaises(SystemExit):
            B.check_brief(tpl.replace("Bước 1: Phân tích", "Bước 1: phân tích", 1))


class TestC10ContentAndGlossary(unittest.TestCase):
    """C10: thuật ngữ PO yêu cầu phải có giải thích (một nguồn glossary.json); vi.json không có số gõ tay / binding sai."""

    def test_po_terms_have_glossary_entries(self) -> None:
        gl = json.loads((REPO / "knowledge/sources/glossary.json").read_text(encoding="utf-8"))["entries"]
        keys = set()
        for e in gl:
            t = re.sub(r"\s*\((AIA|Chubb|Manulife)\)$", "", e["abbr"])
            keys.update(t.split(" / ") if " / " in t else [t]); keys.update(e.get("aliases", []))
        po = ["FYP", "FYC", "APE", "ROI", "MAPA", "K2", "P13", "BAU", "MDRT", "FA", "UM", "SUM", "DM", "SM", "RD", "PSM", "FT", "PT", "HH",
              "Persistency", "Clawback", "Active Ratio", "Productivity", "Case Size", "Growth First"]
        self.assertEqual([t for t in po if t not in keys], [])

    def test_content_validation_rejects_hand_numbers_and_bad_bindings(self) -> None:
        data = {"pdfs": [1, 2], "client": {"scenarios": {"A": 1, "B": 2}}}
        B.validate_content({"text": {"a": "{{bind:pdfs.length}} văn bản, {{bind:client.scenarios.length}} kịch bản"}, "lists": {}}, data)
        for bad in ("tăng 99% doanh số", "{{bind:khong.co}}", "chuẩn hóa 4 mốc"):
            with self.assertRaises(SystemExit, msg=bad):
                B.validate_content({"text": {"a": bad}, "lists": {}}, data)


if __name__ == "__main__":
    unittest.main()
