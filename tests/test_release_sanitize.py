"""Làm sạch bản phát hành (scripts/release_sanitize.py): bỏ comment nhưng không đụng chuỗi, template, regex hay dữ liệu."""
from __future__ import annotations

import subprocess
import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))
import release_sanitize as RS  # noqa: E402

TRICKY = r'''
const x = "{{bind:a.b}}z", h = "#glossary"; let out = null;
const a = "http://x.y/z // không phải comment"; // comment 1
const b = 'it\'s /* not */ a comment'; /* comment 2 */
const re1 = /\/\/[^/]+\//g, re2 = x.replace(/\{\{bind:([a-z_.]+)\}\}/gi, "");
const t = `dòng ${a /* c3 */ + `lồng ${b}`} // trong template ${ {k: 1}.k }`;
const d = 10 / 2 / 1; // chia, không phải regex
if (/^#(glossary|tu-dien)$/.test(h)) out = [a, b, t, d];
'''


class TestReleaseSanitize(unittest.TestCase):
    def test_strip_js_keeps_semantics(self) -> None:
        s = RS.strip_js(TRICKY)
        for gone in ("comment 1", "comment 2", "c3", "chia, không phải regex"):
            self.assertNotIn(gone, s)
        for kept in ('"http://x.y/z // không phải comment"', r"'it\'s /* not */ a comment'", r"/\/\/[^/]+\//g",
                     r"/\{\{bind:([a-z_.]+)\}\}/gi", "// trong template ${ {k: 1}.k }", "10 / 2 / 1", r"/^#(glossary|tu-dien)$/"):
            self.assertIn(kept, s)
        node = subprocess.run(["node", "-e", s + "\nconsole.log(JSON.stringify([a,b,t,d,'x'.replace(re1,'')]))"],
                              capture_output=True, text=True, encoding="utf-8")
        ref = subprocess.run(["node", "-e", TRICKY + "\nconsole.log(JSON.stringify([a,b,t,d,'x'.replace(re1,'')]))"],
                             capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(node.returncode, 0, node.stderr)
        self.assertEqual(node.stdout, ref.stdout)

    def test_public_outputs_have_no_comments_or_internal_traces(self) -> None:
        for name in ("W24_Strategy_Lab.html", "W24_Bao_Cao.html"):
            p = REPO / "outputs/public" / name
            if not p.exists():
                continue
            html = p.read_text(encoding="utf-8")
            self.assertNotIn("<!--", html, name)
            self.assertEqual(RS.internal_traces(html), [], name)

    def test_release_snapshot_only_relabels_version(self) -> None:
        snap = {"meta": {"model_version": "abc-dirty", "n": 1}, "tables": {"t": [{"model_version": "abc-dirty", "v": 2.5}]}}
        out = RS.release_snapshot(snap)
        self.assertEqual(out["meta"]["n"], 1)
        self.assertEqual(out["tables"]["t"][0]["v"], 2.5)
        self.assertNotIn("dirty", str(out))


class TestReleaseGate(unittest.TestCase):
    """C9-04: bộ kiểm phát hành phải bắt được từng trường hợp Codex tái lập (fixture ngoài thư mục phát hành)."""

    def _scan(self, html: str) -> list:
        import tempfile
        import check_public_build as C
        good = (REPO / "outputs/public/W24_Bao_Cao.html").read_text(encoding="utf-8")
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "W24_Bao_Cao.html"
            p.write_text(good.replace("</body>", html + "</body>"), encoding="utf-8")
            return C.scan(p)

    def test_catches_each_leak(self) -> None:
        if not (REPO / "outputs/public/W24_Bao_Cao.html").exists():
            self.skipTest("chưa dựng bản công khai")
        self.assertEqual(self._scan(""), [])
        for leak in ("<style>/* ghi chú */</style>", "<script>var a = 1; // ghi chú\n</script>",
                     r"<p>D:\Python\Git\repo\x.txt</p>", "<p>https://zalo.me/tj-demo</p>", "<p>SRC-REQ-001</p>"):
            self.assertNotEqual(self._scan(leak), [], leak)

    def test_default_run_requires_both_public_outputs(self) -> None:
        import check_public_build as C
        orig = C.DEFAULTS
        try:
            C.DEFAULTS = [orig[0], REPO / "outputs/public/__khong_co__.html"]
            self.assertEqual(C.main([]), 1)
        finally:
            C.DEFAULTS = orig


if __name__ == "__main__":
    unittest.main()
