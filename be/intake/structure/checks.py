"""Checks on a parsed document: nothing dropped silently (FR-029), locators unique."""

from __future__ import annotations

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
