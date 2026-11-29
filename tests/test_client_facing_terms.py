"""C19 · Khách hàng không biết mã dự án nội bộ: "W24" và "Package A" không được xuất hiện ở chữ khách nhìn thấy
(bộ tài liệu giao khách, Từ điển, chữ giao diện, chân trang/tiêu đề trang). Tên file/biến nội bộ không tính."""
import json
import re
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
BANNED = re.compile(r"\bW24\b|Package A")


def strings(x):
    if isinstance(x, str):
        yield x
    elif isinstance(x, dict):
        for v in x.values():
            yield from strings(v)
    elif isinstance(x, list):
        for v in x:
            yield from strings(v)


class TestClientFacingTerms(unittest.TestCase):
    def test_client_documents(self) -> None:
        for p in sorted((REPO / "outputs/client").glob("*.md")):
            with self.subTest(file=p.name):
                self.assertEqual(BANNED.findall(p.read_text(encoding="utf-8")), [])

    def test_ui_text_and_glossary(self) -> None:
        vi = json.loads((REPO / "web/content/vi.json").read_text(encoding="utf-8"))
        gl = json.loads((REPO / "knowledge/sources/glossary.json").read_text(encoding="utf-8"))
        for name, obj in (("vi.json", {k: v for k, v in vi.items() if k != "_doc"}), ("glossary.json", gl)):
            with self.subTest(source=name):
                self.assertEqual([s for s in strings(obj) if BANNED.search(s)], [])

    def test_public_page_chrome(self) -> None:
        html = (REPO / "outputs/public/W24_Bao_Cao.html").read_text(encoding="utf-8")
        for pat in (r"<b>W24 Strategy Lab</b>", r"— W24\"", r"Package A · ", r"W24 đề xuất", r"mô hình W24"):
            self.assertIsNone(re.search(pat, html), pat)


if __name__ == "__main__":
    unittest.main()
