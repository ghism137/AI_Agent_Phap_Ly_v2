"""T010: structure parser. Texts are made up; the v1 failures are in test_parser_v1_regressions.py."""

import unittest

from intake.structure import duplicate_locators, flatten, overlaps, parse_document, parse_text, quoted_units, uncovered

FULL = """BỘ LAO ĐỘNG MẪU
Số: 01/2030/TT-ABC
THÔNG TƯ
Căn cứ Luật Mẫu số 1/2029/QH99;
Chương I
QUY ĐỊNH CHUNG
Điều 1. Phạm vi điều chỉnh
Thông tư này quy định việc mẫu.
Điều 2. Đối tượng áp dụng
1. Người lao động.
2. Người sử dụng lao động gồm:
a) Doanh nghiệp;
b) Hợp tác xã;
c) Cơ quan;
d) Tổ chức;
đ) Cá nhân.
Chương II
CHẾ ĐỘ
MẪU
Mục 1
TIỀN LƯƠNG
Điều 3. Tiền lương
Trả theo tháng.
Chương III
ĐIỀU KHOẢN THI HÀNH
Điều 4. Hiệu lực và trách nhiệm thi hành
1. Thông tư này có hiệu lực thi hành từ ngày 01 tháng 01 năm 2030.
2. Các cơ quan chịu trách nhiệm thi hành Thông tư này./.
Nơi nhận:
- Như Điều 4;
- Lưu: VT.
KT. BỘ TRƯỞNG
THỨ TRƯỞNG
Nguyễn Văn Mẫu
PHỤ LỤC I
BẢNG MỨC LƯƠNG
(Kèm theo Thông tư số 01/2030/TT-ABC)
| Nhóm | Mức |
|---|---|
| 1 | 10 |
PHỤ LỤC II
MẪU QUYẾT ĐỊNH
Điều 1. Hỗ trợ cho ông (bà) ……
Nơi nhận:
- ……
"""


def locs(parsed_nodes):
    return [n["locator"] for n in flatten(parsed_nodes)]


def codes(items):
    return [i["code"] for i in items]


class WholeDocumentTests(unittest.TestCase):
    def setUp(self):
        self.doc = parse_document(FULL)
        self.by = {n["locator"]: n for n in flatten(self.doc.nodes)}

    def test_locators_in_order(self):
        self.assertEqual(locs(self.doc.nodes), [
            "mo-dau", "d1", "d2", "d2k1", "d2k2", "d2k2pa", "d2k2pb", "d2k2pc", "d2k2pd", "d2k2pdd", "d3", "d4", "d4k1",
            "d4k2", "pl01", "pl02"])
        self.assertEqual((self.doc.errors, self.doc.issues), ([], []))

    def test_every_character_is_owned_once(self):
        self.assertEqual(uncovered(FULL, self.doc), [])
        self.assertEqual(overlaps(self.doc), [])
        self.assertEqual(duplicate_locators(self.doc), [])

    def test_excluded_reasons(self):
        got = [(r["reason"], FULL[r["char_start"]:r["char_end"]].split("\n")[0]) for r in self.doc.excluded_ranges]
        self.assertEqual(got, [("tieu_de", "Chương I"), ("tieu_de", "Chương II"), ("tieu_de", "Mục 1"),
                               ("tieu_de", "Chương III"), ("noi_nhan", "Nơi nhận:"), ("chu_ky", "KT. BỘ TRƯỞNG")])

    def test_context_and_titles(self):
        d3 = self.by["d3"]
        self.assertEqual((d3["chapter"], d3["chapter_title"], d3["section"], d3["section_title"]),
                         ("Chương II", "CHẾ ĐỘ MẪU", "Mục 1", "TIỀN LƯƠNG"))
        self.assertNotIn("section", self.by["d4"])
        self.assertEqual(self.by["pl01"]["title"], "BẢNG MỨC LƯƠNG")
        self.assertTrue(self.by["pl01"]["has_table"])
        self.assertIn("Điều 1. Hỗ trợ", FULL[self.by["pl02"]["char_start"]:self.by["pl02"]["char_end"]])

    def test_same_input_same_output(self):
        self.assertEqual(parse_document(FULL), self.doc)

    def test_roles(self):
        self.assertEqual(self.by["d4"]["provision_roles"], ["hieu_luc", "trach_nhiem"])
        self.assertNotIn("provision_roles", self.by["d3"])

    def test_nodes_match_schema(self):
        try:
            from jsonschema import Draft202012Validator
            from referencing import Registry, Resource
        except ImportError:
            self.skipTest("jsonschema chưa cài")
        import json
        from pathlib import Path
        specs = Path(__file__).resolve().parents[2] / "specs"
        common = json.loads((specs / "001-data-contract/contracts/common.schema.json").read_text(encoding="utf-8"))
        schema = json.loads((specs / "002-ingestion-v2/contracts/structure.schema.json").read_text(encoding="utf-8"))
        registry = Registry().with_resources([(s["$id"], Resource.from_contents(s)) for s in (common, schema)])
        for part, value in (("nodes", self.doc.nodes), ("excluded_ranges", self.doc.excluded_ranges)):
            check = Draft202012Validator({"$ref": f"{schema['$id']}#/properties/{part}"}, registry=registry)
            self.assertEqual([e.message for e in check.iter_errors(value)], [])


