import unittest

from intake.pdf_text import _check_invariant, clean_pages, has_text_layer, read_pdf
from intake.textdoc import normalize_text

# A line that reaches the right margin and stops in the middle of a sentence.
FULL = "Người sử dụng lao động mẫu có trách nhiệm thông báo cho người lao động mẫu về"
END = "Nội dung thử nghiệm kết thúc tại đây."
GAZETTE = "CÔNG BÁO/Số 101 + 102/Ngày 01-02-2099"


def compact(*parts: str) -> str:
    return "".join("".join(normalize_text(part).split()) for part in parts)


def numbered(*numbers: int) -> list[str]:
    """One page per number, the number alone on the first line."""
    return [f"{n}\nTrang mẫu thứ {i} có nội dung riêng." for i, n in enumerate(numbers)]


class PageFurnitureTests(unittest.TestCase):
    def test_gazette_header_with_and_without_page_number(self):
        doc = clean_pages([f"{GAZETTE}\n{END}", f"3 {GAZETTE}\n{END}", f"{END}\n{GAZETTE} 4"])
        self.assertEqual(doc.text, "\n".join([END] * 3))
        self.assertEqual(
            [(r["page"], r["reason"]) for r in doc.removed_lines],
            [(1, "dau_trang"), (2, "dau_trang"), (3, "chan_trang")],
        )

    def test_page_numbers_that_follow_the_page_sequence(self):
        doc = clean_pages(numbered(2, 3, 4))
        self.assertEqual([r["text"] for r in doc.removed_lines], ["2", "3", "4"])
        self.assertEqual({r["reason"] for r in doc.removed_lines}, {"so_trang"})
        self.assertEqual(doc.warnings, [])

    def test_table_row_numbers_are_kept(self):
        pages = numbered(2, 3, 106, 5, 134, 7)
        doc = clean_pages(pages)
        self.assertEqual([r["text"] for r in doc.removed_lines], ["2", "3", "5", "7"])
        self.assertIn("106", doc.text.split("\n"))
        self.assertIn("134", doc.text.split("\n"))
        self.assertEqual(doc.warnings, ["page_number_uncertain:3", "page_number_uncertain:5"])

    def test_two_table_pages_with_consecutive_row_numbers_are_kept(self):
        doc = clean_pages(numbered(1, 2, 3, 106, 107))
        self.assertEqual([r["text"] for r in doc.removed_lines], ["1", "2", "3"])

    def test_appendix_restarts_numbering(self):
        doc = clean_pages(numbered(1, 2, 3, 4, 1, 2, 3))
        self.assertEqual(len(doc.removed_lines), 7)

    def test_single_number_is_not_certain(self):
        doc = clean_pages([END, f"2\n{END}"])
        self.assertEqual(doc.removed_lines, [])
        self.assertIn("page_number_uncertain:2", doc.warnings)

    def test_repeated_edge_line_is_dropped_from_the_second_page_on(self):
        head = "Tài liệu thử nghiệm của nhóm"
        doc = clean_pages([f"{head}\nNội dung trang {i}." for i in range(4)])
        self.assertEqual([r["page"] for r in doc.removed_lines], [2, 3, 4])
        self.assertEqual(doc.text.count(head), 1)

    def test_repeated_sentence_at_the_edge_is_body_text(self):
        doc = clean_pages([END] * 4)
        self.assertEqual(doc.removed_lines, [])

    def test_page_without_text_is_reported_and_not_joined_across(self):
        doc = clean_pages([FULL, "", "tiếp theo ở trang sau."])
        self.assertEqual(doc.warnings, ["page_without_text:2"])
        self.assertEqual(doc.text, f"{FULL}\n\ntiếp theo ở trang sau.")


