"""T033: cases where a cut fell in the wrong place, and the exact thresholds (spec 002 FR-005, FR-006, data-model §6).
Texts are made up."""

import unittest

from ingestion.v2_blocks import Piece, merge_small
from ingestion.v2_split import Options
from tests.test_ingestion_v2 import article, build, clause, locs, point, sen

TITLE = "Điều 1. Quy định mẫu"
MARK = "[^1]"


def cut(*lines, size=2000, strategy="C", **kwargs):
    return build("\n".join(lines), strategy, size, **kwargs)


def one(n, head="Quy"):
    """A single sentence of exactly `n` characters."""
    return (head + " " + "abc " * n)[:n - 1].rstrip().ljust(n - 1, "a") + "."


def of_length(n, head=TITLE):
    """One article of exactly `n` characters with two clauses."""
    rest = n - len(head) - 2
    return "\n".join([head, clause(1, rest // 2), clause(2, rest - rest // 2)])


def formula(a, b, one="- A là ", two="- B là "):
    return "\n".join(["Tiền = A x B", "Trong đó:", one + sen(a), two + sen(b)])


def example(n, number=1):
    head = f"Ví dụ {number}: "
    return head + sen(n - len(head))


def table(*cells, header=True):
    head = ["| STT | Nội dung |", "|---|---|"] if header else []
    return head + [f"| {i} | {c} |" for i, c in enumerate(cells)]


class Cut(unittest.TestCase):
    def codes(self, result, code):
        return [w["chunk_id"].split("#")[1] for w in result.warnings if w["code"] == code]

    def whole(self, result, part):
        self.assertEqual(sum(part in c["content"] for c in result.chunks), 1, f"{part[:30]!r} {locs(result.chunks)}")


class FormulaTests(Cut):
    def test_formula_and_list_stay_together_when_more_text_follows(self):
        forms = (("- A là ", "- B là "), ("A là ", "B là "), ("A: ", "B: "), ("1. A là ", "2. B là "))
        for one, two in forms[:3]:
            for n in (200, 1100):
                with self.subTest(one=one, n=n):
                    block = formula(n, n, one, two)
                    result = cut(TITLE, "1. Cách tính tiền:", sen(1600), block,
                                 *[sen(900, w) for w in ("Sau", "Tiếp", "Nữa", "Cuối")], "2. " + sen(300))
                    self.whole(result, block)

    def test_two_formulas_in_a_row_are_each_kept(self):
        blocks = [formula(200, 200), formula(200, 201)]
        result = cut(TITLE, "1. " + sen(1500), *blocks, *[sen(900, w) for w in ("Sau", "Tiếp", "Nữa")], "2. " + sen(300))
        for block in blocks:
            self.whole(result, block)

    def test_a_heading_and_its_dash_list_are_not_part_of_the_where_list(self):
        block = formula(60, 60)
        result = cut(TITLE, "a) " + one(150), "b) " + one(100), block, "Cụ thể:", "- " + one(200), "- " + one(200), size=300)
        self.whole(result, block)

    def test_last_line_of_a_formula_is_not_the_caption_of_the_table_below(self):
        block = formula(100, 100)
        result = cut(TITLE, "1. " + sen(1500), block, *table(*[sen(90)] * 40), "2. " + sen(300))
        self.whole(result, block)

    def test_numbered_where_list_in_an_appendix_is_not_cut(self):
        block = formula(1200, 1200, "1. A là ", "2. B là ")
        result = cut(TITLE, "Một.", "Nơi nhận:", "- x", "PHỤ LỤC I", "DANH MỤC MẪU", block)
        self.whole(result, block)


class LeadTests(Cut):
    def test_title_before_a_long_example_stays_with_it(self):
        result = cut(TITLE, example(1980))
        self.assertEqual(locs(result.chunks), ["d1"])
        self.assertEqual(self.codes(result, "solid_above_max"), ["d1"])

    def test_clause_lead_before_a_long_example_stays_with_it(self):
        result = cut(TITLE, "1. Cách tính như sau:", example(1980), "2. " + sen(500))
        self.assertEqual(locs(result.chunks), ["d1k1", "d1k2"])
        self.assertIn("1. Cách tính như sau:\nVí dụ", result.chunks[0]["content"])

    def test_forced_point_of_the_first_clause_takes_the_title(self):
        for head in ([], ["Áp dụng như sau:"]):
            with self.subTest(head=head):
                meta = {"effective_exceptions": [{"locators": ["d1k1pa"], "valid_from": "2031-01-01"}]}
                result = cut(TITLE, *head, "1. Gồm:", "a) Một.", "b) Hai.", "2. Ba.", meta=meta)
                self.assertEqual(locs(result.chunks), ["d1k1pa", "d1k1pb", "d1k2"])
                self.assertTrue(result.chunks[0]["content"].startswith(TITLE))

    def test_lead_and_point_over_the_limit_warn_chunk_above_max(self):
        result = cut(TITLE + " " + "x" * 30, "a) " + sen(1990))
        self.assertEqual(self.codes(result, "chunk_above_max"), locs(result.chunks))
        self.assertEqual(self.codes(result, "solid_above_max"), [])

    def test_short_first_sentence_that_is_no_lead_stays_small(self):
        result = cut(TITLE, "a) " + one(150) + " " + one(1900, "Sau"))
        self.assertEqual(len(result.chunks), 2)
        self.assertLessEqual(max(len(c["content"]) for c in result.chunks), 2000)
        self.assertEqual(self.codes(result, "chunk_below_min"), locs(result.chunks)[:1])

    def test_each_point_goes_with_its_only_example(self):
        first, second = "a) " + one(700), "b) " + one(700)
        result = cut(TITLE, "1. Gồm:", first, example(600), second, example(600, 2))
        self.assertEqual(locs(result.chunks), ["d1k1pa", "d1k1pb"])
        self.whole(result, first + "\n" + example(600))
        self.whole(result, second + "\n" + example(600, 2))

    def test_two_examples_in_a_row_are_pieces_of_their_own(self):
        result = cut(TITLE, "1. " + one(1000), example(600), example(600, 2), "2. " + one(300))
        starts = [c["content"][:7] for c in result.chunks if "Ví dụ" in c["content"]]
        self.assertEqual(starts, ["Ví dụ 1", "Ví dụ 2"])


class UntitledArticleTests(Cut):
    def test_first_paragraph_of_an_untitled_article_is_no_title(self):
        result = cut("Điều 1. " + one(1500), one(1500, "Sau"))
        self.assertEqual(len(result.chunks), 2)
        self.assertLessEqual(max(len(c["content"]) for c in result.chunks), 2000)

    def test_long_lead_of_an_untitled_article_is_a_piece_of_its_own(self):
        result = cut("Điều 1. " + one(900)[:-1] + ":", clause(1, 1200), clause(2, 1200))
        self.assertEqual(locs(result.chunks), ["d1~1", "d1k1", "d1k2"])

    def test_long_title_or_bare_number_still_goes_with_what_follows(self):
        for head, body in (("Điều 1. " + "Tên rất dài " * 25, one(1980)), ("Điều 1.", example(1996))):
            with self.subTest(head[:12]):
                self.assertEqual(locs(cut(head.strip(), body).chunks), ["d1"])


class PointTests(Cut):
    def test_a_part_of_a_split_point_is_not_joined_to_another_point(self):
        for first in (one(150) + " " + one(1900, "Sau"), one(600) + " " + one(1900, "Sau")):
            with self.subTest(len(first)):
                result = cut(TITLE, "1. Gồm:", "a) " + one(100), "b) " + first, "2. " + sen(100))
                self.assertFalse([c for c in result.chunks if "a) " in c["content"] and "b) " in c["content"]])
                self.assertTrue(result.chunks[0]["content"].startswith(TITLE + "\n1. Gồm:\na) "))

    def test_point_that_goes_on_in_an_example_is_not_joined_to_the_point_before(self):
        result = cut(TITLE, "1. Gồm:", "a) " + one(1500), "b) " + one(300), example(600), "2. " + sen(100))
        self.assertEqual(locs(result.chunks), ["d1k1pa", "d1k1pb", "d1k2"])

    def test_small_whole_point_still_joins_a_whole_neighbour(self):
        points = ["a) " + one(1700), "b) " + one(100), "c) " + one(1900)]
        result = cut(TITLE, "1. Gồm:", *points)
        self.assertEqual(locs(result.chunks), ["d1k1pa-pb", "d1k1pc"])


class BoundaryMarkTests(Cut):
    def assert_cut_after_marker(self, result, text):
        self.assertEqual(len(result.chunks), 2, locs(result.chunks))
        first = result.chunks[0]
        self.assertTrue(text[:first["char_end"]].endswith(MARK), first["content"][-30:])
        self.assertTrue(first["content"].endswith("."))

    def test_footnote_marker_stays_with_its_sentence_and_paragraph(self):
        for name, lines in (("same line", [one(1200) + MARK + " " + one(1200, "Sau")]),
                            ("line end", [one(1200) + MARK, one(1200, "Sau")]),
                            ("own line", [one(1200), MARK, one(1200, "Sau")])):
            with self.subTest(name):
                text = "\n".join([TITLE, *lines])
                self.assert_cut_after_marker(build(text, "C"), text)

    def test_table_row_with_a_marker_after_it_stays_in_the_table(self):
        rows = table(*[sen(100)] * 33)
        rows[12] += MARK
        result = cut(TITLE, "Bảng:", *rows)
        self.assertEqual(len(result.chunks), 2)
        self.assertEqual(sum(c["content"].count("| 10 |") for c in result.chunks), 1)
        self.assertTrue(result.chunks[1]["content"].startswith("| STT | Nội dung |"), result.chunks[1]["content"][:40])

    def test_accented_lower_case_word_does_not_start_a_sentence(self):
        result = cut(TITLE, sen(1300)[:-1] + " v.v. đối với " + sen(1300, "xưởng"))
        self.assertFalse([c for c in result.chunks if c["content"].endswith("v.v.")])

    def test_no_cut_after_an_abbreviation(self):
        result = cut(TITLE, sen(1900)[:-1] + " tại TP. Mẫu và " + sen(400, "xưởng"))
        self.assertFalse([c for c in result.chunks if c["content"].endswith("TP.")])


class TableTests(Cut):
    def test_first_piece_counts_title_caption_and_header(self):
        rows = table(*[sen(90)] * 40)
        result = cut(TITLE, "Bảng " + "x" * 200 + ":", *rows)
        self.assertLessEqual(result.chunks[0]["char_end"] - result.chunks[0]["char_start"], 2000)
        for row in rows[2:]:
            self.whole(result, row)

    def test_first_row_of_a_table_without_a_header_is_a_row(self):
        result = cut(TITLE, "Bảng:", *table(*[sen(150)] * 30, header=False))
        self.assertLessEqual(max(c["char_end"] - c["char_start"] for c in result.chunks), 2000)
        over = cut(TITLE, "Bảng:", *table(*[sen(2100)] * 3, header=False))
        self.assertEqual(len(over.chunks), 3)
        self.assertEqual(self.codes(over, "chunk_above_max"), locs(over.chunks))

    def test_caption_stays_with_its_table(self):
        block = "\n".join(["Bảng 1. Mức mẫu", *table(*[sen(100)] * 15)])
        self.whole(cut(TITLE, sen(1500), block, sen(1500, "Sau")), block)


class ThresholdTests(Cut):
    def test_article_at_the_limit_is_one_chunk(self):
        self.assertEqual(locs(build(of_length(2000), "C").chunks), ["d1"])
        self.assertEqual(locs(build(of_length(2001), "C").chunks), ["d1k1", "d1k2"])

    def test_appendix_at_the_limit_is_one_chunk(self):
        for n, count in ((2000, 1), (2001, 2)):
            head = "PHỤ LỤC I\nDANH MỤC MẪU\n"
            rest = n - len(head) - 1
            body = f"I. {sen(rest // 2 - 3)}\nII. {sen(rest - rest // 2 - 4)}"
            chunks = cut(article(1, "Một."), "Nơi nhận:", "- x", head + body).chunks
            self.assertEqual(sum("#pl01" in c["chunk_id"] for c in chunks), count, n)
            if count == 1:
                self.assertEqual(chunks[-1]["chunk_method"], "structure")

    def test_block_at_the_solid_limit_is_not_cut(self):
        for n, kept in ((3000, 1), (3001, 0)):
            block = example(n)
            result = cut(TITLE, "1. " + sen(300), block, "2. " + sen(300))
            self.assertEqual(sum(block in c["content"] for c in result.chunks), kept, n)

    def test_clauses_join_up_to_the_limit_exactly(self):
        for n, want in ((1899, ["d1k1-k2", "d1k3"]), (1900, ["d1k1", "d1k2", "d1k3"])):
            result = cut(TITLE, clause(1, 100 - len(TITLE) - 1), clause(2, n), clause(3, 500))
            self.assertEqual(locs(result.chunks), want, n)

    def test_merge_small_measures_without_outer_white_space(self):
        text = "a" * 10 + " " * 5 + "b" * 30
        pieces = [Piece(0, 15), Piece(15, 45)]
        self.assertEqual(len(merge_small(text, pieces, 45, 11)), 1)
        self.assertEqual(len(merge_small(text, pieces, 45, 10)), 2)

    def test_lead_of_exactly_the_floor_is_a_piece_of_its_own(self):
        lead = one(250 - len(TITLE) - 1)[:-1] + ":"
        result = cut(TITLE, lead, clause(1, 1800), clause(2, 500))
        self.assertEqual(locs(result.chunks), ["d1~1", "d1k1", "d1k2"])

    def test_clause_of_exactly_the_limit_is_one_structural_piece(self):
        result = cut(TITLE, clause(1, 500), clause(2, 2000))
        self.assertEqual([c["chunk_method"] for c in result.chunks], ["structure", "structure"])

    def test_strategy_a_warns_when_a_lead_and_its_point_pass_the_limit(self):
        result = cut(TITLE + " " + "x" * 30, "a) " + sen(1990), strategy="A")
        self.assertEqual(self.codes(result, "chunk_above_max"), locs(result.chunks))

    def test_formula_two_lines_above_its_where_list_is_kept(self):
        block = "Tiền = A x B\n(đơn vị tính: đồng)\n" + formula(1100, 1100).split("\n", 1)[1]
        self.whole(cut(TITLE, "1. " + sen(1500), block, "2. " + sen(300)), block)

    def test_table_under_the_solid_limit_stays_whole_among_text(self):
        block = "\n".join(table(*[sen(100)] * 22))
        self.whole(cut(TITLE, "1. " + sen(500), block, sen(900, "Sau"), "2. " + sen(300)), block)

    def test_strategy_a_uses_the_same_limit(self):
        self.assertEqual(Options(strategy="A").solid, 2000)


if __name__ == "__main__":
    unittest.main()
