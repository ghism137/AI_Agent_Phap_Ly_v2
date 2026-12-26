"""`python -m ingestion.v2_chunker` over a made-up `van_ban/` folder (spec 002 T012)."""

import contextlib
import hashlib
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from ingestion import v2_build, v2_chunker, v2_sources
from ingestion.v2_split import Options
from intake.schemas import validate
from intake.textdoc import TextDoc
from tests import fixtures_docx as fx
from tests import fixtures_manifest as fm
from tests.test_intake_pdf import make_pdf

_MAIN = "01_2099_ND-CP"
_SECOND = "02_2099_ND-CP"
_APPENDIX = "01_2099_ND-CP__pl01"
_LINES = ("QUY ĐỊNH GIẢ LẬP", "Điều 1. Phạm vi mẫu", "Quy tắc mẫu dùng cho kiểm thử, do nhóm tự đặt ra để thử việc đọc.",
          "Điều 2. Đối tượng mẫu", "Đối tượng mẫu do nhóm tự đặt ra, không lấy từ văn bản thật nào.")
_APPENDIX_LINES = ("PHỤ LỤC I", "DANH MỤC MẪU", "Mục thử thứ nhất do nhóm tự đặt ra, không lấy từ văn bản thật nào.",
                   "Mục thử thứ hai cũng do nhóm tự đặt ra để đủ chữ cho việc kiểm dạng file.")


def docx(*lines):
    return fx.make_docx("".join(fx.paragraph(line) for line in lines))


