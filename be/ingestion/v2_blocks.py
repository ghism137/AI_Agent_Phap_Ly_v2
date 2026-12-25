"""Cut text inside one legal unit: paragraphs, tables, formulas, sentences (spec 002 FR-006, data-model §6).

Every function works on offsets of the full text and returns places where a piece may start.
"""

from __future__ import annotations

import re
from bisect import bisect_left, bisect_right
from dataclasses import dataclass, replace

EXAMPLE_RE = re.compile(r"^[ \t]*Ví dụ(?:\s+\d+)?\s*:", re.M)
_UNIT_LINE = re.compile(r"\s*(?:\d+[a-zđ]?\.|[a-zđ]\))\s*\S")
_ITEM = re.compile(r"\s*(?:[-+–•*]\s|Ví dụ(?:\s+\d+)?\s*:|Trong đó\b|\d+(?:\.\d+)*[.)]?\s|[a-zđ]\)\s|“)")
_WHERE = re.compile(r"^\s*Trong đó\s*$|\bTrong đó\s*:")
_SEPARATOR = re.compile(r"\s*\|(?:\s*:?-+:?\s*\|)+\s*$")
_NOTE = r"\[\^[^\]\s]+\]"  # footnote marker: it belongs to the sentence or line before it
_NOTES = re.compile(r"[ \t]*" + _NOTE)
_SENTENCE = re.compile(rf"(\S+)[.!?…](?:[”\")]|\s*{_NOTE})*\s+(?=[“\"(]*([^\W\d_]))")
_SEMICOLON = re.compile(rf";(?:\s*{_NOTE})*\s+")
_SYMBOL = re.compile(r"\s*(?:[-+–•*]\s|(?:\d+[.)]\s+)?[^.;:!?=\n]{1,60}?(?:\s+là\s|\s*:[ \t]*\S))")  # "- ..", "X là .."
_ENDS = (".", ";", "!", "?", "…", "”", "|")
_DASH = re.compile(r"\s*[-+–•*]\s")
_NAME_MAX = 120  # a short line without end punctuation above a dash list names the list ("7. Tỉnh ...")
_LEAD_MAX = 300  # a longer line before a table is a paragraph, not its caption


@dataclass(frozen=True)
class Piece:
    start: int
    end: int
    method: str = "structure"
    header: str | None = None  # table header repeated in front of the piece
    warning: str | None = None

    @property
    def size(self) -> int:
        return self.end - self.start


def trim(text: str, start: int, end: int) -> tuple[int, int]:
    while end > start and text[end - 1].isspace():
        end -= 1
    while start < end and text[start].isspace():
        start += 1
    return start, end


def length(text: str, start: int, end: int) -> int:
    a, b = trim(text, start, end)
    return b - a


def bare(line: str) -> str:
    """`line` without footnote markers and trailing white space."""
    return _NOTES.sub("", line).rstrip()


def is_lead(text: str, start: int, end: int) -> bool:
    """A title, heading or sentence ending with ":": it introduces what follows."""
    return not bare(text[start:end]).endswith(_ENDS)


def pack(text: str, marks: list[int], end: int, limit: int, floor: int = 0) -> list[tuple[int, int]]:
    """Join neighbours up to `limit`. A last span under `floor` takes units back from the one before it."""
    marks = sorted(set(marks))
    starts = [marks[0]]
    for i, mark in enumerate(marks[1:], 1):
        after = marks[i + 1] if i + 1 < len(marks) else end
        if length(text, starts[-1], after) > limit:
            starts.append(mark)
    if len(starts) > 1 and end - starts[-1] < floor:
        lower = [m for m in marks if starts[-2] < m < starts[-1] and floor <= end - m <= limit and m - starts[-2] >= floor]
        if lower:
            starts[-1] = lower[-1]
    return list(zip(starts, starts[1:] + [end]))


def glue_short(text: str, spans: list[tuple[int, int]], limit: int, floor: int) -> list[tuple[int, int]]:
    """A title or short lead is not a piece of its own: join it to the span after it, which is then cut further."""
    out: list[tuple[int, int]] = []
    for a, b in spans:
        short = out and length(text, *out[-1]) < floor
        if (short and (length(text, a, b) > limit or len(out) == 1)
                and (is_lead(text, *out[-1]) or length(text, out[-1][0], b) <= limit)):
            out[-1] = (out[-1][0], b)
        else:
            out.append((a, b))
    return out


def lines_of(text: str, start: int, end: int) -> list[tuple[int, int]]:
    out, pos = [], start
    while pos < end:
        stop = text.find("\n", pos, end)
        stop = end if stop < 0 else stop
        if text[pos:stop].strip():
            out.append((pos, stop))
        pos = stop + 1
    return out


