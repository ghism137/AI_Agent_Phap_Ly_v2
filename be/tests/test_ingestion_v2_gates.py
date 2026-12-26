"""Fail-closed gates of `ingestion.v2_build`: documents that would lose or mix up text (spec 002 T012)."""

import io
import json
import os
import subprocess
import sys
import unittest
import zipfile
from pathlib import Path
from unittest import mock

from ingestion import v2_build, v2_chunker, v2_sources
from intake.textdoc import TextDoc
from tests import fixtures_docx as fx
from tests import fixtures_manifest as fm
from tests.test_ingestion_v2_build import _APPENDIX, _APPENDIX_LINES, _LINES, _MAIN, _SECOND, BuildCase, docx

_DRAWINGML = "http://schemas.openxmlformats.org/drawingml/2006/main"


def scanned_pdf(width: int = 1200, height: int = 1600) -> bytes:
    """One page that is only an image, written by hand."""
    objects = [
        "<< /Type /Catalog /Pages 2 0 R >>", "<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        "<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Resources << /XObject << /I 4 0 R >> >> >>",
        f"<< /Type /XObject /Subtype /Image /Width {width} /Height {height} /Length 1 >>\nstream\nx\nendstream",
    ]
    out, offsets = "%PDF-1.4\n", []
    for number, body in enumerate(objects, 1):
        offsets.append(len(out))
        out += f"{number} 0 obj\n{body}\nendobj\n"
    xref = len(out)
    out += f"xref\n0 {len(objects) + 1}\n0000000000 65535 f \n"
    out += "".join(f"{offset:010d} 00000 n \n" for offset in offsets)
    out += f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n"
    return out.encode("ascii")


def scanned_docx() -> bytes:
    """A docx whose only content is a large picture."""
    buffer = io.BytesIO(fx.make_docx(fx.paragraph()))
    with zipfile.ZipFile(buffer, "a") as archive:
        archive.writestr("word/media/image1.png", b"0" * 200_000)
    return buffer.getvalue()


class SourceGateTests(BuildCase):
    def test_scans_are_not_read(self):
        for name, data, format_ in (("scan.pdf", scanned_pdf(), "pdf"), ("scan.docx", scanned_docx(), "docx")):
            with self.subTest(name=name):
                record = self.add(_SECOND, data, file_format=format_, file_name=name)
                self.assert_blocked(self.build(self.add(), record), "loại scan")

    def test_only_usable_text_is_read(self):
        record = self.add(_SECOND, file_format="pdf", file_name="mau.pdf")
        for kind, pages in (("scan_co_chu", "1"), ("lan_lon", "2 5"), ("loi_font", "1"), ("doc_cu", ""), ("hong", "")):
            found = {"ket_qua": kind, "ly_do": "lý do mẫu", "trang_can_ocr": pages}
            real = v2_sources.inspect

            def fake(path, found=found, real=real, name=record["file_name"]):
                return found if path.name == name else real(path)

            with self.subTest(kind=kind), mock.patch.object(v2_sources, "inspect", fake):
                result = self.build(self.add(), record)
                self.assert_blocked(result, f"loại {kind}")
                if pages:
                    self.assertIn(f"{len(pages.split())} trang cần OCR: {pages}", result.blocked[0].reason)

    def test_page_that_is_a_small_image(self):
        """Under the size `file_kind` calls a scan, the page still has something to read and no text."""
        record = self.add(_SECOND, scanned_pdf(600, 800), file_format="pdf", file_name="mau.pdf")
        real = v2_sources.inspect
        with mock.patch.object(v2_sources, "inspect", lambda p: {"ket_qua": "chu"} if p.suffix == ".pdf" else real(p)):
            self.assert_blocked(self.build(self.add(), record), "trang 1 không có chữ nhưng có ảnh")

    def test_short_docx_is_read(self):
        short = ("PHỤ LỤC I", "DANH MỤC MẪU", "Mục thử.")
        result = self.build(self.add(), self.appendix(lines=short))
        self.assertEqual(result.blocked, [])
        self.assertEqual(result.chunks[-1]["content"], "\n".join(short))

    def test_unread_content_blocks(self):
        record = self.add(_SECOND)
        for code in ("formula_not_read:1", "object_not_read:2", "endnotes_not_read"):
            real = v2_sources.read_docx

            def fake(data, code=code, real=real):
                doc = real(data)
                return TextDoc(doc.text, warnings=[code])

            with self.subTest(code=code), mock.patch.object(v2_sources, "read_docx", fake):
                result = self.build(record)
                self.assertEqual(result.chunks, [])
                self.assertIn(code.split(":")[0], result.blocked[0].reason)

    def test_picture_blocks_only_inside_content(self):
        picture = f'<w:r><w:drawing><a:blip xmlns:a="{_DRAWINGML}"/></w:drawing></w:r>'
        lines = [fx.paragraph(line) for line in _LINES]
        result = self.build(self.add(), self.add(_SECOND, fx.make_docx("".join([*lines, fx.paragraph(picture)]))))
        self.assert_blocked(result, "image_not_read: d2: 1 ảnh")
        result = self.build(self.add(data=fx.make_docx("".join([lines[0], fx.paragraph(picture), *lines[1:]]))))
        self.assertEqual([(w["code"], w["detail"][:7]) for w in result.warnings], [("image_not_read", "mo-dau:")])
        self.assertEqual(len(result.chunks), 2)


