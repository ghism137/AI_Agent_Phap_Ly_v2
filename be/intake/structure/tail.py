"""End of the document: recipients, signature block, appendices, and roles of the final articles."""

from __future__ import annotations

import re

from .common import ARTICLE_RE, CLAUSE_RE, MARK, Line, is_upper, strip_marks

RECIPIENTS_RE = re.compile(r"^Nơi nhận\s*:?")
_OFFICE = (
    r"BỘ TRƯỞNG|THỨ TRƯỞNG|THỦ TƯỚNG|PHÓ THỦ TƯỚNG|CHỦ TỊCH|PHÓ CHỦ TỊCH|CHÁNH ÁN|PHÓ CHÁNH ÁN|VIỆN TRƯỞNG|PHÓ VIỆN TRƯỞNG|"
    r"TỔNG GIÁM ĐỐC|PHÓ TỔNG GIÁM ĐỐC|GIÁM ĐỐC|PHÓ GIÁM ĐỐC|CHỦ NHIỆM|TỔNG KIỂM TOÁN|THỐNG ĐỐC|CỤC TRƯỞNG|TỔNG CỤC TRƯỞNG"
)
SIGNATURE_RE = re.compile(rf"^(?:(?:TM|KT|TL|TUQ|Q)\.\s*[A-ZĐÀ-Ỹ]|(?:{_OFFICE})(?:\s+[A-ZĐÀ-Ỹ ]+)?$)")
PASSED_RE = re.compile(r"^(?:Bộ luật|Luật|Pháp lệnh|Nghị quyết) này (?:đã )?được (?:Quốc hội|Ủy ban Thường vụ Quốc hội|Uỷ ban Thường vụ Quốc hội)\b.*")
CONSOLIDATED_RE = re.compile(r"^XÁC THỰC VĂN BẢN HỢP NHẤT")
APPENDIX_RE = re.compile(rf"^(?:PHỤ LỤC|Phụ lục)(?:\s+(?:SỐ\s+|số\s+)?([IVXLC]+|\d+|[A-Z])\b)?\s*{MARK}*\s*[.:–-]?\s*(.*)$")
FORM_RE = re.compile(r"^(?:MẪU|Mẫu)(?:\s+(?:SỐ|số))?\s*[.:]?\s*\d+[A-Za-z]?(?:[.:/–-].*)?$")
_LAW = r"(?:Bộ luật|Luật|Pháp lệnh|Nghị quyết|Nghị định|Thông tư(?: liên tịch)?|Quyết định)"

_TITLE_ROLES = (
    ("hieu_luc", re.compile(rf"^hiệu lực(?: thi hành)?(?:$|\s*,| và | của {_LAW} này)|điều khoản thi hành", re.I)),
    ("chuyen_tiep", re.compile(r"chuyển tiếp", re.I)),
    ("trach_nhiem", re.compile(r"trách nhiệm (?:tổ chức )?thi hành|^tổ chức thực hiện$|trách nhiệm hướng dẫn", re.I)),
)
_BODY_ROLES = (
    ("hieu_luc", re.compile(rf"{_LAW} này có hiệu lực(?: thi hành)? (?:từ|kể từ) ngày|hết hiệu lực(?: thi hành)? kể từ ngày {_LAW} này có hiệu lực")),
    ("trach_nhiem", re.compile(rf"chịu trách nhiệm (?:tổ chức )?thi hành {_LAW} này")),
)


def roman(value: str) -> int | None:
    """Number of an appendix label; None for a letter or an ill-formed numeral."""
    if value.isdigit():
        return int(value)
    digits = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100}
    if not value or any(c not in digits for c in value):
        return None
    total = 0
    for here, after in zip(value, value[1:] + " "):
        total += -digits[here] if digits.get(after, 0) > digits[here] else digits[here]
    return total


def appendix_start(line: str, after_tail: bool) -> tuple[int | None, str] | None:
    """(number, title on the same line) when the line opens an appendix.

    A citation ("Phụ lục I ban hành kèm theo ...") is not a heading: title case counts only when the line holds nothing
    else. After the signature block a form number ("Mẫu số 01") also opens an appendix.
    """
    m = APPENDIX_RE.match(line)
    if m:
        rest = m[2].strip()
        if (not rest or is_upper(rest)) and (line.startswith("PHỤ LỤC") or not rest):
            return (roman(m[1]) if m[1] else None), strip_marks(rest)
    if after_tail and FORM_RE.match(line):
        return None, strip_marks(line)
    return None


def tail_reason(line: str) -> str | None:
    if RECIPIENTS_RE.match(line):
        return "noi_nhan"
    if SIGNATURE_RE.match(line) or PASSED_RE.match(line) or CONSOLIDATED_RE.match(line):
        return "chu_ky"
    return None


def table_reason(line: str) -> str | None:
    """Word files often lay out recipients and signature as a borderless table, one row for the whole block."""
    if not (line.startswith("|") and line.endswith("|")):
        return None
    cells = [" ".join(strip_marks(c).split()) for c in line.strip("|").split("|")]
    if any(RECIPIENTS_RE.match(c) for c in cells):
        return "noi_nhan"
    signed = any("XÁC THỰC VĂN BẢN HỢP NHẤT" in c or re.match(rf"(?:TM|KT|TL|TUQ|Q)\.\s*(?:{_OFFICE}|CHÍNH PHỦ|ỦY BAN|UỶ BAN|HỘI ĐỒNG|QUỐC HỘI)", c)
                 or re.match(rf"(?:{_OFFICE})\b", c) for c in cells)
    return "chu_ky" if signed else None


def _ends_body(later: list[Line]) -> bool:
    """No article or clause follows before the first appendix; else the row belongs to a table of the body."""
    for line in later:
        if appendix_start(line.text, True):
            return True
        if ARTICLE_RE.match(line.text) or CLAUSE_RE.match(line.text):
            return False
    return True


def find_tail(lines: list[Line], first: int) -> int | None:
    """Index of the first line of the recipients/signature block, searching from line `first`."""
    for i in range(first, len(lines)):
        if tail_reason(lines[i].text) or (table_reason(lines[i].text) and _ends_body(lines[i + 1:])):
            # a consolidated text puts the issuer and an empty number before the certification line
            while i - 1 > first and re.match(r"^(?:Số\s*:|BỘ [A-ZĐÀ-Ỹ ,]+$|VĂN PHÒNG QUỐC HỘI$)", lines[i - 1].text):
                i -= 1
            return i
    return None


def provision_roles(title: str, body: str) -> list[str]:
    """FR-030. `body` must have quoted text blanked out."""
    flat = " ".join(strip_marks(body).split())
    found = {role for role, pattern in _TITLE_ROLES if pattern.search(title)}
    found |= {role for role, pattern in _BODY_ROLES if pattern.search(flat)}
    return [role for role in ("hieu_luc", "chuyen_tiep", "trach_nhiem") if role in found]
