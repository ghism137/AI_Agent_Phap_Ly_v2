"""Appendices after the signature block. Articles inside a form are content, not nodes (data-model §6)."""

from __future__ import annotations

from ..ids import appendix_locator
from .common import TABLE_ROW_RE, Line, Parsed, is_upper, marks_in, strip_marks
from .tail import APPENDIX_RE, appendix_start

_TITLE_LINES = 6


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
