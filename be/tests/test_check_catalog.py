import unittest

from intake.check_catalog import check_rows, compare, same_title

GOV = "https://congbao.chinhphu.vn/van-ban/"


def row(**kw):
    base = dict(id="LD-01", viec_can_lam="Tải", title="Nghị định 10/2025/NĐ-CP về tiền lương làm thêm giờ",
                official_number="10/2025/NĐ-CP", doc_id="10_2025_ND-CP", domain="lao_dong", groups="LD2", role="Hướng dẫn",
                priority="P1", verify="", status="con_hieu_luc", download_status="da_tim_link",
                source_url=GOV + "nghi-dinh-so-10-2025-nd-cp-1.htm", source_site="congbao.chinhphu.vn", assignee="", notes="")
    return base | kw


def lookup(**kw):
    base = dict(id="LD-01", so_hieu="10/2025/NĐ-CP", tim_thay=True, so_hieu_nguon="10/2025/NĐ-CP",
                ten="Quy định về tiền lương làm thêm giờ", ngay_ky="2025-01-10",
                nguon=[dict(url=GOV + "x.htm", mien="congbao.chinhphu.vn", tieu_de="", chinh_thong=True)])
    return base | kw


def vbhn(number, day, url=GOV + "v.htm", **kw):
    hit = dict(so_hieu=number, ngay_ky=day, url=url, mien="", chinh_thong=True)
    return dict(id="LD-01", vbhn=[hit], moi_nhat=number, con_sua_doi_chua_gop="khong") | kw


def found(results):
    return {(r["cot"], r["nhan"]) for r in results}


class Layer1Tests(unittest.TestCase):
    def test_clean_row_has_no_finding(self):
        self.assertEqual(check_rows([row()]), [])

    def test_seeded_errors_are_reported(self):
        cases = {
            "bad form": (dict(official_number="10/0225/NĐ-CPP"), ("official_number", "lech")),
            "term": (dict(official_number="10/2025/QH13"), ("official_number", "lech")),
            "empty number": (dict(official_number=""), ("official_number", "thieu")),
            "wants consolidated": (dict(title="NĐ 10/2025/NĐ-CP (VBHN mới nhất)"), ("title", "lech")),
            "two documents": (dict(title="Luật A 10/2025/NĐ-CP (VBHN) và NĐ 11/2025/NĐ-CP"), ("title", "lech")),
            "link of another number": (dict(source_url=GOV + "van-ban-hop-nhat-so-122-vbhn-vpqh-4.htm"), ("source_url", "lech")),
            "link prefix": (dict(source_url=GOV + "nghi-dinh-so-110-2025-nd-cp-4.htm"), ("source_url", "lech")),
            "private site": (dict(source_url="https://luat.example.vn/a", source_site="luat.example.vn"), ("source_url", "lech")),
            "role": (dict(role="lien_quan"), ("role", "lech")),
            "role vs status": (dict(status="het_hieu_luc_toan_bo"), ("role", "lech")),
            "domain": (dict(domain="dat_dai"), ("domain", "lech")),
            "no link": (dict(source_url="", source_site=""), ("download_status", "lech")),
        }
        for name, (change, expected) in cases.items():
            with self.subTest(name):
                self.assertIn(expected, found(check_rows([row(**change)])))

    def test_undetermined_status_is_unverified_not_wrong(self):
        self.assertEqual(found(check_rows([row(status="chua_xac_dinh")])), {("status", "chua_xac_minh")})

    def test_duplicate_number(self):
        self.assertIn(("official_number", "lech"), found(check_rows([row(), row(id="LD-02")])))

    def test_downloaded_row_needs_a_file(self):
        done = row(download_status="da_tai")
        self.assertEqual(check_rows([done], ["10-2025-ND-CP.pdf"]), [])
        self.assertEqual(check_rows([done], ["LD-01.docx"]), [])
        self.assertIn(("download_status", "chua_xac_minh"), found(check_rows([done], ["LD-011.docx"])))

    def test_number_forms_met_in_the_catalog(self):
        for number in ("7/VBHN-BNV", "05/2024/TT-BGTVT", "12/2023/TT-BTTTT", "03/VBHN-BNNPTNT"):
            with self.subTest(number):
                title = f"Văn bản {number} (01/02/2024)"
                results = check_rows([row(official_number=number, title=title, source_url=GOV + "a.htm")])
                self.assertNotIn(("official_number", "lech"), found(results))


