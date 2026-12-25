"""Read a docx with the standard library (spec 002 research R3).

One line per paragraph, in body order; tables become Markdown tables; automatic numbering is written out.
Footnotes are marked `[^n]` in the text and returned apart, both real Word footnotes (numbered in order of first
reference) and typed ones: a `[n] ...` block closing the document, each `n` referenced inside an earlier line.

Content that text cannot carry is counted, never guessed: `formula_not_read:n` (a formula with fractions, indices,
roots...; a formula of plain runs is read), `object_not_read:n` (embedded equation or sheet). Pictures, charts and
diagrams are returned by place, in `TextDoc.images`.
"""

from __future__ import annotations

import io
import re
import xml.etree.ElementTree as ET
import zipfile
from collections import Counter
from pathlib import Path

from intake.docx_numbering import W, Numbering, val
from intake.textdoc import TextDoc, normalize_text

_MC = "{http://schemas.openxmlformats.org/markup-compatibility/2006}"
_M = "{http://schemas.openxmlformats.org/officeDocument/2006/math}"
# What a formula of plain text may hold besides property elements (`...Pr`).
_FLAT_MATH = {_M + "oMath", _M + "r", _M + "t", W + "t", W + "ins", W + "bookmarkStart", W + "bookmarkEnd", W + "proofErr"}
_PICTURES = {"blip", "imagedata", "chart", "relIds"}  # picture, VML picture, chart, SmartArt
_SKIP = {W + "pPr", W + "rPr", W + "del", W + "moveFrom", _MC + "Fallback"}
_IMAGE = "\ufdd0"  # stands for a picture while places are looked up; a noncharacter, never in a document
_CHARS = {W + "tab": "\t", W + "br": "\n", W + "cr": "\n", W + "noBreakHyphen": "-"}


class _Reader:
    def __init__(self, numbering: Numbering, image: str = ""):
        self.numbering = numbering
        self.image = image  # written where a picture stands
        self.images = 0
        self.note_ids: list[str] = []  # Word footnote ids in order of first reference
        self.warnings: list[str] = []
        self.unread: Counter[str] = Counter()

    def inline(self, element: ET.Element) -> str:
        out = []
        for child in element:
            tag = child.tag
            if tag in _SKIP:
                continue
            if tag in (W + "t", _M + "t"):
                out.append(child.text or "")
            elif tag in _CHARS:
                out.append(_CHARS[tag])
            elif tag == W + "footnoteReference":
                note_id = child.get(W + "id", "")
                if note_id not in self.note_ids:
                    self.note_ids.append(note_id)
                out.append(f"[^{self.note_ids.index(note_id) + 1}]")
            elif tag == _M + "oMath" and not _is_flat(child):
                self.unread["formula_not_read"] += 1
            elif tag == W + "object":  # its preview picture is not counted as an image
                self.unread["object_not_read"] += 1
            elif tag == W + "p":  # a paragraph inside a text box
                out.append("\n" + self.paragraph(child) + "\n")
            else:
                if tag.rsplit("}", 1)[-1] in _PICTURES:
                    self.images += 1
                    out.append(self.image)
                if tag == W + "sym":
                    self.warnings.append("docx_symbol_skipped")
                elif tag == W + "endnoteReference":
                    self.warnings.append("endnotes_not_read")
                out.append(self.inline(child))
        return "".join(out)

    def paragraph(self, element: ET.Element) -> str:
        text = self.inline(element)
        deleted = element.find(f"{W}pPr/{W}rPr/{W}del") is not None
        if deleted and not text.replace(self.image, ""):
            return text
        return self.numbering.label(element) + text

    def blocks(self, element: ET.Element) -> list[str]:
        lines: list[str] = []
        for child in element:
            if child.tag == W + "p":
                lines.append(self.paragraph(child))
            elif child.tag == W + "tbl":
                lines.extend(["", *self.table(child), ""])
            elif child.tag in (_M + "oMathPara", _M + "oMath"):  # a formula standing outside any paragraph
                lines.append(self.inline([child]))
            elif child.tag not in _SKIP:
                lines.extend(self.blocks(child))
        return lines

    def table(self, element: ET.Element) -> list[str]:
        rows = []
        for row in _children(element, "tr"):
            cells = [""] * int(val(row, "trPr/gridBefore") or 0)
            for cell in _children(row, "tc"):
                if next(cell.iter(W + "tbl"), None) is not None:
                    self.warnings.append("nested_table_flattened")
                text = " ".join(" ".join(self.blocks(cell)).split())
                cells.append(text.replace("|", "\\|"))
                cells.extend([""] * (int(val(cell, "tcPr/gridSpan") or 1) - 1))
            rows.append(cells)
        if not rows:
            return []
        width = max(map(len, rows))
        lines = ["| " + " | ".join(row + [""] * (width - len(row))) + " |" for row in rows]
        lines.insert(1, "|" + " --- |" * width)
        return lines


def _is_flat(element: ET.Element) -> bool:
    """A formula made of plain runs only, so that its text read in order is what the reader sees."""
    return element.tag in _FLAT_MATH and all(
        _is_flat(child) for child in element if child.tag not in _SKIP and not child.tag.endswith("Pr"))


def _children(element: ET.Element, name: str):
    """Rows or cells, including those wrapped in content controls or tracked insertions."""
    for child in element:
        if child.tag == W + name:
            yield child
        elif child.tag in (W + "sdt", W + "sdtContent", W + "ins", W + "customXml"):
            yield from _children(child, name)


