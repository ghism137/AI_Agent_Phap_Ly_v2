"""Quoted text in amending documents: units inside “…” belong to the amended document, not to this one."""

from __future__ import annotations

import re
from functools import lru_cache

from .common import MARK, split_lines

_INNER = (
    ("dieu", re.compile(rf"^[“\"]?Điều\s+\d+[a-zđ]?\s*\.\s*\S")),
    ("khoan", re.compile(rf"^[“\"]?\d+[a-zđ]?\.\s*{MARK}*\s*(?=[^\d\s])")),
    ("diem", re.compile(rf"^[“\"]?[a-zđ]\)\s*{MARK}*\s*(?=\S)")),
)


def quote_spans(text: str) -> tuple[list[tuple[int, int]], list[int]]:
    """Outermost quoted spans `(start, end)` and offsets of quotes without a partner.

    An opening quote that never closes masks nothing, so one typing error cannot hide the rest of the document.
    Straight quotes count only as a block: opened at the start of a line, closed at the end of a line.
    """
    stack: list[int] = []
    pairs, lonely = [], []
    for m in re.finditer("[“”]", text):
        if m[0] == "“":
            stack.append(m.start())
        elif stack:
            pairs.append((stack.pop(), m.end()))
        else:
            lonely.append(m.start())
    lonely += stack
    opened = None
    for line in split_lines(text):
        begins = line.text.startswith('"') and opened is None
        if begins:
            opened = line.start
        body = line.text[1:] if begins else line.text
        if opened is not None and re.search(r'"\s*[.;,]*$', body):
            pairs.append((opened, line.end))
            opened = None
    outer: list[tuple[int, int]] = []
    for start, end in sorted(pairs):
        if not outer or start >= outer[-1][1]:
            outer.append((start, end))
    return outer, sorted(lonely)


@lru_cache(maxsize=4)
def _spans(text: str) -> tuple[tuple[int, int], ...]:
    return tuple(quote_spans(text)[0])


def quoted_units(text: str, start: int, end: int) -> list[tuple[str, int]]:
    """Lines that open an article, clause or point inside quoted text in `[start, end)`: places a chunk may be cut."""
    spans = [(a - start, b - start) for a, b in _spans(text)]  # of the whole text: a slice may hold half a pair
    out = []
    for line in split_lines(text[start:end]):
        if not any(a <= line.start < b for a, b in spans):
            continue
        for level, pattern in _INNER:
            if pattern.match(line.text):
                out.append((level, start + line.start))
                break
    return out