class Layer2Tests(unittest.TestCase):
    def test_agreement_with_official_source(self):
        self.assertEqual(found(compare([row()], [lookup(), lookup()])), {("official_number", "dung"), ("title", "dung")})

    def test_private_source_is_never_dung(self):
        private = [dict(url="https://luat.example.vn/a", mien="luat.example.vn", chinh_thong=True)]
        self.assertEqual(found(compare([row()], [lookup(nguon=private)] * 2)), {("official_number", "chua_xac_minh")})

    def test_important_row_needs_an_official_source_in_each_lookup(self):
        private = lookup(nguon=[dict(url="https://luat.example.vn/a", mien="luat.example.vn", chinh_thong=True)])
        self.assertEqual(found(compare([row()], [lookup(), private])),
                         {("official_number", "chua_xac_minh"), ("title", "chua_xac_minh")})
        self.assertIn(("official_number", "dung"), found(compare([row(priority="P2")], [lookup(), private])))

    def test_redirect_link_counts_only_after_it_is_resolved(self):
        link = dict(url="https://vertexaisearch.cloud.google.com/grounding-api-redirect/abc", mien="vbpl.vn", chinh_thong=True)
        results = compare([row()], [lookup(nguon=[link])] * 2)
        self.assertEqual(found(results), {("official_number", "chua_xac_minh")})
        self.assertIn("chuyển hướng", results[0]["ly_do"])
        resolved = lookup(nguon=[link | dict(url_that="https://vbpl.vn/x")])
        self.assertIn(("official_number", "dung"), found(compare([row()], [resolved] * 2)))
        elsewhere = lookup(nguon=[link | dict(url_that="https://luat.example.vn/a")])
        self.assertEqual(found(compare([row()], [elsewhere] * 2)), {("official_number", "chua_xac_minh")})

    def test_one_lookup_is_enough_only_for_low_priority(self):
        self.assertIn(("official_number", "chua_xac_minh"), found(compare([row()], [lookup()])))
        self.assertIn(("official_number", "dung"), found(compare([row(priority="P2")], [lookup()])))

    def test_no_lookup_is_unverified(self):
        self.assertEqual(found(compare([row()], [])), {("official_number", "chua_xac_minh")})

    def test_disagreement_is_reported(self):
        for change in (dict(so_hieu_nguon="10/2025/NĐ-HĐBT"), dict(ngay_ky="2025-02-10"), dict(tim_thay=False)):
            with self.subTest(change):
                self.assertIn(("official_number", "lech"), found(compare([row()], [lookup(), lookup(**change)])))
        other = lookup(ten="Danh mục thuốc hóa dược thuộc phạm vi bảo hiểm")
        self.assertIn(("title", "lech"), found(compare([row()], [other])))

    def test_titles(self):
        self.assertTrue(same_title("NĐ 1/2025/NĐ-CP đầu tư từ quỹ BHXH, BHYT (kèm phụ lục)", "Quy định đầu tư từ quỹ bảo hiểm xã hội, bảo hiểm y tế"))
        self.assertFalse(same_title("Luật Bảo hiểm y tế", "Luật sửa đổi, bổ sung một số điều của Luật Bảo hiểm y tế"))

    def test_consolidated(self):
        r = row(official_number="22/VBHN-VPQH", title="Văn bản hợp nhất 22/VBHN-VPQH (01/02/2025) Luật A")
        cases = [
            ([vbhn("40/VBHN-VPQH", "2026-03-16")], ("official_number", "cu")),
            ([vbhn("22/VBHN-VPQH", "2025-02-01")] * 2, ("official_number", "dung")),
            ([vbhn("22/VBHN-VPQH", "2026-02-01")], ("title", "lech")),
            ([vbhn("22/VBHN-VPQH", "2025-02-01"), vbhn("40/VBHN-VPQH", "2026-03-16")], ("official_number", "lech")),
            ([vbhn("22/VBHN-VPQH", "2025-02-01", con_sua_doi_chua_gop="co")], ("official_number", "lech")),
            ([vbhn("22/VBHN-VPQH", "2025-02-01", url="https://luat.example.vn/a")], ("official_number", "chua_xac_minh")),
        ]
        after = [dict(so_hieu="52/2026/QH16", ngay_hieu_luc="2027-03-01")]  # not in force yet on the milestone
        cases.append(([vbhn("22/VBHN-VPQH", "2025-02-01", con_sua_doi_chua_gop="co", sua_doi_gan_nhat=after)] * 2,
                      ("official_number", "dung")))
        newer = compare([r], [vbhn("40/2026/VBHN-LQ-VPQH", "2026-12-23", sua_doi_gan_nhat=after)])
        self.assertIn("giữ thêm bản đang có", newer[0]["ly_do"])
        both = [r, row(id="LD-01b", official_number="40/2026/VBHN-LQ-VPQH", title="VBHN 40/2026/VBHN-LQ-VPQH")]
        self.assertIn(("official_number", "dung"), found(compare(both, [vbhn("40/2026/VBHN-LQ-VPQH", "2026-12-23")] * 2)))
        outside = vbhn("22/VBHN-VPQH", "2025-02-01", url="https://luat.example.vn/a")
        cases.append(([vbhn("22/VBHN-VPQH", "2025-02-01"), outside], ("official_number", "chua_xac_minh")))
        for lookups, expected in cases:
            with self.subTest(expected):
                self.assertEqual(found(compare([r], lookups)), {expected})


if __name__ == "__main__":
    unittest.main()