class JoinTests(unittest.TestCase):
    def joined(self, first: str, second: str) -> bool:
        return clean_pages([f"{first}\n{second}"]).text == f"{first} {second}"

    def test_broken_sentence_is_joined_also_across_pages(self):
        self.assertTrue(self.joined(FULL, "thời gian làm việc."))
        self.assertTrue(self.joined(FULL, "Việt Nam theo quy định."))
        self.assertTrue(self.joined(FULL, "30 ngày trước khi thực hiện."))
        doc = clean_pages([f"2\n{FULL}", "3\nthời gian làm việc."])
        self.assertEqual(doc.text, f"{FULL} thời gian làm việc.")

    def test_references_at_line_start_are_joined(self):
        for second in ("Điều 13, khoản 3 của văn bản mẫu.", "Điều 7b và tại văn bản mẫu.", "Điều này.”.",
                       "Chương III của văn bản mẫu.", "Phụ lục I ban hành kèm theo."):
            with self.subTest(second=second):
                self.assertTrue(self.joined(FULL, second))

    def test_structural_lines_are_not_joined(self):
        for second in ("Điều 5. Tên điều mẫu", "Điều 7b. Tên điều mẫu", "“Điều 5. Tên điều mẫu", "Chương II",
                       "Mục 1. QUY ĐỊNH CHUNG", "Phần thứ nhất", "2. Khoản mẫu", "b) điểm mẫu", "đ) điểm mẫu",
                       "- gạch đầu dòng", "Ví dụ 2: trường hợp mẫu", "Nơi nhận:", "PHỤ LỤC I", "KT. BỘ TRƯỞNG"):
            with self.subTest(second=second):
                self.assertFalse(self.joined(FULL, second))

    def test_finished_sentence_short_line_and_capitals_are_not_joined(self):
        self.assertFalse(self.joined(FULL + ".", "Câu tiếp theo."))
        self.assertFalse(self.joined("Tiêu đề ngắn", "câu tiếp theo."))
        self.assertFalse(self.joined("QUY ĐỊNH MẪU VỀ VIỆC THỬ NGHIỆM CÁC TRƯỜNG HỢP ĐẶC BIỆT CỦA NHÓM", "nội dung."))

    def test_article_title_over_two_lines(self):
        title = "Điều 8. Trách nhiệm của người sử dụng lao động mẫu trong việc tổ chức thử"
        self.assertTrue(self.joined(title, "nghiệm và đánh giá"))
        self.assertFalse(self.joined(title, "Người lao động mẫu được thông báo."))
        self.assertFalse(self.joined(title, "1. Khoản mẫu."))
        self.assertFalse(self.joined("Chương II " + "Đ" * 60, "nội dung."))


class TableTests(unittest.TestCase):
    def test_table_lines_stay_raw_until_the_next_heading(self):
        rows = ["STT Tên đơn vị mẫu và địa bàn áp dụng thử nghiệm của nhóm trong năm", "1 Đơn vị mẫu A", "106", FULL,
                "tiếp theo trong ô."]
        after = ["Điều 2. Tên điều mẫu", FULL, "thời gian làm việc."]
        doc = clean_pages(["\n".join([FULL, *rows, *after])])
        self.assertEqual(doc.text.split("\n"), [FULL, *rows, after[0], f"{FULL} thời gian làm việc."])
        self.assertEqual(doc.warnings, ["pdf_table_raw"])

    def test_number_rows_without_header(self):
        rows = ["1 Vùng mẫu một 4.960.000 23.800 100%", "2 Vùng mẫu hai 4.410.000 21.200 90%"]
        doc = clean_pages(["\n".join(rows)])
        self.assertEqual(doc.text, "\n".join(rows))
        self.assertIn("pdf_table_raw", doc.warnings)

    def test_dates_in_prose_are_not_a_table(self):
        line = "Áp dụng từ ngày 01 tháng 7 năm 2098 đến ngày 31 tháng 12 năm 2099 đối với"
        self.assertNotIn("pdf_table_raw", clean_pages([f"{line}\n{line}"]).warnings)


class InvariantTests(unittest.TestCase):
    def test_extracted_equals_text_plus_removed(self):
        pages = [f"{GAZETTE}\n2\n  Điều 1.   Tên\u200b mẫu \n{FULL}", f"3\ntiếp theo.\f{END}"]
        doc = clean_pages(pages)
        removed = [r["text"] for r in doc.removed_lines]
        self.assertEqual(sorted(compact(doc.text, *removed)), sorted(compact(*pages)))

    def test_lost_or_added_text_raises(self):
        pages = [["một hai", "ba"]]
        _check_invariant(pages, "một hai ba", {})
        for text in ("một ba", "một hai ba bốn", "ba một hai"):
            with self.subTest(text=text), self.assertRaises(ValueError):
                _check_invariant(pages, text, {})