class NumberingTests(unittest.TestCase):
    def test_inserted_article(self):
        self.assertEqual(locs(parse_text("Điều 10. A\nx.\nĐiều 10a. B\ny.\nĐiều 11. C\nz.")), ["d10", "d10a", "d11"])

    def test_article_goes_back(self):
        doc = parse_document("Điều 1. A\nx.\nĐiều 3. C\ny.\nĐiều 2. B\nz.")
        self.assertEqual(codes(doc.errors), ["article_order", "article_order"])
        self.assertEqual(locs(doc.nodes), ["d1", "d3", "d2"])

    def test_gap_blocks_unless_a_person_explains(self):
        text = "Điều 1. A\n1. Một.\n3. Ba.\na) Ý a;\nc) Ý c."
        self.assertEqual(codes(parse_document(text).errors), ["clause_order", "point_order"])
        clause, point = parse_document(text).errors
        doc = parse_document(text, accepted=[{**clause, "reason": "khoản 2 bị bãi bỏ"}])
        self.assertEqual(doc.errors, [point])  # an explanation covers one error
        self.assertEqual(doc.issues, [{"code": "clause_order", "detail": clause["detail"] + "; giải thích: khoản 2 bị bãi bỏ"}])
        self.assertEqual(parse_document(text, accepted=[{**e, "reason": "x"} for e in (clause, point)]).errors, [])

    def test_explanation_that_matches_nothing_is_reported(self):
        text = "Điều 1. A\n1. Một.\n3. Ba."
        old = {"code": "clause_order", "detail": "lỗi của bản cũ", "reason": "x"}
        for accepted in ([old], [{**parse_document(text).errors[0], "code": "point_order", "reason": "x"}]):
            doc = parse_document(text, accepted=accepted)
            self.assertEqual((codes(doc.errors), codes(doc.issues)), (["clause_order"], ["accepted_issue_unused"]))

    def test_repeated_clause_never_duplicates_a_locator(self):
        doc = parse_document("Điều 1. A\n1. Một.\n2. Hai.\n1. Lặp.\n3. Ba.")
        self.assertEqual(duplicate_locators(doc), [])
        self.assertEqual(codes(doc.errors), ["clause_order"])

    def test_article_with_several_missing_numbers_still_starts_at_the_text(self):
        self.assertEqual(locs(parse_text("Điều 5. A\nx.")), ["d5"])