class BuildCase(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.folder = self.root / "van_ban"
        self.folder.mkdir()
        self.out = self.root / "out.json"
        clean = {k: v for k, v in os.environ.items() if not k.startswith("CHUNK_")}
        patch = mock.patch.dict(os.environ, {**clean, "DATA_ROOT": str(self.root)}, clear=True)
        patch.start()
        self.addCleanup(patch.stop)

    def add(self, doc_id=_MAIN, data=None, **changes):
        """Write the source file and return its manifest record."""
        data = docx(*_LINES) if data is None else data
        meta = fm.document_meta(doc_id, **{"file_sha256": hashlib.sha256(data).hexdigest(), **changes})
        home = self.folder / meta["domain"] / meta["doc_type"]
        home.mkdir(parents=True, exist_ok=True)
        (home / meta["file_name"]).write_bytes(data)
        return meta

    def appendix(self, doc_id=_APPENDIX, lines=_APPENDIX_LINES, **changes):
        return self.add(doc_id, docx(*lines), doc_type="phu_luc", parent_doc_id=_MAIN, **changes)

    def manifest(self, *records, relations=()):
        fm.write_jsonl(self.folder / "manifest.jsonl", list(records))
        fm.write_jsonl(self.folder / "relations.jsonl", list(relations))

    def build(self, *records, **options):
        self.manifest(*records, **options)
        return v2_build.build(Options.from_env())

    def run_main(self):
        stderr = io.StringIO()
        with contextlib.redirect_stderr(stderr):
            code = v2_chunker.main(["--out", str(self.out)])
        return code, stderr.getvalue()

    def assert_blocked(self, result, text, doc_id=_SECOND):
        """Only `doc_id` is blocked, and the first document is still built."""
        self.assertEqual([b.doc_id for b in result.blocked], [doc_id])
        self.assertIn(text, result.blocked[0].reason)
        self.assertEqual({c["doc_id"] for c in result.chunks}, {_MAIN})


class ChunkTests(BuildCase):
    def test_docx_document(self):
        result = self.build(self.add(), self.add(_SECOND))
        self.assertEqual((result.documents, result.blocked, result.skipped, result.warnings), (2, [], [], []))
        self.assertEqual([c["chunk_id"] for c in result.chunks],
                         [f"{_MAIN}#d1", f"{_MAIN}#d2", f"{_SECOND}#d1", f"{_SECOND}#d2"])
        for chunk in result.chunks:
            self.assertEqual(validate("chunk.schema.json", chunk), [])
            self.assertEqual((chunk["text_source"], chunk["valid_from"]), ("docx", "2099-03-01"))

    def test_footnotes_reach_the_chunk(self):
        body = fx.paragraph("Điều 1. Phạm vi mẫu") + fx.paragraph("Quy tắc mẫu", fx.footnote_ref(2), ".") + fx.paragraph(
            "Câu bổ sung do nhóm tự đặt ra để đủ chữ cho việc kiểm dạng file, không lấy từ văn bản nào cả, chỉ dùng cho kiểm thử.")
        data = fx.make_docx(body, footnotes={2: "Chú thích giả lập."})
        chunk = self.build(self.add(data=data)).chunks[0]
        self.assertEqual(chunk["footnotes"], [{"marker": "[^1]", "text": "Chú thích giả lập."}])
        self.assertNotIn("[^1]", chunk["content"])

    def test_effective_exceptions_are_reported(self):
        exception = {"locators": ["d2"], "valid_from": "2099-05-01",
                     "provenance": {"method": "file_text", "evidence": "Điều giả lập", "evidence_file": "a.docx"}}
        result = self.build(self.add(effective_exceptions=[exception]))
        self.assertEqual([(w["code"], w["doc_id"]) for w in result.warnings],
                         [("effective_exceptions_not_applied", _MAIN)])
        self.assertEqual({c["valid_from"] for c in result.chunks}, {"2099-03-01"})

    def test_genre(self):
        genres = {}
        real = v2_build.chunk_document

        def spy(text, *, meta, genre, **options):
            genres[meta["doc_id"]] = genre
            return real(text, meta=meta, genre=genre, **options)

        third, fourth = "03_2099_ND-CP", "04_VBHN-ABC"
        records = [self.add(), self.add(_SECOND), self.add(third, amends=[_MAIN]),
                   self.add(fourth, is_consolidated=True, consolidates=_MAIN, consolidated_through=[_SECOND])]
        with mock.patch.object(v2_build, "chunk_document", spy):
            self.build(*records, relations=[fm.relation()])  # its source is the second document
        self.assertEqual(genres, {_MAIN: "standard", _SECOND: "amending", third: "amending", fourth: "consolidated"})

    def test_other_document_types_are_skipped(self):
        record = fm.document_meta("05_2099_ND-CP", doc_type="bieu_mau", parent_doc_id=_MAIN)
        result = self.build(self.add(), record)
        self.assertEqual(result.skipped, [{"doc_id": "05_2099_ND-CP", "doc_type": "bieu_mau"}])
        self.assertEqual(result.blocked, [])

    def test_thresholds_come_from_the_environment(self):
        sentence = "Quy tắc mẫu dùng cho kiểm thử. " * 4
        record = self.add(data=docx("Điều 1. Phạm vi mẫu", f"1. {sentence}", f"2. {sentence}"))
        self.assertEqual(len(self.build(record).chunks), 1)
        with mock.patch.dict(os.environ, {"CHUNK_MAX_CHARS": "150", "CHUNK_MIN_CHARS": "20",
                                          "CHUNK_SOLID_MAX_CHARS": "150"}):
            self.assertEqual([c["chunk_id"] for c in self.build(record).chunks], [f"{_MAIN}#d1k1", f"{_MAIN}#d1k2"])


class SourceFileTests(BuildCase):
    def test_missing_file(self):
        missing = fm.document_meta(_SECOND)
        self.assert_blocked(self.build(self.add(), missing), "không mở được file")

    def test_hash_mismatch(self):
        self.assert_blocked(self.build(self.add(), self.add(_SECOND, file_sha256="1" * 64)), "file_sha256")

    def test_file_name_outside_the_folder(self):
        record = self.add(_SECOND, file_name="x.docx") | {"file_name": ".."}
        self.assert_blocked(self.build(self.add(), record), "ra ngoài thư mục")

    def test_damaged_docx(self):
        self.assert_blocked(self.build(self.add(), self.add(_SECOND, b"not a zip")), "không đọc được docx")

    def test_pdf_without_enough_text(self):
        record = self.add(_SECOND, make_pdf(["Sample page."]), file_format="pdf", file_name="ngan.pdf")
        self.assert_blocked(self.build(self.add(), record), "loại hong")

    def test_damaged_pdf(self):
        record = self.add(_SECOND, b"not a pdf", file_format="pdf", file_name="hong.pdf")
        self.assert_blocked(self.build(self.add(), record), "loại hong")

    def test_pdf_with_text_layer(self):
        record = self.add(data=make_pdf(["Sample page."], ["Sample page."], []), file_format="pdf", file_name="chu.pdf")
        doc = TextDoc("\n".join(_LINES), warnings=["pdf_table_raw", "page_without_text:3"])
        with mock.patch.object(v2_sources, "inspect", return_value={"ket_qua": "chu"}), \
                mock.patch.object(v2_sources, "read_pdf", return_value=doc):
            result = self.build(record)
        self.assertEqual({c["text_source"] for c in result.chunks}, {"pdf_text"})
        self.assertEqual([(w["code"], w.get("detail")) for w in result.warnings],
                         [("pdf_table_raw", None), ("page_without_text", "3")])


class BlockedTests(BuildCase):
    def test_structure_error_is_not_explained_by_notes(self):
        long = "Nội dung mẫu do nhóm tự đặt ra để kiểm thử, không lấy từ văn bản nào."
        data = docx("Điều 1. Phạm vi mẫu", long, "Điều 3. Nhảy số mẫu", long)
        result = self.build(self.add(), self.add(_SECOND, data, notes="giải thích giả"))
        self.assert_blocked(result, "article_order")

    def test_no_chunk(self):
        self.assert_blocked(self.build(self.add(), self.add(_SECOND, docx(*(["Chỉ có lời mở đầu giả lập."] * 8)))), "không tìm thấy Điều nào")

    def test_chunk_that_fails_the_schema(self):
        real = v2_build.chunk_document

        def broken(text, *, meta, **options):
            result = real(text, meta=meta, **options)
            if meta["doc_id"] == _SECOND:
                for chunk in result.chunks:
                    chunk["content"] = ""
            return result

        with mock.patch.object(v2_build, "chunk_document", broken):
            result = self.build(self.add(), self.add(_SECOND))
        self.assert_blocked(result, f"2 lỗi, đầu tiên ở {_SECOND}#d1: content")

    def test_unforeseen_error_names_only_its_type(self):
        real = v2_build.chunk_document

        def failing(text, *, meta, **options):
            if meta["doc_id"] == _SECOND:
                raise KeyError(text)
            return real(text, meta=meta, **options)

        with mock.patch.object(v2_build, "chunk_document", failing):
            result = self.build(self.add(), self.add(_SECOND))
        self.assert_blocked(result, "KeyError")
        self.assertNotIn("Điều", result.blocked[0].reason)


class AppendixTests(BuildCase):
    def test_chunks_belong_to_the_parent(self):
        result = self.build(self.add(), self.appendix())
        self.assertEqual(result.blocked, [])
        self.assertEqual([(c["chunk_id"], c["doc_id"]) for c in result.chunks][-1], (f"{_MAIN}#pl01", _MAIN))

    def test_number_mismatch(self):
        result = self.build(self.add(), self.appendix("01_2099_ND-CP__pl02"))
        self.assert_blocked(result, "số phụ lục lệch", "01_2099_ND-CP__pl02")

    def test_article_in_an_appendix_file(self):
        result = self.build(self.add(), self.appendix(lines=_LINES))
        self.assert_blocked(result, "nằm ngoài phụ lục", _APPENDIX)

    def test_parent_not_in_manifest(self):
        result = self.build(self.add(_SECOND), self.appendix())
        self.assertEqual([b.doc_id for b in result.blocked], [_APPENDIX])
        self.assertIn("văn bản mẹ", result.blocked[0].reason)

    def test_duplicate_chunk_id_blocks_the_later_document(self):
        parent = self.add(data=docx(*_LINES, *_APPENDIX_LINES))
        result = self.build(parent, self.appendix())
        self.assert_blocked(result, f"chunk_id trùng: {_MAIN}#pl01, đã có ở {_MAIN}", _APPENDIX)


class CommandTests(BuildCase):
    def test_output_is_repeatable_and_readable_by_the_indexer(self):
        self.manifest(self.add(), self.add(_SECOND))
        code, log = self.run_main()
        first = self.out.read_bytes()
        self.assertEqual((code, self.run_main()[0]), (0, 0))
        self.assertEqual(self.out.read_bytes(), first)
        self.assertNotIn(b"\r\n", first)
        self.assertIn("Phạm vi mẫu".encode("utf-8"), first)
        chunks = json.loads(self.out.read_text(encoding="utf-8"))  # as ingestion.indexer reads it
        self.assertIsInstance(chunks, list)
        self.assertEqual(len(chunks), 4)
        self.assertEqual([p.name for p in self.root.glob("out.json*")], ["out.json"])
        self.assertIn("Tổng: 2 văn bản, 4 chunk", log)
        self.assertNotIn("Quy tắc mẫu", log)

    def test_blocked_line_gives_exit_1_and_keeps_the_good_documents(self):
        quote = "Câu trích giả lập rất dài dùng để kiểm tra việc che chữ. " * 2
        bad = fm.document_meta(_SECOND)
        bad["provenance"]["issued_date"] = {"method": "agent", "evidence": quote, "evidence_file": "a.docx"}
        self.manifest(self.add(), bad)
        code, log = self.run_main()
        self.assertEqual(code, 1)
        self.assertIn(f"CHẶN manifest.jsonl dòng 2 ({_SECOND})", log)
        self.assertNotIn("che chữ", log)
        self.assertEqual(len(json.loads(self.out.read_text(encoding="utf-8"))), 2)

    def test_blocked_document_gives_exit_1(self):
        self.manifest(self.add(), fm.document_meta(_SECOND))
        code, log = self.run_main()
        self.assertEqual(code, 1)
        self.assertIn(f"CHẶN {_SECOND}: không mở được file", log)

    def test_cannot_run(self):
        self.out.write_bytes(b"old")
        code, log = self.run_main()  # no manifest
        self.assertEqual(code, 2)
        self.assertIn("manifest.jsonl", log)
        self.manifest(self.add())
        for name, value in (("CHUNK_MAX_CHARS", "nhiều"), ("CHUNK_MIN_CHARS", "5000")):
            with self.subTest(name=name), mock.patch.dict(os.environ, {name: value}):
                code, log = self.run_main()
                self.assertEqual(code, 2)
                self.assertIn(name, log)
        self.assertEqual(self.out.read_bytes(), b"old")

    def test_output_folder_missing(self):
        self.manifest(self.add())
        self.out = self.root / "khong_co" / "out.json"
        self.assertEqual(self.run_main()[0], 2)

    def test_module_on_a_cp1252_console(self):
        self.manifest(self.add(), fm.document_meta(_SECOND))
        run = subprocess.run(
            [sys.executable, "-B", "-m", "ingestion.v2_chunker", "--out", str(self.out)],
            cwd=Path(__file__).resolve().parents[1], env={**os.environ, "PYTHONIOENCODING": "cp1252", "PYTHONUTF8": "0"},
            capture_output=True, timeout=120,
        )
        self.assertEqual(run.returncode, 1, run.stderr.decode("utf-8", "replace"))
        self.assertIn("văn bản bị chặn", run.stderr.decode("utf-8"))


if __name__ == "__main__":
    unittest.main()
