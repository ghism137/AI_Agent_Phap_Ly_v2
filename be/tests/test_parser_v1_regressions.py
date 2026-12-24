"""Lỗi của bộ nhập liệu v1 làm ca kiểm mặc định cho bộ nhập liệu v2.

Ca kiểm nằm trong `regressions/parser_v1_cases.json` (nguồn: specs/002-ingestion-v2/notes/parser-v1-review.md).
Mỗi `target` gọi một hàm v2 ghi trong TARGETS. Hàm chưa có thì ca đó báo skip kèm tên task; khi T009/T010/T012 làm
xong, các ca tự chạy. Đổi tên hàm v2 thì sửa TARGETS, không sửa ca. Ca có `status = pending` cần fixture hoặc task
khác (ghi ở `pending_on`) và luôn skip cho tới khi có runner riêng.

Giao diện v2 mà các ca giả định (chốt khi làm T009/T010/T012):
- structure: `intake.structure.parse_text(text, genre="standard") -> list[Node]`; Node theo `$defs/node` của
  specs/002-ingestion-v2/contracts/structure.schema.json (dict hoặc đối tượng có cùng tên trường), có `children`.
- chunk: `ingestion.v2_chunker.chunk_text(text, *, doc_id, max_chars, min_chars, embed) -> list[dict]` với
  `chunk_id`, `content` (nguyên văn, không chèn tiêu đề), `article_title`; `embed(list[str]) -> list[list[float]]`.
- effective_date: `intake.dates.find_effective_date(text) -> str | None` (YYYY-MM-DD).
- clean: `intake.textdoc.normalize_text(text) -> str`.
"""

from __future__ import annotations

import hashlib
import importlib
import json
import unittest
from pathlib import Path
from typing import Any

CASES = json.loads((Path(__file__).parent / "regressions" / "parser_v1_cases.json").read_text(encoding="utf-8"))["cases"]

TARGETS = {
    "structure": ("intake.structure", "parse_text", "T010"),
    "chunk": ("ingestion.v2_chunker", "chunk_text", "T012/T033"),
    "effective_date": ("intake.dates", "find_effective_date", "B1/B3 trích ngày hiệu lực"),
    "clean": ("intake.textdoc", "normalize_text", "T009"),
}
MAX_CHARS, MIN_CHARS = 2000, 200
DOC_ID = "145_2020_ND-CP"


def _load(target: str):
    module, func, task = TARGETS[target]
    try:
        return getattr(importlib.import_module(module), func)
    except (ImportError, AttributeError):
        raise unittest.SkipTest(f"chưa có {module}.{func} ({task})")


def _text(value: Any) -> str:
    if isinstance(value, str):
        return value
    return "".join(part * times for part, times in value["repeat"])


def _get(node: Any, field: str) -> Any:
    return node.get(field) if isinstance(node, dict) else getattr(node, field, None)


def _flatten(nodes: list[Any]) -> list[Any]:
    out: list[Any] = []
    for node in nodes:
        out.append(node)
        out.extend(_flatten(_get(node, "children") or []))
    return out


def _fake_embed(texts: list[str]) -> list[list[float]]:
    """Vector cố định theo nội dung: kiểm thuật toán gom, không cần model thật."""
    return [[b / 255 for b in hashlib.sha256(t.encode("utf-8")).digest()[:8]] for t in texts]


def _cases(target: str) -> list[dict]:
    return [c for c in CASES if c["target"] == target and c.get("status") != "pending"]


class CaseFileTests(unittest.TestCase):
    """Chạy ngay (không cần v2): file ca kiểm đúng dạng."""

    def test_cases_are_well_formed(self):
        ids = [c["id"] for c in CASES]
        self.assertEqual(len(ids), len(set(ids)), "id trùng")
        for case in CASES:
            with self.subTest(case=case["id"]):
                self.assertTrue(case.get("v1_bug"))
                self.assertIn("expect", case)
                if case.get("status") == "pending":
                    self.assertTrue(case.get("pending_on"))
                else:
                    self.assertIn(case["target"], TARGETS)
                    self.assertIn("input", case)


class StructureRegressionTests(unittest.TestCase):
    def test_structure_cases(self):
        parse = _load("structure")
        for case in _cases("structure"):
            with self.subTest(case=case["id"]):
                text = _text(case["input"])
                nodes = _flatten(parse(text, genre=case.get("genre", "standard")))
                body = [n for n in nodes if _get(n, "locator") != "mo-dau"]
                by_loc = {_get(n, "locator"): n for n in body}
                locators = [_get(n, "locator") for n in body]
                exp = case["expect"]
                self.assertEqual(len(locators), len(set(locators)), f"locator trùng: {locators}")
                self.assertEqual(locators, exp["locators"])
                for field, key in (("titles", "title"), ("labels", "label"), ("chapter", "chapter"),
                                   ("chapter_title", "chapter_title"), ("section", "section")):
                    for loc, want in exp.get(field, {}).items():
                        self.assertEqual(_get(by_loc[loc], key), want, f"{loc}.{key}")
                for loc, sub in exp.get("content_contains", {}).items():
                    n = by_loc[loc]
                    self.assertIn(sub, text[_get(n, "char_start"):_get(n, "char_end")], loc)
                for loc, sub in exp.get("content_excludes", {}).items():
                    n = by_loc[loc]
                    self.assertNotIn(sub, text[_get(n, "char_start"):_get(n, "char_end")], loc)


class ChunkRegressionTests(unittest.TestCase):
    def test_chunk_cases(self):
        chunk_text = _load("chunk")
        for case in _cases("chunk"):
            with self.subTest(case=case["id"]):
                text = _text(case["input"])
                chunks = chunk_text(text, doc_id=DOC_ID, max_chars=MAX_CHARS, min_chars=MIN_CHARS, embed=_fake_embed)
                contents = [c["content"] for c in chunks]
                exp = case["expect"]
                self.assertTrue(contents, "không có chunk")
                if "chunk_ids" in exp:
                    self.assertEqual([c["chunk_id"] for c in chunks], exp["chunk_ids"])
                for content in contents:
                    if "max_chars" in exp:
                        self.assertLessEqual(len(content), exp["max_chars"])
                    if "min_chars" in exp:
                        self.assertGreaterEqual(len(content.strip()), exp["min_chars"], content[:60])
                    self.assertIn(content.strip(), text, "content phải là nguyên văn (spec 002 FR-005)")
                if "article_title" in exp:
                    for chunk in chunks:
                        self.assertEqual(chunk.get("article_title"), exp["article_title"], chunk["chunk_id"])
                for marker in exp.get("units_intact", []):
                    units = [u for u in text.split("\n") if u.startswith(marker)]
                    for unit in units:
                        self.assertTrue(any(unit in c for c in contents), f"bị cắt ngang: {unit[:40]}")


class EffectiveDateRegressionTests(unittest.TestCase):
    def test_effective_date_cases(self):
        find = _load("effective_date")
        for case in _cases("effective_date"):
            with self.subTest(case=case["id"]):
                self.assertEqual(find(_text(case["input"])), case["expect"]["equals"])


class CleanRegressionTests(unittest.TestCase):
    def test_clean_cases(self):
        normalize = _load("clean")
        for case in _cases("clean"):
            with self.subTest(case=case["id"]):
                self.assertEqual(normalize(_text(case["input"])), case["expect"]["equals"])


if __name__ == "__main__":
    unittest.main()
