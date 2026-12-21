# Kế hoạch: chuyển kho dữ liệu lao động cũ sang chuẩn metadata mới

**Trạng thái**: đề xuất, chờ chủ dự án quyết (2026-12-21). Chưa sửa dữ liệu nào.
**Phạm vi**: `Data/Data_Raw_n_Processing/` (kho crawl và xử lý Phase 1, chỉ lao động) và `Data/DATA/` (dữ liệu cũ của repo).
**Đích**: `Data/DATA_v2/` theo spec 001 (metadata, quan hệ, bằng chứng) qua quy trình B1–B5 của spec 002.

## 1. Kho cũ có gì (đo ngày 2026-12-21)

| Phần | Số liệu | Đánh giá |
|---|---|---|
| File nguồn đã đăng ký (`registry/sources.json`) | 266 file; **sha256 khớp 266/266** | File còn nguyên vẹn |
| Link nguồn của file | 48/266 có `source_url` (công báo, chinhphu.vn, vbpl.vn); 218 không có | Thiếu nguồn cho phần lớn file |
| Ngày tải (`collected_at`) | 0/266 | Không biết tải lúc nào |
| Người tải | Không có trường nào ghi | Không biết ai tải |
| File chưa đăng ký trong `raw/` | 91 (`word/` 73, `PD4/` 14, `official/` 4) | Chưa rõ nguồn |
| Định dạng | docx 117, pdf 37, html 6 (trang toàn văn, không phải trang thuộc tính), md 106 | md là bản gõ lại, không phải bản gốc |
| Văn bản (`registry/documents.json`) | 61; 40 `verified` có ngày ban hành + hiệu lực, 21 `pending` chưa có ngày | Xem mục 2 |
| Quan hệ đã kiểm (`relations_verified.json`) | 31: `amends` 21, `repeals` 10; 21 cấp văn bản, 10 cấp điều; đều có `effective_from` và vị trí bằng chứng (trang/Điều) | Thiếu câu trích nguyên văn |
| Quan hệ ứng viên (`relations_candidates.json`) | 95 (`supplements` 32, `amends` 26, `guides` 16, `references` 16, `replaces` 3, `repeals` 2), chưa kiểm | Chỉ dùng làm gợi ý |
| `crawl_plan.md` | 75 văn bản kèm link nguồn chính thống | Gợi ý cột `source_url` |

### "Verified" trong kho cũ nghĩa là gì

Người kiểm ghi trong registry là agent (`Codex /root`, `Codex source comparison`, `BHYT Chain Resolver`, `sol-medium`),
đối chiếu với bản PDF công báo theo **vị trí** (ví dụ `pdf/page:1;pdf/page:9/article:3`), không có câu trích nguyên văn,
và ghi rõ "Legal reviewer sign-off remains separate". Không có bước người duyệt. Theo spec 001 (FR-014–FR-016) các giá trị
này **chưa đạt**: thiếu câu trích để máy kiểm, thiếu người duyệt (`verified_by`).

### Khớp với danh mục mới (`Data/DATA_v2/catalog.csv`, 56 dòng)

- **16 dòng có trong kho cũ** (đều lao động): LD-01, 02, 03, 05, 06, 07, 09, 10, 11, 12, 13, 14, 15, 16, 17, 21.
- **5 dòng lao động không có**: LD-04 (337/2025/NĐ-CP), LD-08 (12/2025/TT-BNV), LD-18 (283/2026/NĐ-CP), LD-19
  (50/2024/QH15), LD-20 (105/2026/NĐ-CP). LD-04 và LD-18 có file trong `Data/DATA/Lao_Dong/` nhưng không rõ nguồn (mục 3).
- 35 dòng hôn nhân gia đình, đất đai, dùng chung: kho cũ không có (đúng phạm vi cũ).
- **45 văn bản kho cũ có nhưng danh mục không có**, trong đó có văn bản đã bị thay mà spec 002 US1 cần để đo `as_of`
  (BLLĐ 2012 `10/2012/QH13`, NĐ 12/2022), và chuỗi văn bản là đích của quan hệ đã kiểm (`146/2018/NĐ-CP` 16 quan hệ,
  `25/2008/QH12` 8 quan hệ).

## 2. Ánh xạ sang metadata mới (spec 001)

| Trường mới | Lấy từ kho cũ | Cách vào `DATA_v2` | Còn phải làm |
|---|---|---|---|
| File văn bản | `raw/official/` (ưu tiên), `raw/word/`, `raw/PD4/` | Chép vào `_inbox/{id}/` bằng lệnh `seed-legacy` (mục 4); B1 băm và đặt tên lại | Không dùng `manual_md/`, `hf/` (không phải bản gốc/nguồn bậc 1–2) |
| `source_url`, `source_site` | 48 file có URL; 75 link trong `crawl_plan.md` | Ghi vào `catalog.csv` cột `source_url` **dạng gợi ý**, cột `notes` ghi "link từ kho cũ, cần xác nhận" | Người tải mở link, xác nhận đúng văn bản |
| `source_snapshot` (`__nguon.html`) | Không có | — | **Người tải lưu trang thuộc tính cho từng văn bản** (việc tay chính) |
| `retrieved_at` | Không có | Lấy theo bản lưu trang nguồn (như mọi văn bản) | — |
| `crawler` | Không có | Mã thành viên `legacy` (vai trò: kho cũ) trong `members.csv` | Chủ dự án duyệt thêm mã |
| `official_number`, `issued_date`, `issuer` | registry | B2 trích lại từ file (`method = file_text`); B4 so với registry, lệch thì cảnh báo | — |
| `valid_from`, `valid_to`, `status` | registry (40 văn bản) | B3 đề xuất lại kèm câu trích; B4 so với registry, lệch thì cảnh báo | 21 văn bản `pending` làm như văn bản mới |
| Quan hệ (`relations.jsonl`) | 31 quan hệ đã kiểm | Chuyển định dạng (bảng dưới) thành `proposed.relations.jsonl` với `method = agent`, `agent = legacy`; B3 điền câu trích tại vị trí bằng chứng; B4 kiểm như mọi đề xuất | Người duyệt B5 |
| Quan hệ ứng viên | 95 | Đưa vào B3 làm gợi ý, không tự thành đề xuất | — |
| `verified_by` | — | B5 | Người duyệt khác người tải |

