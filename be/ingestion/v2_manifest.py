"""Read the approved documents and relations of `van_ban/` (spec 002 T011, FR-001).

    load_manifest(folder) -> Manifest

`manifest.jsonl` and `relations.jsonl` are checked line by line against the schemas of spec 001. A line that cannot
be trusted is listed in `blocked` with the reason and never reaches `documents` or `relations` (constitution V).
Besides the schema: no repeated JSON key, every date exists, `valid_to` is not before `valid_from`.
`contract_requirements.json` is not read here (T038).
"""

from __future__ import annotations

import codecs
import json
from collections import Counter
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

from data_paths import docs_dir
from intake.schemas import validate

_MANIFEST = "manifest.jsonl"
_RELATIONS = "relations.jsonl"
_DATE_KEYS = {"issued_date", "valid_from", "valid_to", "status_checked_at", "checked_at", "retrieved_at",
              "effective_from", "ngay", "ngay_ap_dung", "ngay_cong_bo", "ngay_thong_qua"}
_READABLE = ("source_doc_id", "target_doc_id")  # kept on a blocked relation line


@dataclass
class BlockedLine:
    file: str
    line: int  # 1-based, blank lines counted
    reason: str
    doc_id: str | None = None
    relation_id: str | None = None
    source_doc_id: str | None = None
    target_doc_id: str | None = None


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
        record, errors, repeated = None, [], []
        try:
            record = json.loads(raw.decode("utf-8"), object_pairs_hook=lambda pairs: _object(pairs, repeated))
        except UnicodeDecodeError as error:
            errors = [f"not UTF-8 (byte {error.start})"]
        except (ValueError, RecursionError) as error:
            errors = [f"invalid JSON: {error}"]
        else:
            errors = validate(schema_name, record)
            errors = errors or _date_errors(record)
            errors += [f"khóa JSON lặp: {name if len(name) <= 40 else '<khóa dài>'}" for name in repeated]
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
            known = {key: identifier}
            if key == "relation_id" and isinstance(record, dict):
                known |= {name: record[name] for name in _READABLE if isinstance(record.get(name), str)}
            blocked.append(BlockedLine(path.name, number, "; ".join(errors), **known))
        else:
            records.append(record)
    return records


def _object(pairs: list[tuple[str, object]], repeated: list[str]) -> dict:
    """A JSON object; keys given twice are noted, since the parser would silently keep the last value."""
    repeated += [name for name, count in Counter(name for name, _ in pairs).items() if count > 1]
    return dict(pairs)


def _date_errors(record: dict) -> list[str]:
    """For a record that passed its schema: dates that do not exist, and an end before the start."""
    errors = []

    def walk(node: object, path: str) -> None:
        if isinstance(node, dict):
            for name, value in node.items():
                here = f"{path}.{name}" if path else name
                if name in _DATE_KEYS and isinstance(value, str):
                    try:
                        date.fromisoformat(value[:10])  # retrieved_at goes on with "T..."
                    except ValueError:
                        errors.append(f"{here}: ngày không tồn tại")
                else:
                    walk(value, here)
        elif isinstance(node, list):
            for index, value in enumerate(node):
                walk(value, f"{path}[{index}]")

    walk(record, "")
    start, end = record.get("valid_from"), record.get("valid_to")
    if not errors and start and end and end < start:
        errors.append("valid_to: trước valid_from")
    return errors
