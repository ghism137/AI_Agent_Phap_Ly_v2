"""Where to cut a long article or appendix: strategies A, B, C with the size limit as a parameter (spec 002 T033).

    A  join neighbouring clauses up to the limit
    B  clauses joined by meaning (FR-006, research R17); needs `embed`
    C  one clause per piece, examples apart, quoted units of amending documents (trial, not in FR-006)

All three keep the same promises: only an article longer than `max_chars` is cut, a clause that fits is never cut,
`boundaries` (units with their own effective date, FR-031) always start a new piece, same input gives same output.
"""

from __future__ import annotations

import math
import re
from collections.abc import Callable
from dataclasses import dataclass, replace

from intake.structure import quoted_units

from .v2_blocks import EXAMPLE_RE, Piece, cut_text, formulas, merge_small, numbered_marks, outside, pack, solids, trim

Embed = Callable[[list[str]], list[list[float]]]
Span = tuple[int, int]
_FLOOR = {"A": 250, "B": 400, "C": 250}
_SECTION_RE = re.compile(r"^[ \t]*(?:[IVX]+\s*[.:]\s*\S|(?:Mẫu|MẪU)(?:\s+(?:số|SỐ))?\s*[.:]?\s*\d+[A-Za-z]?\b[^,;]{0,80}$)", re.M)


@dataclass(frozen=True)
class Options:
    strategy: str = "B"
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
        clauses = [(k, max(s, a), min(e, b)) for k, s, e in unit_spans(article) if s < b and e > a]
        if trim(text, a, b)[1] - a <= opts.max_chars:
            out.append(Piece(a, b))
        elif not clauses:
            out += _cut_unit(text, article, a, b, opts)
        elif opts.strategy == "A":
            out += _pack_clauses(text, clauses, b, opts)
        elif opts.strategy == "B":
            out += _by_meaning(text, clauses, opts)
        else:
            out += _by_clause(text, clauses, opts)
    return _trimmed(text, out)


def split_appendix(text: str, node: dict, opts: Options) -> list[Piece]:
    """Sections (I., II. or form numbers) first, then numbered items, paragraphs, tables and rows. Articles in a form are content."""
    a, b = node["char_start"], node["char_end"]
    if b - a <= opts.max_chars:
        return [Piece(a, b)]
    marks = [m.start() for m in _SECTION_RE.finditer(text, a, b) if m.start() > a]
    out: list[Piece] = []
    for s, e in _merge([(x, y) for x, y in zip([a, *marks], [*marks, b])], opts):
        if e - s <= opts.max_chars:
            out.append(Piece(s, e))
            continue
        for x, y in pack([s, *numbered_marks(text, s, e)], e, opts.max_chars, opts.floor):
            out += [Piece(x, y)] if y - x <= opts.max_chars else cut_text(text, x, y, opts.max_chars, opts.floor, opts.solid)
    return _trimmed(text, merge_small(out, opts.max_chars, opts.floor))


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


def _point_marks(unit: dict, a: int, b: int) -> list[int]:
    return [s for _, s, _ in unit_spans(unit)[1:] if a < s < b] if unit.get("level") != "diem" else []


def _cut_unit(text: str, unit: dict, a: int, b: int, opts: Options) -> list[Piece]:
    """One clause (or an article without clauses) longer than the limit."""
    points = _point_marks(unit, a, b)
    if opts.strategy != "C":
        out = []
        for s, e in pack([a, *points], b, opts.max_chars, opts.floor):
            out += [Piece(s, e)] if e - s <= opts.max_chars else cut_text(text, s, e, opts.max_chars, opts.floor, opts.solid)
        return out
    out = []
    for s, e in _rule_and_examples(text, a, b, points, opts.max_chars):
        inner = [p for p in points if s < p < e]
        blocks = solids(text, s, e, max(opts.max_chars, opts.solid), points)
        if not EXAMPLE_RE.match(text, s) and e - s <= opts.solid and formulas(text, s, e, points):
            blocks.append((s, e))  # points before a formula define its terms: the rule stays whole
        out += _descend(text, s, e, [outside(inner, blocks), "dieu", "khoan", "diem"], blocks, opts)
    return merge_small(out, opts.max_chars, opts.floor)


def _rule_and_examples(text: str, a: int, b: int, points: list[int], limit: int) -> list[Span]:
    """Cut at each example and at the first point after one. A single example stays with its rule when both fit."""
    examples = {m.start() for m in EXAMPLE_RE.finditer(text, a, b)} - {a}
    marks = [a]
    for x in sorted(examples | set(points)):
        if x in examples or marks[-1] in examples:
            marks.append(x)
    spans = list(zip(marks, [*marks[1:], b]))
    out: list[Span] = []
    i = 0
    while i < len(spans):
        s, e = spans[i]
        alone = (s not in examples and i + 1 < len(spans) and spans[i + 1][0] in examples
                 and (i + 2 == len(spans) or spans[i + 2][0] not in examples))
        if alone and spans[i + 1][1] - s <= limit:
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
        return cut_text(text, a, b, opts.max_chars, opts.floor, opts.solid)
    level, rest = levels[0], levels[1:]
    if isinstance(level, str):  # quoted unit; the first one of its level stays with the sentence that introduces it
        marks = [at for name, at in quoted_units(text, a, b) if name == level and at > a][1:]
        spans = list(zip([a, *marks], [*marks, b])) if level == "dieu" else pack([a, *marks], b, opts.max_chars, opts.floor)
    else:
        spans = pack([a, *(m for m in level if a < m < b)], b, opts.max_chars, opts.floor)
    return [p for s, e in spans for p in _descend(text, s, e, rest, blocks, opts)]


