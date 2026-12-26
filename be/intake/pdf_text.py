"""Text of a PDF that has a usable text layer, cleaned as spec 002 research R5 allows and no further.

Cleaning only drops page furniture (recorded in `removed_lines`), joins lines broken inside a sentence and
normalizes characters. Extracted characters = `text` + `removed_lines` (whitespace ignored), else `ValueError`.

Furniture is dropped only at a page edge: an Official Gazette header; a line repeated at that edge on at least 3
pages and 40 % of pages (never on page 1, never a line that ends like a sentence or opens a unit); a page number.
A bare number is a page number only when `number - page` agrees with another page within 2 pages and that offset is
either the most common one or restarts at 1 or 2 (appendix). Otherwise it is kept and reported as
`page_number_uncertain:<page>` (it may be a table row number).

Line B is joined to line A when all hold: A is nearly full (>= 70 % of the 90th percentile line length, at least 45
characters) or ends with a comma; A does not end a sentence or clause (`. : ; ! ?`); B does not open a Phần,
Chương, Mục, Điều, Khoản, point, dash, "Ví dụ", "Nơi nhận" or appendix; neither is a bare number, an all-capitals
line or part of a table; after a line opening an Điều, B starts with a lower-case letter. Tables are left as the
raw lines (`pdf_table_raw`).
"""

from __future__ import annotations

import io
import math
import re
from collections import Counter
from pathlib import Path

from intake.file_kind import _VI_ONLY, page_kind
from intake.pdf_footnotes import Fragment, place_box, split_footnotes
from intake.textdoc import TextDoc, normalize_text

_GAZETTE = re.compile(r"^(\d{1,4} )?CÔNG BÁO ?/ ?Số\b.*?/ ?Ngày ?\d[\d ./-]*?( \d{1,4})?$", re.I)
_PAGE_WORD = re.compile(r"^Trang \d{1,4}( ?/ ?\d{1,4})?$", re.I)
_NUMBER = re.compile(r"^[-–]? ?(\d{1,4}) ?[-–]?$")
_DIVISION = re.compile(
    r"^[“\"]?(?:(?:Phần|PHẦN) (?:(?:thứ|THỨ) \w+|[IVXLC]+|\d+)|(?:Chương|CHƯƠNG) (?:[IVXLC]+|\d+)"
    r"|(?:Mục|MỤC|Tiểu mục|TIỂU MỤC) \d+)(?![\w])"
)
_OTHER_HEADING = re.compile(r"^[“\"]?(?:Điều \d+[a-zđ]?\.|PHỤ LỤC\b|Nơi nhận\b)")
_ITEM = re.compile(r"^[“\"]?(?:\d{1,3}(?:\.\d{1,3})*[.)](?: |$|\[\^)|[a-zđ]{1,2}\)|[-+–—•*]|Ví dụ(?: \d+)? ?:)")
_ARTICLE = re.compile(r"^[“\"]?Điều \d+[a-zđ]?\.")
_SENTENCE_END = re.compile(r"[.:;!?][”\")\]]*$")
_TABLE_HEAD = re.compile(r"^(STT|Số TT|TT)( \S|$)")
_MARKS = re.compile(r"\[\^\d+\]")
_EDGE = 3
_PYPDF_MIN = (7, 2)  # 7.0 puts spaces inside words ("tai n ạn"), which no later check can see


def has_text_layer(pages: list[str]) -> bool:
    """At least 200 letters a page on average and 1 % of them used only by Vietnamese (research R5)."""
    letters = [ch for page in pages for ch in normalize_text(page) if ch.isalpha()]
    if not pages or len(letters) / len(pages) < 200:
        return False
    return len(_VI_ONLY.findall("".join(letters))) / len(letters) >= 0.01


