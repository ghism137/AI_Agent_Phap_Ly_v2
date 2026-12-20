# Feature Specification: Memory cá nhân hóa

**Feature Branch**: `010-user-memory`

**Created**: 2026-12-20

**Status**: Draft

**Input**: User description: "Lưu sở thích và phản hồi của người dùng (vai trò, lĩnh vực hay làm, loại hợp đồng hay soạn, văn phong, điều khoản ưa dùng, giả thuyết bị đánh dấu sai) để dùng lại ở phiên sau; không lưu nội dung tài liệu, tên các bên, số liệu cụ thể; chỉ ghi khi người dùng xác nhận; người dùng xem và xóa được."

Nguồn: Doc_for_v2 file 1 (UC6, H5), file 3 (M1–M5, E7).

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Giảm cảnh báo đã bị đánh dấu sai (Priority: P1)

Người dùng đánh dấu một giả thuyết rà soát là sai và xác nhận "nhớ cái này"; ở lần rà soát sau, cảnh báo tương tự được
hạ mức hoặc ẩn kèm lý do.

**Why this priority**: Là cách đo được giá trị của memory (E7: precision tăng, recall không giảm).

**Independent Test**: Chạy bộ cài lỗi trước và sau khi nạp phản hồi.

**Acceptance Scenarios**:

1. **Given** người dùng đánh dấu sai giả thuyết loại X, **When** rà hợp đồng khác có điều khoản tương tự, **Then** giả thuyết đó được ghi "đã bị bạn đánh dấu sai trước đây".

---

### User Story 2 - Nhớ sở thích soạn thảo (Priority: P2)

Lĩnh vực, loại hợp đồng hay soạn, điều khoản ưa dùng được dùng trong sinh hợp đồng (spec 011).

---

### User Story 3 - Xem và xóa memory (Priority: P2)

Người dùng xem danh sách mục đã nhớ và xóa từng mục hoặc tất cả.

### Edge Cases

- Mục memory chứa PII: bị che trước khi ghi; mục không qua được bộ che bị từ chối.
- Memory mâu thuẫn nhau: mục mới hơn ưu tiên.
- Memory cũ ít liên quan: điểm giảm theo thời gian.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Hệ thống MUST chỉ ghi memory khi người dùng xác nhận.
- **FR-002**: Mỗi mục memory MUST qua bộ che PII trước khi ghi; không lưu nội dung tài liệu, tên các bên, số liệu cụ thể.
- **FR-003**: Truy xuất MUST chấm điểm theo độ liên quan và độ mới; chỉ đưa vài mục điểm cao nhất vào prompt.
- **FR-004**: Người dùng MUST xem và xóa được memory của mình.
- **FR-005**: Memory MUST tồn tại qua phiên [NEEDS CLARIFICATION: lưu bằng store dài hạn của LangGraph với SQLite/Postgres, và có cần nhiều người dùng (user_id) trong v2 không?]

### Key Entities

- **MemoryItem**: user_id, loại (sở thích / phản hồi), nội dung đã che, nguồn, thời gian tạo/cập nhật.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Precision trên bộ cài lỗi tăng sau khi nạp phản hồi, recall không giảm.
- **SC-002**: 0 mục memory chứa PII trên bộ kiểm tra.

## Assumptions

- Một người dùng thử nghiệm trong v2.
- Làm ở bước 4 của file 3.
