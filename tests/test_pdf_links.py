"""DEC-22: 9 PDF nguồn nằm trong repo; trang HTML có link mở trang gốc cho cả 9 (R2 nếu có, không thì file trong repo)."""
import json
import re
import unittest
from pathlib import Path
from urllib.parse import unquote

REPO = Path(__file__).resolve().parents[1]


class TestPdfLinks(unittest.TestCase):
    def test_all_nine_pdfs_tracked_and_linked(self) -> None:
        pdfs = sorted((REPO / "private/sources").rglob("*.pdf"))
        self.assertEqual(len(pdfs), 9)
        for page in ("outputs/interactive/W24_Strategy_Lab.html", "outputs/public/W24_Strategy_Lab.html"):
            html = (REPO / page).read_text(encoding="utf-8")
            data = json.loads(re.search(r"const DATA = (\{.*?\});\n", html, re.S).group(1))
            self.assertEqual(len(data["pdfs"]), 9, page)
            for p in data["pdfs"]:
                with self.subTest(page=page, file=p["file_id"]):
                    if "/public/" in page:
                        # DEC-36: bản công khai chỉ được link tuyệt đối tới kho bằng chứng; văn bản chưa có trên kho → url rỗng
                        # (giao diện hiện "chưa có bản online"), KHÔNG bao giờ link tương đối vào repo / thư mục private.
                        self.assertTrue(not p["url"] or p["url"].startswith(data["evidence_base"]), p["url"])
                        continue
                    self.assertTrue(p["url"], "thiếu link mở trang gốc")   # Internal MVP giữ đủ 9 nguồn
                    if p["url"].startswith("../../"):                       # link vào repo phải trỏ tới file có thật
                        self.assertTrue((REPO / unquote(p["url"][6:])).is_file(), p["url"])

    def test_public_unlinked_sources_are_exactly_those_not_on_evidence_server(self) -> None:
        manifest = json.loads((REPO / "infra/evidence-worker/manifest.json").read_text(encoding="utf-8"))
        on_server = {sid for sid, f in manifest["files"].items() if f.get("url")}
        html = (REPO / "outputs/public/W24_Bao_Cao.html").read_text(encoding="utf-8")
        data = json.loads(re.search(r"const DATA = (\{.*?\});\n", html, re.S).group(1))
        for p in data["pdfs"]:
            with self.subTest(file=p["file_id"]):
                self.assertEqual(bool(p["url"]), p["sid"] in on_server, p)


if __name__ == "__main__":
    unittest.main()
