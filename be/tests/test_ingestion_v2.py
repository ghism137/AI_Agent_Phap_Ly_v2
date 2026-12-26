"""T012: building v2 chunks (spec 002 FR-005, FR-008, FR-031, data-model §6; spec 001 FR-020). Texts are made up."""

import functools
import hashlib
import json
import re
import unittest
from pathlib import Path

from ingestion.v2_chunker import chunk_document
from ingestion.v2_split import Options
from intake.structure import parse_document

DOC_ID = "999_2030_QH99"
STRATEGIES = "ABC"
SIZES = (1000, 1500, 2000, 3000)
_MARKER = re.compile(r"\[\^[^\]\s]+\]")


def fake_embed(texts):
    return [[b + 1 for b in hashlib.sha256(t.encode("utf-8")).digest()[:8]] for t in texts]


def sen(n, word="Quy tắc mẫu"):
    """Made-up sentences, exactly `n` characters, ending with a full stop."""
    base = f"{word} áp dụng cho xưởng gỗ. "
    return (base * (n // len(base) + 2))[:n - 1].rstrip().ljust(n - 1, "a") + "."


def clause(number, n):
    return f"{number}. " + sen(n - len(f"{number}. "))


def point(letter, n):
    return f"{letter}) " + sen(n - 3)


def article(number, *lines, title="Quy định mẫu"):
    return "\n".join([f"Điều {number}. {title}", *lines])


def build(text, strategy, size=2000, meta=None, genre="standard", **options):
    opts = Options(strategy=strategy, max_chars=size, embed=fake_embed, **options)
    base = {"doc_id": DOC_ID, "valid_from": "2030-01-01", "valid_to": None, "groups": ["nhom_mau"],
            "domain": "lao_dong", "text_source": "docx"}
    notes = [{"marker": "[^1]", "text": "Chú thích mẫu."}]
    return chunk_document(text, meta={**base, **(meta or {})}, opts=opts, genre=genre, footnotes=notes)


def locs(chunks):
    return [c["chunk_id"].split("#", 1)[1] for c in chunks]


def squash(value):
    return "".join(value.split())


def matrix(sizes=SIZES, strategies=STRATEGIES):
    """Run the test once per strategy and size, each in its own subTest."""
    def wrap(test):
        @functools.wraps(test)
        def run(self, *args):
            for strategy in strategies:
                for size in sizes:
                    with self.subTest(strategy=strategy, size=size):
                        test(self, *args, strategy, size)
        return run
    return wrap


class Matrix(unittest.TestCase):
    def assert_nothing_lost(self, text, chunks):
        """Every character of an article or appendix is in exactly one chunk."""
        owned = [0] * len(text)
        for c in chunks:
            for i in range(c["char_start"], c["char_end"]):
                owned[i] += 1
        for node in parse_document(text).nodes:
            if node["level"] == "mo-dau":
                continue
            bad = [i for i in range(node["char_start"], node["char_end"]) if not text[i].isspace() and owned[i] != 1]
            self.assertEqual(bad[:5], [], node["locator"])

    def assert_verbatim(self, text, chunks):
        for c in chunks:
            raw = _MARKER.sub("", text[c["char_start"]:c["char_end"]]).strip()
            content = c["content"]
            if c["has_table"] and content != raw:  # repeated header in front of a table piece
                self.assertTrue(content.endswith(raw), c["chunk_id"])
                self.assertTrue(all(ln.startswith("|") for ln in content[:-len(raw)].strip().split("\n")))
            else:
                self.assertEqual(content, raw, c["chunk_id"])


def whole_document():
    clauses = [clause(i, 700) for i in range(1, 8)]
    return "\n".join([
        "BỘ MẪU", "Số: 01/2030/TT-ABC", "Căn cứ Luật Mẫu;", "Chương I", "QUY ĐỊNH CHUNG", article(1, sen(100)),
        article(2, *clauses), "Mục 1", "TIỀN THƯỞNG MẪU", article(3, "Trả theo tháng."),
        "Nơi nhận:", "- Như trên;", "KT. BỘ TRƯỞNG", "THỨ TRƯỞNG", "Nguyễn Văn Mẫu",
        "PHỤ LỤC I", "DANH MỤC MẪU", "Điều 1. Nội dung của biểu mẫu", sen(120),
    ])


class ChunkBuildTests(Matrix):
    @matrix()
    def test_short_article_stays_one_chunk_with_verbatim_content(self, strategy, size):
        text = article(1, clause(1, 200), clause(2, 200))
        chunks = build(text, strategy, size).chunks
        self.assertEqual([c["chunk_id"] for c in chunks], [f"{DOC_ID}#d1"])
        self.assertEqual(chunks[0]["content"], text)
        self.assertIsNone(chunks[0]["parent_chunk_id"])
        self.assertEqual((chunks[0]["article"], chunks[0]["article_title"]), ("1", "Quy định mẫu"))
        self.assertEqual(chunks[0]["chunk_method"], "structure")

    @matrix()
    def test_every_character_is_in_exactly_one_chunk_with_unique_ids(self, strategy, size):
        text = whole_document()
        chunks = build(text, strategy, size).chunks
        self.assert_nothing_lost(text, chunks)
        self.assert_verbatim(text, chunks)
        ids = [c["chunk_id"] for c in chunks]
        self.assertEqual(len(ids), len(set(ids)))

    @matrix()
    def test_preamble_headings_recipients_and_signature_are_not_chunked(self, strategy, size):
        content = "\n".join(c["content"] for c in build(whole_document(), strategy, size).chunks)
        for outside in ("Căn cứ Luật", "Chương I", "QUY ĐỊNH CHUNG", "Mục 1", "TIỀN THƯỞNG", "Nơi nhận",
                        "Như trên", "THỨ TRƯỞNG", "Nguyễn Văn Mẫu"):
            self.assertNotIn(outside, content)

    def test_context_and_appendix_title_are_copied(self):
        by = {c["chunk_id"].split("#")[1]: c for c in build(whole_document(), "A", 3000).chunks}
        self.assertEqual((by["d3"]["chapter"], by["d3"]["section_title"]), ("Chương I", "TIỀN THƯỞNG MẪU"))
        self.assertEqual(by["pl01"]["appendix_title"], "DANH MỤC MẪU")
        self.assertNotIn("article", by["pl01"])

    @matrix(sizes=(1000, 2000))
    def test_same_input_gives_same_chunks(self, strategy, size):
        self.assertEqual(build(whole_document(), strategy, size).chunks, build(whole_document(), strategy, size).chunks)

    @matrix(sizes=(2000,))
    def test_document_with_blocking_errors_gives_no_chunk(self, strategy, _):
        result = build(article(1, "Một.") + "\n" + article(3, "Ba."), strategy)
        self.assertEqual(result.chunks, [])
        self.assertTrue(result.warnings)

    @matrix()
    def test_footnote_marker_leaves_content(self, strategy, size):
        chunk = build(article(1, "Nội dung mẫu.[^1]"), strategy, size).chunks[0]
        self.assertNotIn("[^1]", chunk["content"])
        self.assertEqual(chunk["footnotes"], [{"marker": "[^1]", "text": "Chú thích mẫu."}])

    def test_footnote_without_text_is_reported(self):
        result = build(article(1, "Nội dung mẫu.[^9]"), "A")
        self.assertNotIn("footnotes", result.chunks[0])
        self.assertEqual([w["code"] for w in result.warnings], ["footnote_missing"])

    @matrix(sizes=(2000,))
    def test_inserted_clause_with_the_letter_dd_is_chunked(self, strategy, _):
        text = article(1, "1. Một.", "1a. Hai.", "1b. Ba.", "1c. Bốn.", "1d. Năm.", "1đ. Sáu.")
        self.assertIn("1đ. Sáu.", build(text, strategy).chunks[-1]["content"])

    @matrix()
    def test_effective_exception_in_the_meta_format_of_spec_001_forces_a_boundary(self, strategy, size):
        text = article(5, *(clause(i, 100) for i in range(1, 5)))
        meta = {"effective_exceptions": [{"locators": ["d5k3"], "valid_from": "2031-01-01"}]}
        self.assertEqual(locs(build(text, strategy, size, meta=meta).chunks), ["d5k1-k2", "d5k3", "d5k4"])


class SchemaTests(Matrix):
    def setUp(self):
        try:
            from jsonschema import Draft202012Validator
            from referencing import Registry, Resource
        except ImportError:
            self.skipTest("jsonschema chưa cài")
        folder = Path(__file__).resolve().parents[2] / "specs/001-data-contract/contracts"
        common, schema = (json.loads((folder / f"{n}.schema.json").read_text(encoding="utf-8")) for n in ("common", "chunk"))
        registry = Registry().with_resources([(s["$id"], Resource.from_contents(s)) for s in (common, schema)])
        self.validator = Draft202012Validator(schema, registry=registry)

    @matrix()
    def check(self, text, strategy, size):
        chunks = build(text, strategy, size).chunks
        self.assertTrue(chunks)
        self.assertEqual([f"{c['chunk_id']}: {e.message}" for c in chunks
                          for e in self.validator.iter_errors(c)][:3], [])

    def test_chunks_match_the_schema(self):
        rows = "\n".join(f"| {i} | Hàng mẫu số {i} |" for i in range(150))
        self.check(whole_document() + "\n| STT | Tên |\n|---|---|\n" + rows)

    def test_chunks_of_article_with_letter_and_long_points_match_the_schema(self):
        points = [point(x, 900) for x in "abcdđ"]
        text = article("12đ", "1. Gồm các trường hợp:", *points, clause(2, 3500))
        self.check(text)
        self.assertEqual({c["article"] for c in build(text, "C").chunks}, {"12dd"})

    def test_chunk_with_footnote_matches_the_schema(self):
        self.check(article(1, "Nội dung mẫu.[^1]"))


if __name__ == "__main__":
    unittest.main()
