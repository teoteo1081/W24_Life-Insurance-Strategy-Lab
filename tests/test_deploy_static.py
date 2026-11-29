"""DEC-36 · chép trang sang nơi phục vụ khác: không gãy link VÀ không lộ tài liệu chưa được duyệt công bố.
Tái lập sự cố 0046M01/0047M01 bằng trang mẫu (bản công khai thật đã hết link tương đối)."""
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))
import deploy_static as DS  # noqa: E402

PAGES = ["outputs/public/W24_Bao_Cao.html", "outputs/public/W24_Strategy_Lab.html"]


def fixture(root: Path, refs: list[str]) -> Path:
    """Repo giả: root/outputs/public/page.html tham chiếu refs; mỗi ref có file thật."""
    pub = root / "outputs" / "public"; pub.mkdir(parents=True)
    for r in refs:
        f = (pub / r).resolve(); f.parent.mkdir(parents=True, exist_ok=True); f.write_bytes(b"x")
    page = pub / "page.html"
    page.write_text("<html><head></head><body>" + "".join(f'"url":"{r}#page=1"' for r in refs) + "</body></html>", encoding="utf-8")
    return page


class TestDeployStatic(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp()); self.addCleanup(shutil.rmtree, self.tmp, True)

    def run_deploy(self, page, allow=frozenset(), **kw):
        return DS.deploy(page, self.tmp / "site", release_root=page.parent, allow=set(allow), repo=self.tmp / "repo", scan=False, **kw)

    def test_naive_copy_is_detected(self) -> None:
        """Tái lập sự cố: chỉ chép file HTML → bộ kiểm phải báo link gãy."""
        page = fixture(self.tmp / "repo", ["../../private/sources/M/0046.pdf"])
        (self.tmp / "naive").mkdir(); shutil.copy2(page, self.tmp / "naive" / "index.html")
        self.assertEqual(DS.dangling(self.tmp / "naive" / "index.html"), ["../../private/sources/M/0046.pdf"])

    def test_private_document_is_blocked_even_if_allowlisted(self) -> None:
        page = fixture(self.tmp / "repo", ["../../private/sources/M/0046.pdf"])
        with self.assertRaises(DS.Blocked):
            self.run_deploy(page, allow={"private/sources/M/0046.pdf"})
        self.assertFalse((self.tmp / "site").exists(), "BLOCKED mà vẫn ghi file")

    def test_unclassified_asset_is_blocked(self) -> None:
        page = fixture(self.tmp / "repo", ["img/chart.png"])
        with self.assertRaises(DS.Blocked):
            self.run_deploy(page)
        self.assertFalse((self.tmp / "site").exists())

    def test_credentials_are_blocked(self) -> None:
        page = fixture(self.tmp / "repo", ["kho.env"])
        with self.assertRaises(DS.Blocked):
            self.run_deploy(page, allow={"outputs/public/kho.env"})

    def test_allowlisted_asset_is_copied_and_relinked(self) -> None:
        page = fixture(self.tmp / "repo", ["img/chart.png"])
        out = self.run_deploy(page, allow={"outputs/public/img/chart.png"})
        self.assertTrue((self.tmp / "site/assets/chart.png").is_file())
        self.assertEqual(DS.dangling(out), [])
        self.assertIn(DS.NOINDEX, out.read_text(encoding="utf-8"))

    def test_dry_run_writes_nothing(self) -> None:
        page = fixture(self.tmp / "repo", ["img/chart.png"])
        inv = self.run_deploy(page, allow={"outputs/public/img/chart.png"}, dry_run=True)
        self.assertEqual(len(inv["assets"]), 1)
        self.assertFalse((self.tmp / "site").exists())

    def test_internal_build_cannot_be_released(self) -> None:
        with self.assertRaises(DS.Blocked):
            DS.deploy(REPO / "outputs/interactive/W24_Bao_Cao.html", self.tmp / "site", dry_run=True)

    def test_destination_inside_repo_is_refused(self) -> None:
        with self.assertRaises(DS.Blocked):
            DS.deploy(REPO / PAGES[0], REPO / "outputs" / "deploy_tmp")

    def test_real_public_pages_pass_scanner_and_copy_no_assets(self) -> None:
        for p in PAGES:
            with self.subTest(page=p):
                inv = DS.deploy(REPO / p, self.tmp / "site", dry_run=True)
                self.assertEqual(inv["assets"], {}, "bản công khai không được kéo theo tài nguyên nào")
                self.assertEqual(DS.local_refs((REPO / p).read_text(encoding="utf-8")), [])

    def test_template_literals_and_absolute_urls_are_not_local(self) -> None:
        html = '<a href="${f.url}#page=1">x</a><a href="https://a.b/c.pdf">y</a>"url":"../x/y.pdf#page=2"'
        self.assertEqual(DS.local_refs(html), ["../x/y.pdf"])


if __name__ == "__main__":
    unittest.main()
