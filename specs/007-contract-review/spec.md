# Feature Specification: Rà soát hợp đồng và sinh giả thuyết

**Feature Branch**: `007-contract-review`

**Created**: 2026-12-20

**Status**: Draft

**Input**: User description: "Rà soát hợp đồng trong phiên, sinh danh sách giả thuyết có căn cứ thuộc các nhãn: trái luật, xung đột giữa hai điều khoản, thiếu nội dung bắt buộc, mơ hồ, căn cứ pháp lý cũ/sai. So cặp điều khoản chỉ trong cùng chủ đề, model rẻ lọc trước, model mạnh xác nhận. Mỗi giả thuyết có nhãn, điều khoản, căn cứ, mức tin cậy và được trình bày là cần luật sư xem."

Nguồn: Doc_for_v2 file 1 (UC4), file 3 (R1–R5, bước 3), file 5 (S17, nhãn "căn cứ pháp lý").

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Điều khoản trái luật (Priority: P1)

Mỗi điều khoản được dùng làm truy vấn vào kho luật (lọc theo `as_of` = ngày ký hợp đồng); hệ thống báo điều khoản mâu
thuẫn quy định bắt buộc, kèm điều luật trích nguyên văn.

**Why this priority**: Pain point H2; tính năng chính của v2.

**Independent Test**: Phần lỗi "trái luật" của bộ cài lỗi; đo precision/recall; 100% giả thuyết có căn cứ.

**Acceptance Scenarios**:

1. **Given** điều khoản "người lao động phải bồi thường 3 tháng lương nếu nghỉ không báo trước" vượt mức luật, **When** rà soát, **Then** có giả thuyết "trái luật" kèm điều luật liên quan.
2. **Given** điều khoản hợp lệ, **When** rà soát, **Then** không sinh giả thuyết trái luật.

---

### User Story 2 - Hai điều khoản mâu thuẫn nhau (Priority: P1)

Hệ thống phát hiện hai điều khoản trong cùng hợp đồng quy định khác nhau về cùng một thời hạn hoặc nghĩa vụ, kèm hai
đoạn trích; chỉ so các cặp cùng chủ đề để giữ chi phí.

**Independent Test**: Phần lỗi "xung đột" của bộ cài lỗi; ghi chi phí mỗi hợp đồng.

**Acceptance Scenarios**:

1. **Given** Điều 3 ghi thử việc 30 ngày, Điều 9 ghi 60 ngày, **When** rà soát, **Then** có giả thuyết "xung đột" trích cả hai.

---

### User Story 3 - Thiếu nội dung bắt buộc và căn cứ cũ (Priority: P2)

Đối chiếu danh sách điều khoản với checklist theo loại hợp đồng (spec 012 FR-010); chỉ mục `bat_buoc` bị thiếu mới thành giả thuyết "thiếu"; hợp đồng
dẫn luật đã hết hiệu lực hoặc số hiệu sai sinh giả thuyết "căn cứ pháp lý" (S17), không sửa hợp đồng.

**Acceptance Scenarios**:

1. **Given** hợp đồng lao động không có nội dung về bảo hiểm xã hội, **When** rà soát, **Then** có giả thuyết "thiếu" kèm Điều 21 BLLĐ 2019.
2. **Given** hợp đồng dẫn "Bộ luật Lao động 2012", **When** rà soát, **Then** có giả thuyết "căn cứ pháp lý" nêu BLLĐ 2019 thay thế từ 01/01/2021.
3. **Given** hợp đồng không có mục giải quyết tranh chấp, và checklist ghi mục này là `nen_co`, **When** rà soát, **Then** không có giả thuyết "thiếu"; mục đó nằm trong danh sách gợi ý.

---

### User Story 4 - Phản hồi trên giả thuyết (Priority: P3)

Người dùng đánh dấu giả thuyết đúng/sai; phản hồi được lưu cho spec 010 (memory).

### Edge Cases

- Điều khoản thuộc nhiều chủ đề: được so trong mỗi chủ đề, không trùng cặp.
- Quy định phụ thuộc địa phương: giả thuyết nêu "phụ thuộc quy định của tỉnh".
- Xung đột giữa các quy định luật (không phải giữa điều khoản): xử lý theo spec 004.
- Vượt giới hạn chi phí lượt: dừng có thông báo, trả phần đã rà.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Mỗi giả thuyết MUST có: nhãn (trái luật / xung đột / thiếu / mơ hồ / căn cứ pháp lý), điều khoản liên quan, căn cứ, mức tin cậy, câu "cần luật sư xem".
- **FR-002**: Giả thuyết "trái luật", "thiếu" MUST có căn cứ là điều luật dựng theo spec 004; "xung đột", "mơ hồ" MUST có đoạn trích hợp đồng. "Thiếu" MUST chỉ dùng cho mục `muc_do = bat_buoc` (spec 002 FR-010) có hiệu lực tại `as_of`; mục `nen_co` bị thiếu thì đưa vào danh sách gợi ý riêng, không phải giả thuyết và không tính vào precision, recall (chủ dự án đồng ý 2026-12-26).
- **FR-003**: Validator MUST chặn giả thuyết không có căn cứ hợp lệ.
- **FR-004**: So cặp MUST chỉ trong cùng chủ đề; bước lọc dùng model rẻ, chỉ cặp bị nghi chuyển cho model mạnh (cascade).
- **FR-005**: Truy xuất luật cho rà soát MUST dùng `as_of` = ngày ký hợp đồng (hỏi lại nếu không xác định được).
- **FR-006**: Kết quả rà soát MUST trả theo từng phần (streaming) để người dùng không chờ hết hợp đồng.
- **FR-007**: Rà soát nhiều điều khoản MUST đạt yêu cầu độ trễ dù reranker chạy CPU [NEEDS CLARIFICATION: rerank qua GPU thuê (RERANK_URL), reranker qua API, hay bỏ rerank ở bước rà soát?]
- **FR-008**: Tính năng MUST đặt sau công tắc, mặc định tắt tới khi qua gate bước 3.

### Key Entities

- **Hypothesis**: nhãn, điều khoản, căn cứ (chunk_id hoặc đoạn trích hợp đồng), mức tin cậy, phản hồi người dùng.
- **ClausePair**: cặp điều khoản cùng chủ đề, kết quả lọc.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Precision và recall cho "trái luật" và "xung đột" được ghi nhận trên bộ cài lỗi; mục tiêu recall ≥ 70%, precision ≥ 60% ở bản đầu.
- **SC-002**: 100% giả thuyết hiển thị có căn cứ hợp lệ.
- **SC-003**: Rà một hợp đồng 10 trang dưới khoảng 2 phút.
- **SC-004**: Có số chi phí mỗi hợp đồng và chi phí mỗi lỗi bắt đúng cho ít nhất hai cấu hình (một model mạnh / cascade).

## Assumptions

- Bản đầu tập trung hợp đồng lao động; đất đai và hôn nhân gia đình khi dữ liệu đạt spec 001–002.
- Nhãn "mơ hồ" là P2, có thể để sau.
