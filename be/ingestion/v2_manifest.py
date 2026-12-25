"""Read the approved documents and relations of `van_ban/` (spec 002 T011, FR-001).

    load_manifest(folder) -> Manifest

`manifest.jsonl` and `relations.jsonl` are checked line by line against the schemas of spec 001. A line that cannot
be trusted is listed in `blocked` with the reason and never reaches `documents` or `relations` (constitution V).
`contract_requirements.json` is not read here (T038).
"""

from __future__ import annotations

import codecs
import json
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

from data_paths import docs_dir
from intake.schemas import validate

_MANIFEST = "manifest.jsonl"
_RELATIONS = "relations.jsonl"


@dataclass
class BlockedLine:
    file: str
    line: int  # 1-based, blank lines counted
    reason: str
    doc_id: str | None = None
    relation_id: str | None = None


@dataclass
class Manifest:
    documents: list[dict] = field(default_factory=list)
    relations: list[dict] = field(default_factory=list)
    blocked: list[BlockedLine] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


def load_manifest(folder: Path | None = None) -> Manifest:
    """Documents and relations of `folder` (default `docs_dir()`), in file order.

    Raises `FileNotFoundError` without `manifest.jsonl`; a missing `relations.jsonl` is only a warning.
    """
    folder = Path(folder) if folder is not None else docs_dir()
    result = Manifest()
    if not (folder / _MANIFEST).is_file():
        raise FileNotFoundError(
            f"{_MANIFEST} not found in {folder}. It is written by `python -m intake approve`; "
            "set DATA_ROOT if the data folder is elsewhere."
        )
    result.documents = _read(folder / _MANIFEST, "document-meta.schema.json", "doc_id", result.blocked)
    if (folder / _RELATIONS).is_file():
        result.relations = _read(folder / _RELATIONS, "relation.schema.json", "relation_id", result.blocked)
    else:
        result.warnings.append(f"{_RELATIONS} not found in {folder}: no relations loaded")
    return result


def _read(path: Path, schema_name: str, key: str, blocked: list[BlockedLine]) -> list[dict]:
    """Valid records of one JSONL file; the other lines are appended to `blocked`."""
    rows = []  # (line number, record or None, identifier or None, errors)
    content = path.read_bytes().removeprefix(codecs.BOM_UTF8)
    # Split on "\n" only and decode per line: one badly encoded line must not take the others with it.
    for number, raw in enumerate(content.split(b"\n"), start=1):
        if not raw.strip():
            continue
        record, errors = None, []
        try:
            record = json.loads(raw.decode("utf-8"))
        except UnicodeDecodeError as error:
            errors = [f"not UTF-8 (byte {error.start})"]
        except (ValueError, RecursionError) as error:
            errors = [f"invalid JSON: {error}"]
        else:
            errors = validate(schema_name, record)
        identifier = record.get(key) if isinstance(record, dict) else None
        rows.append((number, record, identifier if isinstance(identifier, str) else None, errors))

    # Rejected lines count too: with two lines for one identifier there is no telling which one is right.
    counts = Counter(identifier for _, _, identifier, _ in rows if identifier is not None)
    records = []
    for number, record, identifier, errors in rows:
        if counts[identifier] > 1:
            others = [str(n) for n, _, other, _ in rows if other == identifier and n != number]
            errors = [f"duplicate {key}, also on line {', '.join(others)}", *errors]
        if errors:
            blocked.append(BlockedLine(path.name, number, "; ".join(errors), **{key: identifier}))
        else:
            records.append(record)
    return records
