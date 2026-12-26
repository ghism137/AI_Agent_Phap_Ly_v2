"""Checks on a parsed document: nothing dropped silently (FR-029, FR-033), locators unique, errors a person explained."""

from __future__ import annotations

from collections import Counter
from collections.abc import Iterable

from .common import Parsed


def flatten(nodes: list[dict]) -> list[dict]:
    out = []
    for node in nodes:
        out.append(node)
        out.extend(flatten(node.get("children", [])))
    return out


def uncovered(text: str, parsed: Parsed) -> list[tuple[int, int]]:
    """Ranges with non-space characters outside every top-level node and every excluded range."""
    spans = sorted([(n["char_start"], n["char_end"]) for n in parsed.nodes]
                   + [(r["char_start"], r["char_end"]) for r in parsed.excluded_ranges])
    gaps, pos = [], 0
    for start, end in spans + [(len(text), len(text))]:
        if text[pos:start].strip("\ufeff\u200b \t\r\n\xa0"):
            gaps.append((pos, start))
        pos = max(pos, end)
    return gaps


def overlaps(parsed: Parsed) -> list[tuple[int, int]]:
    """Places where two top-level nodes or excluded ranges claim the same characters."""
    spans = sorted([(n["char_start"], n["char_end"]) for n in parsed.nodes]
                   + [(r["char_start"], r["char_end"]) for r in parsed.excluded_ranges])
    return [(b[0], a[1]) for a, b in zip(spans, spans[1:]) if b[0] < a[1]]


def duplicate_locators(parsed: Parsed) -> list[str]:
    seen, twice = set(), []
    for node in flatten(parsed.nodes):
        if node["locator"] in seen:
            twice.append(node["locator"])
        seen.add(node["locator"])
    return twice


def add_images(parsed: Parsed, images: Iterable[int]) -> None:
    """Pictures that could not be read (FR-033): an error inside an article or appendix, else only an issue."""
    places = Counter(_place(parsed, at) for at in images)
    for (blocks, place), count in places.items():
        problem = {"code": "image_not_read", "detail": f"{place}: {count} ảnh, biểu đồ hoặc sơ đồ"}
        (parsed.errors if blocks else parsed.issues).append(problem)


def _place(parsed: Parsed, at: int) -> tuple[bool, str]:
    """(is content, locator of the smallest unit or name of the part) of one character."""
    found, nodes = None, parsed.nodes
    while node := next((n for n in nodes if n["char_start"] <= at < n["char_end"]), None):
        found, nodes = node, node.get("children") or []
    if found:
        return found["level"] != "mo-dau", found["locator"]
    reason = next((r["reason"] for r in parsed.excluded_ranges if r["char_start"] <= at < r["char_end"]), None)
    return reason is None, reason or "không rõ vị trí"


def accept(parsed: Parsed, accepted: Iterable[dict]) -> None:
    """Turn the errors a person explained (`accepted_issues` of the meta, FR-008) into issues. An explanation covers the
    error with the same code and detail and no other."""
    reasons = {(a["code"], a["detail"]): a["reason"] for a in accepted}
    left = []
    for error in parsed.errors:
        reason = reasons.get((error["code"], error["detail"]))
        if reason is None:
            left.append(error)
        else:
            parsed.issues.append({**error, "detail": f"{error['detail']}; giải thích: {reason}"})
    unused = reasons.keys() - {(e["code"], e["detail"]) for e in parsed.errors}
    parsed.issues += [{"code": "accepted_issue_unused", "detail": f"{code}: {detail}"} for code, detail in sorted(unused)]
    parsed.errors = left