class WrappedLineTests(unittest.TestCase):
    """PDF text: a sentence can break right before something that looks like a heading."""

    def test_wrapped_year_is_not_a_clause(self):
        doc = parse_document("Điều 1. A\n1. Tính từ tháng 7 năm\n2020. Trường hợp khác thì thôi.\n2. Hai.")
        self.assertEqual(locs(doc.nodes), ["d1", "d1k1", "d1k2"])
        self.assertEqual((doc.errors, codes(doc.issues)), ([], ["number_in_text"]))

    def test_wrapped_clause_number_with_the_expected_one_later(self):
        doc = parse_document("Điều 1. A\n1. Theo khoản\n5. Trường hợp khác thì thôi.\n2. Hai.")
        self.assertEqual((locs(doc.nodes), doc.errors), (["d1", "d1k1", "d1k2"], []))

    def test_wrapped_citations_of_articles(self):
        text = ("Điều 1. A\n1. Thay cụm từ tại khoản 2 và\nĐiều 13, khoản 3 Điều 21 và\nĐiều 22.\n2. Bỏ cụm từ tại\n"
                "Điều 7b và tên chương.\nĐiều 2. B\nx.")
        self.assertEqual(locs(parse_text(text)), ["d1", "d1k1", "d1k2", "d2"])

    def test_wrapped_chapter_citation(self):
        text = "Điều 1. A\n1. Quy định tại\nChương III của Nghị định này.\n2. Theo\nMục 3 Chương III Luật Mẫu.\nĐiều 2. B\nx."
        doc = parse_document(text)
        self.assertEqual((locs(doc.nodes), doc.excluded_ranges), (["d1", "d1k1", "d1k2", "d2"], []))

    def test_long_title_on_two_lines(self):
        text = "Điều 1. Điều kiện hỗ trợ cho người bị\ntai nạn khi trở lại làm việc\nNgười lao động được hỗ trợ."
        self.assertEqual(parse_text(text)[0]["title"], "Điều kiện hỗ trợ cho người bị tai nạn khi trở lại làm việc")

    def test_article_without_title(self):
        self.assertNotIn("title", parse_text("Điều 1. Ban hành kèm theo Quyết định này bản mẫu.\nĐiều 2. B\nx.")[0])


class AmendingTests(unittest.TestCase):
    TEXT = ("Điều 1. Sửa đổi, bổ sung một số điều của Luật Mẫu\n1. Sửa đổi Điều 58 và Điều 59 như sau:\n“Điều 58. Một\n"
            "1. Ý “trong ngoặc” một.\na) Điểm a.\nĐiều 59. Hai\nLuật này có hiệu lực thi hành từ ngày nào đó.”.\n"
            "2. Thay từ “thị trấn” bằng “đặc khu”.\nĐiều 2. Hiệu lực thi hành\nx.")

    def test_quoted_units_are_not_nodes(self):
        doc = parse_document(self.TEXT, "amending")
        self.assertEqual(locs(doc.nodes), ["d1", "d1k1", "d1k2", "d2"])
        self.assertEqual(doc.errors, [])
        self.assertNotIn("provision_roles", doc.nodes[0])

    def test_quoted_units_are_reported_for_cutting(self):
        got = [(level, self.TEXT[at:].split("\n")[0]) for level, at in quoted_units(self.TEXT, 0, len(self.TEXT))]
        self.assertEqual(got, [("dieu", "“Điều 58. Một"), ("khoan", "1. Ý “trong ngoặc” một."), ("diem", "a) Điểm a."),
                               ("dieu", "Điều 59. Hai")])

    def test_unclosed_quote_does_not_hide_the_rest(self):
        text = "Điều 1. Sửa đổi\n1. Sửa như sau:\n“1. Thiếu ngoặc đóng.\nĐiều 2. Hiệu lực thi hành\nx."
        doc = parse_document(text, "amending")
        self.assertIn("d2", locs(doc.nodes))
        self.assertIn("quote_unbalanced", codes(doc.errors))

    def test_straight_quotes(self):
        text = 'Điều 1. Sửa đổi\n1. Sửa Điều 5 như sau:\n"Điều 5. Mới\n1. Một.\n2. Hai.".\n2. Bãi bỏ Điều 6.'
        self.assertEqual(locs(parse_text(text, "amending")), ["d1", "d1k1", "d1k2"])


