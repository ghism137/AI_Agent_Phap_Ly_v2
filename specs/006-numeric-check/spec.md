# Feature Specification: Tra soát số liệu trong hợp đồng

**Feature Branch**: `006-numeric-check`

**Created**: 2026-12-20

**Status**: Draft

**Input**: User description: "Với hợp đồng trong phiên, LLM chỉ trích các bộ (giá trị, đơn vị, đối tượng, vị trí); code kiểm tra nhất quán nội bộ (tổng các đợt thanh toán bằng tổng giá trị, ngày kết thúc sau ngày bắt đầu, số bằng chữ khớp số bằng số, tỷ lệ không vượt 100%) và kiểm tra với ngưỡng luật qua rule engine (thời gian thử việc, lương thử việc, thời hạn báo trước, lương tối thiểu). Mỗi sai lệch có vị trí và cách tính."

Nguồn: Doc_for_v2 file 1 (UC3), file 3 (T1–T4, bước 2).

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Phát hiện số liệu không khớp nội bộ (Priority: P1)

Luật sư bấm "Tra soát số liệu"; hệ thống liệt kê sai lệch: tổng các đợt thanh toán khác tổng giá trị, ngày kết thúc trước
ngày bắt đầu, số viết bằng chữ khác số viết bằng số, tỷ lệ cộng lại vượt 100%. Mỗi mục có vị trí (điều khoản), giá trị
tìm thấy và phép tính.

**Why this priority**: Pain point H1; dễ nhất, dùng lại rule engine, cho kết quả demo sớm (bước 2 của file 3).

**Independent Test**: Phần lỗi số liệu của bộ hợp đồng cài lỗi (spec 003); đo precision/recall.

**Acceptance Scenarios**:

1. **Given** hợp đồng ghi tổng 300.000.000 đ, ba đợt 100, 100, 90 triệu, **When** tra soát, **Then** báo lệch 10.000.000 đ, chỉ ra ba điều khoản liên quan và phép cộng.
2. **Given** "50.000.000 đồng (Năm mươi lăm triệu đồng)", **When** tra soát, **Then** báo số và chữ không khớp.

---

### User Story 2 - Phát hiện số liệu vượt ngưỡng luật (Priority: P1)

Với hợp đồng lao động: thời gian thử việc vượt giới hạn, lương thử việc thấp hơn tỷ lệ luật định, lương dưới mức tối thiểu
vùng, thời hạn báo trước sai luật. Mỗi mục có căn cứ trích nguyên văn (dựng theo spec 004) và hiệu lực tại `as_of`.

**Independent Test**: Phần lỗi "trái luật dạng số" của bộ cài lỗi.

**Acceptance Scenarios**:

1. **Given** hợp đồng thử việc 90 ngày cho vị trí không thuộc trường hợp được phép, **When** tra soát, **Then** báo vượt giới hạn kèm Điều 25 BLLĐ 2019 trích nguyên văn.
2. **Given** vùng làm việc không xác định được, **When** kiểm lương tối thiểu, **Then** hệ thống hỏi lại vùng, không tự đoán.

---

### User Story 3 - Đối chiếu kết quả với tài liệu (Priority: P2)

Người dùng bấm vào một sai lệch để thấy đoạn gốc trong hợp đồng được tô sáng.

### Edge Cases

- Đơn vị khác nhau (triệu, nghìn, %, ngày làm việc/ngày lịch): chuẩn hóa trước khi so.
- Ngày viết nhiều dạng (dd/mm/yyyy, "ngày … tháng … năm …").
- Ngưỡng luật lấy từ văn bản có lỗi chưa xác nhận: trả "không xác định" (file 5, S4).
- LLM trích sai vị trí: kết quả phải trỏ đúng điều khoản theo vị trí ký tự.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: LLM MUST chỉ trích xuất bộ (giá trị, đơn vị, đối tượng, vị trí) theo schema; mọi phép so sánh, cộng trừ, đổi đơn vị chạy bằng code Decimal.
- **FR-002**: Hệ thống MUST có các kiểm tra nội bộ: tổng thanh toán, thứ tự ngày, số–chữ, tổng tỷ lệ; sai số làm tròn cấu hình được (mặc định 0 với VNĐ).
- **FR-003**: Hệ thống MUST kiểm tra ngưỡng luật lao động qua rule engine: thử việc (thời gian, lương), lương tối thiểu vùng, thời hạn báo trước; ngưỡng lấy từ dữ liệu luật có hiệu lực tại `as_of`.
- **FR-004**: Mỗi sai lệch MUST có: loại, điều khoản và đoạn trích, giá trị, phép tính, căn cứ (nếu là ngưỡng luật).
- **FR-005**: Thiếu dữ kiện để kiểm (vùng, loại công việc) MUST dẫn tới câu hỏi lại, không đoán.
- **FR-006**: Tính năng MUST đặt sau công tắc, mặc định tắt cho tới khi qua gate.

### Key Entities

- **NumericFact**: giá trị, đơn vị, đối tượng, vị trí.
- **Discrepancy**: loại, các NumericFact liên quan, phép tính, căn cứ.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Precision và recall cho lỗi số liệu được ghi nhận trên bộ cài lỗi (gate bước 2); mục tiêu recall ≥ 85%, precision ≥ 80%.
- **SC-002**: 100% sai lệch ngưỡng luật có căn cứ dựng bằng code.
- **SC-003**: Tra soát một hợp đồng 10 trang dưới 60 giây.

## Assumptions

- Đợt đầu chỉ hợp đồng lao động; hợp đồng dân sự/đất đai mở rộng sau.
- Bộ tính toán v1 (`be/rules/`) đã gỡ ở #52, không có rule nào để dùng lại; ngưỡng mới viết dưới dạng rule có `rule_id`, `rule_version`.

## Bài học từ bộ tính toán v1 (đã gỡ, #52)

1. **Thiếu dữ kiện thì hỏi lại, không ném lỗi.** Ví dụ #26: tổng tháng đóng BHTN cộng tháng đã nhận trợ cấp lớn hơn
   tháng làm việc làm rule ném `ValueError` thay vì báo dữ kiện mâu thuẫn và hỏi người dùng.
2. **Nguồn luật trỏ `doc_id` trong `van_ban/`, không trỏ đường dẫn file.** Ví dụ #33: `LAW_SOURCE` trỏ file Bộ luật Dân
   sự đã bị xóa nên căn cứ của rule hỏng âm thầm.
3. **LLM chọn tool và trích dữ kiện không ổn định** giữa các lần chạy và giữa các model; cần bộ eval cố định, chạy lại
   mỗi khi đổi model hay prompt, trước khi tin kết quả.
4. **Trước khi có tính tự động, hệ thống chỉ trả điều luật và công thức** kèm trích dẫn, cộng một câu cố định "chưa hỗ
   trợ tính tự động"; LLM không tự tính ra số.
