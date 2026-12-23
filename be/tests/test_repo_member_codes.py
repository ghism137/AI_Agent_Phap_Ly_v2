"""FR-019 (spec 001): file commit vào repo chỉ dùng mã thành viên (m1, m2), không tên thật. Repo public.

Chỉ quét dữ liệu mẫu trong repo. Dữ liệu thật ở `Data/` nằm ngoài repo, được ghi tên hoặc mã.
"""

from __future__ import annotations

import csv
import io
import json
import re
import unittest
from collections.abc import Iterator
from pathlib import Path
from typing import Any

REPO = Path(__file__).resolve().parents[2]
ROOTS = (REPO / "specs", REPO / "be" / "tests")
MEMBER_KEYS = {"crawler", "verified_by", "assignee"}
CODE = re.compile(r"m[0-9]+")


def walk(node: Any) -> Iterator[tuple[str, str]]:
    """Mọi cặp (khóa, chuỗi) của khóa ghi người, ở mọi độ sâu. Định nghĩa trong schema là dict nên không bị tính."""
    if isinstance(node, dict):
        for key, value in node.items():
            if key in MEMBER_KEYS and isinstance(value, str):
                yield key, value
            else:
                yield from walk(value)
    elif isinstance(node, list):
        for value in node:
            yield from walk(value)


def member_values(suffix: str, text: str) -> list[tuple[str, str]]:
    if suffix == ".csv":
        nodes: Any = list(csv.DictReader(io.StringIO(text, newline="")))
    elif suffix == ".jsonl":
        nodes = [json.loads(line) for line in text.splitlines() if line.strip()]
    else:
        nodes = json.loads(text)
    return list(walk(nodes))


def bad_values(suffix: str, text: str) -> list[tuple[str, str]]:
    """Ô trống là chưa giao người, được phép."""
    return [(k, v) for k, v in member_values(suffix, text) if v and not CODE.fullmatch(v)]


class RepoMemberCodesTest(unittest.TestCase):
    def test_committed_files_use_codes(self) -> None:
        files = [p for root in ROOTS for p in root.rglob("*") if p.suffix in {".json", ".jsonl", ".csv"}]
        self.assertTrue(files, "không thấy file nào để quét: sai đường dẫn?")
        for path in files:
            with self.subTest(path=path.relative_to(REPO).as_posix()):
                bad = bad_values(path.suffix, path.read_text(encoding="utf-8-sig"))
                self.assertEqual([k for k, _ in bad], [], "có giá trị không phải mã m1, m2 (không in ra vì có thể là tên thật)")

    def test_detects_names_in_each_format(self) -> None:
        for suffix, text in [
            (".json", '{"a": [{"crawler": "Nguyễn Văn A"}]}'),
            (".jsonl", '{"verified_by": "m1"}\n{"verified_by": "0900000000"}\n'),
            (".csv", "id,assignee\r\nLD-01,m1\r\nLD-02,Nguyễn Văn A\r\n"),
        ]:
            with self.subTest(suffix=suffix):
                self.assertEqual(len(bad_values(suffix, text)), 1)

    def test_accepts_codes_blank_and_schema_definitions(self) -> None:
        self.assertEqual(bad_values(".csv", "id,assignee\nLD-01,m12\nLD-02,\n"), [])
        self.assertEqual(bad_values(".json", '{"properties": {"crawler": {"$ref": "x"}}, "required": ["crawler"]}'), [])
        self.assertEqual(len(bad_values(".json", '{"crawler": "m1\\n"}')), 1)


if __name__ == "__main__":
    unittest.main()
