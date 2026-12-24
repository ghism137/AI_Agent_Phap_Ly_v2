import hashlib
import json
import re
import unittest
from pathlib import Path

from intake.ids import appendix_locator, doc_id_from_number, doc_type_from_number, locator, relation_id

_SCHEMA = Path(__file__).resolve().parents[2] / "specs" / "001-data-contract" / "contracts" / "common.schema.json"
DEFS = json.loads(_SCHEMA.read_text(encoding="utf-8"))["$defs"]


class DocIdTests(unittest.TestCase):
    def test_numbers(self):
        for number, expected in {
            "01/2099/NĐ-CP": "01_2099_ND-CP",
            "02/2099/QH99": "02_2099_QH99",
            "03/VBHN-BLĐTBXH": "03_VBHN-BLDTBXH",
            "04/2099/TTLT-AAA-BBB": "04_2099_TTLT-AAA-BBB",
            " 05/2099/NQ-HĐTP ": "05_2099_NQ-HDTP",
        }.items():
            with self.subTest(number=number):
                self.assertEqual(doc_id_from_number(number), expected)
                self.assertRegex(expected, DEFS["doc_id"]["pattern"])

    def test_year_only_for_numbers_without_one(self):
        self.assertEqual(doc_id_from_number("196/ABC-PC", year=2099), "196_2099_ABC-PC")
        self.assertEqual(doc_id_from_number("03/VBHN-ABC", year=2099), "03_VBHN-ABC")
        self.assertEqual(doc_id_from_number("01/2098/ND-CP", year=2099), "01_2098_ND-CP")

    def test_invalid_numbers_raise(self):
        for number in ("", "abc", "12", "Số 12/2099", "12/2099/NĐ CP"):
            with self.subTest(number=number), self.assertRaises(ValueError):
                doc_id_from_number(number)

    def test_doc_types(self):
        for number, expected in {
            "01/2099/NĐ-CP": "nghi_dinh",
            "01/2099/TT-BLĐTBXH": "thong_tu",
            "01/2099/TTLT-AAA-BBB": "thong_tu_lien_tich",
            "01/2099/QĐ-TTg": "quyet_dinh_ttg",
            "01/2099/NQ-HĐTP": "nghi_quyet_hdtp",
            "01/VBHN-BLĐTBXH": "vbhn",
            "01/2099/QH99": None,
            "01/2099/UBTVQH99": None,
            "01/2099/NQ-CP": None,
        }.items():
            with self.subTest(number=number):
                self.assertEqual(doc_type_from_number(number), expected)


class LocatorTests(unittest.TestCase):
    def test_locators(self):
        for args, expected in {
            (36,): "d36",
            ("10a",): "d10a",
            ("12đ",): "d12dd",
            (36, 2): "d36k2",
            (36, "2a"): "d36k2a",
            (36, 2, "đ"): "d36k2pdd",
            (7, None, "a"): "d7pa",
            (): "mo-dau",
        }.items():
            with self.subTest(args=args):
                self.assertEqual(locator(*args), expected)
                self.assertTrue(re.match(DEFS["locator"]["pattern"], expected))

    def test_invalid_parts_raise(self):
        for args in ((None, 2), (None, None, "a"), ("x",), (1, "b"), (1, 2, "1"), ("",)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                locator(*args)

    def test_appendix(self):
        self.assertEqual(appendix_locator(1), "pl01")
        self.assertEqual(appendix_locator(12), "pl12")
        for n in (0, 100):
            with self.assertRaises(ValueError):
                appendix_locator(n)


class RelationIdTests(unittest.TestCase):
    def test_key_format(self):
        key = "amends|01_2099_ND-CP#d1|02_2099_ND-CP#"
        expected = hashlib.sha256(key.encode("utf-8")).hexdigest()[:16]
        self.assertEqual(relation_id("amends", "01_2099_ND-CP", "d1", "02_2099_ND-CP", None), expected)
        self.assertNotEqual(expected, relation_id("repeals", "01_2099_ND-CP", "d1", "02_2099_ND-CP", None))


if __name__ == "__main__":
    unittest.main()
