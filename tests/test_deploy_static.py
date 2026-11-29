"""C18 · sự cố 0046M01/0047M01: chép riêng file HTML sang nơi phục vụ khác làm gãy link tương đối.
Test tái lập lỗi (chép tay → bộ kiểm phải bắt được đúng 2 link) và xác nhận deploy_static không để lại link gãy."""
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))
import deploy_static as DS  # noqa: E402

PAGES = ["outputs/public/W24_Bao_Cao.html", "outputs/public/W24_Strategy_Lab.html"]


class TestDeployStatic(unittest.TestCase):
    def test_naive_copy_is_detected(self) -> None:
        """Tái lập sự cố: chỉ chép file HTML → bộ kiểm phải báo link gãy (không được im lặng)."""
        src = REPO / PAGES[0]
        if not DS.local_refs(src.read_text(encoding="utf-8")):
            self.skipTest("bản dựng không còn link tương đối nào — không còn nguy cơ của sự cố này")
        with tempfile.TemporaryDirectory() as d:
            shutil.copy2(src, Path(d) / "index.html")
            bad = DS.dangling(Path(d) / "index.html")
            self.assertTrue(bad, "chép tay mà bộ kiểm không thấy link gãy")
            self.assertTrue(all("private/sources" in b for b in bad), bad)

    def test_deploy_leaves_no_dangling_links(self) -> None:
        for page in PAGES:
            with self.subTest(page=page), tempfile.TemporaryDirectory() as d:
                out = DS.deploy(REPO / page, Path(d) / "site")
                self.assertEqual(DS.dangling(out), [])
                html = out.read_text(encoding="utf-8")
                self.assertIn(DS.NOINDEX, html)
                self.assertNotIn("../../private/", html)

    def test_template_literals_and_absolute_urls_are_not_local(self) -> None:
        html = '<a href="${f.url}#page=1">x</a><a href="https://a.b/c.pdf">y</a>"url":"../x/y.pdf#page=2"'
        self.assertEqual(DS.local_refs(html), ["../x/y.pdf"])


if __name__ == "__main__":
    unittest.main()
