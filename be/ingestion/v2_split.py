"""Where to cut a long article or appendix: strategies A, B, C with the size limit as a parameter (spec 002 T033).

    C  one clause per piece, examples apart (FR-006, the default)
    A  join neighbouring clauses up to the limit (kept to compare, SC-007)
    B  clauses joined by meaning (research R17); needs `embed`

All three keep the same promises: only an article longer than `max_chars` is cut, a clause that fits is never cut,
`boundaries` (units with their own effective date, FR-031) always start a new piece, same input gives same output.
"""

from __future__ import annotations

import os
import re
from collections.abc import Callable, Mapping
from dataclasses import dataclass, replace

from intake.structure import quoted_units

from .v2_blocks import (EXAMPLE_RE, Piece, bare, cut_text, formulas, glue_short, length, merge_small, numbered_marks,
                        outside, pack, solids, trim)
from .v2_semantic import semantic_groups

Embed = Callable[[list[str]], list[list[float]]]
Span = tuple[int, int]
_QUOTED = ("dieu", "khoan", "diem")  # units quoted by an amending document, largest first
_FLOOR = {"A": 250, "B": 400, "C": 250}
_ENV = {"max_chars": "CHUNK_MAX_CHARS", "min_chars": "CHUNK_MIN_CHARS", "solid_max": "CHUNK_SOLID_MAX_CHARS"}
_SECTION_RE = re.compile(r"^[ \t]*(?:[IVX]+\s*[.:]\s*\S|(?:Mẫu|MẪU)(?:\s+(?:số|SỐ))?\s*[.:]?\s*\d+[A-Za-z]?\b[^,;]{0,80}$)", re.M)


@dataclass(frozen=True)
class Options:
    strategy: str = "C"
    max_chars: int = 2000
    min_chars: int | None = None  # None: the default of the strategy
    solid_max: int = 3000  # C: an example, formula or small table may reach this size uncut
    percentile: int = 90
    embed: Embed | None = None
    embed_name: str = "BAAI/bge-m3"

    def __post_init__(self):
        if self.strategy not in _FLOOR:
            raise ValueError(f"unknown strategy: {self.strategy}")
        if self.strategy == "B" and self.embed is None:
            raise ValueError("strategy B needs embed")

    @classmethod
    def from_env(cls, env: Mapping[str, str] | None = None, **overrides) -> Options:
        """Thresholds from the CHUNK_* variables, read at call time; unset or empty keeps the default and `overrides`
        win. ValueError on a value that is not a positive integer, or on limits that contradict each other."""
        env = os.environ if env is None else env
        for key, name in _ENV.items():
            if key not in overrides and (raw := env.get(name)):  # text that is no integer is rejected below
                overrides[key] = int(raw) if re.fullmatch(r"\s*-?[0-9]+\s*", raw) else raw
        opts = cls(**overrides)
        for key, name in _ENV.items():
            value = opts.floor if key == "min_chars" else getattr(opts, key)
            if type(value) is not int or value <= 0:
                raise ValueError(f"{name} must be a positive integer, got {value!r}")
        if opts.floor > opts.max_chars:
            raise ValueError(f"CHUNK_MIN_CHARS={opts.floor} is larger than CHUNK_MAX_CHARS={opts.max_chars}")
        if opts.strategy == "C" and opts.solid_max < opts.max_chars:
            raise ValueError(f"CHUNK_SOLID_MAX_CHARS={opts.solid_max} is smaller than CHUNK_MAX_CHARS={opts.max_chars}")
        return opts

    @property
    def floor(self) -> int:
        return _FLOOR[self.strategy] if self.min_chars is None else self.min_chars

    @property
    def solid(self) -> int:
        return self.solid_max if self.strategy == "C" else self.max_chars

    @property
    def segmenter(self) -> str:
        return f"{self.embed_name}|p{self.percentile}|min{self.floor}|max{self.max_chars}"


def unit_spans(node: dict) -> list[tuple[dict, int, int]]:
    """Children with the introduction of the parent joined to the first one; together they cover the parent."""
    kids = node.get("children") or []
    starts = [node["char_start"], *(k["char_start"] for k in kids[1:])]
    return [(k, a, b) for k, a, b in zip(kids, starts, [*starts[1:], node["char_end"]])]


def split_article(text: str, article: dict, opts: Options, boundaries: frozenset[str] = frozenset()) -> list[Piece]:
    out: list[Piece] = []
    for a, b in _zones(article, boundaries):
        out += [Piece(a, b)] if length(text, a, b) <= opts.max_chars else _split_unit(text, article, a, b, opts)
    return _join_leads(text, article, _trimmed(text, out), opts)


