"""T033: splitting long units (spec 002 FR-005, FR-006, FR-031, data-model §6; spec 001 FR-020). Texts are made up."""

import re
import unittest

from ingestion.v2_chunker import build_chunks
from ingestion.v2_split import Options, semantic_groups
from intake.structure import parse_document
from tests.test_ingestion_v2 import (DOC_ID, Matrix, article, build, clause, fake_embed, locs,
                                     matrix, point, sen, squash)

_LOCATOR = re.compile(r"d\d+(dd|[a-z])?(k\d+[a-z]?(-k\d+[a-z]?)?)?(p[a-z]{1,2}(-p[a-z]{1,2})?)?(~[1-9]\d*)?")


def table(rows, name="hàng", header=True):
    head = "| STT | Nội dung |\n|---|---|\n" if header else ""
    return head + "\n".join(f"| {i} | {name} số {i}. Ghi thêm cho đủ dài; Phần sau |" for i in range(rows))


def whole_in_one(case, chunks, part):
    case.assertEqual(sum(part in c["content"] for c in chunks), 1, f"bị cắt: {part[:40]!r}; {locs(chunks)}")


class ClauseTests(Matrix):
    @matrix()
    def test_clause_not_longer_than_the_limit_is_never_cut(self, strategy, size):
        clauses = [clause(i, n) for i, n in enumerate((size // 2, size, size // 3, size - 10), 1)]
        text = article(1, *clauses)
        chunks = build(text, strategy, size).chunks
        for part in clauses:
            whole_in_one(self, chunks, part)
        self.assert_nothing_lost(text, chunks)

    @matrix()
    def test_fitting_clause_after_a_long_article_lead_is_not_cut(self, strategy, size):
        first = f"1. {sen(size // 3)}\n{sen(size // 3)}"
        chunks = build(article(1, sen(size * 6 // 10), first, clause(2, size // 2)), strategy, size).chunks
        whole_in_one(self, chunks, first)

    @matrix()
    def test_long_clause_is_cut_at_points_with_range_locators(self, strategy, size):
        points = [point(x, size * 3 // 10) for x in "abcdđeg"]
        chunks = build(article(36, "1. Gồm:", *points, clause(2, 300)), strategy, size).chunks
        for part in points:
            whole_in_one(self, chunks, part)
        for loc, c in zip(locs(chunks), chunks):
            self.assertRegex(c["chunk_id"].split("#")[1], _LOCATOR)
            if found := re.fullmatch(r"d36k1p(\w+)-p(\w+)", loc):
                letters = re.findall(r"^(\w)\) ", c["content"], re.M)
                self.assertEqual([letters[0], letters[-1]], [x.replace("dd", "đ") for x in found.groups()])

    @matrix(strategies="A")
    def test_clauses_join_into_ranges_up_to_the_limit_with_strategy_a(self, _, size):
        chunks = build(article(36, *(clause(i, size * 4 // 10) for i in range(1, 6))), "A", size).chunks
        self.assertEqual(locs(chunks), ["d36k1-k2", "d36k3-k4", "d36k5"])
        self.assertEqual({c["parent_chunk_id"] for c in chunks}, {f"{DOC_ID}#d36"})

    @matrix()
    def test_long_point_is_cut_at_sentences_with_suffixes_from_one(self, strategy, size):
        text = article(12, "1. Gồm:", "a) " + sen(200), "b) " + " ".join(sen(200) for _ in range(size // 100)))
        chunks = build(text, strategy, size).chunks
        parts = [c for c in chunks if "pb~" in c["chunk_id"]]
        self.assertEqual([c["chunk_id"] for c in parts], [f"{DOC_ID}#d12k1pb~{i}" for i in range(1, len(parts) + 1)])
        self.assertGreater(len(parts), 1)
        for c in parts:
            self.assertTrue(c["content"].endswith("."), c["content"][-30:])
            self.assertLessEqual(len(c["content"]), size)
        self.assert_nothing_lost(text, chunks)

    @matrix()
    def test_sentence_without_stop_is_cut_after_semicolons(self, strategy, size):
        body = "; ".join(f"Việc mẫu số {i} ghi trong sổ" for i in range(size // 10)) + "."
        chunks = build(article(1, body), strategy, size).chunks
        self.assertGreater(len(chunks), 1)
        for c in chunks[:-1]:
            self.assertTrue(c["content"].endswith(";"), c["content"][-30:])
        self.assertEqual(squash("".join(c["content"] for c in chunks)), squash(article(1, body)))

    @matrix()
    def test_point_chunks_name_their_clause_as_parent(self, strategy, size):
        points = [point(x, size * 4 // 10) for x in "abc"]
        chunks = build(article(36, "1. Gồm:", *points, clause(2, 300)), strategy, size).chunks
        parents = {c["parent_chunk_id"] for loc, c in zip(locs(chunks), chunks) if loc.startswith("d36k1p")}
        self.assertEqual(parents, {f"{DOC_ID}#d36k1"})

    def test_semantic_groups_cut_where_the_meaning_changes(self):
        parts = [sen(500, word) for word in ("Gỗ", "Gỗ", "Sơn", "Sơn")]
        text = "".join(parts)
        units = [(i * 500, (i + 1) * 500) for i in range(4)]
        opts = Options(strategy="B", embed=lambda xs: [[1, 0] if x.startswith("Gỗ") else [0, 1] for x in xs])
        self.assertEqual(semantic_groups(text, units, opts), [(0, 1000), (1000, 2000)])

    def test_range_locator_stays_valid_when_points_precede_numbered_clauses(self):
        lines = [point("a", 600), point("b", 300), clause(1, 300), clause(2, 600)]
        for loc in locs(build(article(1, *lines), "A", 700).chunks):
            self.assertNotRegex(loc, r"p[a-z]+-p\d")

    @matrix()
    def test_no_chunk_holds_only_a_title(self, strategy, size):
        cases = {
            "clause": article(1, clause(1, size - 20), clause(2, size // 2), title="Tên mẫu khá dài cho Điều này"),
            "table": article(1, "Bảng mức áp dụng:", table(size // 20), title="Bảng mức mẫu"),
            "appendix": "\n".join([article(1, "Một."), "Nơi nhận:", "- x", "PHỤ LỤC I", "DANH MỤC MẪU",
                                   "1. " + sen(size - 20) + " " + sen(600)]),
        }
        for name, text in cases.items():
            with self.subTest(case=name):
                titles = ("Điều 1. Tên mẫu khá dài cho Điều này", "Điều 1. Bảng mức mẫu", "PHỤ LỤC I\nDANH MỤC MẪU")
                self.assertEqual([c["chunk_id"] for c in build(text, strategy, size).chunks
                                  if c["content"] in titles], [])

    def test_default_gives_one_chunk_per_clause_without_a_model(self):
        text = article(1, clause(1, 200), clause(2, 1900), clause(3, 700), clause(4, 100))
        parsed = parse_document(text)
        result = build_chunks(text, parsed, doc_id=DOC_ID, opts=Options())
        self.assertEqual(locs(result.chunks), ["d1k1", "d1k2", "d1k3-k4"])
        self.assertEqual({(c["chunk_method"], c["segmenter"]) for c in result.chunks}, {("structure", None)})
        self.assertIn("chunk_below_min", [w["code"] for w in result.warnings])

    def test_max_wins_over_min_and_warns(self):
        text = article(1, clause(1, 300), clause(2, 1800))
        result = build(text, "B", 2000, min_chars=400)
        self.assertEqual(locs(result.chunks), ["d1k1", "d1k2"])
        self.assertIn("chunk_below_min", [w["code"] for w in result.warnings])
        self.assertEqual(result.chunks[0]["segmenter"], "BAAI/bge-m3|p90|min400|max2000")


class TableAndAppendixTests(Matrix):
    @matrix()
    def test_table_not_longer_than_the_limit_is_not_cut(self, strategy, size):
        body = table(15)
        fitted = body + "".join(f"\n| x | {sen(60)} |" for _ in range((size - len(body)) // 70))
        chunks = build(article(1, sen(300), "Mức áp dụng được quy định tại bảng sau đây:", fitted), strategy, size).chunks
        whole_in_one(self, chunks, fitted)

    @matrix()
    def test_long_table_is_cut_between_rows_and_repeats_the_header(self, strategy, size):
        header = "| STT | Nội dung |\n|---|---|"
        body = table(max(size, 3100) // 20)  # over T, and over the 3000 that C keeps whole
        text = article(1, sen(100), body)
        chunks = build(text, strategy, size).chunks
        pieces = [c for c in chunks if c["has_table"]]
        self.assertGreater(len(pieces), 1)
        for row in body.split("\n")[2:]:
            whole_in_one(self, chunks, row)
        for c in pieces[1:]:
            self.assertTrue(c["content"].startswith(header))
            self.assertNotIn("STT", text[c["char_start"]:c["char_end"]])
            self.assertEqual(c["chunk_method"], "recursive")
        self.assert_nothing_lost(text, chunks)
        self.assert_verbatim(text, chunks)

    @matrix()
    def test_long_table_without_a_header_row_warns_and_repeats_nothing(self, strategy, size):
        text = article(1, "Bảng:", table(max(size, 3100) // 20, header=False))
        result = build(text, strategy, size)
        self.assertIn("table_header_unknown", [w["code"] for w in result.warnings])
        self.assert_nothing_lost(text, result.chunks)
        for c in result.chunks:
            self.assertEqual(c["content"], text[c["char_start"]:c["char_end"]])

    @matrix(sizes=(1000,))
    def test_two_tables_apart_by_a_blank_line_keep_their_own_headers(self, strategy, _):
        second = "| Mã | Tên riêng |\n|---|---|\n" + "\n".join(f"| {i} | mục bảng hai số {i} |" for i in range(60))
        chunks = build(article(1, table(10) + "\n\n" + second), strategy, 1000).chunks
        for c in chunks:
            if "bảng hai" in c["content"]:
                self.assertIn("| Mã | Tên riêng |", c["content"], c["chunk_id"])

    @matrix()
    def test_many_small_tables_in_a_row_are_cut_between_tables(self, strategy, size):
        tables = [f"| Mã {i} | Tên |\n|---|---|\n| {i} | mẫu |" for i in range(400)]
        text = article(1, "\n\n".join(tables))
        chunks = build(text, strategy, size).chunks
        self.assertLessEqual(max(len(c["content"]) for c in chunks), size)
        for part in tables:
            whole_in_one(self, chunks, part)
        self.assert_nothing_lost(text, chunks)

    @matrix()
    def test_long_appendix_keeps_a_numbered_name_with_its_dash_list(self, strategy, size):
        items = [f"{i}. Tỉnh Mẫu {i}\n" + "\n".join(f"- Vùng I gồm xã mẫu {i}{j};" for j in range(8))
                 for i in range(1, size // 100)]
        text = "\n".join([article(1, "Một."), "Nơi nhận:", "- x", "PHỤ LỤC I", "DANH MỤC ĐỊA BÀN MẪU", *items])
        chunks = [c for c in build(text, strategy, size).chunks if "#pl01" in c["chunk_id"]]
        self.assertEqual([c["chunk_id"] for c in chunks], [f"{DOC_ID}#pl01~{i}" for i in range(1, len(chunks) + 1)])
        for item in items:
            whole_in_one(self, chunks, item)
        self.assert_nothing_lost(text, build(text, strategy, size).chunks)


    @matrix()
    def test_long_appendix_is_cut_at_headings_then_paragraphs_and_rows(self, strategy, size):
        paragraphs = [sen(size * 4 // 10, f"Đoạn {i}") for i in range(4)]
        rows = table(max(size, 3100) // 20)
        text = "\n".join([article(1, "Một."), "Nơi nhận:", "- x", "PHỤ LỤC I", "DANH MỤC MẪU", "I. PHẦN CHỮ",
                          *paragraphs, "II. PHẦN BẢNG", rows])
        result = build(text, strategy, size)
        chunks = [c for c in result.chunks if "#pl01" in c["chunk_id"]]
        for part in [*paragraphs, *rows.split("\n")[2:]]:
            whole_in_one(self, chunks, part)
        self.assertTrue(any(c["content"].startswith("II. PHẦN BẢNG") for c in chunks), locs(chunks))
        self.assertGreater(sum(c["has_table"] for c in chunks), 1)
        for c in [c for c in chunks if c["has_table"]][1:]:
            self.assertTrue(c["content"].startswith("| STT | Nội dung |"), c["chunk_id"])
        self.assert_nothing_lost(text, result.chunks)


class BoundaryTests(Matrix):
    """FR-031, through build_chunks: `boundaries` are the locators with their own effective date."""

    def cut(self, text, boundaries, strategy, size):
        opts = Options(strategy=strategy, max_chars=size, embed=fake_embed)
        return build_chunks(text, parse_document(text), doc_id=DOC_ID, opts=opts, boundaries=frozenset(boundaries)).chunks

    @matrix()
    def test_clause_with_another_date_splits_a_short_article(self, strategy, size):
        text = article(5, *(clause(i, 100) for i in range(1, 5)))
        self.assertEqual(locs(self.cut(text, {"d5k3"}, strategy, size)), ["d5k1-k2", "d5k3", "d5k4"])

    @matrix()
    def test_point_with_another_date_is_alone(self, strategy, size):
        text = article(5, "1. Gồm:", *(point(x, 80) for x in "abc"), clause(2, 80))
        chunks = self.cut(text, {"d5k1pb"}, strategy, size)
        self.assertEqual(locs(chunks), ["d5k1pa", "d5k1pb", "d5k1pc", "d5k2"])
        self.assert_nothing_lost(text, chunks)


class StrategyCTests(Matrix):
    def cut(self, size, *lines, **kwargs):
        return build(article(1, *lines), "C", size, **kwargs).chunks

    @matrix(strategies="C")
    def test_each_clause_of_a_long_article_is_one_piece(self, _, size):
        chunks = self.cut(size, *(clause(i, size * 3 // 10) for i in range(1, 6)))
        self.assertEqual(locs(chunks), [f"d1k{i}" for i in range(1, 6)])

    @matrix(strategies="C")
    def test_piece_under_250_joins_a_neighbour(self, _, size):
        chunks = self.cut(size, clause(1, 100), clause(2, size * 6 // 10), clause(3, size * 6 // 10))
        self.assertEqual(locs(chunks), ["d1k1-k2", "d1k3"])

    @matrix(strategies="C")
    def test_cut_before_each_example_and_at_the_first_point_after_one(self, _, size):
        lines = ["1. Gồm:", point("a", size // 2), "Ví dụ 1: " + sen(size // 2), "Ví dụ 2: " + sen(size // 2),
                 point("b", size // 2)]
        starts = [c["content"].split(" ")[0] for c in self.cut(size, *lines)]
        self.assertEqual(starts[1:], ["Ví", "Ví", "b)"])

    @matrix(strategies="C")
    def test_single_example_goes_with_its_rule_when_both_fit(self, _, size):
        pair = clause(1, size * 4 // 10) + "\nVí dụ 1: " + sen(size * 4 // 10)
        whole_in_one(self, self.cut(size, pair, clause(2, size * 8 // 10)), pair)

    @matrix(strategies="C")
    def test_rule_with_formula_and_where_list_is_not_cut_up_to_3000(self, _, size):
        rule = "\n".join(["1. Tiền mẫu được tính như sau:", "Tiền = A x B", "Trong đó:",
                          "- A là " + sen(900), "- B là " + sen(900)])
        whole_in_one(self, self.cut(size, rule, clause(2, 900)), rule)

    def test_amending_document_is_cut_at_quoted_clauses_without_quoted_locators(self):
        def quoted(number):
            body = "\n".join(f"{i}. {sen(300)}\n{sen(300)}" for i in range(1, 4))
            return f"Điều {number}. Mẫu {number}\n{body}"
        for label, units in (("một Điều", [quoted(5)]), ("hai Điều", [quoted(5), quoted(6)])):
            with self.subTest(label):
                text = article(1, "Sửa đổi như sau:", "“" + "\n".join(units) + "”")
                chunks = build(text, "C", 1000, genre="amending").chunks
                self.assertEqual({c["chunk_id"].split("#")[1].split("~")[0] for c in chunks}, {"d1"})
                for found in re.findall(r"^\d\. [^\n]*\n[^\n]*?\.(?=”?$)", "\n".join(units), re.M):
                    self.assertTrue(any(found in c["content"] for c in chunks), "khoản được trích bị cắt")
                self.assertFalse([c["chunk_id"] for c in chunks if c["content"].startswith("Quy tắc")])


if __name__ == "__main__":
    unittest.main()
