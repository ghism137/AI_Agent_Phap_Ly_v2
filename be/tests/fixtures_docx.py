"""Synthetic inputs for the intake tests (spec 002, T004): docx bytes, a saved source page, a temporary `Data/` tree.

Everything here is invented: made-up document numbers and placeholder names, never real legal text.
The docx files are the smallest WordprocessingML that exercises `intake.docx_text`, built in memory with `zipfile`.
"""

from __future__ import annotations

import csv
import io
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape, quoteattr

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
CATALOG_COLUMNS = [
    "id", "title", "official_number", "doc_id", "domain", "groups", "role", "priority", "verify", "status",
    "download_status", "source_url", "source_site", "assignee", "notes",
]


def text_run(text: str, *, superscript: bool = False) -> str:
    props = '<w:rPr><w:vertAlign w:val="superscript"/></w:rPr>' if superscript else ""
    return f'<w:r>{props}<w:t xml:space="preserve">{escape(text)}</w:t></w:r>'


def footnote_ref(footnote_id: int) -> str:
    """Run that points at a Word footnote in `footnotes.xml`."""
    return f'<w:r><w:rPr><w:vertAlign w:val="superscript"/></w:rPr><w:footnoteReference w:id="{footnote_id}"/></w:r>'


def paragraph(*parts: str, num: tuple[int, int] | None = None, style: str | None = None) -> str:
    """One `w:p`. A part that starts with `<` is run XML, any other string becomes a plain run."""
    props = ""
    if style:
        props += f'<w:pStyle w:val="{style}"/>'
    if num:
        props += f'<w:numPr><w:ilvl w:val="{num[1]}"/><w:numId w:val="{num[0]}"/></w:numPr>'
    runs = "".join(part if part.startswith("<") else text_run(part) for part in parts)
    return f"<w:p><w:pPr>{props}</w:pPr>{runs}</w:p>"


def cell(*paragraphs: str, span: int = 1, vmerge: str | None = None) -> str:
    """One table cell; strings that are not XML become one paragraph each. `vmerge` is `restart` or `continue`."""
    props = f'<w:gridSpan w:val="{span}"/>' if span > 1 else ""
    if vmerge:
        props += f'<w:vMerge w:val="{vmerge}"/>'
    body = "".join(p if p.startswith("<") else paragraph(p) for p in paragraphs) or paragraph()
    return f"<w:tc><w:tcPr>{props}</w:tcPr>{body}</w:tc>"


def table(rows: list[list[str]]) -> str:
    """A `w:tbl`; a cell that is not already `w:tc` XML is wrapped with `cell`."""
    xml = "".join(
        "<w:tr>" + "".join(c if c.startswith("<w:tc>") else cell(c) for c in row) + "</w:tr>" for row in rows
    )
    return f"<w:tbl><w:tblPr/>{xml}</w:tbl>"


def numbering_xml(
    levels: dict[int, list[tuple[int, int, str, str]]], nums: dict[int, tuple[int, dict[int, int]]]
) -> str:
    """`levels`: abstractNumId -> [(ilvl, start, numFmt, lvlText)]; `nums`: numId -> (abstractNumId, {ilvl: start})."""
    abstracts = "".join(
        f'<w:abstractNum w:abstractNumId="{abstract_id}">'
        + "".join(
            f'<w:lvl w:ilvl="{ilvl}"><w:start w:val="{start}"/><w:numFmt w:val="{fmt}"/>'
            f"<w:lvlText w:val={quoteattr(lvl_text)}/></w:lvl>"
            for ilvl, start, fmt, lvl_text in entries
        )
        + "</w:abstractNum>"
        for abstract_id, entries in levels.items()
    )
    instances = "".join(
        f'<w:num w:numId="{num_id}"><w:abstractNumId w:val="{abstract_id}"/>'
        + "".join(
            f'<w:lvlOverride w:ilvl="{ilvl}"><w:startOverride w:val="{start}"/></w:lvlOverride>'
            for ilvl, start in overrides.items()
        )
        + "</w:num>"
        for num_id, (abstract_id, overrides) in nums.items()
    )
    return f'<w:numbering xmlns:w="{W}">{abstracts}{instances}</w:numbering>'


