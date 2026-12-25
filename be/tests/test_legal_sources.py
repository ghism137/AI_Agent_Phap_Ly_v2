import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from intake import resolve_links
from intake.legal_sources import SOURCE_SITES, is_official, source_tier

SCHEMA = Path(__file__).resolve().parents[2] / "specs/001-data-contract/contracts/document-meta.schema.json"
REDIRECT = "https://vertexaisearch.cloud.google.com/grounding-api-redirect/abc"


class OfficialSourceTests(unittest.TestCase):
    def test_accepts_official_hosts_over_https(self):
        for url in ("https://vbpl.vn/x", "https://hue.gov.vn/a", "https://VBPL.vn/x", "https://www.quochoi.vn/a",
                    "https://tapchitoaan.vn/a", "https://kiemsatcaobang.vn/a"):
            with self.subTest(url):
                self.assertTrue(is_official(url))

    def test_refuses_everything_else(self):
        for url in ("http://thuvienphapluat.vn/x", "https://thuvienphapluat.vn/x", "http://vbpl.vn/x",
                    "https://vbpl.vn.evil.com/x", "https://evil.com/vbpl.vn", "https://fakevbpl.vn/x",
                    "https://vbpl.vn@evil.com/x", "https://evil.com\\.vbpl.vn/x", "https://[vbpl.vn/x", REDIRECT, "", None):
            with self.subTest(url):
                self.assertFalse(is_official(url))

    def test_tiers(self):
        self.assertEqual(source_tier("vbpl"), 1)
        self.assertEqual(source_tier("gov_khac", "luat"), 2)
        self.assertEqual((source_tier("toaan", "giai_dap"), source_tier("toaan", "an_le")), (1, 2))
        self.assertIsNone(source_tier("thuvienphapluat"))

    def test_schema_names_the_same_source_codes_and_tiers(self):
        schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
        self.assertEqual(set(schema["properties"]["source_site"]["enum"]), set(SOURCE_SITES))
        stated = {}
        for rule in schema["allOf"]:
            codes = rule["if"].get("properties", {}).get("source_site", {}).get("enum", [])
            for code in codes:
                stated[code] = rule["then"]["properties"]["source_tier"]["const"]
        self.assertEqual(stated, {c: source_tier(c) for c in SOURCE_SITES if c != "toaan"})


class ResolveLinksTests(unittest.TestCase):
    def test_only_unresolved_google_links_are_waiting(self):
        done = dict(url=REDIRECT, url_that="https://vbpl.vn/x")
        waiting, plain = dict(url=REDIRECT), dict(url="https://vbpl.vn/y")
        self.assertEqual(resolve_links.redirects([dict(nguon=[done, waiting, plain]), dict(vbhn=[waiting])]), [waiting] * 2)

    def test_file_keeps_the_original_link_and_reports_expired_ones(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "a.json"
            path.write_text(json.dumps([dict(id="LD-01", nguon=[dict(url=REDIRECT), dict(url=REDIRECT + "d")])]), encoding="utf-8")
            with patch.object(resolve_links, "real_url", lambda u: "https://vbpl.vn/x" if u == REDIRECT else ""):
                self.assertEqual(resolve_links.main([str(path)]), 1)
            sources = json.loads(path.read_text(encoding="utf-8"))[0]["nguon"]
        self.assertEqual(sources, [dict(url=REDIRECT, url_that="https://vbpl.vn/x"), dict(url=REDIRECT + "d")])


if __name__ == "__main__":
    unittest.main()