def _furniture(pages: list[list[str]]) -> tuple[dict[tuple[int, int], str], list[str]]:
    """`{(page index, line index): reason}` of the lines to drop, and warnings about numbers that were kept."""
    removed: dict[tuple[int, int], str] = {}
    filled = [[i for i, line in enumerate(lines) if line] for lines in pages]

    def edge(page: int, zone: str, size: int) -> list[int]:
        left = [i for i in filled[page] if (page, i) not in removed]
        return left[:size] if zone == "dau_trang" else left[::-1][:size]

    for page, lines in enumerate(pages):
        ends = filled[page][:_EDGE] + filled[page][-_EDGE:]
        for i in dict.fromkeys(ends):
            position = filled[page].index(i)
            zone = "chan_trang" if len(filled[page]) - 1 - position < position else "dau_trang"
            if _GAZETTE.match(lines[i]):
                removed[page, i] = zone
            elif _PAGE_WORD.match(lines[i]):
                removed[page, i] = "so_trang"

    needed = max(3, math.ceil(0.4 * len(pages)))
    for zone in ("dau_trang", "chan_trang"):
        seen = Counter(line for p, lines in enumerate(pages) for line in {lines[i] for i in edge(p, zone, 2)})
        repeated = {
            line for line, count in seen.items()
            if count >= needed and sum(c.isalpha() for c in line) >= 5
            and not (_is_heading(line) or _ITEM.match(line) or _SENTENCE_END.search(line))
        }
        for page in range(1, len(pages)):
            for i in edge(page, zone, 2):
                if pages[page][i] not in repeated:
                    break
                removed[page, i] = zone

    warnings = []
    for zone in ("dau_trang", "chan_trang"):
        found: dict[int, tuple[int, int]] = {}  # page -> (line, number)
        for page, lines in enumerate(pages):
            for i in edge(page, zone, 1):
                if match := _NUMBER.match(lines[i]):
                    found[page] = (i, int(match[1]))
        offsets = {page: number - page - 1 for page, (_, number) in found.items()}
        near = {
            page: offset for page, offset in offsets.items()
            if any(offsets.get(page + step) == offset for step in (-2, -1, 1, 2))
        }
        counts = Counter(near.values()).most_common(2)
        main = counts[0][0] if counts and (len(counts) == 1 or counts[0][1] > counts[1][1]) else None
        first: dict[int, int] = {}  # offset -> smallest number of the run that the page belongs to
        for page in sorted(near):
            offset = near[page]
            previous = next((p for p in (page - 1, page - 2) if near.get(p) == offset), None)
            first[page] = found[page][1] if previous is None else first[previous]
        for page, (i, _) in found.items():
            if page in near and (near[page] == main or first[page] <= 2):
                removed[page, i] = "so_trang"
            else:
                warnings.append(f"page_number_uncertain:{page + 1}")
    return removed, list(dict.fromkeys(warnings))


def _is_heading(line: str) -> bool:
    """A line that opens a structural unit; "Chương III của Bộ luật này" is only a reference."""
    if _OTHER_HEADING.match(line):
        return True
    match = _DIVISION.match(line)
    if not match:
        return False
    rest = line[match.end() :].strip()
    return not rest or rest[0] in ".:-–" or rest.isupper()


def _is_row(line: str) -> bool:
    tokens = line.split()
    numbers = sum(bool(re.fullmatch(r"\d[\d.,]*%?", t)) for t in tokens)
    return numbers >= 3 and numbers * 2 >= len(tokens)


def _table_lines(lines: list[str]) -> set[int]:
    """A table starts at an `STT` header or two number-heavy lines and runs until the next heading."""
    inside, table = False, set()
    for i, line in enumerate(lines):
        if _is_heading(line):
            inside = False
        elif _TABLE_HEAD.match(line) or (_is_row(line) and i + 1 < len(lines) and _is_row(lines[i + 1])):
            inside = True
        if inside:
            table.add(i)
    return table


def _capitals(line: str) -> bool:
    return len(line.split()) > 1 and line.isupper()


def _continues(previous: str, line: str, full: float) -> bool:
    previous = _MARKS.sub("", previous).rstrip()  # "... nghiêm trọng;[^3]" still ends its clause
    if not previous or not line or _is_heading(line) or _ITEM.match(line):
        return False
    if _NUMBER.match(previous) or _NUMBER.match(line) or _capitals(previous) or _capitals(line):
        return False
    if _SENTENCE_END.search(previous) or (len(previous) < full and not previous.endswith(",")):
        return False
    if _is_heading(previous):  # an article title: only an unmistakable continuation is joined
        return bool(_ARTICLE.match(previous)) and line[0].islower()
    return True


def _join(lines: list[str]) -> tuple[list[str], bool]:
    """Join lines broken inside a sentence; also tells whether a table was seen."""
    lengths = sorted(len(line) for line in lines if line)
    full = max(45.0, 0.7 * lengths[int(0.9 * (len(lengths) - 1))]) if lengths else 0.0
    table = _table_lines(lines)
    out: list[str] = []
    for i, line in enumerate(lines):  # widths are those of the physical line, not of the joined paragraph
        if i and i not in table and i - 1 not in table and _continues(lines[i - 1], line, full):
            out[-1] += " " + line
        else:
            out.append(line)
    return out, bool(table)


