"""Phần/Chương/Mục/Điều/Khoản/Điểm of the body of a document."""

from __future__ import annotations

from ..ids import locator
from .common import (ARTICLE_RE, CLAUSE_RE, POINT_RE, TABLE_ROW_RE, Line, Parsed, heading, marks_in, number_follows,
                     point_follows, rtrim, strip_marks)
from .tail import provision_roles

_TITLE_LINES = 5  # longest heading title seen on several lines
_MAX_CLAUSE = 200  # a wrapped year ("... năm / 2020. Trường hợp") is not a clause number


def parse_body(text: str, masked: str, lines: list[Line], end: int, out: Parsed) -> None:
    """Fill `out` from `lines` (all before offset `end`). `masked` is `text` with quoted parts blanked out."""
    context: dict[str, str] = {}
    article: dict | None = None
    prev: tuple[int, str] | None = None
    used: set[str] = set()
    i = 0
    while i < len(lines):
        line = lines[i]
        quoted = masked[line.start] == "\0"
        head = None if quoted else heading(line.text)
        if head:
            _close(text, masked, article, line.start, out)
            article = None
            i = _read_heading(text, lines, i, head, context, out)
            continue
        m = None if quoted else ARTICLE_RE.match(line.text)
        number = (int(m[1]), m[2]) if m else None
        if m and _is_article(m[3], number, prev, lines, i) and not _article_in_text(number, prev, lines[i + 1:], out):
            step = number_follows(prev, number)
            loc = locator(article=f"{m[1]}{m[2]}")
            if step < 1 and prev is not None:
                out.errors.append({"code": "article_order", "detail": f"Điều {m[1]}{m[2]} đứng sau Điều {prev[0]}{prev[1]}"})
            if loc not in used:
                _close(text, masked, article, line.start, out)
                used.add(loc)
                i, title = _article_title(lines, i, m[3])
                article = {"locator": loc, "level": "dieu", "label": f"Điều {m[1]}{m[2]}", "title": title, **context,
                           "char_start": line.start, "char_end": end, "children": [], "_lines": []}
                if not title:
                    del article["title"]
                out.nodes.append(article)
                prev = number
                i += 1
                continue
        if article is not None:
            article["_lines"].append(line)
        i += 1
    _close(text, masked, article, end, out)


def _is_article(rest: str, number: tuple[int, str], prev, lines: list[Line], i: int) -> bool:
    """A wrapped citation can also end with a dot: "... Điều 21 và / Điều 22." """
    if rest:
        return not rest[0].islower()
    return number_follows(prev, number) == 1 and i + 1 < len(lines) and not CLAUSE_RE.match(lines[i + 1].text)


def _article_in_text(number: tuple[int, str], prev, later: list[Line], out: Parsed) -> bool:
    """A forward citation wrapped to the start of a line: the expected next article still comes later."""
    if prev is None or number_follows(prev, number) != 0:
        return False
    found = {(int(m[1]), m[2]) for ln in later if (m := ARTICLE_RE.match(ln.text))}
    if (prev[0] + 1, "") not in found or number not in found:
        return False
    out.issues.append({"code": "number_in_text", "detail": f"Điều {number[0]}{number[1]}: coi là chữ của câu trước (dòng bị ngắt)"})
    return True


def _article_title(lines: list[Line], i: int, rest: str) -> tuple[int, str]:
    """Title and the last line it uses. A line starting in lower case continues the title (PDF line breaks).

    Without a title the first sentence follows the number directly; it ends with punctuation and is content.
    """
    title = rest
    while (title and title[-1] not in ".;:" and i + 1 < len(lines) and lines[i + 1].text[0].islower()
           and not POINT_RE.match(lines[i + 1].text)):
        i += 1
        title += " " + lines[i].text
    title = strip_marks(title)
    return i, "" if title.endswith((".", ";", ":")) else title


