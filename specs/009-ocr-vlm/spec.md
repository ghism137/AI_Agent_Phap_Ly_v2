# Feature Specification: Đọc ảnh chụp và bản scan hợp đồng (OCR + VLM)

**Feature Branch**: `009-ocr-vlm`

**Created**: 2026-12-20

**Status**: Draft

**Input**: User description: "Ảnh chụp và PDF scan hợp đồng được đọc bằng VLM qua API hoặc OCR chạy cục bộ; văn bản thu được đi vào cùng luồng tách điều khoản. Số liệu bị nghi sai được hiển thị kèm vùng ảnh gốc. Đo CER và CER chữ số."

Nguồn: Doc_for_v2 file 1 (OCR + VLM, H4), file 3 (O1–O3, E5).

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Tải ảnh hợp đồng và rà soát như file chữ (Priority: P1)

Luật sư tải ảnh chụp/PDF scan; hệ thống chuyển thành văn bản và tách điều khoản như spec 005, rồi tra soát/rà soát được.

**Why this priority**: Pain point H4; hợp đồng nhận được thường là ảnh/scan.

**Independent Test**: Tập ảnh hợp đồng có nhãn (E5); đo CER.

**Acceptance Scenarios**:

1. **Given** ảnh chụp hợp đồng 3 trang, **When** tải lên, **Then** có danh sách điều khoản và mỗi điều khoản trỏ được về vùng ảnh.

---

### User Story 2 - Đối chiếu con số với ảnh gốc (Priority: P1)

Mỗi con số bị spec 006 nghi sai hiển thị kèm vùng ảnh gốc để người dùng kiểm tra OCR có đọc đúng không.

**Acceptance Scenarios**:

1. **Given** sai lệch tổng thanh toán từ tài liệu scan, **When** xem chi tiết, **Then** thấy vùng ảnh chứa từng con số.

---

### User Story 3 - So sánh VLM qua API và OCR cục bộ (Priority: P3)

Có số CER, CER chữ số, chi phí và thời gian của ít nhất hai phương án trên cùng tập ảnh.

### Edge Cases

- Ảnh không che được PII trước khi gửi VLM: chỉ dùng tài liệu giả lập; với ảnh người dùng thật, cảnh báo và yêu cầu đồng ý hoặc dùng OCR cục bộ.
- Ảnh nghiêng, mờ, nhiều cột: báo chất lượng thấp.
- PDF trộn trang có lớp chữ và trang scan.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Hệ thống MUST chuyển ảnh/PDF scan thành văn bản có vị trí (trang, vùng) cho từng dòng.
- **FR-002**: Văn bản thu được MUST đi vào cùng luồng tách điều khoản và che PII của spec 005.
- **FR-003**: Mỗi con số trích từ tài liệu scan MUST giữ liên kết tới vùng ảnh gốc.
- **FR-004**: Hệ thống MUST ưu tiên lớp chữ khi PDF có lớp chữ.
- **FR-005**: Phương án đọc ảnh MUST chọn được qua cấu hình [NEEDS CLARIFICATION: mặc định VLM qua API (model nào) hay OCR cục bộ (PaddleOCR/VietOCR)?]

### Key Entities

- **PageImage**: trang, ảnh, chất lượng.
- **OcrSpan**: văn bản, vùng (bbox), độ tin cậy.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: CER và CER chữ số đo được trên tập ảnh có nhãn; mục tiêu CER chữ số ≤ 1%.
- **SC-002**: 100% con số bị nghi sai từ tài liệu scan có vùng ảnh hiển thị.

## Assumptions

- Mức ưu tiên P1 trong file 3; làm ở bước 4, sau tra soát và rà soát.
- Tập ảnh đánh giá do nhóm tự chụp từ hợp đồng tự soạn.
