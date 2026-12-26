import json
import re
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator

from data_paths import REPO_ROOT
from intake.schemas import CONTRACT_DIRS, load_schemas, registry, validate
from tests import fixtures_manifest as fm

_SKILL = REPO_ROOT / ".Agent" / "skills" / "intake-b3" / "SKILL.md"


def _refs(node):
    if isinstance(node, dict):
        if isinstance(node.get("$ref"), str):
            yield node["$ref"]
        for value in node.values():
            yield from _refs(value)
    elif isinstance(node, list):
        for value in node:
            yield from _refs(value)


def _skill_examples() -> tuple[dict, dict]:
    """The `proposed.meta.json` and `proposed.relations.jsonl` examples of the intake-b3 skill."""
    blocks = re.findall(r"^```json\n(.*?)^```", _SKILL.read_text(encoding="utf-8"), re.M | re.S)
    meta, relation = (json.loads(block) for block in blocks)
    return meta, relation


class SchemaFileTests(unittest.TestCase):
    def test_every_contract_file_is_loaded(self):
        files = [path.name for folder in CONTRACT_DIRS for path in folder.glob("*.schema.json")]
        self.assertTrue(files)
        self.assertEqual(sorted(load_schemas()), sorted(files))

    def test_every_schema_is_valid(self):
        for name, schema in load_schemas().items():
            with self.subTest(schema=name):
                Draft202012Validator.check_schema(schema)

    def test_every_ref_resolves(self):
        for name, schema in load_schemas().items():
            resolver = registry().resolver(base_uri=schema["$id"])
            for ref in _refs(schema):
                with self.subTest(schema=name, ref=ref):
                    self.assertIsNotNone(resolver.lookup(ref).contents)


class ValidateTests(unittest.TestCase):
    def test_skill_examples_pass(self):
        meta, relation = _skill_examples()
        self.assertEqual(validate("proposed-meta.schema.json", meta), [])
        self.assertEqual(validate("proposed-relation.schema.json", relation), [])

    def test_proposed_relation_rejects_relation_id(self):
        relation = _skill_examples()[1] | {"relation_id": "0" * 16}
        errors = validate("proposed-relation.schema.json", relation)
        self.assertEqual(len(errors), 1)
        self.assertIn("relation_id", errors[0])

    def test_errors_name_the_field(self):
        meta = _skill_examples()[0]
        meta["created_at"] = "hôm nay"
        del meta["fields"]["doc_type"]["provenance"]["agent"]
        del meta["conflicts"]
        errors = validate("proposed-meta.schema.json", meta)
        self.assertEqual(
            [error.split(":")[0] for error in errors],
            ["conflicts", "created_at", "fields.doc_type.provenance.agent"],
        )

    def test_list_index_in_path(self):
        meta = _skill_examples()[0] | {"not_found": [{"field": "status"}]}
        errors = validate("proposed-meta.schema.json", meta)
        self.assertTrue(errors[0].startswith("not_found[0].reason: "), errors)

    def test_alternatives_are_explained(self):
        errors = validate("relation.schema.json", _skill_examples()[1] | {"relation_id": "0" * 16,
                                                                          "target_locator": "Điều 5"})
        self.assertEqual(len(errors), 1)
        self.assertTrue(errors[0].startswith("target_locator: "), errors)
        self.assertIn("không khớp mẫu", errors[0])

    def test_same_input_same_errors(self):
        self.assertEqual(validate("chunk.schema.json", {}), validate("chunk.schema.json", {}))
        self.assertEqual(validate("chunk.schema.json", {}), sorted(validate("chunk.schema.json", {})))

    def test_root_error(self):
        self.assertTrue(validate("chunk.schema.json", [])[0].startswith("(root): "))

    def test_errors_never_repeat_values(self):
        short = "BIMAT ngắn của xã Ea H'Leo"
        for quote in (short, f"{short}, câu trích giả lập. " * 20):
            proof = {"method": "file_text", "evidence": quote, "evidence_file": "a.docx"}
            cases = {
                "evidence list": {"provenance": {"issued_date": proof | {"evidence": [quote]}}},
                "too long": {"provenance": {"issued_date": proof | {"evidence": quote * 30}}},
                "object for a string": {"official_title": proof},
                "list for a string": {"notes": [quote]},
                "bad date": {"valid_from": quote},
                "bad enum": {"status": quote},
                "unknown key": {quote: 1},
                "unknown provenance key": {"provenance": {quote: proof | {"method": quote}}},
                "exceptions": {"effective_exceptions": [{"locators": [quote, quote], "valid_from": quote,
                                                         "provenance": proof}]},
            }
            for name, change in cases.items():
                if name.startswith("unknown") and len(quote) <= 40:
                    continue  # a short unknown key is named, so that a typo can be found
                with self.subTest(case=name, length=len(quote)):
                    errors = validate("document-meta.schema.json", fm.document_meta(**change))
                    self.assertTrue(errors)
                    self.assertNotIn("BIMAT", " ".join(errors))

    def test_unknown_keys_are_counted_and_short_names_given(self):
        errors = validate("document-meta.schema.json", fm.document_meta(la=1, **{"k" * 41: 2}))
        self.assertEqual(len(errors), 1)
        self.assertIn("2 khóa", errors[0])
        self.assertIn("la", errors[0])
        self.assertNotIn("k" * 41, errors[0])

    def test_rule_is_named(self):
        meta = fm.document_meta(status="sai", groups="x", official_number="1")
        del meta["issuer"]
        errors = dict(error.split(": ", 1) for error in validate("document-meta.schema.json", meta))
        self.assertIn("chua_xac_dinh", errors["status"])
        self.assertIn("array", errors["groups"])
        self.assertIn("3", errors["official_number"])
        self.assertIn("bắt buộc", errors["issuer"])

    def test_patterns_are_as_strict_as_ecma(self):
        for field, value in (("valid_from", "2099-03-01\n"), ("valid_from", "２０９９-03-01"),
                             ("doc_id", "01_2099_ND-CP\n"), ("file_sha256", "0" * 64 + "\n"),
                             ("file_name", "a.docx\n"), ("retrieved_at", "２０９９-03-01T00:00:00Z")):
            with self.subTest(field=field, value=value):
                errors = validate("document-meta.schema.json", fm.document_meta() | {field: value})
                self.assertEqual([e.split(":")[0] for e in errors], [field])

    def test_unknown_schema(self):
        with self.assertRaisesRegex(ValueError, "nope.schema.json"):
            validate("nope.schema.json", {})


if __name__ == "__main__":
    unittest.main()
