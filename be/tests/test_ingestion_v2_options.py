"""T033: chunk thresholds from CHUNK_* variables (spec 002 FR-006, data-model §6). Texts are made up."""

import os
import unittest
from unittest import mock

from ingestion.v2_chunker import build_chunks
from ingestion.v2_split import Options
from intake.structure import parse_document
from tests.test_ingestion_v2 import DOC_ID, article, clause, fake_embed, locs, sen

_NAMES = ("CHUNK_MAX_CHARS", "CHUNK_MIN_CHARS", "CHUNK_SOLID_MAX_CHARS")


def limits(opts):
    return opts.max_chars, opts.floor, opts.solid_max


def cut(text, opts):
    return build_chunks(text, parse_document(text), doc_id=DOC_ID, opts=opts)


class FromEnvTests(unittest.TestCase):
    def test_defaults(self):
        self.assertEqual(Options.from_env({}), Options())
        self.assertEqual(limits(Options.from_env({})), (2000, 250, 3000))
        self.assertEqual(Options.from_env({}, strategy="B", embed=fake_embed).floor, 400)

    def test_empty_string_keeps_the_default(self):
        self.assertEqual(Options.from_env(dict.fromkeys(_NAMES, "")), Options())

    def test_max_chars_changes_the_split(self):
        text = article(1, clause(1, 700), clause(2, 700))
        self.assertEqual(locs(cut(text, Options.from_env({})).chunks), ["d1"])
        self.assertEqual(locs(cut(text, Options.from_env({"CHUNK_MAX_CHARS": "1000"})).chunks), ["d1k1", "d1k2"])

    def test_min_chars_changes_the_split(self):
        text = article(1, clause(1, 300), clause(2, 900), clause(3, 900))
        self.assertEqual(locs(cut(text, Options.from_env({})).chunks), ["d1k1", "d1k2", "d1k3"])
        opts = Options.from_env({"CHUNK_MIN_CHARS": "400"})
        self.assertEqual(locs(cut(text, opts).chunks), ["d1k1-k2", "d1k3"])

    def test_solid_max_changes_the_split(self):
        rule = "\n".join(["1. Tiền mẫu được tính như sau:", "Tiền = A x B", "Trong đó:",
                          "- A là " + sen(900), "- B là " + sen(900)])
        text = article(1, rule, clause(2, 900))
        env = {"CHUNK_MAX_CHARS": "1000"}
        kept = cut(text, Options.from_env(env))
        self.assertEqual(sum(rule in c["content"] for c in kept.chunks), 1)
        self.assertIn("solid_above_max", [w["code"] for w in kept.warnings])
        cut_up = cut(text, Options.from_env({**env, "CHUNK_SOLID_MAX_CHARS": "1000"}))
        self.assertFalse(any(rule in c["content"] for c in cut_up.chunks))

    def test_overrides_win_even_over_a_wrong_value(self):
        env = {"CHUNK_MAX_CHARS": "abc", "CHUNK_MIN_CHARS": "300", "CHUNK_SOLID_MAX_CHARS": "5000"}
        self.assertEqual(limits(Options.from_env(env, max_chars=1500)), (1500, 300, 5000))
        self.assertEqual(Options.from_env(env, max_chars=1500, min_chars=None).floor, 250)

    def test_wrong_values_name_the_variable_and_the_value(self):
        for name in _NAMES:
            for raw in ("abc", "1.5", " ", "0", "-5", "+500", "1_000"):
                with self.subTest(name=name, raw=raw):
                    with self.assertRaises(ValueError) as caught:
                        Options.from_env({name: raw})
                    self.assertIn(name, str(caught.exception))
                    self.assertIn(raw.strip(), str(caught.exception))
        for key, value in (("max_chars", None), ("min_chars", 0), ("solid_max", "3000")):
            with self.subTest(key=key), self.assertRaisesRegex(ValueError, "CHUNK_"):
                Options.from_env({}, **{key: value})

    def test_contradicting_limits_are_rejected(self):
        cases = (({"CHUNK_MAX_CHARS": "200"}, "CHUNK_MIN_CHARS=250"),
                 ({"CHUNK_MIN_CHARS": "2001"}, "CHUNK_MIN_CHARS=2001"),
                 ({"CHUNK_SOLID_MAX_CHARS": "1999"}, "CHUNK_SOLID_MAX_CHARS=1999"),
                 ({"CHUNK_MAX_CHARS": "3001"}, "CHUNK_SOLID_MAX_CHARS=3000"))
        for env, message in cases:
            with self.subTest(env=env), self.assertRaisesRegex(ValueError, message):
                Options.from_env(env)
        self.assertEqual(limits(Options.from_env(dict.fromkeys(_NAMES, "900"))), (900, 900, 900))
        self.assertEqual(Options.from_env({"CHUNK_MAX_CHARS": "4000"}, strategy="A").max_chars, 4000)

    def test_environment_is_read_at_call_time(self):
        with mock.patch.dict(os.environ, {"CHUNK_MAX_CHARS": "1200"}):
            self.assertEqual(Options.from_env().max_chars, 1200)
            os.environ["CHUNK_MAX_CHARS"] = "1300"
            self.assertEqual(Options.from_env().max_chars, 1300)
            self.assertEqual(Options.from_env({}).max_chars, 2000)
            self.assertEqual(Options().max_chars, 2000)


if __name__ == "__main__":
    unittest.main()
