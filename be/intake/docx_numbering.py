"""Word's automatic numbering: the "Điều 1.", "1.", "a)" that are not stored in the paragraph text (research R3).

Counters are kept per abstract list, as Word does; a `startOverride` restarts it the first time its `numId` is used.
"""

from __future__ import annotations

import xml.etree.ElementTree as ET

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
_ROMAN = ((1000, "m"), (900, "cm"), (500, "d"), (400, "cd"), (100, "c"), (90, "xc"), (50, "l"), (40, "xl"),
          (10, "x"), (9, "ix"), (5, "v"), (4, "iv"), (1, "i"))


def val(element: ET.Element | None, path: str) -> str | None:
    """`w:val` of the first element at `path` (tag names without the namespace), or `None`."""
    found = element.find("/".join(W + part for part in path.split("/"))) if element is not None else None
    return None if found is None else found.get(W + "val")


def _format(number: int, fmt: str) -> str | None:
    if fmt == "decimal":
        return str(number)
    if fmt == "decimalZero":
        return f"{number:02d}"
    if fmt in ("lowerLetter", "upperLetter"):
        letter = chr(ord("a") + (number - 1) % 26) * ((number - 1) // 26 + 1)
        return letter if fmt == "lowerLetter" else letter.upper()
    if fmt in ("lowerRoman", "upperRoman"):
        out = ""
        for value, digits in _ROMAN:
            count, number = divmod(number, value)
            out += digits * count
        return out if fmt == "lowerRoman" else out.upper()
    return "" if fmt == "none" else None


def _level(element: ET.Element) -> dict:
    restart = val(element, "lvlRestart")
    return {
        "start": int(val(element, "start") or 0),
        "fmt": val(element, "numFmt") or "decimal",
        "text": val(element, "lvlText") or "",
        "suffix": "" if val(element, "suff") == "nothing" else " ",
        "restart": None if restart is None else int(restart),
        "legal": element.find(W + "isLgl") is not None,
    }


class Numbering:
    """Labels for numbered paragraphs, fed in document order."""

    def __init__(self, numbering: ET.Element | None, styles: ET.Element | None):
        self.abstracts: dict[str, dict[int, dict]] = {}
        self.nums: dict[str, tuple[str, dict[int, int]]] = {}
        self.styles: dict[str, ET.Element] = {}
        self.counters: dict[str, dict[int, int]] = {}
        self.restarted: set[tuple[str, int]] = set()
        self.warnings: list[str] = []
        for style in styles.findall(W + "style") if styles is not None else []:
            self.styles[style.get(W + "styleId", "")] = style
        if numbering is None:
            return
        links = {}
        for abstract in numbering.findall(W + "abstractNum"):
            key = abstract.get(W + "abstractNumId", "")
            self.abstracts[key] = {int(lvl.get(W + "ilvl", 0)): _level(lvl) for lvl in abstract.findall(W + "lvl")}
            if val(abstract, "numStyleLink"):
                links[key] = val(abstract, "numStyleLink")
        for num in numbering.findall(W + "num"):
            abstract_id = val(num, "abstractNumId") or ""
            overrides = {}
            for override in num.findall(W + "lvlOverride"):
                ilvl = int(override.get(W + "ilvl", 0))
                if val(override, "startOverride") is not None:
                    overrides[ilvl] = int(val(override, "startOverride"))
                if override.find(W + "lvl") is not None:
                    self.abstracts.setdefault(abstract_id, {})[ilvl] = _level(override.find(W + "lvl"))
            self.nums[num.get(W + "numId", "")] = (abstract_id, overrides)
        for key, style_id in links.items():  # the abstract list borrows the levels of a list style
            target = self.nums.get(self._from_style(style_id)[0] or "")
            if target:
                self.abstracts[key] = self.abstracts.get(target[0], {})

    def _from_style(self, style_id: str | None) -> tuple[str | None, int | None]:
        num_id, ilvl, seen = None, None, set()
        while style_id in self.styles and style_id not in seen:
            seen.add(style_id)
            style = self.styles[style_id]
            num_id = num_id or val(style, "pPr/numPr/numId")
            if ilvl is None and val(style, "pPr/numPr/ilvl") is not None:
                ilvl = int(val(style, "pPr/numPr/ilvl"))
            style_id = val(style, "basedOn")
        return num_id, ilvl

    def label(self, paragraph: ET.Element) -> str:
        """Label plus separator for this paragraph, or an empty string when it is not numbered."""
        style_num, style_ilvl = self._from_style(val(paragraph, "pPr/pStyle"))
        num_id = val(paragraph, "pPr/numPr/numId") or style_num
        if num_id not in self.nums:  # also covers numId 0, which switches numbering off
            return ""
        direct = val(paragraph, "pPr/numPr/ilvl")
        ilvl = int(direct) if direct is not None else style_ilvl or 0
        abstract_id, overrides = self.nums[num_id]
        levels = self.abstracts.get(abstract_id, {})
        if ilvl not in levels:
            return ""
        counters = self.counters.setdefault(abstract_id, {})
        if ilvl in overrides and (num_id, ilvl) not in self.restarted:
            self.restarted.add((num_id, ilvl))
            counters[ilvl] = overrides[ilvl] - 1
        counters[ilvl] = counters.get(ilvl, levels[ilvl]["start"] - 1) + 1
        for deeper in [k for k in counters if k > ilvl]:
            restart = levels.get(deeper, {}).get("restart")
            if restart is None or (restart and ilvl < restart):
                del counters[deeper]
        return self._render(levels, counters, ilvl)

    def _render(self, levels: dict[int, dict], counters: dict[int, int], ilvl: int) -> str:
        level = levels[ilvl]
        if level["fmt"] == "bullet":
            glyph = level["text"]  # symbol-font bullets live in the private use area
            return (glyph if glyph and all(c < "\ue000" or c > "\uf8ff" for c in glyph) else "-") + level["suffix"]
        out = level["text"]
        for index in range(ilvl, -1, -1):
            if f"%{index + 1}" not in out or index not in levels:
                continue
            fmt = "decimal" if level["legal"] else levels[index]["fmt"]
            number = _format(counters.get(index, levels[index]["start"]), fmt)
            if number is None:  # better no label than a wrong one
                self.warnings.append(f"unsupported_numbering:{fmt}")
                return ""
            out = out.replace(f"%{index + 1}", number)
        return out + level["suffix"] if out else ""
