# Feature Specification: Ingestion v2 — hiệu lực, định danh, chunk có ngữ cảnh

**Feature Branch**: `002-ingestion-v2`

**Created**: 2026-12-20

**Status**: Draft

**Input**: User description: "Sửa pipeline ingestion để đọc manifest v2: đưa hiệu lực (valid_from, valid_to, status) và định danh (tên chính thức, số hiệu, source_url) vào từng chunk và payload Qdrant; đưa tiêu đề Điều vào nội dung chunk, gộp chunk chỉ có tiêu đề; tách đến cấp điểm; giữ bảng; khử trùng lặp; lọc truy xuất theo as_of."

Nguồn: Doc_for_v2 file 2 (12 vấn đề, mục ưu tiên v2), file 3 (D1–D4, D7), file 4 (metadata cấp chunk, lưu ý kỹ thuật), file 5 (S14).

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Không trích dẫn quy định hết hiệu lực (Priority: P1)

Người dùng hỏi một câu về lao động kèm thời điểm (hoặc mặc định hôm nay). Hệ thống chỉ truy xuất các đoạn có hiệu lực
tại thời điểm đó; văn bản đã bị thay vẫn có trong kho nhưng không được dùng như đang có hiệu lực.

**Why this priority**: Vấn đề "Chặn" số 1–2 của file 2; sai thời điểm không nhận ra được bằng mắt.

**Independent Test**: Bộ câu hỏi rơi vào văn bản đã bị thay (BLLĐ 2012, NĐ 12/2022); với `as_of` hôm nay không có đoạn
nào của văn bản cũ trong top-k; với `as_of` trước ngày thay thì có.

**Acceptance Scenarios**:

1. **Given** NĐ 12/2022 có `valid_to = 2026-09-09`, **When** truy xuất với `as_of = 2026-12-20`, **Then** không trả đoạn nào của NĐ 12/2022.
2. **Given** cùng câu hỏi với `as_of = 2025-06-01`, **When** truy xuất, **Then** đoạn của NĐ 12/2022 được phép xuất hiện.

---

### User Story 2 - Trích dẫn đọc được và mở được nguồn (Priority: P1)

Mọi đoạn được hiển thị có tên văn bản chính thức, số hiệu, Điều (kèm tên Điều)/Khoản/Điểm và đường dẫn nguồn chính thống.

**Why this priority**: Vấn đề 5–6 của file 2; luật sư cần đối chiếu bản gốc.

**Independent Test**: Lấy ngẫu nhiên 50 chunk sau ingest; 100% có `short_name`, `official_number`, `article_title` (trừ phần mở đầu/phụ lục) và `source_url`.

**Acceptance Scenarios**:

1. **Given** chunk Khoản 2 Điều 36 BLLĐ, **When** đưa cho LLM, **Then** nội dung có dòng "Điều 36. <tên điều>" trước nội dung khoản.

---

### User Story 3 - Chunk sạch, không trùng, đúng cấu trúc (Priority: P2)

Index không còn chunk chỉ là tiêu đề, không có bản trùng nguyên văn; Khoản/Điểm có liên kết tới Điều cha; bảng (mức
lương, mức phạt) giữ được cấu trúc hàng/cột; văn bản có số Điều không đơn điệu bị chặn và báo lại (S14).

**Why this priority**: Vấn đề 4, 7, 9, 10, 11 của file 2; ảnh hưởng chất lượng truy xuất cho rà soát hợp đồng.

**Independent Test**: Chạy bộ đo dữ liệu sau ingest và so với số đo file 2.

**Acceptance Scenarios**:

1. **Given** Điều có tiêu đề và 3 khoản, **When** ingest, **Then** không có chunk nào chỉ chứa dòng tiêu đề; mỗi chunk khoản có `parent_chunk_id`.
2. **Given** một văn bản có số Điều nhảy ngược mà notes không giải thích, **When** ingest, **Then** văn bản bị chặn và có báo cáo.

---

### User Story 4 - Gắn thẻ điều luật quy định nội dung bắt buộc của hợp đồng (Priority: P2)

Các điều quy định nội dung bắt buộc (ví dụ Điều 21 BLLĐ 2019, Điều 398 BLDS 2015) mang thẻ `contract_types`; truy xuất được
checklist theo loại hợp đồng (D7), phục vụ spec 007 và 011.

**Independent Test**: Truy vấn theo `contract_types = hd_lao_dong` trả đúng các điều đã gắn thẻ.

**Acceptance Scenarios**:

