"""Plain text of a source document, shared by the docx and PDF readers (spec 002, T009)."""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass, field

_ZERO_WIDTH = re.compile("[\ufeff\u200b\u200c\u200d\u2060]")
# Every character `str.splitlines` treats as a line end, so later steps agree on where lines are.
_LINE_ENDS = re.compile("\r\n|[\r\v\f\x1c\x1d\x1e\x85\u2028\u2029]")
_NBSP = re.compile("[\xa0\u2007\u202f]")


@dataclass
class TextDoc:
    """Text of one document plus what was taken out of it and what a reviewer should look at.

    `footnotes`: `{"marker": "[^1]", "text": ...}`; the same marker stands in `text` where the note was referenced.
    `images`: for each picture, chart or diagram that could not be read, the offset in `text` of the last character
    before it, or of the first character when nothing is before it (docx only, FR-033).
    `removed_lines`: `{"page": 1, "text": ..., "reason": "dau_trang" | "chan_trang" | "so_trang"}` (PDF only).
    """

    text: str
    footnotes: list[dict[str, str]] = field(default_factory=list)
    removed_lines: list[dict] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    images: list[int] = field(default_factory=list)


def normalize_text(text: str) -> str:
    """NFC, one kind of line end, no BOM or zero-width characters, plain spaces, at most one blank line in a row."""
    text = _LINE_ENDS.sub("\n", _ZERO_WIDTH.sub("", text))
    text = unicodedata.normalize("NFC", _NBSP.sub(" ", text))
    text = "\n".join(line.rstrip() for line in text.split("\n"))
    return re.sub(r"\n{3,}", "\n\n", text).strip("\n")