def make_pdf(*pages: list[str]) -> bytes:
    """A minimal ASCII PDF written by hand: one Helvetica font, one text line per entry."""
    objects = ["<< /Type /Catalog /Pages 2 0 R >>", "", "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>"]
    kids = []
    for lines in pages:
        stream = "BT /F1 10 Tf 40 800 Td " + " ".join(f"({line}) Tj 0 -14 Td" for line in lines) + " ET"
        page_id = len(objects) + 1
        kids.append(f"{page_id} 0 R")
        objects.append(
            "<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] "
            f"/Resources << /Font << /F1 3 0 R >> >> /Contents {page_id + 1} 0 R >>"
        )
        objects.append(f"<< /Length {len(stream)} >>\nstream\n{stream}\nendstream")
    objects[1] = f"<< /Type /Pages /Kids [{' '.join(kids)}] /Count {len(kids)} >>"
    out, offsets = "%PDF-1.4\n", []
    for number, body in enumerate(objects, 1):
        offsets.append(len(out))
        out += f"{number} 0 obj\n{body}\nendobj\n"
    xref = len(out)
    out += f"xref\n0 {len(objects) + 1}\n0000000000 65535 f \n"
    out += "".join(f"{offset:010d} 00000 n \n" for offset in offsets)
    out += f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n"
    return out.encode("ascii")


class ReadPdfTests(unittest.TestCase):
    def test_pypdf_path(self):
        doc = read_pdf(make_pdf(["2", "Sample page one."], ["3", "Sample page two."], []))
        self.assertEqual(doc.text, "Sample page one.\nSample page two.")
        self.assertEqual([r["text"] for r in doc.removed_lines], ["2", "3"])
        self.assertEqual(doc.warnings, ["page_without_text:3"])

    def test_unreadable_file_raises(self):
        with self.assertRaises(ValueError):
            read_pdf(b"not a pdf")

    def test_text_layer_thresholds(self):
        vietnamese = "Người lao động mẫu được hưởng quyền lợi thử nghiệm. " * 6
        self.assertTrue(has_text_layer([vietnamese, vietnamese]))
        self.assertFalse(has_text_layer([vietnamese, "", "", ""]))  # too few letters a page on average
        self.assertFalse(has_text_layer(["plain english sample text " * 20]))
        self.assertFalse(has_text_layer([]))



class FootnoteMarkTests(unittest.TestCase):
    def test_lines_around_a_mark_are_joined_like_lines_without_one(self):
        full = "Người lao động được hưởng trợ cấp theo mức suy giảm khả năng lao động của mình"
        doc = clean_pages([f"Điều 1. Mẫu\n1.[^1] {full}\nvà được chi trả;[^2]\n2.[^3] {full}\nhằng tháng."])
        self.assertEqual(doc.text.split("\n"), ["Điều 1. Mẫu", f"1.[^1] {full} và được chi trả;[^2]", f"2.[^3] {full} hằng tháng."])


class PageEdgeAndVersionTests(unittest.TestCase):
    LINE = "Người lao động được hưởng trợ cấp theo mức suy giảm khả năng lao động do kết luận giám"

    def test_empty_lines_at_a_page_edge_do_not_break_a_sentence(self):
        doc = clean_pages([f"Điều 1. Mẫu\n{self.LINE}\n \n", "\n \nđịnh lại của hội đồng.\nCâu sau."])
        self.assertIn("kết luận giám định lại của hội đồng.", doc.text)

    def test_old_pypdf_is_refused(self):
        from unittest import mock

        import pypdf

        with mock.patch.object(pypdf, "__version__", "7.0.0"), self.assertRaisesRegex(ValueError, "cần pypdf >= 7.2"):
            read_pdf(b"%PDF-1.4")

if __name__ == "__main__":
    unittest.main()
