"""Chép một trang công khai đã dựng sang nơi phục vụ khác — mặc định TỪ CHỐI (DEC-36).

Bối cảnh: sự cố 0046M01/0047M01. Chép riêng file HTML làm gãy 2 link tương đối. Nhưng nếu tự động chép kèm
mọi file được tham chiếu thì có thể đưa tài liệu nội bộ ra ngoài. Vì vậy script này:

  * chỉ nhận trang nằm trong thư mục phát hành công khai `outputs/public/` (không nhận bản nội bộ),
  * bắt trang qua trình quét có sẵn `check_public_build.scan` (secret, đường dẫn cục bộ, thư mục private, dấu vết nội bộ),
  * mọi tham chiếu tương đối phải nằm trong danh sách duyệt `check_public_build.RELEASE_ASSETS` (mặc định RỖNG),
    không bao giờ được nằm trong `private/` hay có dạng credentials (.env, khóa, token) — gặp là BLOCKED, không chép gì,
  * `--dry-run`: in bản kê phát hành (trang, tài nguyên sẽ chép, tham chiếu bị chặn, link ngoài) mà không ghi file,
  * chỉ ghi vào <đích>/index.html và <đích>/assets/<tên file>, đích không được nằm trong repo,
  * `--verify-base <URL>`: sau khi đã phục vụ, gọi thật mọi link PDF nguồn và tài nguyên → phải 200.

Thẻ noindex chỉ xin máy tìm kiếm không lập chỉ mục — KHÔNG phải kiểm soát truy cập: ai có link vẫn mở được.
Địa chỉ nơi phục vụ chỉ truyền lúc chạy, KHÔNG ghi vào repo (repo đang công khai).

Đo lượt đọc (GA4): bản dựng trong repo để trống mã đo; `--ga4 G-XXXX --ga4-host <host>` điền vào bản triển khai
(mã đo không bao giờ ghi vào repo W24). Không truyền thì trang triển khai không đo gì.

Dùng: py -3 scripts/deploy_static.py <outputs/public/x.html> <thư-mục-đích> [--dry-run] [--verify-base URL] [--ga4 ID --ga4-host HOST]
      py -3 scripts/deploy_static.py --check <file.html đã triển khai>      # chỉ kiểm link gãy
Mã thoát: 0 đạt · 1 link gãy / kiểm thật lỗi · 2 BLOCKED (chính sách phát hành)
"""
from __future__ import annotations

import argparse
import re
import shutil
import sys
import urllib.request
from pathlib import Path
from urllib.parse import quote, unquote, urljoin

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))
import check_public_build as CPB  # noqa: E402  (trình quét phát hành có sẵn — nguồn duy nhất của danh sách duyệt)

PUBLIC_DIR = REPO / "outputs" / "public"
NOINDEX = '<meta name="robots" content="noindex, nofollow">'
REF_RE = re.compile(r'(?P<pre>(?:\b(?:href|src)=|"url":)")(?P<ref>[^"#?]+)(?P<post>[#?][^"]*)?"')
ABS_RE = re.compile(r'"url":"(https?://[^"#?]+)')
GA4_ID_RE = re.compile(r"^G-[A-Z0-9]{6,12}$")
GA4_HOST_RE = re.compile(r"^[a-z0-9.-]{3,80}$")
SECRET_NAME_RE = re.compile(r"(^|[._-])(env|secret|token|key|credential|password)s?([._-]|$)|\.(pem|key|p12|pfx)$", re.I)


class Blocked(Exception):
    """Vi phạm chính sách phát hành — không được chép."""


def _is_local(ref: str) -> bool:
    return not (re.match(r"^[a-z][a-z0-9+.-]*:", ref, re.I) or ref.startswith(("//", "${")) or "${" in ref or not ref.strip())


def local_refs(html: str) -> list[str]:
    return sorted({m.group("ref") for m in REF_RE.finditer(html) if _is_local(m.group("ref"))})


def dangling(html_path: Path) -> list[str]:
    """Tham chiếu tương đối trỏ tới file không tồn tại cạnh trang — đúng loại lỗi của sự cố."""
    html = html_path.read_text(encoding="utf-8")
    return [r for r in local_refs(html) if not (html_path.parent / unquote(r)).is_file()]