def split_appendix(text: str, node: dict, opts: Options) -> list[Piece]:
    """Sections (I., II. or form numbers) first, then numbered items, paragraphs, tables and rows. Articles in a form
    are content."""
    a, b = node["char_start"], node["char_end"]
    if b - a <= opts.max_chars:
        return [Piece(a, b)]
    marks = [m.start() for m in _SECTION_RE.finditer(text, a, b) if m.start() > a]
    sections = glue_short(text, _merge(text, list(zip([a, *marks], [*marks, b])), opts), opts.max_chars, opts.floor)
    out: list[Piece] = []
    for s, e in sections:
        blocks = solids(text, s, e, max(opts.max_chars, opts.solid), [])
        items = pack(text, [s, *outside(numbered_marks(text, s, e), blocks)], e, opts.max_chars, opts.floor)
        for x, y in items if len(items) == 1 else glue_short(text, items, opts.max_chars, opts.floor):
            out += [Piece(x, y)] if length(text, x, y) <= opts.max_chars else _cut(text, x, y, opts)
    return _trimmed(text, merge_small(text, out, opts.max_chars, opts.floor))


def _cut(text: str, a: int, b: int, opts: Options) -> list[Piece]:
    return cut_text(text, a, b, opts.max_chars, opts.floor, opts.solid)


def _zones(article: dict, boundaries: frozenset[str]) -> list[Span]:
    cuts = set()
    for clause, s, e in unit_spans(article):
        points = [(p, x, y) for p, x, y in unit_spans(clause) if p["locator"] in boundaries]
        if clause["locator"] in boundaries or points:
            cuts |= {s, e}
        for _, x, y in points:
            cuts |= {max(x, s), y}  # the lead of the clause goes with its first point
    a, b = article["char_start"], article["char_end"]
    cuts = sorted({a, b} | {c for c in cuts if a < c < b})
    return list(zip(cuts, cuts[1:]))


def _units(text: str, parent: dict, a: int, b: int, opts: Options) -> list[tuple[dict | None, int, int, bool]]:
    """(child, start, end, keep) in `[a, b)`. The introduction stays with the first child when both fit. Otherwise a
    long introduction is a unit of its own, and a title is kept with a child that fits (`keep`: over the limit)."""
    out: list[tuple[dict | None, int, int, bool]] = []
    for kid, s, e in unit_spans(parent):
        s, e = max(s, a), min(e, b)
        if s >= e:
            continue
        s = s if out else a  # `a` may hold the title of the article above `parent`
        lead = length(text, s, kid["char_start"])
        fits = length(text, max(s, kid["char_start"]), e) <= opts.max_chars
        if lead and fits and length(text, s, e) > opts.max_chars:
            if lead >= opts.floor:
                out += [(None, s, kid["char_start"], False), (kid, kid["char_start"], e, False)]
            else:
                out.append((kid, s, e, True))
        else:
            out.append((kid, s, e, False))
    return out


def _split_unit(text: str, unit: dict, a: int, b: int, opts: Options) -> list[Piece]:
    """An article or clause longer than the limit: its children grouped as the strategy says, long ones cut."""
    units = _units(text, unit, a, b, opts)
    if opts.strategy == "C" and (unit["level"] != "dieu" or not any(k and k["level"] == "khoan" for k, *_ in units)):
        return _cut_rule(text, a, b, units, opts)
    if not units:
        return _descend(text, a, b, list(_QUOTED), solids(text, a, b, max(opts.max_chars, opts.solid), []), opts)
    out: list[Piece] = []
    group: list[Span] = []

    def flush() -> None:
        if group and opts.strategy == "A":
            out.extend(Piece(x, y) for x, y in pack(text, [g[0] for g in group], group[-1][1], opts.max_chars, opts.floor))
        elif group and opts.strategy == "B":
            out.extend(Piece(x, y, "semantic") for x, y in semantic_groups(text, group, opts))
        else:
            out.extend(Piece(x, y) for x, y in _merge(text, group, opts))
        group.clear()

    for kid, s, e, keep in units:
        if not keep and length(text, s, e) <= opts.max_chars:
            group.append((s, e))
            continue
        flush()
        if keep:
            out.append(Piece(s, e, warning="chunk_above_max"))
        else:
            out += _split_unit(text, kid, s, e, opts) if kid else _cut(text, s, e, opts)
    flush()
    return out


def _cut_rule(text: str, a: int, b: int, units: list, opts: Options) -> list[Piece]:
    """Strategy C, one clause: examples apart, then points, quoted units, paragraphs."""
    points = [s for _, s, _, _ in units if s > a]
    kept = [(s, e) for _, s, e, keep in units if keep]
    out: list[Piece] = []
    for s, e in _rule_and_examples(text, a, b, points, opts.max_chars):
        blocks = solids(text, s, e, max(opts.max_chars, opts.solid), points) + kept
        if not EXAMPLE_RE.match(text, s) and length(text, s, e) <= opts.solid and formulas(text, s, e, points):
            blocks.append((s, e))  # points before a formula define its terms: the rule stays whole
        for p in _descend(text, s, e, [outside([p for p in points if s < p < e], blocks), *_QUOTED], blocks, opts):
            lead = p.warning == "solid_above_max" and any(x <= p.start and p.end <= y for x, y in kept)
            out.append(replace(p, warning="chunk_above_max") if lead else p)  # a lead with its unit is no solid block
    return merge_small(text, out, opts.max_chars, opts.floor, [a, *points, b])


