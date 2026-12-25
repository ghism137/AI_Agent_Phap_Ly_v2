"""Errors a person explained, and appendix files next to their parent (spec 002 FR-008, FR-034, T012)."""

import unittest

from tests.test_ingestion_v2_build import _APPENDIX, _APPENDIX_LINES, _MAIN, _SECOND, BuildCase, docx

_LONG = "Nội dung mẫu do nhóm tự đặt ra để kiểm thử, không lấy từ văn bản nào."
_JUMP = docx("Điều 1. Phạm vi mẫu", _LONG, "Điều 3. Nhảy số mẫu", _LONG)
_JUMP_ERROR = {"code": "article_order", "detail": "Điều 3 đứng sau Điều 1", "reason": "Điều 2 bị bãi bỏ"}
_SECOND_APPENDIX = f"{_SECOND}__pl01"


class AcceptedIssueTests(BuildCase):
    def test_explained_error_lets_the_document_through(self):
        result = self.build(self.add(), self.add(_SECOND, _JUMP, accepted_issues=[_JUMP_ERROR]))
        self.assertEqual((result.blocked, result.blocked_lines), ([], []))
        self.assertEqual([c["chunk_id"] for c in result.chunks][-2:], [f"{_SECOND}#d1", f"{_SECOND}#d3"])
        self.assertEqual([(w["code"], w["doc_id"]) for w in result.warnings], [("article_order", _SECOND)])
        self.assertIn("Điều 2 bị bãi bỏ", result.warnings[0]["detail"])

    def test_explanation_of_another_error_does_not(self):
        other = {**_JUMP_ERROR, "detail": "Điều 5 đứng sau Điều 1"}
        self.assert_blocked(self.build(self.add(), self.add(_SECOND, _JUMP, accepted_issues=[other])), "article_order")

    def test_stale_explanation_is_reported(self):
        result = self.build(self.add(accepted_issues=[_JUMP_ERROR]))
        self.assertEqual((result.blocked, [w["code"] for w in result.warnings]), ([], ["accepted_issue_unused"]))

    def test_explained_preface(self):
        lines = ("BẢNG MỨC MẪU", *_APPENDIX_LINES)
        error = {"code": "appendix_preface", "detail": "1 dòng chữ lạ trước tên phụ lục", "reason": "Tên bảng, đã có ở phụ lục"}
        self.assert_blocked(self.build(self.add(), self.appendix(lines=lines)), "appendix_preface", _APPENDIX)
        result = self.build(self.add(), self.appendix(lines=lines, accepted_issues=[error]))
        self.assertEqual(result.blocked, [])
        self.assertTrue(result.chunks[-1]["content"].startswith("PHỤ LỤC I"))


class AppendixAndParentTests(BuildCase):
    def test_letterhead_is_left_out_of_the_chunk(self):
        lines = ("CHÍNH PHỦ", "(Kèm theo Nghị định số 01/2099/NĐ-CP ngày 01 tháng 02 năm 2099 của Chính phủ)", *_APPENDIX_LINES)
        result = self.build(self.add(), self.appendix(lines=lines))
        self.assertEqual((result.blocked, [w["code"] for w in result.warnings]), ([], ["appendix_preface"]))
        self.assertEqual(result.chunks[-1]["content"], "\n".join(_APPENDIX_LINES))

    def test_heading_names_the_parent_or_what_it_consolidates(self):
        lines = ("(Kèm theo Nghị định số 02/2099/NĐ-CP ngày 01 tháng 02 năm 2099 của Chính phủ)", *_APPENDIX_LINES)
        self.assert_blocked(self.build(self.add(), self.appendix(lines=lines)), "appendix_parent_mismatch", _APPENDIX)
        parent = self.add(is_consolidated=True, consolidates=_SECOND, consolidated_through=["03_2099_ND-CP"])
        self.assertEqual(self.build(parent, self.appendix(lines=lines)).blocked, [])

    def test_blocked_parent_blocks_its_appendix(self):
        appendix = self.add(_SECOND_APPENDIX, docx(*_APPENDIX_LINES), doc_type="phu_luc", parent_doc_id=_SECOND)
        result = self.build(appendix, self.add(), self.appendix(), self.add(_SECOND, _JUMP))
        self.assertEqual([b.doc_id for b in result.blocked], [_SECOND, _SECOND_APPENDIX])
        self.assertIn(f"văn bản mẹ {_SECOND} bị chặn", result.blocked[1].reason)
        self.assertEqual({c["doc_id"] for c in result.chunks}, {_MAIN})
        self.assertEqual(result.chunks[-1]["chunk_id"], f"{_MAIN}#pl01")  # the other appendix stays
        self.assertEqual(result.warnings, [])

    def test_blocked_appendix_is_reported_on_its_parent(self):
        result = self.build(self.add(), self.appendix(lines=("Chữ lạ.", *_APPENDIX_LINES)))
        self.assertEqual({c["doc_id"] for c in result.chunks}, {_MAIN})
        self.assertEqual(result.warnings, [{"code": "appendix_blocked", "detail": _APPENDIX, "doc_id": _MAIN}])


if __name__ == "__main__":
    unittest.main()