class TailTests(unittest.TestCase):
    def test_law_signed_without_recipients(self):
        text = "Điều 1. A\nx.\nLuật này được Quốc hội khóa XX thông qua ngày 01 tháng 01 năm 2030.\nCHỦ TỊCH QUỐC HỘI\nNguyễn Văn Mẫu"
        doc = parse_document(text)
        self.assertEqual([r["reason"] for r in doc.excluded_ranges], ["chu_ky"])
        self.assertTrue(text[doc.excluded_ranges[0]["char_start"]:].startswith("Luật này được"))

    def test_consolidated_certification_block(self):
        text = "Điều 1. A\nx.\nBỘ MẪU\nSố:   /VBHN-ABC\nXÁC THỰC VĂN BẢN HỢP NHẤT\nNơi nhận:\n- Lưu.\nKT. BỘ TRƯỞNG\nNguyễn Văn Mẫu"
        doc = parse_document(text, "consolidated")
        self.assertEqual([r["reason"] for r in doc.excluded_ranges], ["chu_ky", "noi_nhan", "chu_ky"])
        self.assertEqual(uncovered(text, doc), [])

    def test_signature_laid_out_as_a_table(self):
        row = "| CƠ QUAN MẪU Số: 01/VBHN-ABC | XÁC THỰC VĂN BẢN HỢP NHẤT CHỦ NHIỆM Nguyễn Văn Mẫu |\n| --- | --- |"
        for text, reasons in ((f"Điều 1. A\nx.\n\n{row}", ["chu_ky"]),
                              ("Điều 1. A\nx.\n| Nơi nhận: - Lưu. | TM. CHÍNH PHỦ THỦ TƯỚNG |\n|---|---|", ["noi_nhan"])):
            doc = parse_document(text, "consolidated")
            self.assertEqual([r["reason"] for r in doc.excluded_ranges], reasons)
            self.assertEqual(text[doc.nodes[0]["char_start"]:doc.nodes[0]["char_end"]], "Điều 1. A\nx.")

    def test_table_of_offices_in_the_body_is_not_a_signature(self):
        doc = parse_document("Điều 1. A\n1. Bảng:\n| GIÁM ĐỐC | 10 |\n|---|---|\n2. Hai.")
        self.assertEqual((locs(doc.nodes), doc.excluded_ranges), (["d1", "d1k1", "d1k2"], []))

    def test_appendix_file_alone(self):
        text = "Phụ lục\nDANH MỤC ĐỊA BÀN\n1. Vùng I gồm:\na) Xã Mẫu.\nĐiều 1. Mẫu trong phụ lục"
        self.assertEqual(locs(parse_text(text)), ["pl01"])

    def test_forms_after_signature_without_appendix_heading(self):
        text = "Điều 1. A\nx.\nNơi nhận:\n- Lưu.\nBỘ TRƯỞNG\nMẫu số 01\nĐơn\nĐiều 1. Trong mẫu\nMẫu số 02\nĐơn khác"
        self.assertEqual(locs(parse_text(text)), ["d1", "pl01", "pl02"])

    def test_articles_after_signature_are_not_dropped_silently(self):
        text = "Điều 1. A\nx.\nNơi nhận:\n- Lưu.\nBỘ TRƯỞNG\nQUY CHẾ MẪU\nĐiều 1. Trong quy chế\ny."
        self.assertEqual(codes(parse_document(text).errors), ["tail_content"])

    def test_effect_of_a_contract_has_no_role(self):
        self.assertNotIn("provision_roles", parse_text("Điều 23. Hiệu lực của hợp đồng lao động\nHợp đồng có hiệu lực từ ngày ký.")[0])

    def test_transition_role(self):
        self.assertEqual(parse_text("Điều 9. Điều khoản chuyển tiếp\nHợp đồng cũ vẫn dùng.")[0]["provision_roles"], ["chuyen_tiep"])


class FootnoteTests(unittest.TestCase):
    def test_marks_next_to_numbers(self):
        text = "Điều 1. Tên[^1]\n1.[^2] Một.\n2. Hai:\na)[^3] Ý a;\nb) Ý b."
        nodes = {n["locator"]: n for n in flatten(parse_text(text, "consolidated"))}
        self.assertEqual(list(nodes), ["d1", "d1k1", "d1k2", "d1k2pa", "d1k2pb"])
        self.assertEqual((nodes["d1"]["title"], nodes["d1"]["footnotes"], nodes["d1k2"]["footnotes"]), ("Tên", ["1", "2", "3"], ["3"]))