def _typed_footnotes(text: str, warnings: list[str]) -> tuple[str, list[dict[str, str]]]:
    lines = text.split("\n")
    starts = [i for i, line in enumerate(lines) if re.match(r"\[1\](?!\d)", line)]
    if not starts:
        return text, []
    body, block = "\n".join(lines[: starts[-1]]), lines[starts[-1] :]
    notes: list[list[str]] = []
    for line in block:
        head = f"[{len(notes) + 1}]"
        if line.startswith(head):
            notes.append([line[len(head) :].strip()])
        else:
            notes[-1].append(line)
    # A reference stands inside a line; `[n]` opening a line is a numbered paragraph (as in precedents).
    opening = re.compile(r'^[\s"“”\'|]*\[\d+\]', re.M)
    inside = opening.sub(lambda m: " " * len(m[0]), body)
    found = [inside.find(f"[{n}]") for n in range(1, len(notes) + 1)]
    headings = {"QUYẾT ĐỊNH", "NỘI DUNG ÁN LỆ"}
    if -1 in found or found != sorted(found) or headings & {line.strip() for line in block}:
        if len(notes) > 1 or found[0] != -1:
            warnings.append("typed_footnotes_unmatched")
        return text, []
    for n in range(len(notes), 0, -1):
        positions = [m.start() for m in re.finditer(rf"\[{n}\]", inside)]
        for at in reversed(positions):
            body = body[:at] + f"[^{n}]" + body[at + len(f"[{n}]") :]
            inside = inside[:at] + f"[^{n}]" + inside[at + len(f"[{n}]") :]
    footnotes = []
    for n, parts in enumerate(notes, 1):
        note = normalize_text("\n".join(parts))
        if note:
            footnotes.append({"marker": f"[^{n}]", "text": note})
        else:
            warnings.append(f"footnote_missing:{n}")
    return body.rstrip("\n"), footnotes


def _image_offsets(marked: str, text: str) -> list[int]:
    """Offset in `text` of the character before (else after) each picture of `marked`, the same text with `_IMAGE` in
    it. Spaces are not compared: a line that holds only a picture is no blank line in `marked`."""
    places = [i for i, c in enumerate(text) if not c.isspace()]
    out, before = [], 0
    for c in marked:
        if c == _IMAGE:
            out.append(places[max(before - 1, 0)] if places else 0)
        elif not c.isspace():
            before += 1
    return out


def _after_typed_footnotes(offsets: list[int], old: str, new: str) -> list[int]:
    """Offsets in `new`, which is `old` with `[n]` written `[^n]` and the closing notes taken out. A picture inside a
    note goes to the place of its mark."""
    moved, j = {}, 0
    for i, c in enumerate(old):
        if j < len(new) and new[j] == "^" and c != "^":
            j += 1
        if j == len(new):
            break
        moved[i] = j
        j += 1
    heads = [(m.start(), new.find(f"[^{m[1]}]")) for m in re.finditer(r"^\[(\d+)\]", old, re.M) if m.start() not in moved]
    return [moved[at] if at in moved else max([place for start, place in heads if start <= at][-1:] + [0]) for at in offsets]


def _xml(archive: zipfile.ZipFile, name: str) -> ET.Element | None:
    return ET.fromstring(archive.read(name)) if name in archive.namelist() else None


def read_docx(path_or_bytes: str | Path | bytes) -> TextDoc:
    """Text, footnotes and warnings of a docx. Raises `ValueError` when the file is not a readable docx."""
    source = io.BytesIO(path_or_bytes) if isinstance(path_or_bytes, bytes) else path_or_bytes
    try:
        with zipfile.ZipFile(source) as archive:
            document = ET.fromstring(archive.read("word/document.xml"))
            numbering, styles, notes = (
                _xml(archive, f"word/{name}.xml") for name in ("numbering", "styles", "footnotes")
            )
    except (zipfile.BadZipFile, KeyError, ET.ParseError) as exc:
        raise ValueError(f"không đọc được docx: {type(exc).__name__}: {exc}") from exc
    reader = _Reader(Numbering(numbering, styles))
    body = document.find(W + "body")
    text = normalize_text("\n".join(reader.blocks(body) if body is not None else []))
    images = []
    if reader.images:  # read again with the pictures marked, so that `text` never depends on them
        marked = "\n".join(_Reader(Numbering(numbering, styles), _IMAGE).blocks(body))
        images = _image_offsets(normalize_text(marked), text)
    footnotes = []
    note_reader = _Reader(Numbering(numbering, styles))
    by_id = {n.get(W + "id"): n for n in (notes.findall(W + "footnote") if notes is not None else [])}
    for n, note_id in enumerate(reader.note_ids, 1):
        seen = note_reader.images
        note = normalize_text("\n".join(note_reader.blocks(by_id[note_id]))).strip() if note_id in by_id else ""
        if note:
            footnotes.append({"marker": f"[^{n}]", "text": note})
        else:
            reader.warnings.append(f"footnote_missing:{n}")
        images += [max(text.find(f"[^{n}]"), 0)] * (note_reader.images - seen)  # a picture in a note: at its mark
    if not reader.note_ids:
        plain = text
        text, footnotes = _typed_footnotes(plain, reader.warnings)
        if images and footnotes:
            images = _after_typed_footnotes(images, plain, text)
    warnings = reader.warnings + reader.numbering.warnings + note_reader.warnings
    warnings += [f"{code}:{count}" for code, count in sorted((reader.unread + note_reader.unread).items())]
    return TextDoc(text=text, footnotes=footnotes, warnings=list(dict.fromkeys(warnings)), images=sorted(images))
