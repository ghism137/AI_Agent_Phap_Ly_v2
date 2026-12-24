"""T013: footnotes and text boxes of a PDF page, from size and height. Texts are made up."""

import unittest

from intake.pdf_footnotes import Fragment, place_box, split_footnotes


def page(*items):
    """(text, size, y) pieces; each ends its line unless the text ends with a space."""
    return [Fragment(t if t.endswith(" ") else t + "\n", size, y) for t, size, y in items]


BODY = [("Điều 1. Tên mẫu của văn bản thử nghiệm dài", 14, 700), ("Nội dung của điều này được nêu ở đây.", 14, 680)]


class FootnoteTests(unittest.TestCase):
    def test_note_leaves_the_text_and_the_mark_stays_in_place(self):
        pages = [page(*BODY, ("1.", 14, 660), ("1 ", 9, 664), ("Khoản một của điều.", 14, 660),
                      ("1 ", 8, 100), ("Khoản này được sửa đổi", 10, 98), ("theo Luật Mẫu.", 10, 88))]
        texts, notes, warnings = split_footnotes(pages)
        self.assertIn("1.\n[^1] Khoản một", texts[0])
        self.assertNotIn("Luật Mẫu", texts[0])
        self.assertEqual([(n, " ".join(t.split())) for n, t in notes], [("1", "Khoản này được sửa đổi theo Luật Mẫu.")])
        self.assertEqual(warnings, [])

    def test_note_goes_on_at_the_foot_of_the_next_page(self):
        pages = [page(*BODY, ("2 ", 9, 684), ("2 ", 8, 100), ("Phần đầu,", 10, 98)),
                 page(*BODY, ("phần cuối.", 10, 90))]
        texts, notes, _ = split_footnotes(pages)
        self.assertEqual(" ".join(notes[0][1].split()), "Phần đầu, phần cuối.")
        self.assertNotIn("phần cuối", texts[1])

    def test_notes_of_a_form_that_restart_stay_in_the_form(self):
        pages = [page(*BODY, ("1 ", 9, 684), ("1 ", 8, 100), ("Chú thích của luật.", 10, 98)),
                 page(*BODY, ("1 ", 8, 100), ("Ghi tên đơn vị.", 10, 98))]
        texts, notes, warnings = split_footnotes(pages)
        self.assertEqual(len(notes), 1)
        self.assertIn("Ghi tên đơn vị.", texts[1])
        self.assertEqual(warnings, ["footnote_out_of_order:2"])

    def test_small_text_above_body_text_and_exponents_are_not_notes(self):
        pages = [page(*BODY, ("Diện tích 10 m", 14, 640), ("2 ", 9, 645), ("Ghi chú nhỏ", 10, 600), ("Dòng thân cuối.", 14, 500))]
        texts, notes, _ = split_footnotes(pages)
        self.assertEqual((texts[0], notes), ("".join(f.text for f in pages[0]), []))

    def test_note_without_a_mark_in_the_body_is_reported(self):
        self.assertEqual(split_footnotes([page(*BODY, ("1 ", 8, 100), ("Mồ côi.", 10, 98))])[2], ["footnote_without_mark:1"])

    def test_page_with_unknown_sizes_is_left_alone(self):
        self.assertEqual(split_footnotes([[Fragment("Chữ", 0.0, 0.0)]]), (["Chữ"], [], []))


class TextBoxTests(unittest.TestCase):
    def test_box_returns_to_its_empty_band(self):
        out, moved = place_box(page(("QUỐC HIỆU", 13, 760), ("Căn cứ Luật Mẫu;", 14, 600), ("Điều 1. A", 14, 580), ("TÊN VĂN BẢN", 14, 700)))
        self.assertTrue(moved)
        self.assertEqual("".join(f.text for f in out).split("\n"), ["QUỐC HIỆU", "", "TÊN VĂN BẢN", "", "Căn cứ Luật Mẫu;", "Điều 1. A", ""])

    def test_columns_side_by_side_stay(self):
        columns = page(("Điều 9. Z", 14, 400), ("Nơi nhận:", 12, 268), ("- Lưu.", 11, 180), ("KT. BỘ TRƯỞNG", 14, 263), ("Nguyễn Văn Mẫu", 14, 136))
        self.assertEqual(place_box(columns), (columns, False))


if __name__ == "__main__":
    unittest.main()