def _check_invariant(pages: list[list[str]], text: str, removed: dict[tuple[int, int], str]) -> None:
    kept, at = "".join(text.split()), 0
    for page, lines in enumerate(pages):
        for i, line in enumerate(lines):
            if (page, i) in removed:
                continue
            compact = "".join(line.split())
            if not kept.startswith(compact, at):
                raise ValueError(f"chữ sau khi làm sạch lệch chữ trích từ PDF ở trang {page + 1}")
            at += len(compact)
    if at != len(kept):
        raise ValueError("chữ sau khi làm sạch nhiều hơn chữ trích từ PDF")


def clean_pages(pages: list[str]) -> TextDoc:
    """Clean the raw text of each page (research R5). Pure and deterministic."""
    raw = [normalize_text(page).split("\n") for page in pages]
    lines = [[re.sub(r"[ \t]+", " ", line).strip() for line in page] for page in raw]
    removed, warnings = _furniture(lines)
    kept: list[str] = []
    for page, page_lines in enumerate(lines):
        whole = "\n".join(page_lines)
        if not any(ch.isalpha() for ch in whole):
            warnings.append(f"page_without_text:{page + 1}")
            kept.append("")  # text on both sides of a missing page is never joined
        elif page_kind(whole, 0) == "vo":
            warnings.append(f"page_broken_font:{page + 1}")
        left = [line for i, line in enumerate(page_lines) if (page, i) not in removed]
        while left and not left[-1]:  # empty lines at a page edge would hide a sentence that goes on to the next page
            left.pop()
        kept.extend(left[next((i for i, line in enumerate(left) if line), 0) :])
    joined, has_table = _join(kept)
    if has_table:
        warnings.append("pdf_table_raw")
    text = normalize_text("\n".join(joined))
    _check_invariant(raw, text, removed)
    removed_lines = [
        {"page": page + 1, "text": lines[page][i], "reason": removed[page, i]} for page, i in sorted(removed)
    ]
    return TextDoc(text=text, removed_lines=removed_lines, warnings=warnings)


def read_pdf(path_or_bytes: str | Path | bytes) -> TextDoc:
    """Extract with `pypdf` and clean. Raises `ValueError` when the file cannot be read."""
    import pypdf
    from pypdf import PdfReader
    from pypdf.errors import PyPdfError

    if tuple(int(n) for n in re.findall(r"\d+", pypdf.__version__)[:2]) < _PYPDF_MIN:
        raise ValueError(f"cần pypdf >= {_PYPDF_MIN[0]}.{_PYPDF_MIN[1]} (requirements.txt), máy đang có {pypdf.__version__}")
    source = io.BytesIO(path_or_bytes) if isinstance(path_or_bytes, bytes) else path_or_bytes
    try:
        pages = [_fragments(page) for page in PdfReader(source).pages]
    except PyPdfError as exc:
        raise ValueError(f"không đọc được pdf: {type(exc).__name__}: {exc}") from exc
    placed = [place_box(page) for page in pages]
    texts, notes, warnings = split_footnotes([page for page, _ in placed])
    warnings += [f"text_box_moved:{i}" for i, (_, moved) in enumerate(placed, 1) if moved]
    doc = clean_pages(texts)
    footnotes = []
    for number, raw in notes:
        lines = [" ".join(line.split()) for line in normalize_text(raw).split("\n")]
        footnotes.append({"marker": f"[^{number}]", "text": "\n".join(_join([ln for ln in lines if ln])[0])})
    return TextDoc(text=doc.text, footnotes=footnotes, removed_lines=doc.removed_lines, warnings=doc.warnings + warnings)


def _fragments(page) -> list[Fragment]:
    """Pieces of text with their size and height on the page; joined they are the text `pypdf` extracts."""
    out: list[Fragment] = []

    def visit(text, cm, tm, _font, size):
        scale = abs((tm[3] or 1) * (cm[3] or 1))
        out.append(Fragment(text, round(abs(size) * scale, 1), cm[5] + tm[5] * (cm[3] or 1)))

    whole = page.extract_text(visitor_text=visit) or ""
    if "".join(f.text for f in out) != whole:
        return [Fragment(whole, 0.0, 0.0)]  # sizes unknown: footnotes are not looked for on this page
    return out