Chuyển định dạng quan hệ đã kiểm:

| Kho cũ | Mới |
|---|---|
| `relation_type` `amends` / `repeals` | `type` giữ nguyên |
| `source_doc_id` `doc:45/2019/QH14` | `doc_id` theo quy tắc spec 001 (`45_2019_QH14`) |
| `source_provision_id` `…:body/article:220` | `source_locator` `d220`; khoản/điểm `dNkMpX` |
| `target_locators` `[["body"]]` | `target_locator` `null` (cả văn bản); vị trí điều/khoản → locator |
| `effective_from` | giữ nguyên |
| `evidence_source_id` + `evidence_locator` | B3 mở đúng trang/Điều, chép câu trích nguyên văn vào `provenance.evidence`, `evidence_file` = file văn bản |

## 3. `Data/DATA/` (dữ liệu cũ của repo)

| Phần | Nguồn gốc tìm được | Dùng thế nào |
|---|---|---|
| `word/` (110 file) | 95 file trùng từng byte với `raw/` của kho cũ | Giữ: code biểu mẫu đang đọc (`be/forms`) |
| `legal_forms/` | Xuất từ pipeline kho cũ; 92/101 nguồn không có URL; nghiệm thu kỹ thuật (37/37 test) nhưng ghi rõ `LEGAL_APPLICABILITY_UNVERIFIED` | Giữ cho biểu mẫu; không coi metadata là đúng |
| `Lao_Dong/` (18 docx) | **Không trùng byte với kho cũ**, không có ghi chép nguồn, người tải, ngày tải; xuất hiện lần đầu trong repo ngày 2026-09-23 | Không nhập thẳng. Chỉ dùng khi bản tải lại từ nguồn chính thống trùng nội dung (B4 so chữ); nếu không thì bỏ |

## 4. Việc đề xuất (chủ dự án chọn)

| # | Việc | Ghi vào | Mặc định đề xuất |
|---|---|---|---|
| Q1 | Lệnh `python -m intake seed-legacy`: khớp dòng danh mục với file kho cũ theo số hiệu, chép vào `_inbox/{id}/` (không sửa kho cũ), ghi `notes` "nạp từ kho cũ" | Spec 002: task mới trong US0 sau T016 | Làm |
| Q2 | Gợi ý `source_url` từ kho cũ vào `catalog.csv` (16 dòng LD có trong kho cũ) | `Data/DATA_v2/catalog.csv` | Làm, kèm ghi chú "cần xác nhận" |
| Q3 | Thêm mã `legacy` vào `members.csv` làm `crawler` cho file nạp từ kho cũ | `Data/DATA_v2/members.csv` | Làm |
| Q4 | Chuyển 31 quan hệ đã kiểm thành đề xuất cho B3/B4 | Spec 002: task mới trong US0 sau T019 | Làm |
| Q5 | Thêm vào danh mục các văn bản lịch sử cần cho đo `as_of` và là đích của quan hệ đã kiểm: `10/2012/QH13`, `12/2022/NĐ-CP`, `146/2018/NĐ-CP`, `25/2008/QH12`, `58/2014/QH13`, `75/2023/NĐ-CP`, `02/2025/NĐ-CP`, `74/2024/NĐ-CP` (vai trò `lich_su`) | `catalog.csv` + file 4 mục 5 | Làm |
| Q6 | 37 văn bản kho cũ còn lại không có trong danh mục (BHXH, BHYT, việc làm…) | — | Để trong kho, xem lại khi mở rộng phạm vi |
| Q7 | Xóa sản phẩm của pipeline cũ không dùng cho v2: `data/staging/` (282 MB), `data/releases/` (111 MB), `data/cleaned/`, `data/chunks.jsonl` (đã commit trong git riêng của kho, lấy lại được) | Kho cũ | Xóa |
| Q8 | Spec 002 research R3: xử lý số tự đánh của Word (`w:numPr`, `lvlText` như `"Điều %1."`, `start` ghi đè theo `numId`); code cũ đã gặp ca này, chữ trong docx không có số Điều/Khoản/Điểm | Spec 002 research R3 + T009 | Làm |

Không làm: nhập giá trị registry làm metadata (thiếu câu trích, chưa người duyệt); dùng `manual_md/`, `hf/`; sửa file trong
kho cũ.