class StructureGateTests(BuildCase):
    def test_body_without_articles(self):
        data = docx("NGHỊ QUYẾT GIẢ LẬP DÙNG ĐỂ KIỂM THỬ", "1. Nội dung quyết nghị mẫu do nhóm tự đặt ra.",
                    "2. Giao cơ quan giả lập thực hiện đúng nội dung mẫu này.", *_APPENDIX_LINES)
        self.assert_blocked(self.build(self.add(), self.add(_SECOND, data)), "không tìm thấy Điều nào")

    def test_body_swallowed_by_a_cited_appendix(self):
        data = docx("Điều 1. Phạm vi mẫu", "Danh mục thực hiện theo quy định mẫu được nêu tại", "Phụ lục I",
                    "kèm theo văn bản giả lập dùng cho việc kiểm thử.", "Điều 2. Đối tượng mẫu",
                    "Đối tượng mẫu do nhóm tự đặt ra để kiểm thử.")
        self.assert_blocked(self.build(self.add(), self.add(_SECOND, data)), "viện dẫn")

    def test_form_with_its_own_articles_stays(self):
        data = docx(*_LINES, "PHỤ LỤC I", "MẪU HỢP ĐỒNG", "Điều 1. Công việc mẫu", "Nội dung công việc mẫu.")
        self.assertEqual(self.build(self.add(data=data)).blocked, [])

    def test_text_outside_the_appendix(self):
        lines = ("BẢNG MỨC MẪU", "Mức MATMAT là năm.", *_APPENDIX_LINES)
        result = self.build(self.add(), self.appendix(lines=lines))
        self.assert_blocked(result, "appendix_preface: 2 dòng chữ lạ", _APPENDIX)
        self.assertNotIn("MATMAT", result.blocked[0].reason)

    def test_appendix_doc_id_is_the_parent_plus_number(self):
        for doc_id, parent in (("05_2099_ND-CP", _MAIN), (_APPENDIX, _SECOND), (_APPENDIX, _APPENDIX)):
            with self.subTest(doc_id=doc_id, parent=parent):
                record = self.appendix(doc_id) | {"parent_doc_id": parent}
                result = self.build(self.add(), self.add(_SECOND), record)
                self.assertEqual([b.doc_id for b in result.blocked], [doc_id])
                self.assertIn("__plNN", result.blocked[0].reason)

    def test_appendices_are_built_last(self):
        parent = self.add(data=docx(*_LINES, *_APPENDIX_LINES))
        result = self.build(self.appendix(), parent, self.add(_SECOND))
        self.assertEqual([b.doc_id for b in result.blocked], [_APPENDIX])
        self.assertEqual([c["doc_id"] for c in result.chunks], [_MAIN] * 3 + [_SECOND] * 2)
        ordered = self.build(self.appendix(), self.add(), self.add(_SECOND))
        self.assertEqual(ordered.chunks[-1]["chunk_id"], f"{_MAIN}#pl01")