1. **Given** loại `hd_lao_dong`, **When** lấy checklist, **Then** có Điều 21 BLLĐ 2019 kèm các khoản nội dung.

### Edge Cases

- Điều bị sửa ở thời điểm khác văn bản: `valid_from/valid_to` cấp chunk ghi đè cấp văn bản.
- VBHN và văn bản gốc cùng có trong kho: VBHN ưu tiên khi truy xuất (file 5, S5); không nhân đôi top-k.
- Văn bản `chua_co_hieu_luc`: không dùng cho `as_of` trước ngày hiệu lực.
- Collection cũ `legal_chunks` phải giữ nguyên để so sánh (không ghi đè).
- Re-ingest nhiều lần cho cùng kết quả (id xác định).

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Ingestion MUST đọc văn bản từ `manifest.jsonl` (spec 001) thay vì suy metadata từ tên thư mục/tên file; bỏ `status = in_force` gán cứng.
- **FR-002**: Mỗi chunk MUST có các trường cấp chunk của file 4 mục 9 (chunk_id dạng `{doc_id}#d{dieu}k{khoan}p{diem}`, article_title, parent_chunk_id, valid_from, valid_to, has_table, groups, domain, contract_types, content_hash, char_start/char_end, cross_refs).
- **FR-003**: Payload Qdrant MUST chứa các trường cần lọc và trích dẫn: hiệu lực, định danh, nguồn, article_title, groups, contract_types.
- **FR-004**: Truy xuất MUST nhận tham số `as_of` và chỉ trả chunk có `valid_from ≤ as_of` và (`valid_to` rỗng hoặc `valid_to ≥ as_of`).
- **FR-005**: Nội dung đưa cho LLM MUST có tiêu đề Điều (và tên Chương/Mục nếu có); chunk chỉ có tiêu đề MUST được gộp.
- **FR-006**: Parser MUST tách đến cấp Điểm khi Điều/Khoản vượt ngưỡng độ dài, và giữ bảng ở dạng có cấu trúc.
- **FR-007**: Ingestion MUST khử trùng theo `content_hash` và `file_sha256`; VBHN và văn bản gốc không cùng chiếm top-k cho cùng một quy định.
- **FR-008**: Ingestion MUST kiểm tra cấu trúc (số Điều/Khoản/Điểm tăng liên tục) và chặn văn bản vi phạm không có giải thích.
- **FR-009**: Ingestion MUST ghi vào collection mới (ví dụ `legal_chunks_v2`) với checksum, không thay đổi collection cũ.
- **FR-010**: Hệ thống MUST lưu danh sách điều luật gắn `contract_types` dạng dữ liệu được duyệt, truy xuất được theo loại hợp đồng.
- **FR-011**: Router miền MUST không cắt mất tài liệu của câu hỏi liên miền (lao động + dân sự chung) [NEEDS CLARIFICATION: bỏ lọc miền cứng, hay giữ lọc mềm bằng điểm cộng?]

### Key Entities

- **Chunk v2**: đơn vị truy xuất có định danh vị trí (Điều/Khoản/Điểm), hiệu lực, nguồn, cha–con.
- **ContractRequirement**: liên kết loại hợp đồng → các điều luật quy định nội dung bắt buộc.
- **IngestReport**: số liệu sau ingest (số chunk theo loại, trùng, chặn, thiếu trường).

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 0 chunk chỉ là tiêu đề; 0 chunk trùng nguyên văn trong `legal_chunks_v2`.
- **SC-002**: 100% chunk lao động có hiệu lực, định danh và `source_url`; 100% chunk có nhãn Điều có `article_title`.
- **SC-003**: Trên bộ câu hỏi văn bản đã bị thay (E8), tỷ lệ trích văn bản hết hiệu lực (stale rate) với `as_of` hôm nay bằng 0.
- **SC-004**: Độ phủ Điều top-5 trên bộ golden retrieval lao động không giảm so với baseline (43/45 trước v2).

## Assumptions

- Phạm vi đợt này: lao động và `chung/` liên quan; hôn nhân gia đình, đất đai ingest khi đội crawl nộp đạt spec 001.
- BGE-M3 dense giữ làm mặc định; hybrid vẫn tắt trừ khi đo lại tốt hơn.
- Danh sách điều luật mang thẻ `contract_types` do chủ dự án duyệt.
- Văn bản sửa đổi (`amends` cấp Điều, D8) để sau v2; ở đợt này chỉ ghi ở cấp văn bản.
