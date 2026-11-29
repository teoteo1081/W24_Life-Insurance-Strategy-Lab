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

    def test_compound_and_draft(self) -> None:
        self.assertEqual(B.vn_labels("Ba kịch bản (`SYNTHETIC ASSUMPTION`, 45 đại lý)"), "Ba kịch bản (*giả định tổng hợp*, 45 đại lý)")
        self.assertEqual(B.vn_labels("`ADOPT` · `ADAPT` · `AVOID` · NEED VALIDATION"), "*(áp dụng)* · *(cải tiến)* · *(tránh)* · cần kiểm chứng")
        out = B.vn_labels("DRAFT — RESEARCH USE ONLY. Điểm kiểm 75% ở Bước 2")
        self.assertIn("kiểm 75% ở Bước 2", out)
        self.assertNotIn("DRAFT", out)


if __name__ == "__main__":
    unittest.main()
