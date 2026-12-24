"""Footnotes at the foot of PDF pages (consolidated documents), found by font size and height on the page.

A footnote is smaller than the body text, has no body text below it on its page and opens with a number that is
smaller still; the same small number stands in the body where the note belongs. Sizes are compared with the most
common size of the document, never with fixed values. The body mark becomes `[^n]` and the note moves to `footnotes`.
A note may go on at the foot of the next page. Notes of a form that restart at 1 stay in the text of the form.
"""

from __future__ import annotations

import re
from collections import Counter
from dataclasses import dataclass

_NUMBER = re.compile(r"\s*(\d{1,3})\s*")
_SMALL = 0.92  # of the body size: footnote text
_MARK = 0.75  # of the body size: footnote number


@dataclass(frozen=True)
class Fragment:
    text: str
    size: float
    y: float


def split_footnotes(pages: list[list[Fragment]]) -> tuple[list[str], list[tuple[str, str]], list[str]]:
    """(page texts with `[^n]` marks, [(number, raw note text)], warnings)."""
    whole = ["".join(f.text for f in page) for page in pages]
    sizes: Counter[float] = Counter()
    for f in (f for page in pages for f in page if f.size > 0):
        sizes[round(f.size, 1)] += len("".join(f.text.split()))
    if not sizes:
        return whole, [], []
    body = sizes.most_common(1)[0][0]
    notes: list[list[str]] = []
    note_size, left, warnings = 0.0, [], []
    for i, page in enumerate(pages):
        region = _region(page, body, note_size)
        taken: set[int] = set()
        for k in region:
            number = _mark(page[k], body)
            if number and (not notes or int(number) == int(notes[-1][0]) + 1):
                notes.append([number, ""])
            elif number and not taken:
                warnings.append(f"footnote_out_of_order:{i + 1}")
                break
            else:
                notes[-1][1] += page[k].text
                note_size = page[k].size if page[k].text.strip() else note_size
            taken.add(k)
        note_size = note_size if taken else 0.0
        left.append([f for k, f in enumerate(page) if k not in taken])
    known, used, out = {n for n, _ in notes}, [], []
    for page in left:
        text = ""
        for f in page:
            number = _mark(f, body)
            if number in known and number not in used:
                used.append(number)
                text = f"{text.rstrip(' ')}[^{number}]" + (" " if f.text[-1:].isspace() else "")
            else:
                text += f.text
        out.append(text)
    plain = Counter("".join("".join(whole).split()))
    kept = Counter("".join(re.sub(r"\[\^(\d+)\]", r"\1", "".join(out)).split()))
    if plain != kept + Counter("".join("".join(n + t for n, t in notes).split())):
        raise ValueError("chữ sau khi tách chú thích lệch chữ trích từ PDF")
    return out, [(n, t) for n, t in notes], warnings + [f"footnote_without_mark:{n}" for n, _ in notes if n not in used]


def place_box(page: list[Fragment]) -> tuple[list[Fragment], bool]:
    """A text box comes out after the rest of its page. When it fills an empty band higher on the page, put it back
    there. Columns side by side (recipients and signature) share their heights and stay as they are."""
    shown = [i for i, f in enumerate(page) if f.text.strip()]
    jump = next((k for k in range(len(shown) - 1, 0, -1)
                 if page[shown[k]].y > page[shown[k - 1]].y + 2 * page[shown[k]].size > 0), None)
    if jump is None:
        return page, False
    cut = shown[jump]
    low, high = (pick(page[i].y for i in shown[jump:]) for pick in (min, max))
    rest = [i for i in shown[:jump]]
    below = next((i for i in rest if page[i].y < low), None)
    if below is None or any(low - 1 <= page[i].y <= high + 1 for i in rest) or any(page[i].y > high for i in rest if i > below):
        return page, False
    gap = Fragment("\n", 0.0, low)
    return page[:below] + [gap] + page[cut:] + [gap] + page[below:cut], True


def _mark(f: Fragment, body: float) -> str | None:
    number = _NUMBER.fullmatch(f.text)
    return number[1] if number and 0 < f.size <= body * _MARK else None


def _region(page: list[Fragment], body: float, note_size: float) -> range:
    """Fragments of the notes of a page. `note_size` > 0: the page before ended with a note, which may go on here
    without a number of its own."""
    floor = min((f.y for f in page if f.text.strip() and not _NUMBER.fullmatch(f.text) and not 0 < f.size <= body * _SMALL),
                default=float("inf"))  # height of the lowest body line
    for i, f in enumerate(page):
        small = f.text.strip() and f.y < floor and 0 < f.size <= body * _SMALL
        if not small or (_NUMBER.fullmatch(f.text) and not _mark(f, body)):
            continue
        if _mark(f, body) or abs(f.size - note_size) < 0.3:
            end = i + 1
            while end < len(page) and (not page[end].text.strip() or page[end].y < floor):
                end += 1
            return range(i, end)
        break
    return range(0)
