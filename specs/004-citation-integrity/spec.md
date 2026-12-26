# Feature Specification: Toàn vẹn trích dẫn — trích dẫn có cấu trúc, resolver viện dẫn, xung đột quy định

**Feature Branch**: `004-citation-integrity`

**Created**: 2026-12-20

**Status**: Draft

**Input**: User description: "Model không được tự viết số hiệu/Điều: câu trả lời trả về chunk_id cho từng khẳng định, code dựng trích dẫn. Thêm resolver viện dẫn lúc ingest sinh bảng citation_links với trạng thái chuẩn, bảng errata có duyệt, và quy tắc xử lý xung đột theo cấp hiệu lực/cơ quan/thời điểm như file 5."

Nguồn: Doc_for_v2 file 5 (toàn bộ), file 2 (vấn đề 10, validator chỉ kiểm từ vựng).

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Trích dẫn không thể bịa (Priority: P1)

Mỗi khẳng định trong câu trả lời gắn với một hoặc nhiều chunk đã truy xuất; tên văn bản, số hiệu, Điều/Khoản/Điểm hiển
thị do code dựng từ metadata của chunk. Khẳng định không gắn được chunk bị loại hoặc thay bằng "chưa đủ căn cứ".

**Why this priority**: S15; nền cho mọi tính năng rà soát (spec 007) và sinh hợp đồng (spec 011).

**Independent Test**: Bộ bẫy trích dẫn: model cố ghi số hiệu/Điều không có trong ngữ cảnh; 0 trích dẫn như vậy lọt ra.

**Acceptance Scenarios**:

1. **Given** model trả khẳng định gắn chunk Khoản 1 nhưng viết "khoản 2", **When** dựng câu trả lời, **Then** trích dẫn hiển thị là Khoản 1 (từ metadata).
2. **Given** khẳng định không gắn chunk nào, **When** validator chạy, **Then** khẳng định bị loại hoặc gắn "chưa đủ căn cứ".

---

### User Story 2 - Viện dẫn trong văn bản luật có trạng thái (Priority: P1)

Mọi câu "theo Điều X Luật Y" trong kho được tách thành bản ghi liên kết với trạng thái chuẩn (resolved_exact,
resolved_official_errata, resolved_inferred, candidate, unresolved_not_found, unresolved_ambiguous, external,
target_not_in_force). Agent chỉ đi theo liên kết được phép; liên kết `candidate` hiển thị "có thể là …".

**Independent Test**: Bộ bẫy S1/S2 (bản sao có số hiệu/số Điều sai); resolver gắn đúng trạng thái, agent không dùng làm căn cứ.

**Acceptance Scenarios**:

1. **Given** viện dẫn "Nghị định 145/2020/NĐ-CB", **When** resolver chạy, **Then** trạng thái `unresolved_not_found` kèm ứng viên 145/2020/NĐ-CP, và câu trả lời dùng mẫu câu S1 của file 5.
2. **Given** viện dẫn tới văn bản đã hết hiệu lực tại `as_of`, **When** trả lời, **Then** nêu văn bản thay thế (`replaced_by`) và ngày.

---

### User Story 3 - Xung đột quy định được xử lý thống nhất (Priority: P2)

Khi hai quy định có hiệu lực tại `as_of` cho kết quả khác nhau: khác cấp → chọn cấp cao hơn và nêu quy định kia; cùng cơ
quan → chọn văn bản sau và nêu cả hai; còn lại → nhãn "xung đột cần luật sư đánh giá", không tự chọn.

**Independent Test**: Bộ bẫy S7/S8/S9 (cặp thật hoặc giả lập) cho đúng hành vi.

### Edge Cases