def _rule_and_examples(text: str, a: int, b: int, points: list[int], limit: int) -> list[Span]:
    """Cut at each example and at the first point after one. A single example stays with its rule when both fit."""
    examples = {m.start() for m in EXAMPLE_RE.finditer(text, a, b)} - {a}
    marks = [a]
    for x in sorted(examples | set(points)):
        if x in examples or marks[-1] in examples:
            marks.append(x)
    # A point that goes on in an example is split: its start is no part of the points before it.
    marks = sorted({*marks, *(m for s, e in zip(marks, marks[1:]) if e in examples and not formulas(text, s, e, points)
                              and (m := max((p for p in points if s < p < e), default=None)))})
    spans = list(zip(marks, [*marks[1:], b]))
    out: list[Span] = []
    i = 0
    while i < len(spans):
        s, e = spans[i]
        alone = (s not in examples and i + 1 < len(spans) and spans[i + 1][0] in examples
                 and (i + 2 == len(spans) or spans[i + 2][0] not in examples))
        if alone and length(text, s, spans[i + 1][1]) <= limit:
            out.append((s, spans[i + 1][1]))
            i += 2
        else:
            out.append((s, e))
            i += 1
    return out


def _descend(text: str, a: int, b: int, levels: list, blocks: list[Span], opts: Options) -> list[Piece]:
    a, b = trim(text, a, b)
    if b - a <= opts.max_chars:
        return [Piece(a, b)]
    if any(s <= a and b <= e for s, e in blocks):
        return [Piece(a, b, warning="solid_above_max")]
    if not levels:
        return _cut(text, a, b, opts)
    level, rest = levels[0], levels[1:]
    if isinstance(level, str):  # quoted unit; the first one of its level stays with the sentence that introduces it
        marks = [at for name, at in quoted_units(text, a, b) if name == level and at > a][1:]
        spans = list(zip([a, *marks], [*marks, b])) if level == "dieu" else pack(text, [a, *marks], b, opts.max_chars, opts.floor)
    else:
        spans = pack(text, [a, *(m for m in level if a < m < b)], b, opts.max_chars, opts.floor)
    return [p for s, e in spans for p in _descend(text, s, e, rest, blocks, opts)]


def _merge(text: str, spans: list[Span], opts: Options) -> list[Span]:
    """Join a span under the floor to the one before it, else to the one after it, within the limit."""
    out: list[Span] = []
    for a, b in spans:
        small = out and min(length(text, a, b), length(text, *out[-1])) < opts.floor
        if small and length(text, out[-1][0], b) <= opts.max_chars:
            out[-1] = (out[-1][0], b)
        else:
            out.append((a, b))
    return out


def _join_leads(text: str, article: dict, pieces: list[Piece], opts: Options) -> list[Piece]:
    """A title, or a short lead ending with ":", is no chunk of its own (FR-005): it goes with what it introduces. A
    whole clause or point is never taken for a lead."""
    units = [k for clause in article.get("children") or [] for k in (clause, *(clause.get("children") or []))]
    units = [trim(text, u["char_start"], u["char_end"]) for u in units]
    out: list[Piece] = []
    start = None
    for i, p in enumerate(pieces):
        if start is not None:
            p, start = _with_lead(text, start, p, opts), None
        raw = bare(text[p.start:p.end])
        # A first line is a title only if the article has one, or it is the bare number; else it is content.
        title = (p.start == article["char_start"] and "\n" not in raw
                 and bool(article.get("title") or len(raw) <= len(article["label"]) + 1))
        lead = raw.endswith(":") and p.end - p.start < opts.floor and not any(p.start <= a and b <= p.end for a, b in units)
        if (title or lead) and i + 1 < len(pieces):
            start = p.start
        else:
            out.append(p)
    return out


def _with_lead(text: str, start: int, piece: Piece, opts: Options) -> Piece:
    joined = replace(piece, start=start)
    if length(text, start, piece.end) <= opts.max_chars:
        return joined
    solid = length(text, start, piece.end) <= opts.solid and any(
        a <= piece.start and piece.end <= b for a, b in solids(text, start, piece.end, opts.solid, []))
    return replace(joined, warning="solid_above_max" if solid else "chunk_above_max")


def _trimmed(text: str, pieces: list[Piece]) -> list[Piece]:
    out = []
    for p in pieces:
        a, b = trim(text, p.start, p.end)
        if a < b:
            out.append(replace(p, start=a, end=b))
    return out