class RelationAndWarningTests(BuildCase):
    def test_blocked_relation_blocks_its_source(self):
        result = self.build(self.add(), self.add(_SECOND), relations=["", fm.relation(effective_from=None)])
        self.assert_blocked(result, "relations.jsonl dòng 2")

    def test_consolidated_dates_are_flagged(self):
        record = self.add("04_VBHN-ABC", is_consolidated=True, consolidates=_MAIN, consolidated_through=[_SECOND])
        self.assertIn("consolidated_dates_not_applied", [w["code"] for w in self.build(record).warnings])

    def test_supplements_means_amending(self):
        genres = {}
        real = v2_build.chunk_document

        def spy(text, *, meta, genre, **options):
            genres[meta["doc_id"]] = genre
            return real(text, meta=meta, genre=genre, **options)

        with mock.patch.object(v2_build, "chunk_document", spy):
            self.build(self.add(_SECOND), relations=[fm.relation(type="supplements")])
        self.assertEqual(genres, {_SECOND: "amending"})

    def test_all_other_types_are_skipped(self):
        records = [fm.document_meta("05_2099_ND-CP"), fm.document_meta("06_2099_ND-CP"),
                   fm.document_meta("07_2099_ND-CP"), fm.document_meta("08_2099_ND-CP")]
        types = ("an_le", "ban_an", "giai_dap", "bieu_mau")
        records = [record | {"doc_type": kind} for record, kind in zip(records, types)]
        manifest = v2_build.load_manifest
        with mock.patch.object(v2_build, "load_manifest", lambda folder: self._with(manifest(folder), records)):
            result = self.build(self.add())
        self.assertEqual([s["doc_type"] for s in result.skipped], list(types))
        self.assertEqual(result.blocked, [])

    def _with(self, manifest, records):
        manifest.documents += records
        return manifest

    def test_parser_issues_are_warnings(self):
        data = docx(*_LINES, "Câu mẫu có “dấu ngoặc mở mà không được đóng lại.")
        self.assertIn("quote_unbalanced", [w["code"] for w in self.build(self.add(data=data)).warnings])

    def test_duplicate_id_inside_a_document_leaves_no_trace(self):
        real = v2_build.chunk_document

        def doubled(text, *, meta, **options):
            result = real(text, meta=meta, **options)
            if meta["doc_id"] == _MAIN:
                result.chunks.append({**result.chunks[0], "chunk_id": f"{_SECOND}#d1"})
                result.chunks.append(result.chunks[-1])
            return result

        with mock.patch.object(v2_build, "chunk_document", doubled):
            result = self.build(self.add(), self.add(_SECOND))
        self.assertEqual([b.doc_id for b in result.blocked], [_MAIN])
        self.assertIn("chính văn bản này", result.blocked[0].reason)
        self.assertEqual([c["chunk_id"] for c in result.chunks], [f"{_SECOND}#d1", f"{_SECOND}#d2"])


class ConsoleTests(BuildCase):
    def test_empty_manifest_keeps_the_old_output(self):
        self.out.write_bytes(b"old")
        self.manifest()
        code, log = self.run_main()
        self.assertEqual((code, self.out.read_bytes()), (2, b"old"))
        self.assertIn("không có văn bản", log)

    def test_output_is_replaced_through_a_temporary_file(self):
        self.manifest(self.add())
        self.out.write_bytes(b"old")
        with mock.patch.object(v2_chunker.os, "replace", side_effect=OSError("giả lập")):
            self.assertEqual(self.run_main()[0], 2)
        self.assertEqual(self.out.read_bytes(), b"old")
        self.assertEqual(list(self.root.glob("*.tmp")), [])

    def test_report_lines(self):
        fm.write_jsonl(self.folder / "manifest.jsonl",
                       [self.add(), "", fm.document_meta("05_2099_ND-CP", doc_type="bieu_mau", parent_doc_id=_MAIN),
                        "", "hỏng"])
        code, log = self.run_main()
        self.assertEqual(code, 1)
        for text in ("CHẶN manifest.jsonl dòng 5", "BỎ QUA 05_2099_ND-CP", "CẢNH BÁO manifest: 1",
                     "relations.jsonl not found"):
            self.assertIn(text, log)

    def test_report_never_repeats_a_quote(self):
        quote = "BIMAT câu trích giả lập ở xã Ea H'Leo, dùng để kiểm thử. " * 10
        bad = fm.document_meta(_SECOND, official_title=[quote], short_name=quote, valid_from=quote)
        bad["provenance"]["issued_date"]["evidence"] = quote
        long_id = fm.document_meta() | {"doc_id": quote}
        self.manifest(self.add(), bad, long_id)
        code, log = self.run_main()
        self.assertEqual(code, 1)
        self.assertNotIn("BIMAT", log)

    def test_module_with_a_lone_surrogate(self):
        bad = json.dumps(fm.document_meta(_SECOND) | {"doc_id": "\ud800"})
        self.manifest(self.add(), bad)
        run = subprocess.run(
            [sys.executable, "-B", "-m", "ingestion.v2_chunker", "--out", str(self.out)],
            cwd=Path(__file__).resolve().parents[1], env={**os.environ, "PYTHONIOENCODING": "cp1252"},
            capture_output=True, timeout=120,
        )
        self.assertEqual(run.returncode, 1, run.stderr.decode("utf-8", "replace"))
        self.assertIn("\\ud800", run.stderr.decode("utf-8"))


if __name__ == "__main__":
    unittest.main()
