import csv
import io
import tempfile
import unittest
import zipfile
from pathlib import Path

from intake.file_kind import GROUPS, SCAN_PIXELS, check_inbox, file_kind, match_id, page_kind

VIETNAMESE = "Tòa án nhân dân tối cao hướng dẫn áp dụng thống nhất pháp luật trong xét xử. " * 4
LEGACY_FONT = "Céng hßa x· héi chñ nghÜa ViÖt Nam §éc lËp Tù do H¹nh phóc " * 4


class PageKindTests(unittest.TestCase):
    def test_page_kinds(self):
        self.assertEqual(page_kind(VIETNAMESE, 0), "chu")
        self.assertEqual(page_kind(VIETNAMESE, 40_000), "chu")  # small stamp or logo
        self.assertEqual(page_kind(VIETNAMESE, SCAN_PIXELS), "anh_co_chu")
        self.assertEqual(page_kind("", SCAN_PIXELS), "anh")
        self.assertEqual(page_kind(LEGACY_FONT, 0), "vo")
        self.assertEqual(page_kind("Nơi nhận", 0), "trong")

    def test_file_kinds(self):
        self.assertEqual(file_kind(["chu", "chu", "trong"])[0], "chu")
        self.assertEqual(file_kind(["anh", "anh"])[:2], ("scan", [1, 2]))
        self.assertEqual(file_kind(["anh_co_chu", "anh"])[0], "scan_co_chu")
        self.assertEqual(file_kind(["chu", "anh", "chu"])[:2], ("lan_lon", [2]))
        self.assertEqual(file_kind(["vo", "vo"])[0], "loi_font")
        self.assertEqual(file_kind(["trong"])[0], "hong")

    def test_match_id(self):
        ids = {"AL-20-2018", "LD-21", "LD-21b", "BA-LD4-01", "GD-01-2016"}
        for name, expected in {
            "AL-20-2018.pdf": "AL-20-2018", "AL-20-2018 trang nguon.html": "AL-20-2018", "LD-21b.docx": "LD-21b",
            "LD-21_pl01.docx": "LD-21", "BA-LD4-01.pdf": "BA-LD4-01", "GD-01-2017.pdf": "", "20.2018.AL.pdf": "",
        }.items():
            self.assertEqual(match_id(name, ids), expected, name)


class InboxTests(unittest.TestCase):
    def test_report_flags_and_keeps_model_columns(self):
        from pypdf import PdfWriter

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name in GROUPS.values():
                (root / name).write_text("id\nGD-01-2016\n", encoding="utf-8-sig")
            folder = root / "nhap" / "giai_dap"
            folder.mkdir(parents=True)
            writer, blank = PdfWriter(), io.BytesIO()
            writer.add_blank_page(200, 200)
            writer.write(blank)
            (folder / "GD-01-2016.pdf").write_bytes(blank.getvalue())
            (folder / "GD-01-2016.html").write_text("x", encoding="utf-8")
            (folder / "tai-ve.pdf").write_bytes(b"<html>404</html>")
            with zipfile.ZipFile(folder / "GD-01-2016_2.docx", "w") as archive:
                archive.writestr("word/document.xml", f"<w:t>{VIETNAMESE}</w:t>")
            rows = {row["file"]: row for row in check_inbox(root / "nhap", root, {})}
            self.assertEqual({name: row["ket_qua"] for name, row in rows.items()},
                             {"GD-01-2016.pdf": "hong", "tai-ve.pdf": "hong", "GD-01-2016_2.docx": "chu"})
            self.assertIn("tên file chưa bắt đầu bằng mã", rows["tai-ve.pdf"]["ly_do"])
            sha = rows["GD-01-2016_2.docx"]["sha256"]
            (folder / "GD-01-2016.html").unlink()  # the saved source page is optional (spec 001 FR-013)
            again = check_inbox(root / "nhap", root, {sha: {"model_ket_qua": "chu", "model_ly_do": "ok"}})
            self.assertEqual([r["model_ket_qua"] for r in again if r["sha256"] == sha], ["chu"])
            self.assertEqual({r["file"]: r["ly_do"] for r in again}, {n: r["ly_do"] for n, r in rows.items()})

    def test_files_in_domain_subfolders_are_found(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for catalog in GROUPS.values():
                (root / catalog).write_text("id\nLD-02\n", encoding="utf-8")
            folder = root / "nhap" / "quy_pham" / "LD"
            folder.mkdir(parents=True)
            (folder / "LD-02.pdf").write_bytes(b"<html>404</html>")
            self.assertEqual([row["id"] for row in check_inbox(root / "nhap", root, {})], ["LD-02"])


if __name__ == "__main__":
    unittest.main()
