# Feature Specification: Sinh hợp đồng đủ nội dung bắt buộc

**Feature Branch**: `011-contract-generation`

**Created**: 2026-12-20

**Status**: Draft

**Input**: User description: "Từ mô tả giao dịch và thông tin các bên, xác định loại hợp đồng và luật điều chỉnh, lấy checklist nội dung bắt buộc từ kho luật và biểu mẫu gần nhất, sinh dàn ý rồi từng điều; chạy tra soát số liệu và rà soát trên chính bản nháp, sửa và lặp tối đa N vòng. Bản nháp đạt khi phủ đủ checklist và không còn giả thuyết trái luật."

Nguồn: Doc_for_v2 file 1 (UC5, H3), file 3 (G1–G5, bước 5).

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Soạn hợp đồng lao động từ mô tả (Priority: P1)

Luật sư mô tả: loại hợp đồng, các bên, công việc, lương, thời hạn. Hệ thống hỏi lại dữ kiện còn thiếu, rồi trả bản nháp
phủ đủ nội dung bắt buộc (Điều 21 BLLĐ 2019 và văn bản hướng dẫn có hiệu lực), mỗi điều có căn cứ.

**Why this priority**: Pain point H3; dùng lại toàn bộ spec 005–007.

**Independent Test**: 10 yêu cầu sinh hợp đồng; đo độ phủ checklist và số giả thuyết "trái luật" còn lại.

**Acceptance Scenarios**:

1. **Given** mô tả thiếu mức lương, **When** yêu cầu soạn, **Then** hệ thống hỏi lại mức lương.
2. **Given** mô tả đủ, **When** soạn xong, **Then** bản nháp phủ 100% checklist và không còn giả thuyết "trái luật".

---

### User Story 2 - Hợp đồng không có mẫu sẵn (Priority: P2)

Với loại hợp đồng dân sự thông dụng không có biểu mẫu, hệ thống dựa vào checklist từ luật (ví dụ Điều 398 BLDS 2015).

---

### User Story 3 - Xuất bản nháp (Priority: P3)

Người dùng tải bản nháp dạng docx.

### Edge Cases

- Sau N vòng vẫn còn giả thuyết trái luật: trả bản nháp kèm danh sách vấn đề còn lại, không giấu.
- Sở thích trong memory mâu thuẫn quy định bắt buộc: quy định bắt buộc thắng, báo cho người dùng.
- Loại hợp đồng chưa có checklist được duyệt: báo chưa hỗ trợ.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Hệ thống MUST xác định loại hợp đồng và luật điều chỉnh từ mô tả; không chắc thì hỏi lại.
- **FR-002**: Checklist nội dung bắt buộc MUST lấy từ dữ liệu `contract_types` đã duyệt (spec 002), có hiệu lực tại `as_of`.
- **FR-003**: Hệ thống MUST dùng biểu mẫu gần nhất trong `DATA/legal_forms/` nếu có và sở thích từ memory (spec 010).
- **FR-004**: Sinh theo dàn ý rồi từng điều; không sinh tự do cả hợp đồng trong một lần.
- **FR-005**: Bản nháp MUST qua spec 006 và 007; sửa và lặp tối đa N vòng (cấu hình).
- **FR-006**: Kết quả MUST kèm báo cáo độ phủ checklist và giả thuyết còn lại.
- **FR-007**: Thông tin các bên MUST qua bộ che PII khi gửi API.

### Key Entities

- **ContractDraft**: loại, các điều, phiên bản sau mỗi vòng, báo cáo độ phủ.
- **Checklist**: danh sách nội dung bắt buộc theo loại hợp đồng, kèm căn cứ.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Độ phủ checklist trung bình ≥ 95% trên 10 yêu cầu.
- **SC-002**: Số giả thuyết "trái luật" còn lại trung bình ≤ 0,5 mỗi bản nháp.
- **SC-003**: Chi phí mỗi bản nháp được ghi và nằm trong ngân sách.

## Assumptions

- Làm cuối cùng (bước 5) vì cần bộ rà soát ở spec 007.
- Đợt đầu: hợp đồng lao động; hợp đồng đất đai, thỏa thuận tài sản vợ chồng khi dữ liệu đạt.
- Bản nháp là tham khảo cho luật sư, không phải văn bản dùng ngay.