def _pack_clauses(text: str, clauses: list, end: int, opts: Options) -> list[Piece]:
    out: list[Piece] = []
    group: list[int] = []
    for clause, s, e in clauses:
        if e - s > opts.max_chars:
            if group:
                out += [Piece(x, y) for x, y in pack(group, s, opts.max_chars, opts.floor)]
            group = []
            out += _cut_unit(text, clause, s, e, opts)
        else:
            group.append(s)
    return out + ([Piece(x, y) for x, y in pack(group, end, opts.max_chars, opts.floor)] if group else [])


def _by_clause(text: str, clauses: list, opts: Options) -> list[Piece]:
    out: list[Piece] = []
    whole: list[Span] = []
    for clause, s, e in clauses:
        s, e = trim(text, s, e)
        if e - s <= opts.max_chars:
            whole.append((s, e))
            continue
        out += [Piece(*w) for w in _merge(whole, opts)]
        whole = []
        out += _cut_unit(text, clause, s, e, opts)
    return out + [Piece(*w) for w in _merge(whole, opts)]


def _merge(spans: list[Span], opts: Options) -> list[Span]:
    """Join a span under the floor to the one before it, else to the one after it, within the limit."""
    out: list[Span] = []
    for a, b in spans:
        small = out and (b - a < opts.floor or out[-1][1] - out[-1][0] < opts.floor)
        if small and b - out[-1][0] <= opts.max_chars:
            out[-1] = (out[-1][0], b)
        else:
            out.append((a, b))
    return out


def _by_meaning(text: str, clauses: list, opts: Options) -> list[Piece]:
    """FR-006. A clause over the limit is grouped by point, separately from its neighbours."""
    out: list[Piece] = []
    group: list[Span] = []

    def flush():
        out.extend(Piece(a, b, "semantic") for a, b in semantic_groups(text, group, opts))
        group.clear()

    for clause, s, e in clauses:
        if e - s <= opts.max_chars:
            group.append((s, e))
            continue
        flush()
        marks = [s, *_point_marks(clause, s, e)]
        for a, b in zip(marks, [*marks[1:], e]):
            if b - a <= opts.max_chars:
                group.append((a, b))
            else:
                flush()
                out.extend(cut_text(text, a, b, opts.max_chars, opts.floor, opts.solid))
        flush()
    flush()
    return out


def semantic_groups(text: str, units: list[Span], opts: Options) -> list[Span]:
    if len(units) < 2:
        return list(units)
    vectors = opts.embed([text[a:b].strip() for a, b in units])
    drops = [1 - _cosine(x, y) for x, y in zip(vectors, vectors[1:])]
    cut_at = _percentile(drops, opts.percentile)
    groups = [[0]]
    for i, drop in enumerate(drops, 1):
        if drop >= cut_at:
            groups.append([i])
        else:
            groups[-1].append(i)
    size = lambda g: units[g[-1]][1] - units[g[0]][0]
    i = 0
    while i < len(groups):  # over the limit: cut again at the largest drop
        g = groups[i]
        if size(g) > opts.max_chars and len(g) > 1:
            k = max(range(1, len(g)), key=lambda k: (drops[g[k] - 1], -k))
            groups[i:i + 1] = [g[:k], g[k:]]
        else:
            i += 1
    while True:  # under the floor: join the closer neighbour that fits
        for i, g in enumerate(groups):
            if size(g) >= opts.floor:
                continue
            near = [j for j in (i - 1, i + 1) if 0 <= j < len(groups)]
            near = [j for j in near if size(groups[min(i, j)] + groups[max(i, j)]) <= opts.max_chars]
            if near:
                j = min(near, key=lambda j: (drops[groups[max(i, j)][0] - 1], j))
                low = min(i, j)
                groups[low:low + 2] = [groups[low] + groups[low + 1]]
                break
        else:
            return [(units[g[0]][0], units[g[-1]][1]) for g in groups]


def _cosine(x: list[float], y: list[float]) -> float:
    norm = math.sqrt(sum(a * a for a in x)) * math.sqrt(sum(b * b for b in y))
    return sum(a * b for a, b in zip(x, y)) / norm if norm else 0.0


def _percentile(values: list[float], q: int) -> float:
    ordered = sorted(values)
    pos = (len(ordered) - 1) * q / 100
    low = math.floor(pos)
    high = min(low + 1, len(ordered) - 1)
    return ordered[low] + (ordered[high] - ordered[low]) * (pos - low)


def _trimmed(text: str, pieces: list[Piece]) -> list[Piece]:
    out = []
    for p in pieces:
        a, b = trim(text, p.start, p.end)
        if a < b:
            out.append(replace(p, start=a, end=b))
    return out