def inventory(src: Path, *, release_root: Path = PUBLIC_DIR, allow: set | None = None, repo: Path = REPO, scan: bool = True) -> dict:
    """Bản kê phát hành. Không ghi gì. Ném Blocked nếu vi phạm chính sách."""
    allow = CPB.RELEASE_ASSETS if allow is None else allow
    src = src.resolve()
    if release_root.resolve() not in src.parents:
        raise Blocked(f"chỉ được phát hành trang trong {release_root} (bản nội bộ không được chép ra ngoài): {src}")
    if scan:
        errs = CPB.scan(src)
        if errs:
            raise Blocked("trình quét bản công khai báo lỗi: " + "; ".join(errs))
    html = src.read_text(encoding="utf-8")
    assets, blocked = {}, []
    for ref in local_refs(html):
        f = (src.parent / unquote(ref)).resolve()
        try:
            rel = f.relative_to(repo.resolve()).as_posix()
        except ValueError:
            blocked.append(f"{ref} → ngoài repo"); continue
        if "private" in Path(rel).parts or SECRET_NAME_RE.search(f.name):
            blocked.append(f"{ref} → {rel} (thư mục private / dạng credentials — luôn cấm)")
        elif rel not in allow:
            blocked.append(f"{ref} → {rel} (chưa có trong RELEASE_ASSETS — chưa được duyệt công bố)")
        elif not f.is_file():
            blocked.append(f"{ref} → {rel} (không tồn tại)")
        else:
            assets[ref] = f
    if blocked:
        raise Blocked("tham chiếu bị chặn: " + " | ".join(blocked))
    return {"page": src, "assets": assets, "external": sorted(set(ABS_RE.findall(html)))}


def fill_tracking(html: str, ga4: str | None, host: str | None) -> str:
    """Điền mã đo GA4 + host vào 2 thẻ meta trống của bản Báo cáo. Không truyền ⇒ giữ trống (không đo)."""
    if not ga4 and not host:
        return html
    if not (ga4 and host and GA4_ID_RE.match(ga4) and GA4_HOST_RE.match(host)):
        raise Blocked(f"--ga4 / --ga4-host không hợp lệ: {ga4!r} {host!r}")
    for name, val in (("w24-ga4", ga4), ("w24-ga4-host", host)):
        tag = f'<meta name="{name}" content="">'
        if html.count(tag) != 1:
            raise Blocked(f"trang không có đúng 1 thẻ {tag} để điền mã đo")
        html = html.replace(tag, f'<meta name="{name}" content="{val}">')
    return html


def deploy(src: Path, dest_dir: Path, *, dry_run: bool = False, ga4: str | None = None, ga4_host: str | None = None, **kw) -> Path | dict:
    inv = inventory(src, **kw)
    dest_dir = dest_dir.resolve()
    if REPO.resolve() == dest_dir or REPO.resolve() in dest_dir.parents:
        raise Blocked(f"đích không được nằm trong repo W24: {dest_dir}")
    html = fill_tracking(Path(src).read_text(encoding="utf-8"), ga4, ga4_host)
    if dry_run:
        return inv
    mapping = {}
    for ref, f in inv["assets"].items():
        (dest_dir / "assets").mkdir(parents=True, exist_ok=True)
        shutil.copy2(f, dest_dir / "assets" / f.name)
        mapping[ref] = "assets/" + quote(f.name)
    html = REF_RE.sub(lambda m: m.group("pre") + mapping.get(m.group("ref"), m.group("ref")) + (m.group("post") or "") + '"', html)
    if NOINDEX not in html:
        html = html.replace("<head>", "<head>\n" + NOINDEX, 1)
    dest_dir.mkdir(parents=True, exist_ok=True)
    out = dest_dir / "index.html"
    out.write_text(html, encoding="utf-8", newline="")
    bad = dangling(out)
    if bad:
        raise SystemExit(f"còn link gãy sau triển khai: {bad}")
    return out


def verify_live(html_path: Path, base: str) -> list[str]:
    html = html_path.read_text(encoding="utf-8")
    urls = sorted(set(ABS_RE.findall(html)) | {urljoin(base, r) for r in local_refs(html)})
    errs = []
    for u in urls:
        try:
            req = urllib.request.Request(u, method="HEAD", headers={"User-Agent": "w24-deploy-check"})
            code = urllib.request.urlopen(req, timeout=20).status
        except Exception as e:  # noqa: BLE001
            code = getattr(e, "code", str(e))
        if code != 200:
            errs.append(f"{code} {u}")
    return errs


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("dest", nargs="?")
    ap.add_argument("--verify-base")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--ga4")
    ap.add_argument("--ga4-host")
    a = ap.parse_args()
    if a.check:
        bad = dangling(Path(a.src))
        print("link gãy:", bad or "0")
        return 1 if bad else 0
    try:
        res = deploy(Path(a.src), Path(a.dest or "."), dry_run=a.dry_run, ga4=a.ga4, ga4_host=a.ga4_host)
    except Blocked as e:
        print("BLOCKED —", e)
        return 2
    if a.dry_run:
        print(f"BẢN KÊ PHÁT HÀNH (dry-run, chưa ghi gì)\n  trang: {res['page']}\n  tài nguyên sẽ chép: {[str(p) for p in res['assets'].values()] or 'không có'}"
              f"\n  link ngoài (kho bằng chứng…): {len(res['external'])}\n  lưu ý: noindex không phải kiểm soát truy cập")
        return 0
    print(f"đã triển khai {res} · tài nguyên chép kèm: 0 ngoài danh sách duyệt · link gãy: 0")
    if a.verify_base:
        errs = verify_live(res, a.verify_base)
        print("kiểm link thật:", errs or "tất cả 200")
        return 1 if errs else 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