def _read_heading(text: str, lines: list[Line], i: int, head: tuple[str, str, str], context: dict, out: Parsed) -> int:
    kind, label, title = head
    j, parts = i + 1, [title] if title else []
    while (j < len(lines) and j - i <= _TITLE_LINES and not heading(lines[j].text)
           and not ARTICLE_RE.match(lines[j].text)):
        parts.append(lines[j].text)
        j += 1
    if j < len(lines) and not heading(lines[j].text) and not ARTICLE_RE.match(lines[j].text):
        out.errors.append({"code": "heading_title", "detail": f"{label}: không thấy Điều ngay sau tên"})
    lower = {"part": ("part", "chapter", "chapter_title", "section", "section_title"),
             "chapter": ("chapter", "chapter_title", "section", "section_title"),
             "section": ("section", "section_title"), "subsection": ()}[kind]
    for key in lower:
        context.pop(key, None)
    name = strip_marks(" ".join(parts))
    if kind == "part":
        context["part"] = f"{label}. {name}" if name else label
    elif kind != "subsection":
        context[kind] = label
        if name:
            context[f"{kind}_title"] = name
    out.excluded_ranges.append({"char_start": lines[i].start, "char_end": lines[j - 1].end, "reason": "tieu_de"})
    return j


def _close(text: str, masked: str, article: dict | None, end: int, out: Parsed) -> None:
    if article is None:
        return
    article["char_end"] = rtrim(text, article["char_start"], end)
    number = article["label"].removeprefix("Điều ")
    clause: dict | None = None
    prev_clause, prev_point = None, None
    starts: list[dict] = []
    own = [ln for ln in article.pop("_lines") if masked[ln.start] != "\0"]
    numbers = [(int(c[1]), c[2]) if (c := CLAUSE_RE.match(ln.text)) else None for ln in own]
    for k, line in enumerate(own):
        cur, p = numbers[k], POINT_RE.match(line.text)
        if cur:
            step = number_follows(prev_clause, cur)
            where = f"Điều {number}: khoản {cur[0]}{cur[1]}"
            expected = (prev_clause[0] + 1 if prev_clause else 1, "")
            if cur[0] > _MAX_CLAUSE or (step == 0 and expected in numbers[k + 1:]):
                out.issues.append({"code": "number_in_text", "detail": f"{where}: coi là chữ của câu trước (dòng bị ngắt)"})
                continue
            if step < 1:
                out.errors.append({"code": "clause_order", "detail": where + _after(prev_clause and f"{prev_clause[0]}{prev_clause[1]}")})
            if step < 0:
                continue
            label = f"{cur[0]}{cur[1]}"
            clause = {"locator": locator(article=number, clause=label), "level": "khoan", "label": label,
                      "char_start": line.start, "char_end": 0, "children": []}
            article["children"].append(clause)
            starts.append(clause)
            prev_clause, prev_point = cur, None
        elif p:
            step = point_follows(prev_point, p[1])
            if step < 1:
                inside = f" khoản {clause['label']}" if clause else ""
                out.errors.append({"code": "point_order", "detail": f"Điều {number}{inside}: điểm {p[1]}" + _after(prev_point)})
            if step < 0:
                continue
            point = {"locator": locator(article=number, clause=clause["label"] if clause else None, point=p[1]),
                     "level": "diem", "label": p[1], "char_start": line.start, "char_end": 0}
            (clause or article)["children"].append(point)
            starts.append(point)
            prev_point = p[1]
    for k, node in enumerate(starts):
        after = [n["char_start"] for n in starts[k + 1:] if node["level"] == "diem" or n["level"] == "khoan"]
        node["char_end"] = rtrim(text, node["char_start"], after[0] if after else article["char_end"])
    for node in [article, *starts]:
        body = text[node["char_start"]:node["char_end"]]
        if marks_in(body):
            node["footnotes"] = marks_in(body)
        if TABLE_ROW_RE.search(body):
            node["has_table"] = True
        if node.get("children") == []:
            del node["children"]
    roles = provision_roles(article.get("title", ""), masked[article["char_start"]:article["char_end"]])
    if roles:
        article["provision_roles"] = roles


def _after(prev: str | None) -> str:
    return f" đứng sau {prev}" if prev else " đứng đầu"
