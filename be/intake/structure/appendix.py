"""Appendices after the signature block. Articles inside a form are content, not nodes (data-model §6)."""

from __future__ import annotations

import re
from collections.abc import Collection

from ..ids import appendix_locator, doc_id_from_number
from .common import MARK, TABLE_ROW_RE, Line, Parsed, is_upper, marks_in, strip_marks
from .tail import APPENDIX_RE, appendix_start

_TITLE_LINES = 6
_NUMBER = r"\d+\s*/\s*[\w/-]*[^\W\d_][\w/-]*"
_DATE = r"ngày\s+\d{0,2}\s*tháng\s+\d{0,2}\s*năm\s+\d{4}"
_ATTACHED = re.compile(
    rf"\(\s*(?:Ban hành\s+)?kèm theo\b(?:số\s*:|\.(?!\s)|[^()|.;:]){{1,300}}\)|"
    rf"(?:Ban hành\s+)?kèm theo\s[^\d\n|]{{1,40}}số\s*:?\s*{_NUMBER}(?:\s+{_DATE})?(?:\s+của\s[^\n|.;:\d]*)?", re.I)
_LETTERHEAD = re.compile(
    rf"CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM|Độc lập\s*-\s*Tự do\s*-\s*Hạnh phúc|(?:Luật\s+)?số\s*:\s*(?:{_NUMBER}|/[\w/-]+)|"
    rf"(?:(?:Hà Nội|(?:TP\.|Thành phố)\s*Hồ Chí Minh)\s*,\s*)?{_DATE}", re.I)
_ISSUERS = frozenset(name.strip() for name in """
    QUỐC HỘI; ỦY BAN THƯỜNG VỤ QUỐC HỘI; VĂN PHÒNG QUỐC HỘI; CHÍNH PHỦ; THỦ TƯỚNG CHÍNH PHỦ; VĂN PHÒNG CHÍNH PHỦ;
    THANH TRA CHÍNH PHỦ; TÒA ÁN NHÂN DÂN TỐI CAO; HỘI ĐỒNG THẨM PHÁN; HỘI ĐỒNG THẨM PHÁN TÒA ÁN NHÂN DÂN TỐI CAO;
    VIỆN KIỂM SÁT NHÂN DÂN TỐI CAO; NGÂN HÀNG NHÀ NƯỚC VIỆT NAM; BẢO HIỂM XÃ HỘI VIỆT NAM; TỔNG LIÊN ĐOÀN LAO ĐỘNG VIỆT NAM;
    BỘ LAO ĐỘNG - THƯƠNG BINH VÀ XÃ HỘI; BỘ NỘI VỤ; BỘ TƯ PHÁP; BỘ TÀI CHÍNH; BỘ CÔNG AN; BỘ QUỐC PHÒNG; BỘ Y TẾ;
    BỘ XÂY DỰNG; BỘ CÔNG THƯƠNG; BỘ NGOẠI GIAO; BỘ GIÁO DỤC VÀ ĐÀO TẠO; BỘ KHOA HỌC VÀ CÔNG NGHỆ; BỘ GIAO THÔNG VẬN TẢI;
    BỘ NÔNG NGHIỆP VÀ MÔI TRƯỜNG; BỘ NÔNG NGHIỆP VÀ PHÁT TRIỂN NÔNG THÔN; BỘ TÀI NGUYÊN VÀ MÔI TRƯỜNG;
    BỘ KẾ HOẠCH VÀ ĐẦU TƯ; BỘ THÔNG TIN VÀ TRUYỀN THÔNG; BỘ VĂN HÓA, THỂ THAO VÀ DU LỊCH; BỘ DÂN TỘC VÀ TÔN GIÁO
""".replace("\n", " ").split(";"))
_SPELLING = (("–", "-"), ("—", "-"), ("|", "\n"), ("OÀ", "ÒA"), ("Oà", "Òa"), ("oà", "òa"), ("OÁ", "ÓA"), ("oá", "óa"), ("UỶ", "ỦY"), ("uỷ", "ủy"))


def parse_appendices(text: str, lines: list[Line], shown: list[bool], after_tail: bool, out: Parsed) -> None:
    opened: list[tuple[int, int, str]] = []  # line index, number, title on the heading line
    form_mode = not APPENDIX_RE.match(lines[0].text)
    for i, line in enumerate(lines):
        found = appendix_start(line.text, after_tail and form_mode) if shown[i] else None
        if not found:
            continue
        number, title = found
        last = opened[-1][1] if opened else 0
        if opened and number is not None and number <= last:
            out.issues.append({"code": "appendix_order", "detail": f"phụ lục {number} đứng sau phụ lục {last}"})
            continue
        if opened and number is None and not form_mode:
            continue  # the word alone inside an open appendix: running title or table heading
        if number is not None and number != last + 1:
            out.issues.append({"code": "appendix_order", "detail": f"phụ lục {number} đứng sau phụ lục {last}"})
        opened.append((i, number or last + 1, title))
    for k, (i, number, title) in enumerate(opened):
        stop = opened[k + 1][0] if k + 1 < len(opened) else len(lines)
        start, end = lines[i].start, lines[stop - 1].end
        node = {"locator": appendix_locator(number), "level": "phu-luc", "label": _label(lines[i].text, title),
                "char_start": start, "char_end": end}
        name = _title(lines[i + 1:stop], title)
        if name:
            node["title"] = name
        if marks_in(text[start:end]):
            node["footnotes"] = marks_in(text[start:end])
        if TABLE_ROW_RE.search(text[start:end]):
            node["has_table"] = True
        out.nodes.append(node)


def _label(line: str, title: str) -> str:
    line = strip_marks(line)
    return (line.removesuffix(title).rstrip(" .:–-") if title != line else line) or line


def _title(lines: list[Line], title: str) -> str:
    """Upper-case lines right under the heading."""
    parts = [title] if title else []
    for line in lines[:_TITLE_LINES]:
        if not is_upper(line.text) or line.text.startswith("|"):
            break
        parts.append(line.text)
    return strip_marks(" ".join(parts))


def check_preface(text: str, parsed: Parsed, parents: Collection[str]) -> None:
    """What stands before the heading of an appendix file (FR-034): only a letterhead and the "kèm theo" line may."""
    before = next((n for n in parsed.nodes if n["level"] == "mo-dau"), None)
    if not before or not any(n["level"] == "phu-luc" for n in parsed.nodes):
        return
    raw = re.sub(MARK, "", text[before["char_start"]:before["char_end"]])
    for old, new in _SPELLING:
        raw = raw.replace(old, new)
    attached = [m[0] for m in _ATTACHED.finditer(raw)]
    rest = _LETTERHEAD.sub("\n", _ATTACHED.sub("\n", raw))
    lines = [" ".join(line.split()).strip(" -_*.:").upper() for line in rest.split("\n")]
    strange = [line for line in lines if re.search(r"[^\W_]", line) and line not in _ISSUERS]
    if strange:
        parsed.errors.append({"code": "appendix_preface", "detail": f"{len(strange)} dòng chữ lạ trước tên phụ lục"})
    else:
        parsed.issues.append({"code": "appendix_preface", "detail": "phần đầu trang trước tên phụ lục không thành chunk"})
    for number in [m[0] for line in attached if (m := re.search(_NUMBER, line))]:
        number = "".join(number.split())
        try:
            named = doc_id_from_number(number)
        except ValueError:
            named = None
        if named not in parents:
            parsed.errors.append({"code": "appendix_parent_mismatch", "detail": f"dòng kèm theo ghi số {number}, khác văn bản mẹ"})