def make_docx(
    body: str, *, footnotes: dict[int, str] | None = None, numbering: str | None = None, styles: str | None = None
) -> bytes:
    """Zip a minimal docx. `footnotes` maps footnote id to text; `styles` is the inner XML of `w:styles`."""
    parts = {"word/document.xml": f'<w:document xmlns:w="{W}"><w:body>{body}<w:sectPr/></w:body></w:document>'}
    if footnotes is not None:
        separator = '<w:footnote w:type="separator" w:id="-1"><w:p><w:r><w:separator/></w:r></w:p></w:footnote>'
        notes = "".join(
            f'<w:footnote w:id="{note_id}"><w:p><w:r><w:footnoteRef/></w:r>{text_run(" " + text)}</w:p></w:footnote>'
            for note_id, text in footnotes.items()
        )
        parts["word/footnotes.xml"] = f'<w:footnotes xmlns:w="{W}">{separator}{notes}</w:footnotes>'
    if numbering is not None:
        parts["word/numbering.xml"] = numbering
    if styles is not None:
        parts["word/styles.xml"] = f'<w:styles xmlns:w="{W}">{styles}</w:styles>'
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        for name, xml in parts.items():
            archive.writestr(name, '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>' + xml)
    return buffer.getvalue()


def sample_docx() -> bytes:
    """Paragraphs, a table and two Word footnotes."""
    body = (
        paragraph("QUY ĐỊNH MẪU")
        + paragraph("Điều 1. Phạm vi mẫu", footnote_ref(2))
        + paragraph("1. Nội dung thử nghiệm", footnote_ref(3), " do nhóm tự đặt.")
        + table([["STT", "Tên mục"], ["1", "Mục thử A"]])
        + paragraph("Điều 2. Hiệu lực thi hành")
    )
    return make_docx(body, footnotes={2: "Chú thích mẫu thứ nhất.", 3: "Chú thích mẫu thứ hai."})


def text_footnote_docx() -> bytes:
    """Footnotes typed as text: superscript `[n]` in the body and a `[n] ...` block at the end of the document."""
    body = (
        paragraph("Điều 1. Phạm vi mẫu", text_run("[1]", superscript=True))
        + paragraph("1. Nội dung thử nghiệm", text_run("[2]", superscript=True), ".")
        + paragraph("Người ký mẫu")
        + paragraph("[1] Ghi chú mẫu thứ nhất.")
        + paragraph("Đoạn nối của ghi chú thứ nhất.")
        + paragraph("[2] Ghi chú mẫu thứ hai.")
    )
    return make_docx(body)


def source_page_html(
    url: str = "https://vbpl.vn/trang-mau", status: str = "Còn hiệu lực", valid_from: str = "01/07/2020"
) -> str:
    """A saved source page as a browser writes it, with the `saved from url` comment."""
    return (
        "<!DOCTYPE html>\n"
        f"<!-- saved from url=({len(url):04d}){url} -->\n"
        '<html lang="vi"><head><meta charset="utf-8"><title>Trang mẫu</title>'
        "<style>p { color: black; }</style><script>var x = 1;</script></head><body>"
        "<h1>Văn bản mẫu 01/2099/NĐ-CP</h1>"
        f"<p>Tình trạng hiệu lực: {escape(status)}</p>"
        f"<p>Ngày có hiệu lực: {escape(valid_from)}</p>"
        "</body></html>\n"
    )


def catalog_row(catalog_id: str = "LD-01", **values: str) -> dict[str, str]:
    """A catalog row with harmless defaults; `values` override any column."""
    row = dict.fromkeys(CATALOG_COLUMNS, "")
    row.update(
        id=catalog_id, title="Nghị định mẫu", official_number="01/2099/NĐ-CP", doc_id="01_2099_ND-CP",
        domain="lao_dong", role="Gốc", status="chua_xac_dinh", download_status="da_tai",
        source_url="https://vbpl.vn/trang-mau", source_site="vbpl", assignee="m1",
    )
    row.update(values)
    return row


def make_data_tree(root: Path, rows: list[dict[str, str]] | None = None) -> Path:
    """Create `danh_muc/`, `nhap/`, `xu_ly/`, `van_ban/` under `root` with a `catalog.csv` (UTF-8 with BOM)."""
    for name in ("danh_muc", "nhap/quy_pham/LD", "xu_ly", "van_ban"):
        (root / name).mkdir(parents=True, exist_ok=True)
    with (root / "danh_muc" / "catalog.csv").open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, CATALOG_COLUMNS)
        writer.writeheader()
        writer.writerows([catalog_row()] if rows is None else rows)
    return root
