# Feature Specification: Tra cứu web kiểm tra hiệu lực văn bản

**Feature Branch**: `008-validity-web-check`

**Created**: 2026-12-20

**Status**: Draft

**Input**: User description: "Khi điểm truy xuất thấp, khi lần kiểm tra hiệu lực đã cũ, hoặc khi câu hỏi có từ chỉ thời điểm, hệ thống tra nguồn chính thống trên web để kiểm tra hiệu lực văn bản sắp trích dẫn. Quy tắc kích hoạt, danh sách domain, xử lý mâu thuẫn nằm trong code; model rẻ chỉ thực thi skill cố định và trả bản ghi theo schema. Cache theo doc_id; văn bản mới/bị thay được đưa vào hàng đợi cho đội crawl."

Nguồn: Doc_for_v2 file 1 (UC7), file 3 (W1–W7), file 5 (S16).

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Cảnh báo khi văn bản trong kho đã bị thay (Priority: P1)

Người dùng hỏi về xử phạt lao động; kho có NĐ 12/2022 nhưng nguồn bậc 1 cho biết đã bị NĐ 283/2026 thay. Câu trả lời
nói rõ văn bản nào thay thế, từ ngày nào, và kho chưa có nội dung văn bản mới; không tự viết nội dung văn bản mới từ đoạn
trích tìm kiếm.

**Why this priority**: Kho luôn chậm hơn thực tế; giảm stale rate (E8).

**Independent Test**: Bộ 20–30 câu hỏi văn bản đã bị thay; so stale rate RAG thuần và RAG + tra cứu.

**Acceptance Scenarios**:

1. **Given** văn bản sắp trích có `replaced_by` trên nguồn bậc 1, **When** trả lời, **Then** chunk bị đánh dấu cũ và câu trả lời nêu văn bản thay thế.
2. **Given** kết quả chỉ có trên trang bên thứ ba, **When** xử lý, **Then** chỉ dùng làm manh mối lấy số hiệu rồi tra lại nguồn chính thống; nội dung không vào câu trả lời.

---

### User Story 2 - Chi phí tăng theo số văn bản, không theo số câu hỏi (Priority: P2)

Kết quả kiểm tra hiệu lực được cache theo doc_id với TTL; hỏi lại trong thời hạn không tra lại web.

**Acceptance Scenarios**:

1. **Given** doc_id đã kiểm tra 3 ngày trước, TTL 7 ngày, **When** hỏi lại, **Then** không có lời gọi web.

---

### User Story 3 - Hàng đợi cho đội crawl (Priority: P3)

Văn bản mới hoặc bị thay phát hiện qua tra cứu được ghi vào hàng đợi theo định dạng spec 001 để đội crawl xử lý.

### Edge Cases

- Nội dung web chứa prompt injection: bọc trong thẻ dữ liệu, đầu ra không đúng schema bị loại.
- Nguồn bậc 1 và bậc 2 mâu thuẫn: ưu tiên bậc 1, rồi RAG đã kiểm tra, rồi bậc 2; bên thứ ba bị loại.
- Dịch vụ tìm kiếm lỗi/hết hạn mức: trả lời bằng RAG kèm ghi chú "chưa kiểm tra được hiệu lực".

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Quy tắc kích hoạt MUST nằm trong code: điểm truy xuất cao nhất dưới ngưỡng, hoặc `status_checked_at` cũ hơn thời hạn, hoặc câu hỏi có từ chỉ thời điểm.
- **FR-002**: Skill kiểm tra hiệu lực MUST tạo truy vấn theo mẫu, chỉ đọc domain bậc 1–2 (danh sách dùng chung với spec 001 FR-003, đọc qua `be/intake/legal_sources.py`, không giữ bản riêng), trả bản ghi schema: doc_id, status, replaced_by, amended_by, source_url, source_tier.
- **FR-003**: Xử lý mâu thuẫn RAG–web MUST bằng code theo thứ tự ưu tiên nguồn; model không chọn.
- **FR-004**: Kết quả MUST được cache theo doc_id với TTL cấu hình (7–30 ngày).
- **FR-005**: Mọi lời gọi web và model MUST qua trace và giới hạn chi phí (spec 003).
- **FR-006**: Hệ thống MUST dùng một dịch vụ tìm kiếm có lọc domain [NEEDS CLARIFICATION: dùng dịch vụ search nào (có lọc domain, chi phí), hay API tra cứu của vbpl.vn nếu có?]

### Key Entities

- **ValidityCheck**: doc_id, status, replaced_by, amended_by, source_url, source_tier, checked_at.
- **CrawlQueueItem**: số hiệu, lý do (mới/bị thay), nguồn phát hiện.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Stale rate giảm rõ so với RAG thuần trên bộ E8.
- **SC-002**: Chi phí trung bình mỗi câu tăng không quá 20% nhờ cache.
- **SC-003**: 0 câu trả lời lấy nội dung từ nguồn bên thứ ba.

## Assumptions

- Tra cứu web chỉ kiểm tra hiệu lực, không lấy nội dung câu trả lời từ web.
- Mô hình quyết định cho bước kích hoạt (W7) để sau.
