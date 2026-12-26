"""Split a legal document into Điều/Khoản/Điểm with stable locators (spec 002 research R2, T010).

    parse_text(text) -> list of nodes ($defs/node of structure.schema.json)
    parse_document(text) -> nodes, excluded ranges, blocking errors and issues

Pure functions: same text, same result. Offsets refer to the text passed in.
"""

from __future__ import annotations

from collections.abc import Collection, Iterable

from .amending import quote_spans, quoted_units
from .appendix import check_preface, parse_appendices
from .checks import accept, add_images, duplicate_locators, flatten, overlaps, uncovered
from .common import ARTICLE_RE, Parsed, heading, rtrim, split_lines
from .standard import parse_body
from .tail import appendix_start, find_tail, table_reason, tail_reason

PARSER_VERSION = "structure-1"
GENRES = ("standard", "amending", "consolidated")
_LONG_TAIL = 4000  # recipients and signature never need this much; more means a part was not recognised

__all__ = ["PARSER_VERSION", "Parsed", "duplicate_locators", "flatten", "overlaps", "parse_document", "parse_text",
           "quoted_units", "uncovered"]


def parse_text(text: str, genre: str = "standard") -> list[dict]:
    return parse_document(text, genre).nodes


def parse_document(text: str, genre: str = "standard", *, images: Iterable[int] = (),
                   appendix_of: Collection[str] | None = None, accepted: Iterable[dict] = ()) -> Parsed:
    """`images`: `TextDoc.images`. `appendix_of`: given for an appendix file (FR-034), the `doc_id` its heading may name:
    the parent document and the text it consolidates. `accepted`: `accepted_issues` of the meta, written by a person."""
    if genre not in GENRES:
        raise ValueError(f"unknown genre: {genre}")
    out = Parsed()
    spans, lonely = quote_spans(text)
    masked = _blank(text, spans)
    if lonely:
        problem = {"code": "quote_unbalanced", "detail": f"{len(lonely)} dấu ngoặc kép lẻ, vị trí đầu {lonely[0]}"}
        (out.errors if genre == "amending" else out.issues).append(problem)
    lines = split_lines(text)
    shown = [masked[ln.start] != "\0" for ln in lines]
    first = next((i for i, ln in enumerate(lines) if shown[i] and (ARTICLE_RE.match(ln.text) or heading(ln.text))), None)
    tail = find_tail(lines, first + 1) if first is not None else None
    after_tail = tail is not None
    search = tail if after_tail else 0
    appendix = next((i for i in range(search, len(lines)) if shown[i] and appendix_start(lines[i].text, after_tail)), None)
    if appendix is not None and first is not None and appendix < first:
        first = None  # the file is an appendix on its own; "Điều 1." inside a form is not an article
    body_end = min(i for i in (tail, appendix, len(lines)) if i is not None)
    body_stop = lines[body_end].start if body_end < len(lines) else len(text)

    start = first if first is not None else body_end
    if start > 0:
        out.nodes.append({"locator": "mo-dau", "level": "mo-dau", "label": "Mở đầu", "char_start": lines[0].start,
                          "char_end": lines[start - 1].end})
    if first is not None:
        parse_body(text, masked, lines[first:body_end], body_stop, out)
    if tail is not None:
        _exclude_tail(text, lines[tail:appendix], out)
    if appendix is not None:
        parse_appendices(text, lines[appendix:], shown[appendix:], after_tail, out)
    add_images(out, images)
    if appendix_of is not None:
        check_preface(text, out, appendix_of)
    accept(out, accepted)
    return out


def _blank(text: str, spans: list[tuple[int, int]]) -> str:
    """Replace quoted text by NUL, keeping newlines and offsets."""
    parts, pos = [], 0
    for start, end in spans:
        parts.append(text[pos:start])
        parts.append("".join("\n" if c == "\n" else "\0" for c in text[start:end]))
        pos = end
    return "".join(parts) + text[pos:]


def _exclude_tail(text: str, lines: list, out: Parsed) -> None:
    reason, start = None, lines[0].start
    for line in lines:
        found = tail_reason(line.text) or table_reason(line.text)
        if found and reason and found != reason:
            out.excluded_ranges.append({"char_start": start, "char_end": rtrim(text, start, line.start), "reason": reason})
            start = line.start
        reason = found or reason or "chu_ky"
    out.excluded_ranges.append({"char_start": start, "char_end": lines[-1].end, "reason": reason})
    size = lines[-1].end - lines[0].start
    if size > _LONG_TAIL or any(ARTICLE_RE.match(ln.text) for ln in lines):
        out.errors.append({"code": "tail_content", "detail": f"phần sau Nơi nhận/chữ ký dài {size} ký tự hoặc có Điều mà không có tên phụ lục"})
