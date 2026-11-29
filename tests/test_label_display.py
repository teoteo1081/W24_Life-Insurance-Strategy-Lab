"""C19 · Quyết định A (TJ 2026-11-29): nhãn phân loại hiển thị tiếng Việt, nghĩa giữ nguyên.
Bộ tài liệu (Python vn_labels) và trang báo cáo (report.js LABEL_VI) phải dùng cùng bảng nhãn; chỉ thay nhãn đứng riêng."""
import re
import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))
import build_client_package as B  # noqa: E402


class TestLabelDisplay(unittest.TestCase):
    def test_python_and_page_share_label_table(self) -> None:
        js = (REPO / "web/report/report.js").read_text(encoding="utf-8")
        block = js[js.index("const LABEL_VI = ["):js.index("const LABEL_RE")]
        pairs = re.findall(r'\["([A-Z_ ]+)", "([^"]+)"\]', block)
        self.assertEqual(pairs, list(B.LABEL_VI))

    def test_unknown_never_becomes_number(self) -> None:
        self.assertEqual(B.vn_labels("ROI thực tế = `UNKNOWN`."), "ROI thực tế = *(chưa có dữ liệu)*.")

    def test_only_standalone_labels(self) -> None:
        for s in ("préUNKNOWN", "UNKNOWN2", "[UNKNOWN : 7]", "giả định A1, A7", "[AIAVAD 2604-069 : 3]", "PROPOSALS"):
            self.assertEqual(B.vn_labels(s), s, s)

    def test_combining_marks_are_part_of_word(self) -> None:
        for s in ("pre\u0301UNKNOWN", "UNKNOWN\u0301", "\u0915\u093cUNKNOWN"):   # NFD; dấu Devanagari U+093C
            self.assertEqual(B.vn_labels(s), s, repr(s))
        self.assertEqual(B.vn_labels("SOURCE_CLAIM · SOURCE CLAIM"), "nguồn chưa đối chiếu toàn văn · nguồn chưa đối chiếu toàn văn")

    def test_page_translator_same_cases(self) -> None:
        """Chạy đúng đoạn LABEL_VI…vnText của report.js bằng Node với cùng ca biên."""
        import json as _json, shutil, subprocess
        node = shutil.which("node")
        if not node:
            self.fail("thiếu Node — không được báo PASS khi chưa chạy kiểm tra bản web")
        js = (REPO / "web/report/report.js").read_text(encoding="utf-8")
        code = js[js.index("const LABEL_VI = ["):js.index("function vnLabels")]
        cases = {"préUNKNOWN": "préUNKNOWN", "pre\u0301UNKNOWN": "pre\u0301UNKNOWN", "UNKNOWN2": "UNKNOWN2", "[UNKNOWN : 7]": "[UNKNOWN : 7]",
                 "giả định A1, A7": "giả định A1, A7", "ROI = UNKNOWN.": "ROI = chưa có dữ liệu.",
                 "(SYNTHETIC ASSUMPTION)": "(giả định tổng hợp)", "SOURCE CLAIM": "nguồn chưa đối chiếu toàn văn",
                 "SOURCE_CLAIM": "nguồn chưa đối chiếu toàn văn", "UNKNOWŃ": "UNKNOWŃ", "क़UNKNOWN": "क़UNKNOWN"}
        prog = code + "\nconst C = " + _json.dumps(cases, ensure_ascii=False) + ";\nconst out = {}; for (const k in C) out[k] = vnText(k);\n" \
            "const d = vnText('DRAFT — RESEARCH USE ONLY. Điểm kiểm 75% ở Bước 2'); out.__draft = d;\nprocess.stdout.write(JSON.stringify(out));"
        r = subprocess.run([node, "-e", prog], capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(r.returncode, 0, r.stderr)
        got = _json.loads(r.stdout)
        for k, v in cases.items():
            self.assertEqual(got[k], v, k)
        self.assertIn("kiểm 75% ở Bước 2", got["__draft"])
        self.assertNotIn("DRAFT", got["__draft"])

    def test_compound_and_draft(self) -> None:
        self.assertEqual(B.vn_labels("Ba kịch bản (`SYNTHETIC ASSUMPTION`, 45 đại lý)"), "Ba kịch bản (*giả định tổng hợp*, 45 đại lý)")
        self.assertEqual(B.vn_labels("`ADOPT` · `ADAPT` · `AVOID` · NEED VALIDATION"), "*(áp dụng)* · *(cải tiến)* · *(tránh)* · cần kiểm chứng")
        out = B.vn_labels("DRAFT — RESEARCH USE ONLY. Điểm kiểm 75% ở Bước 2")
        self.assertIn("kiểm 75% ở Bước 2", out)
        self.assertNotIn("DRAFT", out)


if __name__ == "__main__":
    unittest.main()
