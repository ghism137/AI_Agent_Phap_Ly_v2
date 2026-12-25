"""Chunk every document of `van_ban/` that the manifest lists (spec 002 T012; FR-001, FR-008, FR-033, FR-034, data-model §6).

    build(opts) -> BuildResult

A document that cannot be trusted (source file, structure, schema, identifiers, a blocked relation line) gives no
chunk and is listed in `blocked` with the reason; the others are still built (constitution V). Order of the output:
documents in manifest order, then appendix files in manifest order, so that on a repeated `chunk_id` the appendix
file is the one blocked, not its parent. An appendix file is blocked along with its parent. The command line is in
`v2_chunker`; source files are read by `v2_sources`.
"""

from __future__ import annotations

import re
from collections.abc import Collection
from dataclasses import dataclass, field
from pathlib import Path

from data_paths import docs_dir
from intake.schemas import validate
from intake.structure.common import ARTICLE_RE, split_lines

from .v2_chunker import chunk_document
from .v2_manifest import BlockedLine, load_manifest
from .v2_sources import Blocked, read_source
from .v2_split import Options

_OTHER_TASKS = ("an_le", "ban_an", "giai_dap", "bieu_mau")  # judicial documents and forms have their own chunkers
_APPENDIX_NUMBER = re.compile(r"__pl([0-9]{2})$")


@dataclass
class BlockedDocument:
    doc_id: str
    reason: str


@dataclass
class BuildResult:
    documents: int = 0  # valid manifest lines: built, blocked or skipped
    chunks: list[dict] = field(default_factory=list)
    blocked: list[BlockedDocument] = field(default_factory=list)
    blocked_lines: list[BlockedLine] = field(default_factory=list)  # manifest.jsonl, relations.jsonl
    skipped: list[dict] = field(default_factory=list)  # {"doc_id", "doc_type"}
    warnings: list[dict] = field(default_factory=list)  # {"code", ...}


def build(opts: Options, folder: Path | None = None) -> BuildResult:
    """Chunks of `folder` (default `docs_dir()`) in manifest order. Raises `FileNotFoundError` without a manifest."""
    folder = Path(folder) if folder is not None else docs_dir()
    manifest = load_manifest(folder)
    out = BuildResult(documents=len(manifest.documents), blocked_lines=manifest.blocked)
    out.warnings = [{"code": "manifest", "detail": text} for text in manifest.warnings]
    known = {meta["doc_id"]: meta for meta in manifest.documents}
    amending = {r["source_doc_id"] for r in manifest.relations if r["type"] in ("amends", "supplements")}
    unsure: dict[str, list[str]] = {}  # doc_id -> blocked relation lines it is the source of
    for line in manifest.blocked:
        if line.source_doc_id:
            unsure.setdefault(line.source_doc_id, []).append(str(line.line))
    built: set[str] = set()
    seen: dict[str, str] = {}  # chunk_id -> doc_id of the manifest line that produced it
    for meta in sorted(manifest.documents, key=lambda record: record["doc_type"] == "phu_luc"):
        doc_id = meta["doc_id"]
        if meta["doc_type"] in _OTHER_TASKS:
            out.skipped.append({"doc_id": doc_id, "doc_type": meta["doc_type"]})
            continue
        genre = "consolidated" if meta["is_consolidated"] else \
            "amending" if doc_id in amending or meta.get("amends") else "standard"
        parent = known.get(meta["parent_doc_id"]) if meta["doc_type"] == "phu_luc" else None
        try:
            if parent and any(b.doc_id == parent["doc_id"] for b in out.blocked):
                raise Blocked(f"văn bản mẹ {parent['doc_id']} bị chặn")
            if doc_id in unsure:
                raise Blocked(f"dòng quan hệ bị chặn (relations.jsonl dòng {', '.join(unsure[doc_id])}): "
                              "không biết chắc là văn bản sửa đổi hay văn bản thường")
            chunks, warnings = _document(folder, meta, genre, known, opts)
            _check_ids(chunks, seen)
        except Blocked as reason:
            out.blocked.append(BlockedDocument(doc_id, str(reason)))
        except Exception as error:  # one unforeseen file must not stop the batch; the message may quote the text
            out.blocked.append(BlockedDocument(doc_id, f"lỗi khi xử lý: {type(error).__name__}"))
        else:
            built.add(doc_id)
            seen.update((chunk["chunk_id"], doc_id) for chunk in chunks)
            out.chunks += chunks
            out.warnings += [{**warning, "doc_id": doc_id} for warning in warnings]
    out.warnings += [{"code": "appendix_blocked", "detail": b.doc_id, "doc_id": known[b.doc_id]["parent_doc_id"]}
                     for b in out.blocked if known[b.doc_id]["parent_doc_id"] in built]
    return out


