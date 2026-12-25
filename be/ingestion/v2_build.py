"""Chunk every document of `van_ban/` that the manifest lists (spec 002 T012; FR-001, FR-008, data-model §6).

    build(opts) -> BuildResult

A document that cannot be trusted (source file, structure, schema, identifiers) gives no chunk and is listed in
`blocked` with the reason; the others are still built (constitution V). The command line is in `v2_chunker`.
"""

from __future__ import annotations

import hashlib
import io
import re
from dataclasses import dataclass, field
from pathlib import Path

from data_paths import docs_dir
from intake.docx_text import read_docx
from intake.pdf_text import has_text_layer, read_pdf
from intake.schemas import validate
from intake.textdoc import TextDoc

from .v2_chunker import chunk_document
from .v2_manifest import BlockedLine, load_manifest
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


class _Blocked(Exception):
    """The reason why one document gives no chunk."""


def build(opts: Options, folder: Path | None = None) -> BuildResult:
    """Chunks of `folder` (default `docs_dir()`) in manifest order. Raises `FileNotFoundError` without a manifest."""
    folder = Path(folder) if folder is not None else docs_dir()
    manifest = load_manifest(folder)
    out = BuildResult(documents=len(manifest.documents), blocked_lines=manifest.blocked)
    out.warnings = [{"code": "manifest", "detail": text} for text in manifest.warnings]
    known = {meta["doc_id"] for meta in manifest.documents}
    amending = {r["source_doc_id"] for r in manifest.relations if r["type"] in ("amends", "supplements")}
    seen: dict[str, str] = {}  # chunk_id -> doc_id of the manifest line that produced it
    for meta in manifest.documents:
        doc_id = meta["doc_id"]
        if meta["doc_type"] in _OTHER_TASKS:
            out.skipped.append({"doc_id": doc_id, "doc_type": meta["doc_type"]})
            continue
        genre = "consolidated" if meta["is_consolidated"] else \
            "amending" if doc_id in amending or meta.get("amends") else "standard"
        try:
            chunks, warnings = _document(folder, meta, genre, known, opts)
            _check_ids(chunks, seen)
        except _Blocked as reason:
            out.blocked.append(BlockedDocument(doc_id, str(reason)))
        except Exception as error:  # one unforeseen file must not stop the batch; the message may quote the text
            out.blocked.append(BlockedDocument(doc_id, f"lỗi khi xử lý: {type(error).__name__}"))
        else:
            seen.update((chunk["chunk_id"], doc_id) for chunk in chunks)
            out.chunks += chunks
            out.warnings += [{**warning, "doc_id": doc_id} for warning in warnings]
    return out


def _document(folder: Path, meta: dict, genre: str, known: set[str], opts: Options) -> tuple[list[dict], list[dict]]:
    appendix = meta["doc_type"] == "phu_luc"
    if appendix and meta["parent_doc_id"] not in known:
        raise _Blocked(f"văn bản mẹ {meta['parent_doc_id']} của phụ lục không có trong manifest")
    text_source, doc = _read(folder, meta)
    # Chunks of an appendix file belong to the parent document (data-model §6).
    used = {**meta, "text_source": text_source, "doc_id": meta["parent_doc_id"] if appendix else meta["doc_id"]}
    result = chunk_document(doc.text, meta=used, opts=opts, genre=genre, footnotes=doc.footnotes)
    errors = [w for w in result.warnings if w["code"] == "blocked"]
    if errors:
        raise _Blocked("lỗi cấu trúc: " + "; ".join(f"{w['cause']}: {w['detail']}" for w in errors))
    if not result.chunks:
        raise _Blocked("không tách được chunk nào")
    if appendix:
        _check_appendix(meta["doc_id"], result.chunks)
    found = [(chunk["chunk_id"], error) for chunk in result.chunks for error in validate("chunk.schema.json", chunk)]
    if found:
        raise _Blocked(f"sai chunk.schema.json, {len(found)} lỗi, đầu tiên ở {found[0][0]}: {found[0][1]}")
    warnings = [dict(zip(("code", "detail"), text.split(":", 1))) for text in doc.warnings] + result.warnings
    if meta.get("effective_exceptions"):
        warnings.append({"code": "effective_exceptions_not_applied",
                         "detail": "ngày hiệu lực riêng của từng chunk chưa áp dụng"})
    return result.chunks, warnings


def _read(folder: Path, meta: dict) -> tuple[str, TextDoc]:
    """(text_source, text) of the source file, after checking that it is the file the manifest approved."""
    home = (folder / meta["domain"] / meta["doc_type"]).resolve()
    path = (home / meta["file_name"]).resolve()
    if path.parent != home:  # the schema pattern of file_name still allows ".."
        raise _Blocked(f"file_name trỏ ra ngoài thư mục văn bản: {meta['file_name']!r}")
    try:
        data = path.read_bytes()
    except OSError as error:
        raise _Blocked(f"không mở được file {meta['file_name']}: {type(error).__name__}") from error
    if hashlib.sha256(data).hexdigest() != meta["file_sha256"]:
        raise _Blocked(f"file_sha256 của {meta['file_name']} lệch manifest")
    try:
        if meta["file_format"] == "docx":
            return "docx", read_docx(data)
        from pypdf import PdfReader

        if not has_text_layer([page.extract_text() or "" for page in PdfReader(io.BytesIO(data)).pages]):
            raise _Blocked("pdf không đủ lớp chữ (bản scan), cần OCR")
        return "pdf_text", read_pdf(data)
    except _Blocked:
        raise
    except Exception as error:  # readers raise more than ValueError on a damaged download
        raise _Blocked(f"không đọc được {meta['file_format']}: {type(error).__name__}") from error


def _check_appendix(doc_id: str, chunks: list[dict]) -> None:
    """An appendix file holds appendices only, and the one its `__plNN` names."""
    found = sorted({chunk["chunk_id"].split("#")[1].split("~")[0] for chunk in chunks})
    if not all(locator.startswith("pl") for locator in found):
        raise _Blocked(f"file phụ lục có đơn vị không phải phụ lục: {', '.join(found)}")
    number = _APPENDIX_NUMBER.search(doc_id)
    if number and found != [f"pl{number[1]}"]:
        raise _Blocked(f"số phụ lục lệch: doc_id ghi pl{number[1]}, đọc được {', '.join(found)}")


def _check_ids(chunks: list[dict], seen: dict[str, str]) -> None:
    own: set[str] = set()
    for chunk in chunks:
        chunk_id = chunk["chunk_id"]
        if chunk_id in seen or chunk_id in own:
            raise _Blocked(f"chunk_id trùng: {chunk_id}, đã có ở {seen.get(chunk_id, 'chính văn bản này')}")
        own.add(chunk_id)
