"""Line patterns and small helpers shared by the structure parser (spec 002 research R2)."""

from __future__ import annotations

import re
from dataclasses import dataclass, field

MARK = r"(?:\[\^[^\]\s]+\])"  # footnote marker left in text.md
_MARKS = re.compile(MARK)
_ROMAN = r"[IVXLC]+"

PART_RE = re.compile(rf"^(P(?:hần|HẦN)\s+(?:(?:thứ|THỨ)\s+\w+(?:\s+\w+)?|{_ROMAN}|[A-Z]|\d+)){MARK}*\s*(?:[.:–-]\s*(.*))?$")
CHAPTER_RE = re.compile(rf"^(C(?:hương|HƯƠNG)\s+(?:{_ROMAN}|\d+)[a-z]?){MARK}*(?:\s*[.:–-]\s*(.*)|\s+(.+))?$")
SECTION_RE = re.compile(rf"^((?:Tiểu mục|TIỂU MỤC|M(?:ục|ỤC))\s+(?:{_ROMAN}|\d+)[a-z]?){MARK}*(?:\s*[.:–-]\s*(.*)|\s+(.+))?$")
# The dot after the number separates a heading from a wrapped citation ("Điều 13, khoản 3 ...").
ARTICLE_RE = re.compile(rf"^Điều\s+(\d+)\s?([a-zđ]?)\s*[.:]\s*{MARK}*\s*(.*)$")
CLAUSE_RE = re.compile(rf"^(\d+)([a-zđ]?)\.\s*{MARK}*\s*(?=[^\d\s])")
POINT_RE = re.compile(rf"^([a-zđ])\)\s*{MARK}*\s*(?=\S)")
TABLE_ROW_RE = re.compile(r"^\|.*\|\s*$", re.M)

POINT_ORDER = "aăâbcdđeêghiklmnoôơpqrstuưvxy"
_USUAL_POINTS = "abcdđeghiklmnopqrstuvxy"


@dataclass
class Line:
    start: int
    end: int  # without the newline
    text: str


@dataclass
class Parsed:
    """Result of one document. `errors` block it (FR-008); `issues` are only reported."""

    nodes: list[dict] = field(default_factory=list)
    excluded_ranges: list[dict] = field(default_factory=list)
    errors: list[dict] = field(default_factory=list)
    issues: list[dict] = field(default_factory=list)


def split_lines(text: str) -> list[Line]:
    """Non-empty lines with offsets into `text`; `Line.text` has edge spaces removed and NBSP as a space."""
    out, pos = [], 0
    for raw in text.split("\n"):
        body = raw.replace("\xa0", " ").replace("\ufeff", " ").replace("\u200b", " ")
        stripped = body.strip()
        if stripped:
            start = pos + body.index(stripped)
            out.append(Line(start, start + len(stripped), stripped))
        pos += len(raw) + 1
    return out


def strip_marks(text: str) -> str:
    return " ".join(_MARKS.sub("", text).split())


def marks_in(text: str) -> list[str]:
    return list(dict.fromkeys(m[2:-1] for m in _MARKS.findall(text)))


def is_upper(text: str) -> bool:
    letters = [c for c in strip_marks(text) if c.isalpha()]
    return bool(letters) and not any(c.islower() for c in letters)


def rtrim(text: str, start: int, end: int) -> int:
    """Move `end` back over trailing whitespace."""
    while end > start and text[end - 1].isspace():
        end -= 1
    return end


def heading(line: str) -> tuple[str, str, str] | None:
    """(kind, label, title on the same line) for a Phần/Chương/Mục line, else None.

    "Chương III của Nghị định này" and "Mục 3 Chương III Luật ..." are wrapped citations: without punctuation the rest
    of the line must be upper case.
    """
    m = PART_RE.match(line)
    if m:
        return "part", " ".join(m[1].split()), m[2] or ""
    for kind, pattern in (("chapter", CHAPTER_RE), ("section", SECTION_RE)):
        m = pattern.match(line)
        if not m:
            continue
        if m[3] and not is_upper(m[3]):
            return None
        title = m[2] or m[3] or ""
        if title[:1].islower():
            return None
        label = " ".join(m[1].split())
        return ("subsection" if label.lower().startswith("tiểu") else kind), label, title
    return None


def point_follows(prev: str | None, letter: str) -> int:
    """1: next letter, 0: skips letters, -1: repeats or goes back."""
    if prev is None:
        return 1 if letter == "a" else 0
    if letter in _USUAL_POINTS and prev in _USUAL_POINTS:
        step = _USUAL_POINTS.index(letter) - _USUAL_POINTS.index(prev)
    else:
        step = (POINT_ORDER + "fjwz").index(letter) - (POINT_ORDER + "fjwz").index(prev)
    return 1 if step == 1 else (0 if step > 0 else -1)


def number_follows(prev: tuple[int, str] | None, cur: tuple[int, str]) -> int:
    """Same scale for `(number, letter)`: 12 -> 12a -> 12b -> 13."""
    if prev is None:
        return 1 if cur[0] == 1 else 0
    rank = lambda v: (v[0], POINT_ORDER.index(v[1]) + 1 if v[1] in POINT_ORDER and v[1] else 0)
    if rank(cur) <= rank(prev):
        return -1
    if cur[0] == prev[0]:
        return 1
    return 1 if cur[0] == prev[0] + 1 and not cur[1] else 0
