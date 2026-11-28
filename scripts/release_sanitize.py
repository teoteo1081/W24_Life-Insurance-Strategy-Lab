"""Làm sạch bản phát hành (public / giao khách) — PO addendum "Client-facing release hygiene", 2026-11-28.

Bản nội bộ (outputs/interactive) giữ nguyên comment để phát triển. Bản phát hành (outputs/public) THỰC SỰ bỏ:
  - comment HTML <!-- -->, comment CSS /* */, comment JS // và /* */ (tokenizer hiểu chuỗi '…' "…", template `…${…}…`
    và regex literal, nên không đụng vào dữ liệu hay mã);
  - nhãn phiên bản làm việc nội bộ (vd. "1ca9445-dirty") trong snapshot nhúng → RELEASE_TAG.
Không đổi chữ hiển thị, số liệu hay logic: kiểm bằng probe so toàn văn hiển thị và tự kiểm 60/60 trước/sau khi lọc.
"""
from __future__ import annotations

import re

RELEASE_TAG = "W24 · bản phát hành 2026-11-28"
# Dấu vết quy trình nội bộ không được có trong bản phát hành (check_public_build.py dùng danh sách này).
INTERNAL_PATTERNS = [r"Codex", r"\bAGY\b", r"Antigravity", r"Claude", r"Long Cycle", r"\bLC\d", r"\bC[5-9]-0\d", r"AUDIT_(?:PASS|FAIL)",
                     r"TASK_BOARD", r"PROMPT\.md", r"-dirty\b", r"Product Owner", r"wheel-check", r"\bDEC-\d{2}\b", r"(?i)claude:", r"SRC-REQ"]

_REGEX_PREV = set("(,=:[!&|?{};+-*%<>~^")
_REGEX_KW = ("return", "typeof", "case", "do", "else", "in", "of", "new", "delete", "void", "throw", "instanceof", "yield", "await")


def strip_js(src: str) -> str:
    out, i, n = [], 0, len(src)
    stack = []          # ngăn xếp template literal: mỗi phần tử = số ngoặc { đang mở trong ${…}
    last = ""           # ký tự / từ có nghĩa gần nhất (để phân biệt regex với phép chia)

    def regex_ok() -> bool:
        if not last:
            return True
        if last in _REGEX_PREV:
            return True
        return any(last.endswith(k) and (len(last) == len(k) or not (last[-len(k) - 1].isalnum() or last[-len(k) - 1] in "_$")) for k in _REGEX_KW)

    def read_template(j: int) -> int:
        """Từ sau dấu ` đọc tới ` đóng hoặc ${ (trả vị trí sau ký tự dừng)."""
        while j < n:
            c = src[j]
            if c == "\\":
                j += 2; continue
            if c == "`":
                return j + 1
            if c == "$" and j + 1 < n and src[j + 1] == "{":
                stack.append(0)
                return j + 2
            j += 1
        raise ValueError("template literal chưa đóng")

    while i < n:
        c = src[i]
        if c in "'\"":
            j = i + 1
            while j < n and src[j] != c:
                if src[j] == "\\":
                    j += 1
                if src[j] == "\n":
                    raise ValueError("chuỗi xuống dòng không hợp lệ ở vị trí %d" % i)
                j += 1
            out.append(src[i:j + 1]); i = j + 1; last = "a"; continue
        if c == "`":
            j = read_template(i + 1); out.append(src[i:j]); i = j; last = "a" if src[j - 1] == "`" else "{"; continue
        if c == "}" and stack:
            if stack[-1] == 0:
                stack.pop(); j = read_template(i + 1); out.append(src[i:j]); i = j; last = "a" if src[j - 1] == "`" else "{"; continue
            stack[-1] -= 1
        if c == "{" and stack:
            stack[-1] += 1
        if c == "/" and i + 1 < n and src[i + 1] == "/":
            j = src.find("\n", i)
            i = n if j < 0 else j
            continue
        if c == "/" and i + 1 < n and src[i + 1] == "*":
            j = src.find("*/", i + 2)
            if j < 0:
                raise ValueError("comment /* chưa đóng")
            out.append(" " if (out and not out[-1][-1:].isspace()) else "")
            i = j + 2; continue
        if c == "/" and regex_ok():
            j, cls = i + 1, False
            while j < n:
                d = src[j]
                if d == "\\":
                    j += 2; continue
                if d == "[":
                    cls = True
                elif d == "]":
                    cls = False
                elif d == "/" and not cls:
                    break
                elif d == "\n":
                    raise ValueError("regex xuống dòng ở vị trí %d" % i)
                j += 1
            j += 1
            while j < n and src[j].isalpha():
                j += 1
            out.append(src[i:j]); i = j; last = "a"; continue
        out.append(c)
        if not c.isspace():
            if c.isalnum() or c in "_$":
                last = (last if last and (last[-1].isalnum() or last[-1] in "_$") else "") + c
                last = last[-12:]
            else:
                last = c
        i += 1
    s = "".join(out)
    return re.sub(r"[ \t]+\n", "\n", re.sub(r"\n\s*\n+", "\n", s))


def strip_css(src: str) -> str:
    return re.sub(r"\n\s*\n+", "\n", re.sub(r"/\*.*?\*/", "", src, flags=re.S))


def sanitize_html(html: str) -> str:
    parts, pos = [], 0
    for m in re.finditer(r"(<script\b[^>]*>)(.*?)(</script>)|(<style\b[^>]*>)(.*?)(</style>)", html, re.S):
        parts.append(re.sub(r"<!--.*?-->", "", html[pos:m.start()], flags=re.S))
        if m.group(1):
            body = m.group(2)
            if 'type="application/json"' in m.group(1) or 'type="application/ld+json"' in m.group(1):
                parts.append(m.group(0))
            else:
                parts.append(m.group(1) + strip_js(body) + m.group(3))
        else:
            parts.append(m.group(4) + strip_css(m.group(5)) + m.group(6))
        pos = m.end()
    parts.append(re.sub(r"<!--.*?-->", "", html[pos:], flags=re.S))
    out = "".join(parts)
    # thẻ meta dành cho môi trường xem trước của công cụ phát triển — không thuộc sản phẩm
    return re.sub(r'<meta name="claude:[^"]*"[^>]*>\n?', "", out)


def release_snapshot(snap: dict) -> dict:
    """Thay nhãn phiên bản làm việc nội bộ (git hash + '-dirty') bằng nhãn phát hành; không đổi số liệu."""
    def walk(x):
        if isinstance(x, dict):
            return {k: (RELEASE_TAG if k == "model_version" else walk(v)) for k, v in x.items()}
        if isinstance(x, list):
            return [walk(v) for v in x]
        return x
    return walk(snap)


def internal_traces(text: str) -> list[str]:
    return [p for p in INTERNAL_PATTERNS if re.search(p, text)]