class ImagePlaceTests(unittest.TestCase):
    TEXT = """NGHỊ ĐỊNH
Chương I
MẪU CHUNG
Điều 1. A
1. Một.
2. Hai:
a) Ý a.
Nơi nhận:
- Lưu: VT.
TM. CHÍNH PHỦ
Người Ký
PHỤ LỤC I
DANH MỤC
Mục mẫu."""

    def problems(self, *before):
        """Pictures right after these pieces of text."""
        doc = parse_document(self.TEXT, images=[self.TEXT.index(piece) + len(piece) - 1 for piece in before])
        return [e["detail"].split(":")[0] for e in doc.errors], [e["detail"].split(":")[0] for e in doc.issues]

    def test_picture_in_an_article_or_appendix_blocks(self):
        for piece, place in (("Điều 1. A", "d1"), ("Một.", "d1k1"), ("Hai:", "d1k2"), ("Ý a.", "d1k2pa"), ("Mục mẫu.", "pl01")):
            with self.subTest(piece=piece):
                self.assertEqual(self.problems(piece), ([place], []))

    def test_picture_elsewhere_is_only_reported(self):
        for piece, place in (("NGHỊ ĐỊNH", "mo-dau"), ("MẪU CHUNG", "tieu_de"), ("Lưu: VT.", "noi_nhan"), ("Người Ký", "chu_ky")):
            with self.subTest(piece=piece):
                self.assertEqual(self.problems(piece), ([], [place]))

    def test_picture_at_an_unknown_place_blocks(self):
        self.assertEqual(self.problems("NGHỊ ĐỊNH\n"), (["không rõ vị trí"], []))  # a line end belongs to no part

    def test_pictures_are_counted_by_place(self):
        at = self.TEXT.index("Một.")
        self.assertEqual(parse_document(self.TEXT, images=[at, at]).errors,
                         [{"code": "image_not_read", "detail": "d1k1: 2 ảnh, biểu đồ hoặc sơ đồ"}])


class PrefaceTests(unittest.TestCase):
    """What may stand before the heading of an appendix file (FR-034)."""

    def parse(self, *before, parents=("01_2099_ND-CP",)):
        doc = parse_document("\n".join([*before, "PHỤ LỤC I", "DANH MỤC", "Mục mẫu."]), appendix_of=set(parents))
        return codes(doc.errors), codes(doc.issues)

    def test_letterhead_is_let_through(self):
        for before in (
            ["CHÍNH PHỦ", "-------", "CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM", "Độc lập - Tự do - Hạnh phúc", "______"],
            ["| BỘ LAO ĐỘNG – THƯƠNG BINH VÀ XÃ HỘI ------- Số: 01/2099/TT-ABC | CỘNG HOÀ XÃ HỘI CHỦ NGHĨA VIỆT NAM Độc lập – Tự do – Hạnh phúc |",
             "| --- | --- |", "| | Hà Nội, ngày 01 tháng 02 năm 2099 |"],
            ["(Kèm theo Nghị định số 01/2099/NĐ-CP ngày 01 tháng 02 năm 2099 của Chính phủ)"],
            ["(Ban hành kèm theo Nghị định số: 01/2099/NĐ-CP", "ngày 01 tháng 02 năm 2099 của Chính phủ)"],
            ["Ban hành kèm theo Nghị định số 01/2099/NĐ-CP ngày 01 tháng 02 năm 2099 của Chính phủ"],
            ["Số:       /2099/TT-ABC"],
        ):
            with self.subTest(before=before):
                self.assertEqual(self.parse(*before), ([], ["appendix_preface"]))

    def test_other_words_block(self):
        for before in (["BẢNG MỨC MẪU"], ["CHÍNH PHỦ", "Mức mẫu là năm."], ["BỘ MẪU HỢP ĐỒNG"], ["CHÍNH PHỦ DANH MỤC NGHỀ"], ["500.000"],
                       ["Kèm theo Nghị định số 01/2099/NĐ-CP ngày 01 tháng 02 năm 2099. Mức mẫu là năm."],
                       ["(Kèm theo Nghị định số 01/2099/NĐ-CP. Mức mẫu là năm)"], ["(Kèm theo hồ sơ; mức mẫu là năm)"],
                       ["| BỘ NỘI VỤ | Mức mẫu |", "| --- | --- |"]):
            with self.subTest(before=before):
                self.assertEqual(self.parse(*before)[0], ["appendix_preface"])

    def test_number_of_another_document_blocks(self):
        line = "(Kèm theo Nghị định số 02/2099/NĐ-CP ngày 01 tháng 02 năm 2099 của Chính phủ)"
        self.assertEqual(self.parse(line), (["appendix_parent_mismatch"], ["appendix_preface"]))
        self.assertEqual(self.parse(line.replace("02/2099/", "01/2099//"))[0], ["appendix_parent_mismatch"])
        self.assertEqual(self.parse(line, parents=("04_VBHN-ABC", "02_2099_ND-CP")), ([], ["appendix_preface"]))

    def test_no_preface_or_not_an_appendix_file(self):
        self.assertEqual(self.parse(), ([], []))
        self.assertEqual(codes(parse_document("BẢNG MỨC MẪU\nPHỤ LỤC I\nMục mẫu.").errors), [])


if __name__ == "__main__":
    unittest.main()
