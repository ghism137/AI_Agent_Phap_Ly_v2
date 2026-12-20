# Feature Specification: Hợp đồng dữ liệu luật v2 (data contract)

**Feature Branch**: `001-data-contract`

**Created**: 2026-12-20

**Status**: Draft

**Input**: User description: "Chuẩn hóa ranh giới giữa đội crawl (người khác làm) và hệ thống: mọi văn bản luật đi vào ingestion phải theo chuẩn file 4 (thư mục, tên file, metadata cấp văn bản, manifest.jsonl); có bộ kiểm tra tự động chặn dữ liệu sai; chuyển bộ dữ liệu lao động đã crawl (Data_Raw_n_Processing, release phase1) sang chuẩn này."

Nguồn: Doc_for_v2 file 4 (mục 3, 9, 10), file 2 (vấn đề 1, 2, 5, 6, 7), file 3 (D1, D2, D5).

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Đội crawl nộp lô văn bản và nhận kết quả kiểm tra (Priority: P1)

Người crawl đặt văn bản vào `DATA_v2/` theo chuẩn thư mục, tên file và `*.meta.json`, rồi chạy bộ kiểm tra. Bộ kiểm tra
trả danh sách lỗi cụ thể theo từng file (thiếu trường, sai enum, sai quy tắc tên, nguồn ngoài danh sách, trùng hash,
doc_id trùng) và chỉ ghi các văn bản đạt vào `manifest.jsonl`.

**Why this priority**: Crawl do người khác làm; đây là điểm bàn giao duy nhất. Không có nó, dữ liệu sai đi thẳng vào index.

**Independent Test**: Chuẩn bị một thư mục mẫu gồm văn bản đạt và văn bản cài lỗi từng loại; chạy kiểm tra; mọi lỗi cài
sẵn được báo đúng loại, văn bản đạt vào manifest.

**Acceptance Scenarios**:

1. **Given** một `*.meta.json` thiếu `valid_from`, **When** chạy kiểm tra, **Then** file bị từ chối với thông báo nêu đúng trường thiếu.
2. **Given** `source_url` thuộc thuvienphapluat.vn, **When** chạy kiểm tra, **Then** file bị từ chối vì nguồn không được phép.
3. **Given** hai file cùng `file_sha256`, **When** chạy kiểm tra, **Then** file thứ hai bị từ chối là bản trùng.
4. **Given** lô hợp lệ, **When** chạy kiểm tra, **Then** `manifest.jsonl` có đúng một dòng cho mỗi văn bản, chạy lại không đổi kết quả.

---

### User Story 2 - Chuyển dữ liệu lao động hiện có sang chuẩn v2 (Priority: P1)

Bộ dữ liệu lao động đã crawl (release `phase1-febf5129f0e33d40`, 61 văn bản, 3.110 chunk) được chuyển sang cấu trúc
`DATA_v2/lao_dong/` (và `chung/` khi dùng chung) với metadata cấp văn bản theo file 4. Trường không có bằng chứng từ
nguồn thì để trống và bị đánh dấu "cần bổ sung", không điền giá trị giả.

**Why this priority**: Lao động là lĩnh vực demo trước; dữ liệu đã có nhưng chưa theo chuẩn.

**Independent Test**: Chạy bộ chuyển đổi rồi chạy bộ kiểm tra của Story 1; báo cáo cho biết bao nhiêu văn bản đạt, bao
nhiêu thiếu trường nào.

**Acceptance Scenarios**:

1. **Given** văn bản có `issued_date = 2020-01-01` không có bằng chứng nguồn, **When** chuyển đổi, **Then** giá trị bị bỏ và văn bản vào danh sách cần bổ sung.
2. **Given** văn bản có tiêu đề "Văn bản 02/2025/NĐ-CP" hoặc chứa "(mock)", **When** chuyển đổi, **Then** văn bản không được đánh dấu đạt.
3. **Given** BLLĐ hợp nhất (VBPLHN2026), **When** chuyển đổi, **Then** `doc_id`, `official_number`, `is_consolidated`, `consolidates` đúng theo file 4, năm ban hành không bị gán 2026.

---

### User Story 3 - Báo cáo độ phủ danh mục (Priority: P2)

Chủ dự án xem báo cáo: với danh mục văn bản P0/P1/P2 của file 4 mục 5–8, văn bản nào đã có trong manifest, văn bản nào
còn thiếu, văn bản nào là bản cũ (đã bị thay).

**Why this priority**: Giúp giao việc cho đội crawl và biết khi nào đủ dữ liệu để đánh giá.

**Independent Test**: Chạy báo cáo trên manifest hiện có; danh sách thiếu khớp cột "Repo" của file 4.

**Acceptance Scenarios**:

1. **Given** manifest không có NĐ 158/2025, **When** chạy báo cáo, **Then** văn bản hiện ở nhóm "thiếu, P0".

### Edge Cases

