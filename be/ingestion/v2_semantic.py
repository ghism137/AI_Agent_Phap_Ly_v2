"""Strategy B: clauses joined by meaning (spec 002 T033, research R17). Cut where similarity drops the most."""

from __future__ import annotations

import math
from typing import TYPE_CHECKING

from .v2_blocks import length

if TYPE_CHECKING:
    from .v2_split import Options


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
    size = lambda g: length(text, units[g[0]][0], units[g[-1]][1])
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