def _document(folder: Path, meta: dict, genre: str, known: dict[str, dict], opts: Options) -> tuple[list[dict], list[dict]]:
    appendix, parents = meta["doc_type"] == "phu_luc", None
    if appendix:
        _check_appendix_id(meta, known)
        parents = {meta["parent_doc_id"], known[meta["parent_doc_id"]].get("consolidates")}
    text_source, doc = read_source(folder, meta)
    # Chunks of an appendix file belong to the parent document (data-model §6).
    used = {**meta, "text_source": text_source, "doc_id": meta["parent_doc_id"] if appendix else meta["doc_id"]}
    result = chunk_document(doc.text, meta=used, opts=opts, genre=genre, footnotes=doc.footnotes, images=doc.images,
                            appendix_of=parents)
    errors = [w for w in result.warnings if w["code"] == "blocked"]
    if errors:
        raise Blocked("lỗi cấu trúc: " + "; ".join(f"{w['cause']}: {w['detail']}" for w in errors))
    if appendix:
        _check_appendix(meta["doc_id"], doc.text, result)
    else:
        if not any(chunk["chunk_id"].split("#")[1].startswith("d") for chunk in result.chunks):
            raise Blocked("không tìm thấy Điều nào")
        _check_swallowed(doc.text, result.nodes)
    found = [(chunk["chunk_id"], error) for chunk in result.chunks for error in validate("chunk.schema.json", chunk)]
    if found:
        raise Blocked(f"sai chunk.schema.json, {len(found)} lỗi, đầu tiên ở {found[0][0]}: {found[0][1]}")
    warnings = [dict(zip(("code", "detail"), text.split(":", 1))) for text in doc.warnings] + result.warnings
    if meta.get("effective_exceptions"):
        warnings.append({"code": "effective_exceptions_not_applied",
                         "detail": "ngày hiệu lực riêng của từng chunk chưa áp dụng"})
    if meta["is_consolidated"]:
        warnings.append({"code": "consolidated_dates_not_applied",
                         "detail": "phần đã sửa đổi mang ngày của cả văn bản, chưa lọc được theo hiệu lực (T025)"})
    return result.chunks, warnings


def _check_appendix_id(meta: dict, known: Collection[str]) -> None:
    """`doc_id` of an appendix file is its parent plus `__plNN` (common.schema.json)."""
    parent = meta["parent_doc_id"]
    number = _APPENDIX_NUMBER.search(meta["doc_id"])
    if not number or meta["doc_id"] != parent + number[0]:
        raise Blocked(f"doc_id của phụ lục phải là parent_doc_id + __plNN, parent_doc_id đang là {parent}")
    if parent not in known:
        raise Blocked(f"văn bản mẹ {parent} của phụ lục không có trong manifest")


def _check_appendix(doc_id: str, text: str, result) -> None:
    """An appendix file holds nothing but the appendix its `__plNN` names and what `check_preface` let through."""
    outside, end = [], 0
    for node in result.nodes:
        if node["level"] in ("mo-dau", "phu-luc"):
            outside.append(text[end:node["char_start"]])
            end = node["char_end"]
    size = len("".join("".join([*outside, text[end:]]).split()))
    if size:
        raise Blocked(f"file phụ lục có {size} ký tự nằm ngoài phụ lục")
    found = sorted({chunk["chunk_id"].split("#")[1].split("~")[0] for chunk in result.chunks})
    number = _APPENDIX_NUMBER.search(doc_id)[1]
    if found != [f"pl{number}"]:
        raise Blocked(f"số phụ lục lệch: doc_id ghi pl{number}, đọc được {', '.join(found) or 'không có'}")


def _check_swallowed(text: str, nodes: list[dict]) -> None:
    """A cited "Phụ lục …" alone on its line opens an appendix there: the next article of the body ends up in it."""
    articles = [node for node in nodes if node["level"] == "dieu"]
    if not articles:
        return
    following = int(re.match(r"d([0-9]+)", articles[-1]["locator"])[1]) + 1
    for node in nodes:
        if node["level"] != "phu-luc":
            continue
        lines = split_lines(text[node["char_start"]:node["char_end"]])
        first = next((match for line in lines if (match := ARTICLE_RE.match(line.text))), None)
        if first and int(first[1]) == following and not first[2]:
            raise Blocked(f"nghi dòng mở {node['locator']} là viện dẫn phụ lục: Điều {following} của thân văn bản "
                          "nằm trong phụ lục")


def _check_ids(chunks: list[dict], seen: dict[str, str]) -> None:
    own: set[str] = set()
    for chunk in chunks:
        chunk_id = chunk["chunk_id"]
        if chunk_id in seen or chunk_id in own:
            raise Blocked(f"chunk_id trùng: {chunk_id}, đã có ở {seen.get(chunk_id, 'chính văn bản này')}")
        own.add(chunk_id)
