"""Stable identifiers: `doc_id`, `doc_type`, `locator`, `relation_id` (spec 002 T006, research R10).

Formats follow `specs/001-data-contract/contracts/common.schema.json`. Pure functions; input that cannot be turned
into a valid identifier raises `ValueError` instead of being guessed.
"""

from __future__ import annotations

import hashlib
import re
import unicodedata

_DOC_ID = re.compile(r"[0-9]+(_[0-9]{4})?_[A-Z0-9]+(-[A-Z0-9]+)*")
_ARTICLE = re.compile(r"([0-9]+)(đ|dd|[a-z])?")
_CLAUSE = re.compile(r"[0-9]+(đ|dd|[a-z])?")
_POINT = re.compile(r"đ|[a-z]{1,2}")


def _ascii_upper(text: str) -> str:
    text = unicodedata.normalize("NFC", text).replace("Đ", "D").replace("đ", "d")
    return "".join(c for c in unicodedata.normalize("NFD", text) if not unicodedata.combining(c)).upper()


def doc_id_from_number(official_number: str, *, year: int | None = None) -> str:
    """`145/2020/NĐ-CP` -> `145_2020_ND-CP`.

    `year` is the issue year, inserted after the number only when the number itself carries none and the document
    is not a consolidated text (`VBHN`): official letters such as `196/TANDTC-PC`.
    """
    parts = _ascii_upper(official_number).strip().split("/")
    if year is not None and len(parts) == 2 and not parts[1].startswith("VBHN"):
        parts.insert(1, str(year))
    doc_id = "_".join(parts)
    if len(parts) < 2 or not _DOC_ID.fullmatch(doc_id):
        raise ValueError(f"không dựng được doc_id từ số hiệu {official_number!r}")
    return doc_id


def doc_type_from_number(official_number: str) -> str | None:
    """Document type from the number's suffix; `None` when the number alone does not tell (QH, UBTVQH, others)."""
    suffix = _ascii_upper(official_number).strip().rsplit("/", 1)[-1]
    exact = {"ND-CP": "nghi_dinh", "QD-TTG": "quyet_dinh_ttg", "NQ-HDTP": "nghi_quyet_hdtp"}
    if suffix in exact:
        return exact[suffix]
    for prefix, doc_type in (("TTLT-", "thong_tu_lien_tich"), ("TT-", "thong_tu"), ("VBHN-", "vbhn")):
        if suffix.startswith(prefix):
            return doc_type
    return None


def _part(value: str | int, pattern: re.Pattern[str], name: str) -> str:
    text = unicodedata.normalize("NFC", str(value)).strip().lower()
    if not pattern.fullmatch(text):
        raise ValueError(f"{name} không hợp lệ: {value!r}")
    return text.replace("đ", "dd")


def locator(article: str | int | None = None, clause: str | int | None = None, point: str | None = None) -> str:
    """`d36k2pa`; `d7pa` for a point of an article without clauses; `mo-dau` when nothing is given."""
    if article is None:
        if clause is not None or point is not None:
            raise ValueError("Khoản hoặc điểm phải thuộc một Điều")
        return "mo-dau"
    out = "d" + _part(article, _ARTICLE, "Điều")
    if clause is not None:
        out += "k" + _part(clause, _CLAUSE, "Khoản")
    if point is not None:
        out += "p" + _part(point, _POINT, "điểm")
    return out


def appendix_locator(n: int) -> str:
    """Appendix number `n` (1-99) -> `pl01`."""
    if not 0 < n < 100:
        raise ValueError(f"số phụ lục không hợp lệ: {n}")
    return f"pl{n:02d}"


def relation_id(
    type_: str, source_doc_id: str, source_locator: str | None, target_doc_id: str, target_locator: str | None
) -> str:
    """First 16 hex characters of sha256 of `type|source#locator|target#locator` (data-model.md §5, step 3).

    A `None` locator (the whole document) is written as an empty string.
    """
    key = f"{type_}|{source_doc_id}#{source_locator or ''}|{target_doc_id}#{target_locator or ''}"
    return hashlib.sha256(key.encode("utf-8")).hexdigest()[:16]