- Chunk có bản ghi errata: hiển thị cả nguyên văn và nội dung đính chính kèm nguồn.
- Rule engine không dùng ngưỡng từ văn bản có lỗi chưa xác nhận: trả "không xác định".
- Quy định địa phương: liên kết `external`, câu trả lời nói rõ phụ thuộc tỉnh.
- Quy định `sap_hieu_luc` (spec 012 FR-004) được dùng để trả lời và đề xuất, nhưng câu trả lời phải nêu quy định đang áp dụng trước, rồi nêu quy định sắp áp dụng kèm ngày có hiệu lực. Không được viết như đang áp dụng. Chunk mang cờ `thieu_ban_hien_hanh` (spec 012 FR-035) thì câu trả lời phải nói kho chưa có bản đang áp dụng của quy định này; câu đó dựng bằng code, không để LLM tự viết.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Đầu ra LLM ở bước tổng hợp MUST có cấu trúc: danh sách khẳng định, mỗi khẳng định kèm `chunk_id` đã có trong ngữ cảnh.
- **FR-002**: Trích dẫn hiển thị MUST được dựng bằng code từ metadata chunk (short_name, official_number, article, article_title, clause, point, source_url).
- **FR-003**: Validator MUST kiểm: chunk_id có trong ngữ cảnh, chunk có hiệu lực tại `as_of` hoặc mang nhãn `sap_hieu_luc` và khẳng định có nêu ngày bắt đầu áp dụng, số liệu trong khẳng định có trong chunk được gắn (giữ kiểm tra từ vựng hiện có).
- **FR-004**: Resolver MUST chạy lúc ingest, sinh `citation_links` theo schema file 5 mục 2, có phiên bản. Đầu vào là `cross_refs` của chunk (spec 002 FR-032): câu chữ gốc, vị trí và đích đã nối; resolver chỉ thêm trạng thái, ứng viên và bản đính chính, MUST NOT trích viện dẫn lần thứ hai (chủ dự án duyệt 2026-12-26). `cross_refs` có đích `null` thì resolver tìm ứng viên rồi gán `candidate`, `unresolved_*` hoặc `external`; tìm được ứng viên cũng không ghi ngược vào `cross_refs`.
- **FR-005**: Bảng `errata` MUST chỉ nhận bản ghi có nguồn đính chính và người duyệt; không sửa nội dung chunk.
- **FR-006**: Retrieval và tool MUST không mở rộng truy vấn theo liên kết `candidate`, `unresolved_*`, `external`.
- **FR-007**: Bộ xử lý xung đột MUST theo thuật toán file 5 mục 4, đọc bảng thứ bậc `level` theo `doc_type` từ dữ liệu cấu hình.
- **FR-008**: Mẫu câu cho các trạng thái (S1, S3, xung đột) MUST thống nhất giữa backend và frontend.
- **FR-009**: Kiểm tra entailment cho khẳng định có số liệu [NEEDS CLARIFICATION: làm trong v2 (tốn chi phí, NLI tiếng Việt cần đánh giá) hay để sau?]
- **FR-010**: Câu trả lời trích văn bản có `status = chua_xac_dinh` MUST kèm câu "Chưa xác nhận tình trạng hiệu lực của văn bản này", dựng bằng code từ metadata, không để LLM tự viết. Văn bản vẫn được dùng làm căn cứ bình thường (spec 001 FR-029; chủ dự án chốt 2026-12-24).

### Key Entities

- **Claim**: khẳng định trong câu trả lời + danh sách chunk_id.
- **CitationLink**: viện dẫn trong văn bản luật và trạng thái (file 5 mục 2).
- **Errata**: lỗi đã xác nhận trong văn bản gốc và nội dung đính chính.
- **AuthorityLevel**: thứ bậc hiệu lực theo `doc_type`.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Unsafe citation rate = 0 trên bộ bẫy (file 5 mục 8).
- **SC-002**: Resolver accuracy ≥ 90% trên bộ viện dẫn có nhãn.
- **SC-003**: Bộ eval citation hiện có không giảm so với baseline (spec 003).

## Assumptions

- Bảng thứ bậc văn bản và bảng ưu tiên luật chung/chuyên ngành cần người có chuyên môn pháp lý duyệt; trước khi duyệt, mọi xung đột ngoài quy tắc "khác cấp" và "cùng cơ quan" đều gắn `conflict_needs_review`.
- Tra vbpl.vn cho resolver dùng chung cơ chế với spec 008.