- Văn bản thuộc nhiều lĩnh vực: phải nằm ở `chung/`, `groups` ghi đủ mã nhóm; cùng doc_id ở hai thư mục bị từ chối.
- Phụ lục, mẫu biểu: có `parent_doc_id`; doc_id dạng `{so_hieu}__mau01`.
- File `.doc` cũ hoặc PDF scan: được nhận kèm ghi chú, báo cho đội xử lý.
- Unicode tổ hợp và dựng sẵn: chuẩn hóa NFC trước khi băm và so khớp.
- `status_checked_at` quá 30 ngày trước ngày ingest: cảnh báo.
- VBHN thiếu `consolidated_through`: từ chối.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Hệ thống MUST định nghĩa schema metadata cấp văn bản đúng file 4 mục 9 (tên trường, kiểu, bắt buộc, enum `doc_type`, `status`, `domain`, `source_site`, `contract_types`).
- **FR-002**: Hệ thống MUST kiểm tra quy tắc thư mục và tên file theo file 4 mục 3 (`{so_hieu_chuan}__{ten_ngan}[__{hau_to}].{ext}`, chỉ ASCII).
- **FR-003**: Hệ thống MUST chỉ nhận `source_url` thuộc danh sách domain bậc 1–2 (file 4 mục 2) và ghi `source_tier` tương ứng; danh sách domain nằm trong một file cấu hình duy nhất dùng chung với tính năng tra cứu web (spec 008).
- **FR-004**: Hệ thống MUST tính lại `file_sha256` và đối chiếu với metadata; từ chối file trùng hash hoặc trùng doc_id.
- **FR-005**: Hệ thống MUST phát hiện giá trị giữ chỗ/giả: tiêu đề dạng "Văn bản <số hiệu>", chữ "mock", ngày không có bằng chứng; văn bản như vậy không được đánh dấu đạt.
- **FR-006**: Hệ thống MUST ghi `manifest.jsonl` một cách xác định (cùng đầu vào → cùng nội dung) và chỉ chứa văn bản đạt.
- **FR-007**: Hệ thống MUST xuất báo cáo kiểm tra đọc được bởi người (theo file, theo loại lỗi) và máy (JSON).
- **FR-008**: Hệ thống MUST cung cấp bộ chuyển đổi một chiều từ release lao động hiện có sang chuẩn v2, không ghi đè dữ liệu gốc.
- **FR-009**: Hệ thống MUST có báo cáo độ phủ so với danh mục file 4 mục 5–8 (danh mục lưu dạng dữ liệu, không viết cứng trong code).
- **FR-010**: Bộ kiểm tra MUST chạy được độc lập với backend (đội crawl dùng mà không cần Qdrant, model hay khóa API).
- **FR-011**: `verified_by` MUST có giá trị trước khi văn bản được nhận vào ingestion.

### Key Entities

- **DocumentMeta**: metadata cấp văn bản (file 4 mục 9): định danh, hiệu lực, quan hệ (amends, replaces, guides, consolidates), nguồn, file, người tải/duyệt.
- **ManifestEntry**: một dòng của `manifest.jsonl` = DocumentMeta đã đạt kiểm tra.
- **ValidationReport**: danh sách lỗi/cảnh báo theo file và tổng hợp theo loại.
- **CatalogItem**: một văn bản trong danh mục file 4 (nhóm, vai trò, ưu tiên, tình trạng repo).

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Trên bộ mẫu cài lỗi (ít nhất 1 ca cho mỗi loại lỗi ở FR-002 đến FR-005), bộ kiểm tra bắt 100% lỗi và 0 báo nhầm trên văn bản hợp lệ.
- **SC-002**: 100% văn bản trong manifest có `official_number`, `short_name`, `valid_from`, `status`, `source_url` hợp lệ.
- **SC-003**: Báo cáo chuyển đổi dữ liệu lao động nêu chính xác số văn bản đạt và số văn bản thiếu theo từng trường.
- **SC-004**: Đội crawl chạy kiểm tra một lô 50 văn bản trong dưới 1 phút trên máy dev.

## Assumptions

- Danh mục, nguồn và schema theo file 4 phiên bản 1.0 (19/12/2026); khi file 4 đổi, schema đổi theo phiên bản.
- Thư mục dữ liệu v2 là `DATA_v2/` ở gốc repo; dữ liệu cũ `DATA/` giữ nguyên cho đến khi spec 002 chuyển xong.
- Link nguồn đầy đủ của dữ liệu lao động có thể nằm ngoài release (danh sách crawl của chủ dự án) [NEEDS CLARIFICATION: link nguồn và ngày hiệu lực thật của 61 văn bản lao động đang lưu ở đâu, hay phải crawl lại theo file 4?]
- File lớn (docx/pdf) có được commit vào git hay chỉ manifest [NEEDS CLARIFICATION: lưu file gốc trong git, Git LFS, hay ngoài repo?]
