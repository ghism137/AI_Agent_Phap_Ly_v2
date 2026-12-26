import io
import tempfile
import unittest
import unicodedata
import zipfile
from pathlib import Path

from intake.docx_text import read_docx
from intake.textdoc import TextDoc, normalize_text
from tests import fixtures_docx as fx


def read(body: str, **parts) -> TextDoc:
    return read_docx(fx.make_docx(body, **parts))


class NormalizeTests(unittest.TestCase):
    def test_marks_spaces_and_blank_lines(self):
        raw = "\ufeffĐiều\xa01. A \r\n\u200b\r\n\r\n\r\nB\x1cC\x85D\u2029E"
        self.assertEqual(normalize_text(raw), "Điều 1. A\n\nB\nC\nD\nE")

    def test_nfc_across_zero_width_and_idempotent(self):
        decomposed = unicodedata.normalize("NFD", "Điều khoản mẫu")
        once = normalize_text(decomposed[:3] + "\u200d" + decomposed[3:])
        self.assertEqual(once, "Điều khoản mẫu")
        self.assertEqual(normalize_text(once), once)


class DocxTests(unittest.TestCase):
    def test_order_table_and_word_footnotes(self):
        doc = read_docx(fx.sample_docx())
        self.assertEqual(
            doc.text,
            "QUY ĐỊNH MẪU\nĐiều 1. Phạm vi mẫu[^1]\n1. Nội dung thử nghiệm[^2] do nhóm tự đặt.\n\n"
            "| STT | Tên mục |\n| --- | --- |\n| 1 | Mục thử A |\n\nĐiều 2. Hiệu lực thi hành",
        )
        self.assertEqual(
            doc.footnotes,
            [{"marker": "[^1]", "text": "Chú thích mẫu thứ nhất."}, {"marker": "[^2]", "text": "Chú thích mẫu thứ hai."}],
        )
        self.assertEqual((doc.warnings, doc.removed_lines), ([], []))

    def test_reads_from_path_and_rejects_non_docx(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "a.docx"
            path.write_bytes(fx.sample_docx())
            self.assertIn("Điều 1.", read_docx(path).text)
        with self.assertRaises(ValueError):
            read_docx(b"not a zip")

    def test_typed_footnotes(self):
        doc = read_docx(fx.text_footnote_docx())
        self.assertEqual(doc.text, "Điều 1. Phạm vi mẫu[^1]\n1. Nội dung thử nghiệm[^2].\nNgười ký mẫu")
        self.assertEqual(
            doc.footnotes,
            [
                {"marker": "[^1]", "text": "Ghi chú mẫu thứ nhất.\nĐoạn nối của ghi chú thứ nhất."},
                {"marker": "[^2]", "text": "Ghi chú mẫu thứ hai."},
            ],
        )

    def test_numbered_paragraphs_are_not_footnotes(self):
        body = fx.paragraph("Nhận định mẫu:") + fx.paragraph("[1] Ý thứ nhất.") + fx.paragraph("[2] Ý thứ hai.")
        doc = read(body)
        self.assertEqual(doc.footnotes, [])
        self.assertIn("[2] Ý thứ hai.", doc.text)

    def test_merged_cells_and_pipe(self):
        body = fx.table([[fx.cell("A|B", span=2), "C"], [fx.cell("D", vmerge="restart"), "E", "F"],
                         [fx.cell(vmerge="continue"), "G", "H"]])
        self.assertEqual(
            read(body).text,
            "| A\\|B |  | C |\n| --- | --- | --- |\n| D | E | F |\n|  | G | H |",
        )

    def test_tracked_changes_breaks_and_text_box(self):
        body = (
            "<w:p><w:r><w:t>Giữ</w:t></w:r><w:del><w:r><w:delText>bỏ</w:delText></w:r></w:del>"
            "<w:ins><w:r><w:t> thêm</w:t></w:r></w:ins><w:r><w:br/><w:t>dòng hai</w:t></w:r></w:p>"
            "<w:sdt><w:sdtContent>" + fx.paragraph("Trong khung") + "</w:sdtContent></w:sdt>"
        )
        self.assertEqual(read(body).text, "Giữ thêm\ndòng hai\nTrong khung")


_MATH = "http://schemas.openxmlformats.org/officeDocument/2006/math"
_DRAWINGML = "http://schemas.openxmlformats.org/drawingml/2006/main"


def omath(inner: str, para: bool = False) -> str:
    ns = f'xmlns:m="{_MATH}"'
    return f"<m:oMathPara {ns}><m:oMath>{inner}</m:oMath></m:oMathPara>" if para else f"<m:oMath {ns}>{inner}</m:oMath>"


def mrun(text: str) -> str:
    return f"<m:r><m:rPr/><m:t>{text}</m:t></m:r>"


class UnreadContentTests(unittest.TestCase):
    def read(self, *parts: str):
        return read_docx(fx.make_docx("".join(parts)))

    def test_flat_formula_is_read(self):
        doc = self.read(fx.paragraph("Công thức mẫu: ", omath(mrun("T = A × ") + mrun("150%"))),
                        fx.paragraph(omath(mrun("B = C"), para=True)), omath(mrun("D = E"), para=True))
        self.assertEqual(doc.text, "Công thức mẫu: T = A × 150%\nB = C\nD = E")
        self.assertEqual(doc.warnings, [])

    def test_structured_formula_is_not_guessed(self):
        fraction = f"<m:f><m:num>{mrun('A')}</m:num><m:den>{mrun('B')}</m:den></m:f>"
        power = f"<m:sSup><m:e>{mrun('x')}</m:e><m:sup>{mrun('2')}</m:sup></m:sSup>"
        doc = self.read(fx.paragraph("Tỷ lệ: ", omath(mrun("T = ") + fraction)), fx.paragraph(omath(power)))
        self.assertEqual(doc.warnings, ["formula_not_read:2"])
        self.assertEqual(doc.text, "Tỷ lệ:")

    def test_objects_are_counted_and_images_placed(self):
        picture = f'<w:r><w:drawing><a:blip xmlns:a="{_DRAWINGML}"/></w:drawing></w:r>'
        vml = '<w:r><w:pict><v:shape xmlns:v="urn:schemas-microsoft-com:vml"><v:imagedata/></v:shape></w:pict></w:r>'
        embedded = '<w:r><w:object><v:shape xmlns:v="urn:schemas-microsoft-com:vml"><v:imagedata/></v:shape></w:object></w:r>'
        doc = self.read(fx.paragraph("Mẫu", picture, vml), fx.table([["Ô", fx.cell(fx.paragraph(embedded))]]))
        self.assertEqual(doc.warnings, ["object_not_read:1"])
        self.assertEqual([doc.text[: at + 1] for at in doc.images], ["Mẫu", "Mẫu"])

    def test_pictures_do_not_change_the_text(self):
        picture = f'<w:r><w:drawing><a:blip xmlns:a="{_DRAWINGML}"/></w:drawing></w:r>'

        def parts(p):
            cell = fx.cell(fx.paragraph("Ô"), fx.paragraph(p))
            return [fx.paragraph(p), fx.paragraph(), fx.paragraph("Một "), fx.paragraph(p), fx.paragraph(), fx.paragraph("Hai", p, " ba"),
                    fx.table([[cell, "Cuối"]])]

        plain, doc = self.read(*parts("")), self.read(*parts(picture))
        self.assertEqual((doc.text, doc.warnings, plain.images), (plain.text, plain.warnings, []))
        self.assertEqual([doc.text[: at + 1].split()[-1] for at in doc.images[1:]], ["Một", "Hai", "Ô"])
        self.assertEqual(doc.images[0], 0)  # nothing stands before it

    def test_picture_in_a_word_footnote_is_at_its_mark(self):
        picture = f'<w:r><w:drawing><a:blip xmlns:a="{_DRAWINGML}"/></w:drawing></w:r>'
        body = fx.paragraph("Một", fx.footnote_ref(2), ".") + fx.paragraph("Hai", fx.footnote_ref(3), ".")
        doc = read_docx(fx.make_docx(body, footnotes={2: "Chú thích một.", 3: "Chú thích hai."}))
        self.assertEqual(doc.images, [])
        source = io.BytesIO(fx.make_docx(body, footnotes={2: "Chú thích một.", 3: "THAY"}))
        changed = io.BytesIO()
        with zipfile.ZipFile(source) as old, zipfile.ZipFile(changed, "w") as new:
            for name in old.namelist():
                data = old.read(name).decode("utf-8")
                new.writestr(name, data.replace("THAY", f"Chú thích</w:t></w:r>{picture}<w:r><w:t>") if "footnotes" in name else data)
        doc = read_docx(changed.getvalue())
        self.assertEqual([doc.text[at:at + 4] for at in doc.images], ["[^2]"])

    def test_picture_with_typed_footnotes(self):
        picture = f'<w:r><w:drawing><a:blip xmlns:a="{_DRAWINGML}"/></w:drawing></w:r>'
        doc = self.read(fx.paragraph("Một[1] rồi[2] hết", picture, "."), fx.paragraph("[1] Chú thích", picture),
                        fx.paragraph("[2] Chú thích", picture))
        self.assertEqual(doc.text, "Một[^1] rồi[^2] hết.")
        self.assertEqual([doc.text[at:] for at in doc.images], ["[^1] rồi[^2] hết.", "[^2] hết.", "t."])

    def test_picture_alone_in_a_deleted_paragraph(self):
        """The paragraph has no text, so it takes no number: the places after it must not shift."""
        picture = f'<w:r><w:drawing><a:blip xmlns:a="{_DRAWINGML}"/></w:drawing></w:r>'
        numbered = '<w:numPr><w:ilvl w:val="0"/><w:numId w:val="1"/></w:numPr>'
        body = f'<w:p><w:pPr>{numbered}<w:rPr><w:del w:id="1" w:author="x"/></w:rPr></w:pPr>{picture}</w:p>'
        body += fx.paragraph("Một", num=(1, 0)) + fx.paragraph("Hai", picture, num=(1, 0))
        doc = read(body, numbering=fx.numbering_xml({1: [(0, 1, "decimal", "%1.")]}, {1: (1, {})}))
        self.assertEqual(doc.text.split(), ["1.", "Một", "2.", "Hai"])
        self.assertEqual([doc.text[: at + 1].split()[-1] for at in doc.images], ["1", "Hai"])

    def test_lines_and_text_boxes_without_images_are_silent(self):
        line = '<w:r><w:pict><v:line xmlns:v="urn:schemas-microsoft-com:vml"/></w:pict></w:r>'
        box = f"<w:r><w:drawing><w:txbxContent>{fx.paragraph('Chữ trong hộp')}</w:txbxContent></w:drawing></w:r>"
        doc = self.read(fx.paragraph("Mẫu", line, box))
        self.assertEqual(doc.warnings, [])
        self.assertIn("Chữ trong hộp", doc.text)


class NumberingTests(unittest.TestCase):
    NUMBERING = fx.numbering_xml(
        {
            0: [(0, 1, "decimal", "Điều %1."), (1, 1, "decimal", "%2."), (2, 1, "lowerLetter", "%3)")],
            1: [(0, 1, "upperRoman", "%1.")],
        },
        {1: (0, {}), 2: (0, {0: 5}), 3: (1, {})},
    )

    def text(self, *items: tuple[str, int, int], **parts) -> str:
        body = "".join(fx.paragraph(t, num=(num_id, ilvl)) for t, num_id, ilvl in items)
        return read(body, numbering=self.NUMBERING, **parts).text

    def test_levels_restart_and_override(self):
        got = self.text(("A", 1, 0), ("b", 1, 1), ("c", 1, 2), ("d", 1, 2), ("e", 1, 1), ("f", 1, 2), ("G", 1, 0),
                        ("h", 1, 1), ("I", 2, 0), ("K", 2, 0), ("x", 3, 0), ("y", 3, 0))
        self.assertEqual(
            got.split("\n"),
            ["Điều 1. A", "1. b", "a) c", "b) d", "2. e", "a) f", "Điều 2. G", "1. h", "Điều 5. I", "Điều 6. K",
             "I. x", "II. y"],
        )

    def test_numbering_from_paragraph_style(self):
        styles = (
            '<w:style w:styleId="Base"><w:pPr><w:numPr><w:numId w:val="1"/></w:numPr></w:pPr></w:style>'
            '<w:style w:styleId="Head"><w:basedOn w:val="Base"/></w:style>'
        )
        body = fx.paragraph("Một", style="Head") + fx.paragraph("Hai", style="Head") + fx.paragraph("Không", num=(0, 0))
        got = read(body, numbering=self.NUMBERING, styles=styles).text
        self.assertEqual(got, "Điều 1. Một\nĐiều 2. Hai\nKhông")

    def test_bullet_and_unsupported_format(self):
        numbering = fx.numbering_xml(
            {0: [(0, 1, "bullet", "\uf0b7")], 1: [(0, 1, "ordinalText", "%1")]}, {1: (0, {}), 2: (1, {})}
        )
        doc = read(fx.paragraph("ý", num=(1, 0)) + fx.paragraph("mục", num=(2, 0)), numbering=numbering)
        self.assertEqual(doc.text, "- ý\nmục")
        self.assertEqual(doc.warnings, ["unsupported_numbering:ordinalText"])


if __name__ == "__main__":
    unittest.main()
