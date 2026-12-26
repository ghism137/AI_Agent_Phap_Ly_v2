import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from ingestion.v2_manifest import load_manifest
from intake.schemas import validate
from tests import fixtures_manifest as fm

_OTHER = "02_2099_ND-CP"
_THIRD = "03_2099_ND-CP"


class ManifestTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)

    def load(self, documents, relations=(), **options):
        fm.write_jsonl(self.folder / "manifest.jsonl", documents, **options)
        fm.write_jsonl(self.folder / "relations.jsonl", list(relations), **options)
        return load_manifest(self.folder)

    def test_fixtures_are_valid(self):
        self.assertEqual(validate("document-meta.schema.json", fm.document_meta()), [])
        self.assertEqual(validate("relation.schema.json", fm.relation()), [])

    def test_valid_records_keep_file_order(self):
        documents = [fm.document_meta(_OTHER), fm.document_meta()]
        relations = [fm.relation("f" * 16), fm.relation("0" * 16)]
        result = self.load(documents, relations)
        self.assertEqual(result.documents, documents)
        self.assertEqual(result.relations, relations)
        self.assertEqual((result.blocked, result.warnings), ([], []))

    def test_bom_crlf_and_blank_lines(self):
        documents = [fm.document_meta(), "", "   ", fm.document_meta(_OTHER)]
        result = self.load(documents, [fm.relation(), ""], newline="\r\n", bom=True)
        self.assertEqual([d["doc_id"] for d in result.documents], ["01_2099_ND-CP", _OTHER])
        self.assertEqual((len(result.relations), result.blocked), (1, []))

    def test_bad_lines_do_not_stop_the_others(self):
        no_title = fm.document_meta(_OTHER)
        del no_title["official_title"]
        result = self.load(['{"doc_id": ', "[1, 2]", no_title, fm.document_meta()])
        self.assertEqual([d["doc_id"] for d in result.documents], ["01_2099_ND-CP"])
        self.assertEqual([(b.file, b.line, b.doc_id) for b in result.blocked],
                         [("manifest.jsonl", 1, None), ("manifest.jsonl", 2, None), ("manifest.jsonl", 3, _OTHER)])
        self.assertIn("invalid JSON", result.blocked[0].reason)
        self.assertIn("object", result.blocked[1].reason)
        self.assertIn("official_title", result.blocked[2].reason)

    def test_line_that_is_not_utf8(self):
        good = json.dumps(fm.document_meta()).encode("utf-8")
        (self.folder / "manifest.jsonl").write_bytes(b'{"doc_id": "\xff"}\n' + good + b"\n")
        result = load_manifest(self.folder)
        self.assertEqual(len(result.documents), 1)
        self.assertEqual([b.line for b in result.blocked], [1])
        self.assertIn("UTF-8", result.blocked[0].reason)

    def test_duplicate_doc_id_blocks_every_copy(self):
        result = self.load([fm.document_meta(), fm.document_meta(_OTHER), fm.document_meta(short_name="Bản khác")])
        self.assertEqual([d["doc_id"] for d in result.documents], [_OTHER])
        self.assertEqual([b.line for b in result.blocked], [1, 3])
        self.assertIn("duplicate doc_id, also on line 3", result.blocked[0].reason)
        self.assertIn("also on line 1", result.blocked[1].reason)

    def test_invalid_copy_still_makes_a_duplicate(self):
        result = self.load([fm.document_meta(), fm.document_meta(status="sai")])
        self.assertEqual(result.documents, [])
        self.assertEqual([b.line for b in result.blocked], [1, 2])
        self.assertIn("status", result.blocked[1].reason)

    def test_relations_are_checked_the_same_way(self):
        relations = [
            fm.relation("a" * 16),
            fm.relation("b" * 16, effective_from=None),
            fm.relation("c" * 16),
            "nope",
            fm.relation("a" * 16, source_doc_id=_THIRD),
        ]
        result = self.load([fm.document_meta()], relations)
        self.assertEqual([r["relation_id"] for r in result.relations], ["c" * 16])
        self.assertEqual([(b.file, b.line, b.relation_id, b.doc_id) for b in result.blocked],
                         [("relations.jsonl", 1, "a" * 16, None), ("relations.jsonl", 2, "b" * 16, None),
                          ("relations.jsonl", 4, None, None), ("relations.jsonl", 5, "a" * 16, None)])
        self.assertIn("effective_from", result.blocked[1].reason)

    def test_dates_must_exist(self):
        def quoted(**changes):
            meta = fm.document_meta(**changes)
            meta["provenance"]["valid_to"] = meta["provenance"]["valid_from"]
            return meta

        exception = {"locators": ["d2"], "valid_from": "2099-02-30", "provenance": fm.relation()["provenance"]}
        cases = {
            "valid_from": fm.document_meta(valid_from="2099-02-30"),
            "issued_date": fm.document_meta(issued_date="0000-00-00"),
            "status_checked_at": fm.document_meta(status_checked_at="2099-13-01"),
            "retrieved_at": fm.document_meta(retrieved_at="2099-99-99T00:00:00Z"),
            "valid_to": quoted(valid_to="2099-04-31"),
            "effective_exceptions[0].valid_from": fm.document_meta(effective_exceptions=[exception]),
        }
        for path, meta in cases.items():
            with self.subTest(path=path):
                result = self.load([meta])
                self.assertEqual(result.documents, [])
                self.assertIn(f"{path}: ngày không tồn tại", result.blocked[0].reason)
        result = self.load([], [fm.relation(effective_from="2099-02-30")])
        self.assertIn("effective_from: ngày không tồn tại", result.blocked[0].reason)

    def test_valid_to_is_not_before_valid_from(self):
        for valid_to, blocked in (("2099-02-28", 1), ("2099-03-01", 0)):
            meta = fm.document_meta(valid_to=valid_to)
            meta["provenance"]["valid_to"] = meta["provenance"]["valid_from"]
            with self.subTest(valid_to=valid_to):
                self.assertEqual(len(self.load([meta]).blocked), blocked)

    def test_repeated_json_key_blocks_the_line(self):
        line = json.dumps(fm.document_meta())
        top = line[:-1] + ', "valid_from": "2099-04-01"}'
        nested = line.replace('"method": "file_text"', '"method": "human", "method": "file_text"', 1)
        for bad in (top, nested):
            result = self.load([bad])
            self.assertEqual(result.documents, [])
            self.assertEqual(result.blocked[0].doc_id, "01_2099_ND-CP")
            self.assertIn("khóa JSON lặp", result.blocked[0].reason)

    def test_blocked_relation_keeps_both_documents(self):
        result = self.load([], [fm.relation(effective_from=None), fm.relation("a" * 16, source_doc_id=5)])
        self.assertEqual([(b.source_doc_id, b.target_doc_id) for b in result.blocked],
                         [("02_2099_ND-CP", "01_2099_ND-CP"), (None, "01_2099_ND-CP")])

    def test_missing_relations_is_a_warning(self):
        fm.write_jsonl(self.folder / "manifest.jsonl", [fm.document_meta()])
        result = load_manifest(self.folder)
        self.assertEqual((len(result.documents), result.relations), (1, []))
        self.assertEqual(len(result.warnings), 1)
        self.assertIn("relations.jsonl", result.warnings[0])

    def test_missing_manifest_raises(self):
        with self.assertRaisesRegex(FileNotFoundError, "manifest.jsonl"):
            load_manifest(self.folder)

    def test_default_folder_is_docs_dir(self):
        folder = self.folder / "van_ban"
        folder.mkdir()
        fm.write_jsonl(folder / "manifest.jsonl", [fm.document_meta()])
        with mock.patch.dict(os.environ, {"DATA_ROOT": str(self.folder)}):
            self.assertEqual(len(load_manifest().documents), 1)


if __name__ == "__main__":
    unittest.main()
