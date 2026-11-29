"""Đưa một trang HTML đã dựng sang nơi phục vụ khác mà không làm gãy link (C18, sau sự cố 0046M01/0047M01).

Sự cố: trang HTML coi là "1 file tự chứa" nhưng dữ liệu nhúng còn link tương đối `../../private/sources/...`
(DEC-22) → chép riêng file HTML sang nơi khác thì 2 PDF Manulife thành 404.

Script này:
  1. tìm MỌI tham chiếu tương đối trong trang (thuộc tính href/src và trường "url" trong dữ liệu nhúng),
  2. chép file được tham chiếu vào <đích>/assets/ và sửa tham chiếu cho khớp,
  3. thêm thẻ noindex (trang không công bố),
  4. KIỂM: không còn tham chiếu tương đối nào trỏ tới file không có ở đích;
     tùy chọn --verify-base <URL đã phục vụ>: gọi thật mọi link (PDF nguồn, tài sản) phải trả 200.
Địa chỉ nơi phục vụ chỉ truyền lúc chạy, KHÔNG ghi vào repo (repo đang công khai).

Dùng: py -3 scripts/deploy_static.py <file.html> <thư-mục-đích> [--verify-base https://.../]
      py -3 scripts/deploy_static.py --check <file.html đã triển khai>      # chỉ kiểm link gãy
"""
from __future__ import annotations

import argparse
import re
import shutil
import sys
import urllib.request
from pathlib import Path
from urllib.parse import quote, unquote, urljoin

NOINDEX = '<meta name="robots" content="noindex, nofollow">'
# tham chiếu trong thuộc tính và trong JSON nhúng; bỏ qua http(s), mailto, #, data:, và chuỗi mẫu JS (${...})
REF_RE = re.compile(r'(?P<pre>(?:\b(?:href|src)=|"url":)")(?P<ref>[^"#?]+)(?P<post>[#?][^"]*)?"')
ABS_RE = re.compile(r'"url":"(https?://[^"#?]+)')


def _is_local(ref: str) -> bool:
    return not (re.match(r"^[a-z][a-z0-9+.-]*:", ref, re.I) or ref.startswith(("//", "${")) or "${" in ref or not ref.strip())


def local_refs(html: str) -> list[str]:
    return sorted({m.group("ref") for m in REF_RE.finditer(html) if _is_local(m.group("ref"))})


def dangling(html_path: Path) -> list[str]:
    """Tham chiếu tương đối trỏ tới file không tồn tại cạnh trang — đúng loại lỗi của sự cố."""
    html = html_path.read_text(encoding="utf-8")
    return [r for r in local_refs(html) if not (html_path.parent / unquote(r)).is_file()]


def deploy(src: Path, dest_dir: Path) -> Path:
    html = src.read_text(encoding="utf-8")
    dest_dir.mkdir(parents=True, exist_ok=True)
    mapping = {}
    for ref in local_refs(html):
        f = (src.parent / unquote(ref)).resolve()
        if not f.is_file():
            raise SystemExit(f"nguồn đã gãy trước khi triển khai: {ref}")
        (dest_dir / "assets").mkdir(exist_ok=True)
        shutil.copy2(f, dest_dir / "assets" / f.name)
        mapping[ref] = "assets/" + quote(f.name)
    html = REF_RE.sub(lambda m: m.group("pre") + mapping.get(m.group("ref"), m.group("ref")) + (m.group("post") or "") + '"', html)
    if NOINDEX not in html:
        html = html.replace("<head>", "<head>\n" + NOINDEX, 1)
    out = dest_dir / "index.html"
    out.write_text(html, encoding="utf-8", newline="")
    bad = dangling(out)
    if bad:
        raise SystemExit(f"còn link gãy sau triển khai: {bad}")
    return out


def verify_live(html_path: Path, base: str) -> list[str]:
    """Gọi thật mọi link PDF nguồn (tuyệt đối) và mọi tài sản tương đối trên nơi phục vụ; trả về danh sách lỗi."""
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
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    if a.check:
        bad = dangling(Path(a.src))
        print("link gãy:", bad or "0")
        return 1 if bad else 0
    out = deploy(Path(a.src), Path(a.dest))
    print(f"đã triển khai {out} · tài sản chép kèm: {len(local_refs(Path(a.src).read_text(encoding='utf-8')))} · link gãy: 0")
    if a.verify_base:
        errs = verify_live(out, a.verify_base)
        print("kiểm link thật:", errs or "tất cả 200")
        return 1 if errs else 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
