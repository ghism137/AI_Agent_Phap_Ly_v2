"""Open the source file of a manifest record and read its text, or say why it cannot be used (spec 002 T012).

Only a file whose kind is `chu` is read (`intake.file_kind`, FR-025): a page that is an image would silently lose
its clauses (FR-013). Content the readers cannot carry into text blocks the document too.
"""

from __future__ import annotations

import hashlib
import io
from pathlib import Path

from intake.docx_text import read_docx
from intake.file_kind import image_pixels_of, inspect
from intake.pdf_text import read_pdf
from intake.textdoc import TextDoc

_SOURCES = {"docx": "docx", "pdf": "pdf_text"}
_LOST_TEXT = ("formula_not_read", "object_not_read", "endnotes_not_read")


class Blocked(Exception):
    """The reason why one document gives no chunk."""


def read_source(folder: Path, meta: dict) -> tuple[str, TextDoc]:
    """(text_source, text) of the file the manifest approved. Raises `Blocked`."""
    home = (folder / meta["domain"] / meta["doc_type"]).resolve()
    path = (home / meta["file_name"]).resolve()
    if path.parent != home:  # the schema pattern of file_name still allows ".."
        raise Blocked(f"file_name trỏ ra ngoài thư mục văn bản: {meta['file_name']!r}")
    try:
        data = path.read_bytes()
    except OSError as error:
        raise Blocked(f"không mở được file {meta['file_name']}: {type(error).__name__}") from error
    if hashlib.sha256(data).hexdigest() != meta["file_sha256"]:
        raise Blocked(f"file_sha256 của {meta['file_name']} lệch manifest")
    file_format = meta["file_format"]
    _check_kind(path, file_format)
    try:
        doc = read_docx(data) if file_format == "docx" else read_pdf(data)
    except Exception as error:  # readers raise more than ValueError on a damaged download
        raise Blocked(f"không đọc được {file_format}: {type(error).__name__}") from error
    lost = [warning for warning in doc.warnings if warning.split(":")[0] in _LOST_TEXT]
    if lost:
        raise Blocked(f"thiếu nội dung khi đọc file: {', '.join(lost)}")
    if file_format == "pdf":
        _check_empty_pages(data, doc)
    return _SOURCES[file_format], doc


def _check_kind(path: Path, file_format: str) -> None:
    found = inspect(path)
    if found["ket_qua"] == "chu":
        return
    if found["ket_qua"] == "hong" and file_format == "docx":
        return  # also said of a short docx without pictures; a damaged one fails in the reader
    reason = f"file loại {found['ket_qua']} ({found.get('ly_do', '')})"
    pages = found.get("trang_can_ocr", "").split()
    if pages and path.suffix.lower() == ".pdf":
        reason += f", {len(pages)} trang cần OCR: {' '.join(pages)}"
    raise Blocked(reason)


def _check_empty_pages(data: bytes, doc: TextDoc) -> None:
    """A page without text but with a picture: `file_kind` calls it a scan only when the picture is large."""
    empty = [int(warning.split(":")[1]) for warning in doc.warnings if warning.startswith("page_without_text:")]
    if empty:
        from pypdf import PdfReader

        pages = PdfReader(io.BytesIO(data)).pages
        seen = [str(number) for number in empty if image_pixels_of(pages[number - 1].get("/Resources"))]
        if seen:
            raise Blocked(f"trang {' '.join(seen)} không có chữ nhưng có ảnh, cần OCR")