def tables(text: str, start: int, end: int) -> list[tuple[int, int]]:
    out: list[tuple[int, int]] = []
    for a, b in lines_of(text, start, end):
        line = bare(text[a:b]).lstrip()
        if not (line.startswith("|") and line.endswith("|")):
            continue
        if out and out[-1][1] + 1 == a:  # an empty line starts another table
            out[-1] = (out[-1][0], b)
        else:
            out.append((a, b))
    return out


def solids(text: str, start: int, end: int, limit: int, units: list[int]) -> list[tuple[int, int]]:
    """Parts that stay together while not longer than `limit`: an example, a formula with its "Trong đó" list, a table
    with its caption. `units` are starts of real clauses and points; they end an example or a formula."""
    lines = lines_of(text, start, end)
    found = [(a, b if b - a <= limit else _list_end(text, a, b)) for a, b in formulas(text, start, end, units)]
    stops = _stops(text, start, end, units)
    found += [(m.start(), next(s for s in stops if s > m.start())) for m in EXAMPLE_RE.finditer(text, start, end)]
    for a, b in tables(text, start, end):
        i = bisect_left(lines, (a, a))
        above = bare(text[slice(*lines[i - 1])]).lstrip() if i else ""
        if above and len(above) <= _LEAD_MAX and above[-1] not in ".|":  # "|": the last row of another table
            found.append((lines[i - 1][0], b))
        found.append((a, b))
    return [(a, b) for a, b in found if b - a <= limit]


def _stops(text: str, start: int, end: int, units: list[int]) -> list[int]:
    return sorted({m.start() for m in EXAMPLE_RE.finditer(text, start, end)} | {u for u in units if start < u < end} | {end})


def formulas(text: str, start: int, end: int, units: list[int]) -> list[tuple[int, int]]:
    """A formula and the "Trong đó" list that explains its symbols."""
    lines, found = lines_of(text, start, end), []
    stops = _stops(text, start, end, units)
    for i, (a, b) in enumerate(lines):
        if _WHERE.search(text[a:b]):
            j = i
            while j > 0 and "=" not in text[slice(*lines[j])] and i - j < 4 and lines[j][0] not in units:
                j -= 1
            if "=" in text[slice(*lines[j])]:
                found.append((lines[j][0], next(s for s in stops if s > a)))
    return found


def _list_end(text: str, start: int, end: int) -> int:
    """End of the list that explains the symbols of the formula at `start`, leaving out the text after it."""
    lines = lines_of(text, start, end)
    i = next(i for i, (a, b) in enumerate(lines) if _WHERE.search(text[a:b]))
    stop = lines[i][1]
    for a, b in lines[i + 1:]:
        if not _SYMBOL.match(text, a, b) or _WHERE.search(text[a:b]):  # prose, or the next formula
            break
        stop = b
    return stop


def outside(marks: list[int], blocks: list[tuple[int, int]]) -> list[int]:
    out, i, reach = [], 0, -1
    blocks = sorted(blocks)
    for m in sorted(set(marks)):
        while i < len(blocks) and blocks[i][0] < m:
            reach = max(reach, blocks[i][1])
            i += 1
        if m >= reach:
            out.append(m)
    return out


def paragraph_marks(text: str, start: int, end: int) -> list[int]:
    """Line starts that open a paragraph. A line after ":" belongs to the sentence that introduces it."""
    marks, lines = [], [ln for ln in lines_of(text, start, end) if bare(text[slice(*ln)])]
    in_table = {ln[0] for a, b in tables(text, start, end) for ln in lines if a < ln[0] < b}
    for (a, b), (c, d) in zip(lines, lines[1:]):
        before = bare(text[a:b])
        names_list = _DASH.match(text[c:d]) and not _DASH.match(before) and before[-1] not in ".;!?" and b - a <= _NAME_MAX
        if before.endswith(":") or names_list or c in in_table:
            continue
        if before[-1] in ".;!?”|" or _ITEM.match(text[c:d]) or text[c:d].lstrip().startswith("|"):
            marks.append(c)
    return marks


def numbered_marks(text: str, start: int, end: int) -> list[int]:
    """Lines "7. ..." outside tables: the items of an appendix list."""
    return [a for a, b in lines_of(text, start, end) if a > start and re.match(r"\s*\d+[a-zđ]?\.\s+\S", text[a:b])]


def sentence_marks(text: str, start: int, end: int) -> list[int]:
    marks = []
    for m in _SENTENCE.finditer(text, start, end):
        word = m[1].lstrip("“\"(")
        opens_line = not text[text.rfind("\n", 0, m.start()) + 1:m.start()].strip()
        if (opens_line and re.fullmatch(r"\d+[a-zđ]?|[a-zđ]", word)) or (word.isupper() and len(word) <= 2):
            continue  # "1. Người ..." or "TP. ..."
        if m.end() < end and m[2].isupper():
            marks.append(m.end())
    return marks


