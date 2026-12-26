# Feature Specification: Harness đo lường, trace chi phí và bộ đánh giá v2

**Feature Branch**: `003-eval-harness`

**Created**: 2026-12-20

**Status**: Draft

**Input**: User description: "Đo baseline bộ eval hiện có (8 bộ, ~162 ca) và chi phí mỗi câu; trace mọi lời gọi LLM (model, token, chi phí, thời gian) với giới hạn chi phí và số bước mỗi lượt; xây bộ 20–30 hợp đồng lao động cài lỗi có đáp án, bộ PII có nhãn, bộ prompt injection, bộ câu hỏi văn bản đã bị thay."

Nguồn: Doc_for_v2 file 1 (Đánh giá), file 3 (E1–E8), file 5 (mục 8 bộ bẫy).

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Biết mỗi lượt tốn bao nhiêu (Priority: P1)

Chủ dự án xem mỗi lượt hỏi/rà soát gọi những model nào, bao nhiêu token, chi phí, thời gian từng bước; lượt vượt giới
hạn chi phí hoặc số bước bị dừng có thông báo.

**Why this priority**: Ngân sách 25–30 USD; mọi quyết định chọn model dựa vào số này (E1, E2).

**Independent Test**: Chạy 5 câu hỏi; trace có đủ trường cho mọi lời gọi; tổng chi phí khớp bảng giá cấu hình.

**Acceptance Scenarios**:

1. **Given** giới hạn 0,05 USD/lượt, **When** một lượt vượt mức, **Then** lượt dừng, trả thông báo và trace ghi lý do.
2. **Given** câu hỏi có PII, **When** xem trace, **Then** trace chỉ chứa bản đã che hoặc hash.

---

### User Story 2 - Baseline trước khi sửa (Priority: P1)

Chạy lại bộ eval hiện có với cấu hình hiện tại để có số so sánh cho mọi thay đổi v2.

**Independent Test**: Một lệnh chạy toàn bộ eval offline + online (có xác nhận chi phí ước tính trước khi chạy) và ghi kết quả.

**Acceptance Scenarios**:

1. **Given** cấu hình hiện tại, **When** chạy baseline, **Then** kết quả và chi phí mỗi câu được lưu cùng commit và cấu hình.

---

### User Story 3 - Bộ hợp đồng cài lỗi có đáp án (Priority: P1)

20–30 hợp đồng (lao động trước) từ mẫu công khai, mỗi hợp đồng cài 2–5 lỗi đã biết vị trí: số liệu, trái luật, xung đột,
thiếu nội dung, căn cứ pháp lý cũ (S17). Có công cụ chấm precision/recall theo từng loại lỗi.

**Independent Test**: Chấm một bộ kết quả giả định; precision/recall tính đúng theo định nghĩa file 1.

**Acceptance Scenarios**:

1. **Given** kết quả bắt 3/4 lỗi và có 1 cảnh báo thừa, **When** chấm, **Then** recall 0,75, precision 0,75 cho đúng loại lỗi.

---

### User Story 4 - Bộ PII, injection và văn bản đã bị thay (Priority: P2)

Có bộ hợp đồng gán nhãn PII để đo recall che và leak rate; 10–20 ca prompt injection trong tài liệu; 20–30 câu hỏi rơi vào
văn bản đã bị thay để đo stale rate (E4, E8); một bộ câu ngắn, thiếu thông tin để đo truy xuất trên cách hỏi thật của người dùng (FR-009).

### Edge Cases

- Ước tính chi phí trước khi chạy eval online; cần xác nhận khi vượt ngưỡng.
- Cache kết quả theo (hash đầu vào, phiên bản dữ liệu, model) để chạy lại eval không tốn lại tiền.
- Model qua endpoint trung gian có thể bị đổi: trace ghi model trả về thực tế.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Mọi lời gọi LLM/VLM/embedding API MUST đi qua một lớp trace chung ghi: thời điểm, bước, model yêu cầu và model thực tế, token vào/ra, chi phí, thời gian, kết quả (thành công/lỗi).
- **FR-002**: Harness MUST áp giới hạn chi phí và số bước mỗi lượt, cấu hình được.
- **FR-003**: Trace MUST không chứa PII chưa che và không chứa khóa API.
- **FR-004**: Hệ thống MUST có lệnh chạy baseline lưu kết quả kèm commit, cấu hình công tắc và tổng chi phí.
- **FR-005**: Bộ hợp đồng cài lỗi MUST có đáp án máy đọc được: loại lỗi, vị trí (điều khoản), căn cứ đúng.
- **FR-006**: Công cụ chấm MUST tính precision, recall theo loại lỗi, chi phí mỗi hợp đồng và chi phí mỗi lỗi bắt đúng.
- **FR-007**: Hệ thống MUST có cache kết quả để chạy lại eval không gọi lại API khi đầu vào không đổi.
- **FR-008**: Dữ liệu eval MUST chỉ là tài liệu tự soạn, mẫu công khai hoặc đã ẩn danh.
- **FR-009**: Harness MUST có bộ câu hỏi ngắn, thiếu thông tin (ví dụ "nghỉ việc báo trước bao lâu"), chạy bằng cùng lệnh đo truy xuất và báo số riêng với bộ câu đủ ý (chủ dự án chốt 2026-12-25, #98). Mỗi câu ghi mọi Điều được coi là đúng, vì câu thiếu thông tin có thể ứng với nhiều Điều; đáp án do người duyệt. Bộ thử 16 câu trước đây quá nhỏ: đúng hay sai một câu đã lệch 6 điểm phần trăm.

### Key Entities

- **TraceEvent**: một lời gọi model với chi phí và thời gian.
- **EvalCase / Annotation**: hợp đồng cài lỗi và đáp án.
- **EvalRun**: một lần chạy (commit, cấu hình, kết quả, chi phí).

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 100% lời gọi model trong một lượt có trace đủ trường.
- **SC-002**: Có số baseline cho 8 bộ eval hiện có và chi phí trung bình mỗi câu.
- **SC-003**: Có ít nhất 20 hợp đồng lao động cài lỗi với tổng ít nhất 60 lỗi có đáp án.
- **SC-004**: Leak rate đo được trên bộ PII; tỷ lệ chặn injection đo được trên bộ injection.

## Assumptions

- Trace lưu JSONL/SQLite cục bộ; chưa dùng dịch vụ trace bên ngoài.
- Bảng giá model là cấu hình tay, cập nhật khi đổi model.
- Người soạn đáp án hợp đồng cài lỗi là nhóm dự án; chưa có luật sư duyệt.