def semicolon_marks(text: str, start: int, end: int) -> list[int]:
    return [m.end() for m in _SEMICOLON.finditer(text, 0, end) if start < m.end() < end]


def table_pieces(text: str, start: int, end: int, limit: int) -> list[Piece]:
    """Cut between rows. The first piece counts what stands before its rows; a repeated header does not count."""
    rows = lines_of(text, start, end)
    first = next((i for i, ln in enumerate(rows) if text[slice(*ln)].strip().startswith("|")), 0)
    sep = next((i for i in range(first, min(first + 4, len(rows))) if _SEPARATOR.match(bare(text[slice(*rows[i])]))), None)
    header = text[rows[first][0]:rows[sep][1]] if sep is not None else None
    body = rows[sep + 1:] if sep is not None else rows[first:]
    if not body:
        return [Piece(start, end, "recursive", warning="chunk_above_max")]
    out = []
    for i, (a, b) in enumerate(pack(text, [start, *(r[0] for r in body[1:])], end, limit)):
        warning = "chunk_above_max" if length(text, a, b) > limit else (None if header else "table_header_unknown")
        out.append(Piece(a, b, "recursive", header if i else None, warning))
    return out


def _mixes(text: str, last: Piece, piece: Piece, bounds: list[int]) -> bool:
    """Would joining them put a part of one unit with another unit? `bounds`: start, later unit starts, end."""
    if not any(last.start < m < piece.end for m in bounds[1:-1]):
        return False
    return any(text[bounds[bisect_right(bounds, p.start) - 1]:p.start].strip()
               or text[p.end:bounds[bisect_left(bounds, p.end)]].strip() for p in (last, piece))


def merge_small(text: str, pieces: list[Piece], limit: int, floor: int, bounds: list[int] | None = None) -> list[Piece]:
    """Join a piece under `floor` to its neighbour when both fit in `limit`, never a part of a unit to another unit."""
    out: list[Piece] = []
    for p in pieces:
        last = out[-1] if out else None
        small = last and min(length(text, p.start, p.end), length(text, last.start, last.end)) < floor
        if (small and not p.header and not last.header and length(text, last.start, p.end) <= limit
                and not _mixes(text, last, p, bounds or [])):
            method = p.method if p.method != "structure" else last.method
            out[-1] = replace(last, end=p.end, method=method, warning=last.warning or p.warning)
        else:
            out.append(p)
    return out


def cut_text(text: str, start: int, end: int, limit: int, floor: int, solid_max: int, level: int = 0) -> list[Piece]:
    """Last levels: paragraphs, table rows, sentences, after ";", lines."""
    if length(text, start, end) <= limit:
        return [Piece(start, end, "recursive")]
    blocks = solids(text, start, end, max(limit, solid_max), [])
    if any(a <= start and trim(text, start, end)[1] <= b for a, b in blocks):
        return [Piece(start, end, "recursive", warning="solid_above_max")]
    big = [t for t in tables(text, start, end) if t[1] - t[0] > max(limit, solid_max)]
    if big:
        a, b = big[0]
        caption = [ln for ln in lines_of(text, start, a)][-1:]
        named = caption and caption[0][1] - caption[0][0] <= _LEAD_MAX and not bare(text[slice(*caption[0])]).endswith((".", "|"))
        head = caption[0][0] if named else a
        if length(text, start, head) < floor:
            head = start  # title
        out = cut_text(text, start, head, limit, floor, solid_max) if text[start:head].strip() else []
        out += table_pieces(text, head, b, limit)
        return out + (cut_text(text, b, end, limit, floor, solid_max) if text[b:end].strip() else [])
    alone = [a for a, _ in tables(text, start, end) if a > start]
    levels = (paragraph_marks, sentence_marks, semicolon_marks, _line_starts)
    for k in range(level, len(levels)):
        marks = outside(levels[k](text, start, end) + (alone if k == 0 else []), blocks)
        if not marks:
            continue
        out = []
        for a, b in glue_short(text, pack(text, [start, *marks], end, limit, floor), limit, floor):
            out += cut_text(text, a, b, limit, floor, solid_max, k + 1)
        return merge_small(text, out, limit, floor)
    return [Piece(start, end, "recursive", warning="chunk_above_max")]


def _line_starts(text: str, start: int, end: int) -> list[int]:
    inside = {ln[0] for a, b in tables(text, start, end) for ln in lines_of(text, a, b)}
    return [a for a, b in lines_of(text, start, end) if a > start and a not in inside and bare(text[a:b])]
